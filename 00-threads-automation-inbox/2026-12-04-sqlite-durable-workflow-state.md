# 자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로

<!-- relations
relations:
  - type: synergy
    target: 2026-12-04-migration-schedule-gap.md
    weight: 0.7
    note: job registry(last_success_at·first_run_at)를 표로 두면 이관 누락·첫 실행 확인이 SQL 한 줄이 된다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agentproof-task-contract.md
    weight: 0.5
    note: 시도·결과·증거를 한 트랜잭션으로 남기는 구조가 '증거 없으면 done 없다'를 DB 수준에서 받쳐준다
  - type: depends_on
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.6
    note: '마지막 성공 시각' 조회가 감시의 입력 — 상태를 어디에 두느냐가 그 조회의 비용을 정한다
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-agent-memory-ssot.md
    weight: 0.4
    note: 메모리(무엇을 기억하나)와 작업 상태(어디까지 갔나)는 다른 문제 — 같은 SQLite로 섞지 않는다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#SQLite` `#Litestream` `#WAL` `#큐` `#내구성` `#백업`

**한 줄** "durable execution이 durable infrastructure를 요구하는 건 아니다 — **오래 남아야 하는 건 컴퓨트가 아니라 워크플로 상태**" — 상태를 SQLite 한 파일에 트랜잭션으로 남기고 **Litestream이 WAL 변경분을 S3 호환 스토리지로 비동기 복제**한다. 단 **동시 쓰기 1개** 제약과 **비동기 복제 지연**은 그대로이고 Honker는 **알파** · **읽을 때** `scheduled-actions/*/state` 같은 JSON 상태 파일이 늘어날 때, 재시도·중복 방지·마지막 성공 시각이 필요할 때

## 원본 질문 & 캡처

