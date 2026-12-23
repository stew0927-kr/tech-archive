# 무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-verification-layer.md
    weight: 0.8
    note: 만든 자와 검사한 자를 나누는 검증 계층 — 여기는 '검사할 것이 왔는가'를 감시
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.7
    note: 병목이 승인 대기인지 앞단 실패인지 구분하는 진단
  - type: synergy
    target: 2026-12-03-morning-topic-rss-pipeline.md
    weight: 0.7
    note: 0건 수집을 성공으로 끝내지 않는 실제 사례(UA 차단)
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

**날짜** 2026-12-05 · **태그** `#Threads` `#자동화` `#무인운영` `#모니터링` `#deadmanswitch` `#Healthchecks` `#runjournal` `#워치독` `#승인대기` `#멱등` `#게이트`

**한 줄** 자동화는 만드는 순간이 아니라 **돌리는 동안** 무너지고, 실패는 예외가 아니라 **"없음"** 으로 온다 — ① 0건 수집·빈 승인 큐가 "성공"으로 끝나고 ② 재시작하면 완료분을 다시 실행해 메일·결제가 두 번 나가고 ③ 승인 UI에서 무한 대기한다. 처방은 **3중 계측**(마지막 성공 ping·입출구 건수 대조·산출물 1건 열기)과 **3장치**(조건 재확인 워치독·run journal 재개·대기 상한)이며, 같은 방법 2회 실패는 멈추고 사람에게 한 줄 보낸다 · **읽을 때** 파이프라인은 도는데 결과가 없는 날이 있을 때, 예약 작업을 사람 없이 돌릴 때, 발송·게시가 중복된 적이 있을 때

> **합친 문서다** — 2026-12-03의 「조용히 비는 큐」(실패가 **보이지 않는** 문제)와 2026-12-05의 「워치독·저널 재개」(멈춘 실행을 **이어 붙이는** 문제)를 한 장에 모았다. 앞은 "돌았나", 뒤는 "끝났나 + 어디까지 했나"이고, 둘 다 **"없음을 소리 내게 하는 장치"** 를 요구한다.

## 원본 질문 & 캡처

### ① 조용히 비는 큐 — @somilabs.ai (2026-11-27)

- https://www.threads.com/@somilabs.ai/post/DgMLgUwkqD2 (좋아요 11 · 답글 14)

> "자동화는 만드는 순간이 아니라 **돌리는 동안 무너진다**는 점입니다. 파이프라인을 다 만들어 놓아도 **앞단(자료 수집)과 뒷단(승인·게시) 사이의 연결 고리를 사람이 한 번씩 확인하지 않으면, 큐가 조용히 비어 있게 됩니다. 오류도 안 나고 알림도 없이요.** 그래서 요즘은 **무인 실행 + 핵심 게이트만 사람 승인** 구조로 다듬고 있습니다."

**답글에서 나온 실무 규칙(읽은 6건)**

- `@kay.kwon.kr` — "큐가 비는 건 승인 단계가 아니라 **앞단에서 이미 실패**한 경우가 많더라. **수집 결과 0건인 날만 따로 알림** 오게 해두는 게 제일 빨리 걸렸음"
- `@dnjstjq0824` — **입구/출구 개수 맞추기**: "앞단 20건 들어왔는데 뒷단 0건이면 실패로 처리", "'보냈습니다'가 아니라 **실제로 나간 결과물 1개를 열어보는** 확인", 외부 발행은 초안까지
- `@hustler_jo91` — "**같은 방법으로 두 번 실패하면 멈추고 폰으로 한 줄**", 결제·고객 연락은 사람
- `@deily.studio.kr` — "**서버 PC 연결 끊길 때**가 제일 무서움"
- `@pickle_honeytip` — 발행 다음 단계인 **'검색에 잡혔는지'** 만 사람이 확인
- `@opula.io` — "**돈 나가는 일·되돌릴 수 없는 일**만 사람이 누른다"

### ② 워치독·저널 재개 — @tripleh.ai (2026-10-20)

- https://www.threads.com/@tripleh.ai/post/DevNTfVH_mt (UTC 10-21 01:17, KST 10/21 10:17)

