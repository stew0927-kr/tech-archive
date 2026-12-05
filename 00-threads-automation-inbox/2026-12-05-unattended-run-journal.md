# 사람이 없을 때 멈춘 자동화를 스스로 잇는 3가지 — 워치독·저널 재개·승인 대기 상한

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-silent-queue-deadmans-switch.md
    weight: 0.8
    note: 저쪽은 '돌았나', 이 문서는 '끝났나 + 어디까지 했나'
  - type: depends_on
    target: 2026-12-04-migration-schedule-gap.md
    weight: 0.6
    note: 스케줄이 등록됐다는 전제 위에서, 이 문서는 조건 대기·재시작에서 깨지는 실패를 다룬다
  - type: synergy
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.6
    note: 저널을 파일로 둘지 SQLite로 둘지 — 재개 절차가 저장 형식을 고른다
  - type: guards
    target: 2026-12-05-circuit-breaker-bulkhead.md
    weight: 0.5
    note: 외부 호출이 멈춘 채 끝나지 않는 것도 같은 '끝났나' 문제다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#무인운영` `#runjournal` `#워치독` `#승인대기` `#멱등` `#ClaudeCode`

**한 줄** 무인 운영이 멈추는 방식은 셋이다 — ① 외부 조건이 예정보다 일찍 풀려도 **잠든 채 남는다** ② 재시작하면 **완료분을 다시 실행**해 메일·결제가 두 번 나간다 ③ 승인 UI에서 **무한 대기**한다. 처방도 셋: **조건 재확인 워치독**, **run journal에서 완료분 건너뛰기**, **대기 상한 후 보류 표시** · **읽을 때** 예약 작업이 사람 없이 돌 때, 발송·게시가 중복된 적이 있을 때

## 원본 질문 & 캡처

- **원문**: @tripleh.ai · 2026-10-20(UTC 10-21 01:17, KST 10/21 10:17) · https://www.threads.com/@tripleh.ai/post/DevNTfVH_mt

> "我讀完 Claude Code **2.1.305**: 這次先修**無人值守流程**. 자동화가 막혔을 때 스스로 이어붙일 가능성이 높아졌다:
> - `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS` 추가 — 사용량 한도가 **리셋 전에 풀리면** unattended retry가 원래 reset까지 기다리지 않는다.
> - **Workflow resume** — run journal에서 이미 완료된 `pipeline()`·`parallel()` 에이전트를 **다시 실행하지 않고** 가져온다.
> - 예약된 Cowork cloud session — WebFetch가 **URL 승인**을 기다리지 못할 때 **서브에이전트마다 5분씩** 기다리던 문제."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 5회차 5번(`downloads/threads_20261205_5.md`). CHANGELOG 원문과 대조했다.

## 기술 핵심 요약

### CHANGELOG(`anthropics/claude-code`, 2.1.305) 대조 — 세 주장 모두 일치

| 원문 주장 | CHANGELOG 실제 문장 | 판정 |
|---|---|---|
| 사용량 한도 재확인 주기 변수 | "Added `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS` **so unattended retry mode notices a usage limit that was lifted before its reset**" | 일치 |
| 저널에서 완료분 재사용 | "Fixed Workflow resume **re-running already-completed `pipeline()` and `parallel()` agents instead of serving them from the run's journal**" | 일치(수정 항목) |
| 승인 대기 5분 | "Fixed … scheduled Cowork cloud sessions **waiting five minutes for each subagent whose WebFetch needed a URL approval that nobody was there to give**" | 일치(수정 항목) |
| (추가 확인) | 2.1.336: "Added `CLAUDE_CODE_RETRY_WATCHDOG_**MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS**` so unattended retry mode can **end a subagent's wait at some usage limits instead of sleeping until they reset**" | 같은 방향의 후속 개선 |

### 원리 — 무인 운영이 멈추는 세 방식

1. **외부 조건 대기로 고착** — 사용량 한도·승인·레이트리밋이 풀릴 때까지 "정해진 시각까지 잠". 조건이 예정보다 일찍 풀려도 잠든 채 남는다 → **조건을 주기적으로 재확인**하는 워치독(`...RECHECK_MS`).
2. **재시작 시 완료분 재실행** — 작업이 중간에 죽고 다시 뜨면 처음부터 다시 한다 → 메일 발송·게시·결제가 두 번 나간다. 해법은 **run journal**(단계별 완료 기록)에서 이미 끝난 단계를 건너뛰는 것.
3. **사람이 없어 승인 대기** — 승인 UI를 만나면 그 자리에서 무한 대기 → **대기 상한**을 두고, 넘으면 그 항목만 "보류"로 표시하고 다음으로 넘어간다.

### 한계·미확인

1. 저널 재개가 안전하려면 **부작용이 있는 단계마다 멱등 키**가 있어야 한다. "완료 기록을 쓰기 전에 죽은" 경우(원자성)를 저널만으로는 못 막는다 → 외부 API의 멱등 키나 **"보내기 전 예약 기록 → 보낸 뒤 확정" 2단계**가 필요하다. **이건 CHANGELOG에 없는 내 추론이다.**
2. Claude Code 내부 구현은 **changelog 문장 수준까지만** 확인. `CLAUDE_CODE_RETRY_WATCHDOG`의 정확한 동작·기본값은 **미확인**.
3. 이 항목은 "도구 소식"이지 검증된 패턴의 벤치마크가 아니다. 아래 적용은 changelog가 보여준 설계를 일반화한 것이다.

### 구현 현황 및 후속 보완 메모 (2026-12-05)

