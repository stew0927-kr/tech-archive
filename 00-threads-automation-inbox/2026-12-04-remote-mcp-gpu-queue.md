# 원격 MCP로 GPU 여러 대에 실험 큐 — CQ

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-always-on-pc-remote-control.md
    weight: 0.7
    note: '폰에서 실행'의 두 갈래 — 저 문서는 세션 유지, 이 문서는 실행을 서버에 위임하고 대화는 닫는다
  - type: alternative
    target: ../05-infra-and-device/2026-11-27-linux-server-docker-trina.md
    weight: 0.4
    note: 정식 스케줄러(Slurm)와 대화형 원격 MCP 중 무엇을 쓸지 — 공정성·회계가 필요하면 Slurm
  - type: guards
    target: 2026-12-04-webapp-mcp-server-stateless.md
    weight: 0.6
    note: 원격으로 실행·파일 쓰기를 노출하는 MCP의 공통 위험 — 읽기 전용·최소 권한·신뢰 검토
  - type: synergy
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.5
    note: 'run → 결과 기록 → 나중에 비교'는 실행 이력 표가 있어야 재현된다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#MCP` `#원격MCP` `#GPU` `#실험큐` `#Slurm` `#오픈소스`

**한 줄** AI 앱 쪽엔 아무것도 설치하지 않고 **원격 MCP 주소 하나**로 여러 대의 GPU를 훑어 빈 GPU를 찾고, 실험을 큐에 넣고, 대화를 닫아도 계속 돌게 한다(CQ) — 대안은 Slurm이지만 작성자는 "너무 복잡"하다고 본다. **공개 라이선스 없음·호스팅 엔드포인트 로그인 필요**라 신뢰 검토 전 운영 투입은 금지 · **읽을 때** 렌더 PC·서버 여러 대를 에이전트가 골라 쓰게 만들고 싶을 때, 실행 기록을 남기는 원격 작업 큐가 필요할 때

## 원본 질문 & 캡처

- **원문**: @play_idealab · 2026-12-03경("18시간 전") · https://www.threads.com/@play_idealab/post/DgdlRlxE9VD
- **참여(관찰 시점 값)**: 조회 516 · 좋아요 4 · 답글 5
- **본문 요지**

> "Claude한테 내 GPU 컴퓨터 5대를 맡겼다." — "비어 있는 GPU 찾아서 이 실험 돌려줘" → 5대를 훑어 빈 GPU를 찾는다 → 그 컴퓨터에 코드를 쓰고 학습 시작 → 자리가 없으면 **줄 세워 두고 비면 알아서 시작**. "어제 돌린 것들 비교해줘" → 기록된 결과를 읽고 정리. **대화창을 닫아도 학습은 계속 돈다.**

- 작성자 후속: 이름은 **CQ**, 무료 공개. GPU 컴퓨터엔 작은 프로그램 하나를 깔고, Claude Code는 한 줄:
  `claude mcp add --transport http --scope user cq https://cq-api.pilab.co.kr/mcp` · 문서 https://cq.pilab.co.kr