> "我讀完 Claude Code **2.1.305**: 這次先修**無人值守流程**. 자동화가 막혔을 때 스스로 이어붙일 가능성이 높아졌다:
> - `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS` 추가 — 사용량 한도가 **리셋 전에 풀리면** unattended retry가 원래 reset까지 기다리지 않는다.
> - **Workflow resume** — run journal에서 이미 완료된 `pipeline()`·`parallel()` 에이전트를 **다시 실행하지 않고** 가져온다.
> - 예약된 Cowork cloud session — WebFetch가 **URL 승인**을 기다리지 못할 때 **서브에이전트마다 5분씩** 기다리던 문제."

**수집 맥락** — ①은 2026-12-03 쓰레드 자동화 리서치 16건 중 16번(`downloads/threads_auto_2.md`), ②는 2026-12-05 리서치 5회차 5번(`downloads/threads_20261205_5.md`). 둘 다 읽기 전용 열람, 캡처 없음, ②의 참여 수치는 미확인.

## 기술 핵심 요약

### 1) 왜 "오류가 안 나는 실패"가 생기나

파이프라인은 각 단계가 **성공(빈 배열 반환 포함)** 으로 끝나기 때문이다. 수집이 0건이어도 예외가 아니고, 승인 큐가 비어도 정상 상태처럼 보인다. 로그에는 "완료"만 남는다.

### 2) 3중 계측 — 생존·의미·실물

| 계층 | 무엇을 | 어떻게 | 잡는 실패 | 근거 |
|---|---|---|---|---|
| ① 생존 | 마지막 성공 시각 | 스크립트 끝 ping(`&&`), Grace Time | 서버 다운·cron 미실행·크래시·비정상 장시간 실행 | Healthchecks.io 문서 |
| ② 의미 | 입구 건수 vs 출구 건수 | 로그에 `collected=N, approved=M, published=K`, `N>0 && K==0` → 실패 | 조용한 0건, 앞단 막힘 | 답글 @kay.kwon.kr·@dnjstjq0824 |
| ③ 실물 | 산출물 1건 실제 열기 | 발행 후 링크 1개를 열어 제목·본문 확인 | "보냈습니다"만 있는 거짓 성공 | 답글 @dnjstjq0824 |

**dead man's switch의 실제 모양** — Healthchecks.io 문서 기준: 작업이 끝날 때마다 **HTTP ping**을 보내고, **정해진 시각에 ping이 오지 않으면 알림**.

```bash
# cron 예 — `&&`라서 exit 0일 때만 ping(=성공 신호)
8 6 * * * /home/me/backup.sh && curl -fsS -m 10 --retry 5 -o /dev/null https://hc-ping.com/<uuid>
```

- **Grace Time**은 정상 실행 시간보다 길게. 상태는 New/Up/**Late**/**Down**/Paused.
- **한계**: ping은 "돌았다"만 말한다. **"0건 수집"처럼 의미상 실패는 ping으로 안 잡힌다** → 그래서 ②·③이 필요하다(문서도 백업·큐·동기화 작업용이라고 범위를 밝힌다).

### 3) 무인 운영이 멈추는 세 방식과 CHANGELOG 대조

1. **외부 조건 대기로 고착** — 사용량 한도·승인·레이트리밋이 풀릴 때까지 "정해진 시각까지 잠". 조건이 예정보다 일찍 풀려도 잠든 채 남는다 → **조건을 주기적으로 재확인**하는 워치독(`...RECHECK_MS`).
2. **재시작 시 완료분 재실행** — 작업이 중간에 죽고 다시 뜨면 처음부터 다시 한다 → 메일 발송·게시·결제가 두 번 나간다. 해법은 **run journal**(단계별 완료 기록)에서 이미 끝난 단계를 건너뛰는 것.
3. **사람이 없어 승인 대기** — 승인 UI를 만나면 그 자리에서 무한 대기 → **대기 상한**을 두고, 넘으면 그 항목만 "보류"로 표시하고 다음으로 넘어간다.

| 원문 주장 | CHANGELOG 실제 문장 | 판정 |
|---|---|---|
| 사용량 한도 재확인 주기 변수 | "Added `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS` **so unattended retry mode notices a usage limit that was lifted before its reset**" | 일치 |
| 저널에서 완료분 재사용 | "Fixed Workflow resume **re-running already-completed `pipeline()` and `parallel()` agents instead of serving them from the run's journal**" | 일치(수정 항목) |
| 승인 대기 5분 | "Fixed … scheduled Cowork cloud sessions **waiting five minutes for each subagent whose WebFetch needed a URL approval that nobody was there to give**" | 일치(수정 항목) |
| (추가 확인) | 2.1.336: "Added `CLAUDE_CODE_RETRY_WATCHDOG_**MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS**` so unattended retry mode can **end a subagent's wait at some usage limits instead of sleeping until they reset**" | 같은 방향의 후속 개선 |