- **원문(공유)**: @hnews50 · 2026-05-29 · https://www.threads.com/@hnews50/post/DY7vAbqDR3K — Hacker News 링크 공유: "SQLite is all you need for durable workflows" (https://obeli.sk/blog/sqlite-is-all-you-need-for-durable-workflows/)
- **원문(도구)**: @thechrisshort · 2026-05-11 · https://www.threads.com/@thechrisshort/post/DYN1tjbCcIH — "russellromney/honker: SQLite extension + bindings for Postgres NOTIFY/LISTEN semantics with durable queues, streams, pub/sub, and scheduler"
- **실사용 예**: @sergeinboca · 2026-08-06 · https://www.threads.com/@sergeinboca/post/Dbs_al2DGsi — Obelisk: Claude Code/Codex/Kimi 세션을 SQLite 한 파일(`~/.obelisk/obelisk.sqlite`)에 FTS5로 인덱싱, **100세션 약 5초**(작성자 주장)
- **캡처 없음**(블로그 원문·README 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 4번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 주장의 뼈대(블로그 원문)

> "durable execution이 durable infrastructure를 요구하는 것처럼 논의되지만, 많은 경우 그렇지 않다. **durable한 부분은 워크플로 상태**다. 컴퓨트는 싸고 버려도 된다."

- 워크플로 진행 상황을 **실행 로그**로 남기고, 이력에서 재생(replay)하고, 활동을 재시도한다. 상태는 **SQLite 파일 하나**에 트랜잭션으로 남긴다 → 네트워크 홉·별도 DB 서비스·추가 운영면이 없다.
- 백업은 **Litestream**이 WAL 변경분을 **비동기로 S3 호환 스토리지에 스트리밍**한다.
- AI 에이전트처럼 **버스트하고 실험적인** 워크로드는 "큰 공유 DB 하나"보다 **작은 서버 여러 개 + 각자 SQLite + 오브젝트 스토리지 백업**이 단순하고 싸며 장애 격리가 좋다.
- **Postgres로 가야 할 때**: 고가용성, 넓은 공유 확장성, **비동기 복제가 아닌 내구성**이 필요할 때.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| Litestream | **Apache-2.0, ★14,773**. 백그라운드에서 WAL을 추적해 로컬 파일 또는 원격 백엔드로 **증분 복제**. `litestream replicate`는 SIGINT/SIGTERM에 graceful shutdown(`shutdown-timeout` 기본 30s) | github.com/benbjohnson/litestream |
| Litestream 부작용 | 복제 시작 시 원본 DB에 내부 `_litestream_lock` 테이블을 만든다 → **스키마·페이지 수·바이트가 달라진다**(정상). 실행 중 삭제 금지 | Litestream README |
| 복제 지연 | **비동기**라 SQLite 볼륨이 사라지면 마지막 로컬 쓰기가 복제 전일 수 있다 → "고가용 공유 DB"와 같지 않다 | obeli.sk 블로그(명시) |
| Honker | **★3,060**, SQLite 확장 + 다언어 바인딩. NOTIFY/LISTEN, **at-least-once 큐**(재시도·지연·우선순위·가시성 타임아웃·dead-letter), 스트림, 스케줄러. 큐 적재와 업무 INSERT를 **같은 트랜잭션**으로 커밋(트랜잭셔널 아웃박스) | github.com/russellromney/honker |
| Honker 상태 | README 스스로 **"Alpha software. Better than experimental, not beta-quality yet."** 라이선스 표기 **Other**(OSI 표준 아님) | 위 저장소 |
| 실사용 예 | Obelisk가 에이전트 세션을 SQLite+FTS5로 인덱싱(작성자 주장, 저장소 존재) | @sergeinboca |

### 원문과 문서가 다른 점 / 주의

1. 블로그는 "SQLite면 충분하다"고 하지만 **동시 쓰기 1개**라는 제약은 그대로다. 쓰기가 몰리는 큐는 WAL + 짧은 트랜잭션 + **단일 writer**로 설계해야 한다.
2. Litestream은 **백업 도구이지 복제 클러스터가 아니다.** "서버 2대가 같은 DB를 쓴다"는 요구에는 답이 안 된다.
3. Honker는 **알파**다. 운영 자동화의 핵심 경로에 넣지 말고 실험 브랜치에서 먼저 검증한다.
4. SQLite에는 `state`를 사람이 읽을 수 있는 JSON으로 두는 장점(디버깅)이 없다. **조회 도구(CLI 한 줄)를 같이 만들어야** JSON 대비 손해가 상쇄된다.

### 미확인

- Obelisk의 "100세션 5초"는 **작성자 주장**(재현하지 않음).
- Litestream + 오라클 무료 오브젝트 스토리지 조합의 실제 비용·한도는 **미확인**(계정 한도 확인 필요).

## 에이전트 적용 방안

**난이도 ★★☆** — 스키마 설계(작업·시도·결과·에러)가 실제 난이도. SQLite/Litestream 자체는 30분. **비용** — 0원 + 오브젝트 스토리지.

- **control-room**: `scheduled-actions/*/state`를 **JSON 파일에서 SQLite로** 옮긴다.

  ```sql
  CREATE TABLE runs(
    id INTEGER PRIMARY KEY,
    action TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    exit_code INTEGER,
    input_hash TEXT,
    output_path TEXT,
    error TEXT
  );
  CREATE INDEX idx_runs_action_started ON runs(action, started_at DESC);
  ```

  재실행 판단·중복 방지·"마지막 성공 시각" 조회가 SQL 한 줄이 된다.
- **shorts-pipeline 렌더 큐**: `jobs(id, video_id, stage, attempts, visibility_until, status)` — Honker 없이도 `UPDATE jobs SET status='running' WHERE id=(SELECT id FROM jobs WHERE status='queued' ORDER BY id LIMIT 1) RETURNING *`로 충분하다. Honker는 **패턴만 참고**.
- **백업**: `litestream replicate /data/state.db s3://…`를 systemd로. 복원 리허설(`litestream restore`)을 **한 번은 해봐야** 한다 — 백업은 복원해 본 적만 백업이다.
- **하지 말 것**: 여러 프로세스가 같은 DB에 쓰기(단일 writer 유지), `_litestream_lock` 삭제, Honker를 운영 큐로 채택, 복원 리허설 없이 "백업됐다"고 보고.

## 참고 링크

- SQLite 내구성 워크플로 블로그 — https://obeli.sk/blog/sqlite-is-all-you-need-for-durable-workflows/
- Litestream — https://github.com/benbjohnson/litestream
- Honker — https://github.com/russellromney/honker
- 원문 — https://www.threads.com/@hnews50/post/DY7vAbqDR3K · https://www.threads.com/@thechrisshort/post/DYN1tjbCcIH · https://www.threads.com/@sergeinboca/post/Dbs_al2DGsi
- 이 아카이브의 연결 문서 — [이관 누락](2026-12-04-migration-schedule-gap.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) · [agentproof 작업 계약](../00-threads-inbox/2026-12-02-agentproof-task-contract.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — job registry(last_success_at·first_run_at)를 표로 두면 이관 누락·첫 실행 확인이 SQL 한 줄이 된다
- 🔗 필수 선행 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — '마지막 성공 시각' 조회가 감시의 입력 — 상태를 어디에 두느냐가 그 조회의 비용을 정한다
- 🤝 함께 쓰기 (0.5): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](../00-threads-inbox/2026-12-02-agentproof-task-contract.md) — 시도·결과·증거를 한 트랜잭션으로 남기는 구조가 '증거 없으면 done 없다'를 DB 수준에서 받쳐준다
- ↔️ 비교/대안 (0.4): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](../00-threads-inbox/2026-12-02-agent-memory-ssot.md) — 메모리(무엇을 기억하나)와 작업 상태(어디까지 갔나)는 다른 문제 — 같은 SQLite로 섞지 않는다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 관측 갈래 ② — 작업 상태와 백업
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — job registry(last_success_at·first_run_at)를 파일이 아닌 표로 두면 이관 누락이 조회로 잡힌다
- 🤝 이 문서와 함께 쓰기 (0.6): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 장부를 SQLite 한 파일(WAL)로 두는 이유가 같다
- 🤝 이 문서와 함께 쓰기 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 저널을 파일로 둘지 SQLite로 둘지 — 재개 절차가 저장 형식을 고른다
- 🤝 이 문서와 함께 쓰기 (0.6): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](2026-12-14-long-run-wake-mcp-events-swarm.md) — 재개는 상태가 트랜잭션에 있어야 성립한다 — "대화 재개 ≠ 세계 상태 복원"의 구현 쪽
- 🤝 이 문서와 함께 쓰기 (0.5): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — 'run → 결과 기록 → 나중에 비교'는 실행 이력 표가 있어야 재현된다

<!-- GRAPH_LINKS_END -->