- **캡처 없음**(본문·답글 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 6번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### 구조

| 층 | 하는 일 |
|---|---|
| 원격 MCP 서버(`cq-api.pilab.co.kr/mcp`, OAuth) | 등록된 워커 목록·상태, 실행 큐, 결과 기록 |
| 워커(GPU 기계마다 `cq setup`) | 빈 GPU 확인, 코드 배치, 실행, 메트릭 보고 |
| 클라이언트 | Claude Code·Claude.ai/Desktop·ChatGPT·Codex·VS Code Copilot — **AI 쪽엔 설치 없음** |

### 도구 목록(README)

`run`, `run_wait`, `run_stop`, `list_runs`, `read_file`, `write_file`, `edit_file`, `grep_files`, `record_result`, `transfer_*` 등. 명령·파일 변경 도구는 **`destructiveHint`** 로 표시돼 클라이언트가 승인을 요청할 수 있다.

### 답글에서 나온 것

- **@asvgewdfsdfb** — "뻘짓 그만하고 **slurm**이나 쓰셈"
- **작성자** — "slurm 계속 쓰는 이유가 뭐임므" → "**slurm 너무 복잡해여**"
- 즉 대안은 **HPC 표준 스케줄러(Slurm)**, 작성자의 반론은 **설정 부담**이다.

### 검증 결과

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 원격 MCP 서버, AI 쪽 설치 없음 | README: 원격 MCP `https://cq-api.pilab.co.kr/mcp`(OAuth), GPU 기계마다 워커 설치(`cq setup`) | [github.com/playideas/cq](https://github.com/playideas/cq) |
| Claude Code 한 줄 연결 | README와 동일한 `claude mcp add --transport http --scope user cq …` | 위 README · [Claude Code MCP](https://code.claude.com/docs/en/mcp) |
| 대화를 닫아도 실행 지속 | README: "Long runs keep going after the conversation ends" — 실행마다 시작자·명령·코드 버전·메트릭·출력 기록 | 위 README |
| 자리가 없으면 줄 세운다 | `run` / `run_wait` / `list_runs` 구조와 일치(스케줄링 정책 자체는 미확인) | 위 README |
| Slurm이 대안 | Slurm은 클러스터 Job 스케줄러 — `sbatch` 제출, `squeue` 조회, `scancel` 취소, `#SBATCH --gpus=1` | [Slurm quickstart(LUMI)](https://docs.lumi-supercomputer.eu/runjobs/scheduled-jobs/slurm-quickstart/) |

### 신뢰·보안 경계 (2026-12-03 기준 확인값)

- **공개 라이선스 없음**, 저장소 **★0**(관찰 시점), 호스팅 엔드포인트는 **로그인 필요(401/403)**.
- 도구가 **파일 쓰기·명령 실행**을 한다 → 신뢰 검토 전 운영 투입 금지. OAuth 승인 범위와 `destructiveHint` 승인 흐름을 먼저 확인한다.
- 데이터가 `cq-api.pilab.co.kr`로 나간다 — **민감 데이터·비공개 코드는 정책 검토 필요**.

### 한계·미확인

1. "5대", "자리가 없으면 줄 세워 둔다"는 **게시글 주장**이나 README의 도구 구조와 일치한다.
2. 실제 **스케줄링 품질**(공정성·선점·GPU 공유)은 **미확인**. Slurm의 큐 정책·회계·우선순위를 대체한다고 보기 어렵다.
3. 워커의 권한 범위(어느 디렉터리까지 쓰나)는 README에서 확인하지 못했다 — **미확인**.

## 에이전트 적용 방안

**control-room — "원격 MCP로 내 작업기계를 조작"하는 패턴.**

- 지금은 GPU 클러스터가 없지만, 같은 패턴으로 **렌더 PC/서버를 MCP 서버로 노출**할 수 있다. `run/run_wait/run_stop` + 실행 기록(누가·무엇·코드 버전·출력)은 control-room의 `inbox_attempt`·`evidence`와 개념이 같다.
- 다만 control-room은 이미 HTTP API가 있으므로 **MCP를 새로 만들기보다 API를 MCP 도구로 얇게 감싸는** 편이 낫다. OAuth·`destructiveHint` 승인은 "외부 발신/결제" 게이트와 같은 철학이다.
- GPU가 생기면 **Slurm(정밀·공정·회계)** vs **CQ류(대화형·간편)** 로 나눈다. 연구실 공용 클러스터면 Slurm, 개인 1~2대면 CQ류. 지금은 **도입 보류**.

**shorts-pipeline — 렌더 팜이 필요해질 때.**

- FFmpeg 렌더는 CPU/GPU 작업 큐다. `run` → `run_wait` → 결과 파일 회수 패턴을 그대로 쓸 수 있다. 단 현재는 로컬 렌더로 충분하고 Docker 빌드도 미검증이므로 **선행 조건 아님**.

## 참고 링크

- 원문 — https://www.threads.com/@play_idealab/post/DgdlRlxE9VD
- CQ 저장소 — https://github.com/playideas/cq
- CQ 문서 — https://cq.pilab.co.kr
- Claude Code MCP — https://code.claude.com/docs/en/mcp
- Slurm quickstart(LUMI) — https://docs.lumi-supercomputer.eu/runjobs/scheduled-jobs/slurm-quickstart/
- 이 아카이브의 연결 문서 — [상시 PC·원격 조종](2026-12-03-always-on-pc-remote-control.md) · [웹앱 MCP 서버](2026-12-04-webapp-mcp-server-stateless.md) · [서버·도커](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — '폰에서 실행'의 두 갈래 — 저 문서는 세션 유지, 이 문서는 실행을 서버에 위임하고 대화는 닫는다
- 🛡️ 안전장치 (0.6): [기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정](2026-12-04-webapp-mcp-server-stateless.md) — 원격으로 실행·파일 쓰기를 노출하는 MCP의 공통 위험 — 읽기 전용·최소 권한·신뢰 검토
- 🤝 함께 쓰기 (0.5): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 'run → 결과 기록 → 나중에 비교'는 실행 이력 표가 있어야 재현된다
- ↔️ 비교/대안 (0.4): [Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) — 정식 스케줄러(Slurm)와 대화형 원격 MCP 중 무엇을 쓸지 — 공정성·회계가 필요하면 Slurm

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.5): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 실행 위임 갈래 — 원격 MCP로 작업기계 큐
- 🛡️ 이 문서를 안전장치로 참조함 (0.4): [codebase-memory-mcp — 저장소를 지식그래프로 색인해 MCP로 질의, 토큰 10배 절감(논문 기준)](2026-12-05-codebase-memory-graph-mcp.md) — MCP 도구를 붙일 때 권한·도구 노출 범위를 함께 정해야 한다
- ↔️ 비교/대안으로 참조함 (0.4): [로컬 추론은 그리드로 재고 고정한다 — llama-bench 파라미터 스윕](2026-12-05-llama-bench-param-sweep.md) — 여러 기계에 작업을 큐잉하는 것과 한 기계의 플래그 조합을 찾는 것은 다른 문제다

<!-- GRAPH_LINKS_END -->