### 4) 한계·미확인

1. 저널 재개가 안전하려면 **부작용이 있는 단계마다 멱등 키**가 있어야 한다. "완료 기록을 쓰기 전에 죽은" 경우(원자성)를 저널만으로는 못 막는다 → 외부 API의 멱등 키나 **"보내기 전 예약 기록 → 보낸 뒤 확정" 2단계**가 필요하다. **이건 CHANGELOG에 없는 내 추론이다.**
2. Claude Code 내부 구현은 **changelog 문장 수준까지만** 확인. `CLAUDE_CODE_RETRY_WATCHDOG`의 정확한 동작·기본값은 **미확인**.
3. 이 항목은 "도구 소식"이지 검증된 패턴의 벤치마크가 아니다. 아래 적용은 changelog가 보여준 설계를 일반화한 것이다.
4. ①의 답글 6건은 **작성자 경험**이지 측정값이 아니다. 다만 ③(실물 확인)은 같은 실수가 반복되는 지점이라 규칙으로 굳힐 값이 있다.

### 5) 구현 현황 및 후속 보완 메모 (2026-12-05)

- `stew0927-kr/agent-toolkit`의 `run-journal`은 이미 `intent --external-key` 예약과 중단 시 `exit 14 (UNCERTAIN, 자동 재실행 차단)`까지 구현돼 있다.
- 향후 외부 서비스 연동 시 ① `Idempotency-Key`를 지원하는 결제·메일 API에는 `external_key`를 그대로 헤더/파라미터로 넘기고, ② Gmail SMTP·카페 글쓰기처럼 미지원인 곳은 `exit 14` 발생 시 보낸 편지함/목록을 먼저 조회해 실제 반영 여부를 확인하는 **선조회 훅(verify-hook)** 을 붙이면 완전해진다.

## 에이전트 적용 방안

**3중 계측을 먼저 붙이고 자동화를 늘린다.** 새 파이프라인마다 ① ping ② 건수 로그 ③ 실물 확인 링크를 기본값으로 넣는다.

**게이트 설계(무엇을 사람에게 남길까)**

- 남긴다 — **결제 실행 / 외부 발송 / 공개 게시 / 고객 직접 연락**(되돌릴 수 없는 것)
- 넘긴다 — 수집·정리·초안·내부 문서·리포트 생성
- 멈춤 규칙 — **같은 방법 2회 실패 → 정지 + 알림**(재시도 폭주 금지). 알림은 Telegram/Slack/문자 중 **2개 이상**(한 채널 장애 대비)

| 단계 | 할 일 | 산출물 |
|---|---|---|
| 0 | 파이프라인 1개에 ping + "0건 알림"만 붙인다(반나절) | 감시 2종 |
| 1 | 로그에 `collected/approved/published` 건수 기록 | 건수 로그 |
| 2 | `N>0 && K==0` 규칙을 알림으로 | 의미 실패 알림 |
| 3 | 발행 후 링크 1건 실제 열기(사람 또는 스크립트 + 사람 확인) | 실물 확인 |
| 4 | 게이트 표를 문서로 고정(무엇이 사람 손을 거치는가) | 게이트 표 |
| 5 | 월 1회 "알림이 울렸는데 실제 실패였나" 되돌아보기 | 알림 품질 |

**run journal — JSONL 한 파일로 충분**

```json
{"run":"daily-digest-20261205","step":"fetch_rss","key":"sha256:9f1c…","status":"done","at":"2026-12-05T06:00:12+09:00"}
{"run":"daily-digest-20261205","step":"summarize","key":"sha256:4ab0…","status":"done","at":"2026-12-05T06:01:40+09:00"}
{"run":"daily-digest-20261205","step":"send_mail","key":"sha256:77d2…","status":"started","at":"2026-12-05T06:02:03+09:00"}
```

- 재개: `status == "done"`인 단계는 **건너뛰고**, `started`인 단계는 **결과를 먼저 조회**(보냈는지 확인)한 뒤에만 다시 실행. 무조건 재실행하지 않는다.
- `key`는 "이 단계의 입력 hash"다. 입력이 바뀌면 새 단계로 취급한다(어제 요약을 오늘 재사용하지 않도록).

**워치독 — "잠"을 없애고 "재확인"으로**