- `stew0927-kr/agent-toolkit`의 `run-journal`은 이미 `intent --external-key` 예약과 중단 시 `exit 14 (UNCERTAIN, 자동 재실행 차단)`까지 구현돼 있다.
- 향후 외부 서비스 연동 시 ① `Idempotency-Key`를 지원하는 결제·메일 API에는 `external_key`를 그대로 헤더/파라미터로 넘기고, ② Gmail SMTP·카페 글쓰기처럼 미지원인 곳은 `exit 14` 발생 시 보낸 편지함/목록을 먼저 조회해 실제 반영 여부를 확인하는 **선조회 훅(verify-hook)**을 붙이면 완전해진다.

## 에이전트 적용 방안

**(A) run journal — JSONL 한 파일로 충분**

```json
{"run":"daily-digest-20261205","step":"fetch_rss","key":"sha256:9f1c…","status":"done","at":"2026-12-05T06:00:12+09:00"}
{"run":"daily-digest-20261205","step":"summarize","key":"sha256:4ab0…","status":"done","at":"2026-12-05T06:01:40+09:00"}
{"run":"daily-digest-20261205","step":"send_mail","key":"sha256:77d2…","status":"started","at":"2026-12-05T06:02:03+09:00"}
```

- 재개: `status == "done"`인 단계는 **건너뛰고**, `started`인 단계는 **결과를 먼저 조회**(보냈는지 확인)한 뒤에만 다시 실행. 무조건 재실행하지 않는다.
- `key`는 "이 단계의 입력 hash"다. 입력이 바뀌면 새 단계로 취급한다(어제 요약을 오늘 재사용하지 않도록).

**(B) 워치독 — "잠"을 없애고 "재확인"으로**

```text
WAIT(condition, max_wait, recheck):
  deadline = now + max_wait
  while now < deadline:
      if condition(): return OK
      sleep(recheck)                 # 고정 대기 대신 조건 재확인
  return EXPIRED                     # 상한 도달 → 그 항목만 '보류'
```

- 한도·승인·레이트리밋 대기는 전부 이 함수를 통과시킨다. `EXPIRED`면 실행 전체를 죽이지 않고 **보류 목록에 넣고 다음 항목으로**, 마지막에 "보류 N건" 한 줄.
- **프로세스 밖 워치독**도 하나: cron이 띄운 작업이 `started`로 남아 있으면 `at + 예상 소요 × 2` 뒤에 경고(조용한 좀비 방지). dead man's switch(마지막 성공 시각)와 역할이 다르다 — 저쪽은 "돌았나", 여기는 **"끝났나"**.

**(C) 승인이 필요한 항목을 무인 경로에서 분리**

- 무인 실행에서는 **발송·게시·결제를 하지 않는다**. 초안과 승인 요청 문장을 만들어 큐에 넣고, **사람이 있는 시간대의 별도 작업**이 처리한다.
- 무인 실행의 성공 조건은 "보냈다"가 아니라 **"초안 N건 생성 + 보류 M건 기록"**. 이렇게 해야 0건 발송이 실패로 보이지 않는다.

**stdlib `runlog` CLI(★상)** — 서브커맨드 `start|step|done|status|resume`. `json`/`sqlite3`(저널)·`time.monotonic`+`datetime`(상한)·`hashlib`(단계 키)·`signal`(SIGTERM 시 `started` 유지)·락 파일(중복 실행 방지). 기존 스크립트는 각 단계 앞뒤에 **두 줄만** 넣으면 된다.

**추천 순서** — ① 저널+워치독 ② 타임아웃·서킷 ③ 예산 ④ 트레이스 ⑤ 도구 게이트. 앞의 둘이 "무인으로 돌려도 **안전**"을, 뒤의 셋이 "무인으로 돌려도 **설명 가능**"을 만든다.

## 참고 링크

- 원문 — https://www.threads.com/@tripleh.ai/post/DevNTfVH_mt
- Claude Code CHANGELOG — https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md
- 이 아카이브의 연결 문서 — [silent-queue-deadmans-switch](2026-12-03-silent-queue-deadmans-switch.md) · [migration-schedule-gap](2026-12-04-migration-schedule-gap.md) · [sqlite-durable-workflow-state](2026-12-04-sqlite-durable-workflow-state.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [조용히 비는 큐 — 자동화가 실패를 말하지 않을 때](2026-12-03-silent-queue-deadmans-switch.md) — 저쪽은 '돌았나', 이 문서는 '끝났나 + 어디까지 했나'
- 🔗 필수 선행 (0.6): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — 스케줄이 등록됐다는 전제 위에서, 이 문서는 조건 대기·재시작에서 깨지는 실패를 다룬다
- 🤝 함께 쓰기 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 저널을 파일로 둘지 SQLite로 둘지 — 재개 절차가 저장 형식을 고른다
- 🛡️ 안전장치 (0.5): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 외부 호출이 멈춘 채 끝나지 않는 것도 같은 '끝났나' 문제다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 무인 운영 갈래의 정본 — '끝났나 + 어디까지 했나'
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): ["돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기](2026-12-05-langfuse-otlp-tracing.md) — 저널이 '어디까지 했나'를, 트레이스가 '무엇을 했나'를 남긴다
- 🤝 이 문서와 함께 쓰기 (0.6): [스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다](2026-12-05-sse-stream-cancel.md) — 중단된 실행의 부분 결과 보존은 저널 재개와 같은 자리
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [LLM Wiki를 DynamoDB에 올리는 이유와 테이블 설계 — 여러 에이전트가 같은 지식을 동시에 쓸 때](2026-12-05-llm-wiki-on-dynamodb.md) — DB로 옮겨도 '쓰기 도중 죽었을 때'는 남는다 — 멱등·예약 기록 규칙은 그대로 필요
- 🤝 이 문서와 함께 쓰기 (0.5): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 열린 서킷은 그 실행을 '부분 실패'로 끝내고 다음 실행에서 재개한다

<!-- GRAPH_LINKS_END -->