```text
WAIT(condition, max_wait, recheck):
  deadline = now + max_wait
  while now < deadline:
      if condition(): return OK
      sleep(recheck)                 # 고정 대기 대신 조건 재확인
  return EXPIRED                     # 상한 도달 → 그 항목만 '보류'
```

- 한도·승인·레이트리밋 대기는 전부 이 함수를 통과시킨다. `EXPIRED`면 실행 전체를 죽이지 않고 **보류 목록에 넣고 다음 항목으로**, 마지막에 "보류 N건" 한 줄.
- **프로세스 밖 워치독**도 하나: cron이 띄운 작업이 `started`로 남아 있으면 `at + 예상 소요 × 2` 뒤에 경고(조용한 좀비 방지). **생존 ping(마지막 성공 시각)은 "돌았나", 이 워치독은 "끝났나"** 로 역할이 다르다. 둘 다 필요하다.

**승인이 필요한 항목을 무인 경로에서 분리**

- 무인 실행에서는 **발송·게시·결제를 하지 않는다**. 초안과 승인 요청 문장을 만들어 큐에 넣고, **사람이 있는 시간대의 별도 작업**이 처리한다.
- 무인 실행의 성공 조건은 "보냈다"가 아니라 **"초안 N건 생성 + 보류 M건 기록"**. 이렇게 해야 0건 발송이 실패로 보이지 않는다.

**stdlib `runlog` CLI(★상)** — 서브커맨드 `start|step|done|status|resume`. `json`/`sqlite3`(저널)·`time.monotonic`+`datetime`(상한)·`hashlib`(단계 키)·`signal`(SIGTERM 시 `started` 유지)·락 파일(중복 실행 방지). 기존 스크립트는 각 단계 앞뒤에 **두 줄만** 넣으면 된다.

**추천 순서** — ① ping + 0건 알림(반나절) ② 저널+워치독 ③ 타임아웃·서킷 ④ 예산 ⑤ 트레이스 ⑥ 도구 게이트. ①·②가 "무인으로 돌려도 **안전**"을, 뒤의 셋이 "무인으로 돌려도 **설명 가능**"을 만든다.

**하지 말 것** — 예외만 잡는 `try/except`(빈 배열은 예외가 아니다), 성공 로그만 남기기, 알림 채널 1개, 무조건 재실행(저널 무시). **주의** — 알림이 너무 많으면 아무도 안 본다. "0건·2회 연속 실패·건수 불일치·끝나지 않은 실행" 네 가지만 울리게 좁힌다.

## 참고 링크

- 원문 — https://www.threads.com/@somilabs.ai/post/DgMLgUwkqD2 · https://www.threads.com/@tripleh.ai/post/DevNTfVH_mt
- Healthchecks.io 문서 — https://healthchecks.io/docs/ · cron 모니터링 — https://healthchecks.io/docs/monitoring_cron_jobs/
- Claude Code CHANGELOG — https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md
- 이 아카이브의 연결 문서 — [검증 계층](../00-threads-inbox/2026-12-02-agent-verification-layer.md) · [자동화 병목](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) · [아침 글감 파이프라인](2026-12-03-morning-topic-rss-pipeline.md) · [migration-schedule-gap](2026-12-04-migration-schedule-gap.md) · [sqlite-durable-workflow-state](2026-12-04-sqlite-durable-workflow-state.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — 만든 자와 검사한 자를 나누는 검증 계층 — 여기는 '검사할 것이 왔는가'를 감시
- 🤝 함께 쓰기 (0.7): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 0건 수집을 성공으로 끝내지 않는 실제 사례(UA 차단)
- 🤝 함께 쓰기 (0.7): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) — 병목이 승인 대기인지 앞단 실패인지 구분하는 진단
- 🔗 필수 선행 (0.6): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — 스케줄이 등록됐다는 전제 위에서, 이 문서는 조건 대기·재시작에서 깨지는 실패를 다룬다
- 🤝 함께 쓰기 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 저널을 파일로 둘지 SQLite로 둘지 — 재개 절차가 저장 형식을 고른다
- 🛡️ 안전장치 (0.5): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 외부 호출이 멈춘 채 끝나지 않는 것도 같은 '끝났나' 문제다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](2026-12-14-long-run-wake-mcp-events-swarm.md) — 무인 실행의 3중 계측·저널·워치독이 "돌았나·끝났나"를 맡았다 — 이 문서는 "무엇이 끝났다는 것을 어떻게 아나"와 "멈춘 것을 어떻게 이어가나"를 더한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — 세션은 프로세스에 묶인다 — 마지막 성공 시각을 감시하지 않으면 조용히 멈춘다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일](2026-12-03-apps-script-price-watch.md) — 파싱 실패는 예외 없이 '0원'이 된다 — 0건·추출 실패를 따로 알린다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](2026-12-03-excel-bulk-edit-3step.md) — 단계별 재조회·입출구 대조가 없으면 '고쳤다'는 로그만 남고 값은 틀린다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 0건 수집·조용한 차단(UA 없음)은 실패로 처리해야 한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [노션 명단 98명에게 개별 메일 — 루프·플래그로 멱등하게](2026-12-03-notion-batch-personal-mail.md) — 실패한 행의 플래그를 되돌리고, 같은 방법 2회 실패 시 정지
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — 피드가 조용히 끊기는 실패 — Error Trigger·마지막 성공 시각 감시
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [퇴근 일지 자동 작성 — 메일·일정·커밋을 하루 한 장으로](2026-12-03-worklog-mail-calendar-commit.md) — 매일 도는 작업이 조용히 멈추지 않게 마지막 성공 시각을 감시
- 🤝 이 문서와 함께 쓰기 (0.8): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 16건을 관통하는 마지막 결론 — 실패를 말하게 만드는 계측
- 🤝 이 문서와 함께 쓰기 (0.8): [서버·도커·디스크 감시를 2개 컨테이너로 — Beszel](2026-12-04-beszel-server-monitoring.md) — 관측은 두 층 — Beszel은 '자원', dead man's switch는 '작업 생존'. 둘 다 있어야 '서버는 멀쩡한데 큐가 빈' 상태를 잡는다
- 🤝 이 문서와 함께 쓰기 (0.8): [Claude Duet 실행·검증·비용 — 22종과 안티패턴 10종](../07-claude-duet-and-muse/2026-12-12-claude-duet-execution-and-cost.md) — '설정했다 ≠ 돌아간다'·조용한 0건 — 듀엣 루틴도 같은 3중 계측이 필요하다
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [건축물대장·등기부등본 자동화 — 무료 공식 API와 "없는 API"](2026-12-03-building-register-api-automation.md) — 월간 갱신 데이터라 '최신'으로 오인하면 조용한 실패 — 확인 시점·출처를 남긴다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 무인 운영 갈래의 정본 — 3중 계측(돌았나) + 저널·워치독(끝났나·어디까지) — 12-03 '조용히 비는 큐'와 통합
- 🤝 이 문서와 함께 쓰기 (0.7): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](2026-12-10-unhobbling-agent-harnesses.md) — 무인 하네스에 "문제 보고 도구"를 두면 조용한 실패가 신고로 올라오고, 감사는 그 보고를 증거로 쓴다
- ↔️ 비교/대안으로 참조함 (0.7): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — 저 문서는 '돌았는데 0건', 여기는 '스케줄 자체가 없음' — 감시자는 감시 대상의 등록 여부를 모른다
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — '마지막 성공 시각' 조회가 감시의 입력 — 상태를 어디에 두느냐가 그 조회의 비용을 정한다
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — '돌았나'를 보는 장치가 먼저 있고, 이 문서는 '멈춘 외부 호출'을 끊는다
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): ["돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기](2026-12-05-langfuse-otlp-tracing.md) — 저널이 '어디까지 했나'를, 트레이스가 '무엇을 했나'를 남긴다
- 🤝 이 문서와 함께 쓰기 (0.6): [스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다](2026-12-05-sse-stream-cancel.md) — 중단된 실행의 부분 결과 보존은 저널 재개와 같은 자리
- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 무인 예약 실행기·권한 프로파일 잠금·한도 문구 패턴 감지가 멈추지 않게 하는 장치
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [LLM Wiki를 DynamoDB에 올리는 이유와 테이블 설계 — 여러 에이전트가 같은 지식을 동시에 쓸 때](2026-12-05-llm-wiki-on-dynamodb.md) — DB로 옮겨도 '쓰기 도중 죽었을 때'는 남는다 — 멱등·예약 기록 규칙은 그대로 필요
- 🤝 이 문서와 함께 쓰기 (0.5): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 열린 서킷은 그 실행을 '부분 실패'로 끝내고 다음 실행에서 재개한다

<!-- GRAPH_LINKS_END -->
