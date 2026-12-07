# 오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-litellm-budget-gate.md
    weight: 0.7
    note: 지출 상한과 실패 상한 — 같은 사고(무한 루프·재시도 폭주)를 다른 층에서 막는다
  - type: depends_on
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.6
    note: '돌았나'를 보는 장치가 먼저 있고, 이 문서는 '멈춘 외부 호출'을 끊는다
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.5
    note: 열린 서킷은 그 실행을 '부분 실패'로 끝내고 다음 실행에서 재개한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#타임아웃` `#서킷브레이커` `#벌크헤드` `#resilience4j` `#무인운영` `#표준라이브러리`

**한 줄** 실패는 "오류"가 아니라 **"느리고 영영 끝나지 않는"** 형태로 와서 스레드·커넥션·ephemeral port를 붙잡고 서버를 소진한다 — 모든 원격 호출에 **연결·요청 타임아웃**을 걸고, **느린 호출 비율**까지 보는 서킷 브레이커(CLOSED/OPEN/HALF_OPEN)를 두고, 부가 호출은 **벌크헤드**로 격리한다. cron으로 프로세스가 새로 뜨는 구조에서는 **상태를 SQLite에** 둬야 의미가 있다 · **읽을 때** 외부 API 지연으로 파이프라인 전체가 밀릴 때, 재시도가 폭주할 때

## 원본 질문 & 캡처

- **원문**: @tech_pm_kimpm · 2026-07-26 · https://www.threads.com/@tech_pm_kimpm/post/DbRd_y_E4RQ

> "외부 API에 장애가 발생했지만 **오류 응답을 반환하지 않고 연결만 유지한 채 계속 응답하지 않았다.** … 약 30분 후에는 추천 기능과 무관한 **핵심 기능까지** 정상적으로 사용할 수 없게 됐다. 확인 결과 외부 API 호출에는 **타임아웃이 없었고**, 응답을 기다리는 요청들이 서버의 요청 처리 자원과 외부 연결을 **계속 점유**하고 있었다."

- **보조 원문**: @fajarhide · 2024-12-30 · https://www.threads.com/@fajarhide/post/DEO5vbrP_el — "combine **circuit breaker** with retry pattern and rate limiting … Use the **bulkhead pattern** to prevent local failures from affecting the entire system."
- **원문은 설계 퀴즈 형식이라 정답이 게시글에 공개돼 있지 않다(미확인).** 아래 원리는 퀴즈 정답이 아니라 AWS·resilience4j 문서로 독립 검증한 것이다.
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 5회차 3번(`downloads/threads_20261205_5.md`).

## 기술 핵심 요약

### AWS Builders' Library 「Timeouts, retries, and backoff with jitter」

- 실패는 "요청이 평소보다 오래 걸리고, 영영 끝나지 않는" 형태로 나타나고, 그동안 클라이언트는 **메모리·스레드·커넥션·ephemeral port**를 붙잡는다. 쌓이면 서버가 자원을 소진한다 → **모든 원격 호출(같은 박스 안 프로세스 간 포함)에 연결 타임아웃과 요청 타임아웃을 건다.**
- 타임아웃 값은 **다운스트림 지연 지표**에서 출발한다: 허용할 false timeout 비율(예: 0.1%)을 정하고 그에 해당하는 백분위(p99.9)를 고른다. 인터넷 구간은 **최악 네트워크 지연을 더하고**, p99.9가 p50에 붙어 있는 서비스는 **패딩**을 둔다.
- **재시도는 안전하지 않을 수 있다**: 과부하 중인 시스템에 부하를 더하고, 부작용이 있는 호출은 "타임아웃 = 미실행"이 아니다 → **멱등 설계**가 전제.
- 폭주를 막는 것이 **백오프 + 지터**. **"주기적 cron 작업"도 버스트 원인**으로 명시돼 있다 — 개인 자동화에 그대로 해당.

### resilience4j — 서킷 브레이커의 형태

- 상태: **CLOSED / OPEN / HALF_OPEN** + `METRICS_ONLY`·`DISABLED`·`FORCED_OPEN`.
- **슬라이딩 윈도**: 호출 N개(카운트) 또는 최근 N초(시간) 집계.
- 여는 조건 2개: **실패율 임계값**과 **느린 호출 비율 임계값**(예: 5초 초과가 50% 이상). 이 두 번째 조건이 이번 사례(오류 없이 느리기만 한 API)에 정확히 맞는 장치다.
- **최소 호출 수**를 채우기 전에는 실패율을 계산하지 않는다(9건 모두 실패해도 10건이 안 되면 열리지 않음).
- **Apache-2.0**, `resilience4j/resilience4j` **10,818★**(2026-12-05).

### 한계

1. 서킷 상태는 기본적으로 **프로세스 로컬** — cron으로 5분마다 새 프로세스가 뜨면 상태가 매번 리셋돼 아무것도 막지 못한다 → **파일/SQLite/Redis에 상태를 둬야** 의미가 생긴다.
2. 재시도와 서킷을 같이 쓰면 "열린 서킷에 재시도가 몰리는" 조합 → **OPEN일 때는 재시도하지 않고 즉시 실패**가 규칙.
3. 느린 호출 임계값은 **타임아웃보다 작아야** 한다(타임아웃 30초인데 느린 기준 60초면 영원히 안 열린다).

**무료 여부** — 개념·패턴 무료, resilience4j는 Apache-2.0. Python에서는 직접 구현하거나 `pybreaker`(버전·유지보수 상태 **미확인**).

## 에이전트 적용 방안

**(A) 타임아웃 — 한 줄 방어**

```python
import urllib.request
with urllib.request.urlopen("https://api.example.com/x", timeout=10) as r:
    data = r.read()      # timeout은 '소켓 I/O' 단위 — 연결 시도와 각 recv 대기에 각각 걸린다
```

- **`urlopen(timeout=)`은 호출 전체 마감이 아니다** — Python 3.12 실측, 헤더를 보낸 뒤 1초 간격으로 1바이트씩만 흘리는 서버에 `timeout=2`로 붙여도 **10.0초에 정상 완료**됐다. `timeout`은 연결 시도와 **각 소켓 `recv` 대기**에 각각 걸리는 단일 I/O 타임아웃이라, 느리게 흘리는(drip) 응답이나 리다이렉트·본문 재시도 체인은 상한 없이 늘어진다. **요청 전체 마감**이 필요하면 ① `time.monotonic()` 기준 남은 시간을 매 소켓 작업에 다시 계산해 넣는 **데드라인**, ② 워커 스레드 + `concurrent.futures`의 `future.result(timeout=…)`(기다리기는 끊기지만 스레드·소켓은 남는다), ③ 워커 **프로세스** 타임아웃 후 강제 종료 중 하나를 함께 건다. 아래 `curl`은 `--connect-timeout`이 연결만, `--max-time`이 **요청 전체** 마감이다.

```bash
curl --connect-timeout 3 --max-time 10 --retry 2 --retry-delay 2 --retry-max-time 30 https://api.example.com/x
```

**(B) 프로세스가 바뀌어도 유지되는 서킷 상태 — SQLite 한 테이블**

```sql
CREATE TABLE IF NOT EXISTS breaker(
  name TEXT PRIMARY KEY,
  state TEXT NOT NULL,           -- closed | open | half_open
  failures INTEGER NOT NULL DEFAULT 0,
  slow INTEGER NOT NULL DEFAULT 0,
  calls INTEGER NOT NULL DEFAULT 0,
  opened_at REAL, updated_at REAL);
```

판정 규칙(작게 시작): `calls >= 10` 이고 (`failures/calls >= 0.5` 또는 `slow/calls >= 0.5`) → **open**, `opened_at` 기록. `now - opened_at >= 60`이면 **half_open**으로 시험 1건 허용, 성공 시 closed·카운터 0, 실패 시 다시 open(대기 2배). **OPEN인 동안은 호출하지 않고 즉시 실패**를 돌려주고, 호출부는 "실패"가 아니라 **"지금은 안 부름"** 으로 구분해 사용자에게 다르게 말한다.

**(C) 벌크헤드** — 추천·수집 같은 **부가 호출에만** 별도 타임아웃과 별도 동시성 상한(`ThreadPoolExecutor(max_workers=2)`). 부가 기능 실패는 **빈 결과로 대체**하고 본 기능은 계속 간다. 이번 사례의 피해는 "추천이 안 나옴"이 아니라 "핵심 기능이 죽음"이었다.

**(D) 알림** — OPEN 전환 시 1회, half_open 성공으로 복구 시 1회. 매 호출마다 알리면 아무도 안 본다.

**stdlib `breaker` 래퍼 CLI(★상, 가장 빨리 이득)** — `breaker run --name fetch_api --timeout 10 -- python fetch.py`처럼 기존 스크립트를 고치지 않고 감싼다(성공/실패/느림을 종료 코드·소요 시간으로 판정). `time.monotonic()`·`threading.Lock`·`sqlite3`(WAL)·`dataclasses`·`argparse`·`concurrent.futures`만 쓴다. 가짜 시계 주입으로 상태 전이 단위 테스트가 쉽다.

**control-room / morning-radar** — 수집 대상마다 서킷 이름을 붙인다(`rss_feed_a`, `api_b`). 크론 실행은 **한 실행 = 여러 호출**이므로, 열린 서킷이 하나라도 있으면 그 실행을 "부분 실패"로 끝내고 다음 실행에서 재개한다. "실패 0건 vs 보류 N건"을 구분해 보고하는 것이 핵심.

## 참고 링크

- 원문 — https://www.threads.com/@tech_pm_kimpm/post/DbRd_y_E4RQ
- 보조 — https://www.threads.com/@fajarhide/post/DEO5vbrP_el
- AWS Builders' Library — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
- resilience4j — https://resilience4j.readme.io/docs/circuitbreaker
- 이 아카이브의 연결 문서 — [litellm-budget-gate](2026-12-05-litellm-budget-gate.md) · [unattended-run-recovery](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 지출 상한과 실패 상한 — 같은 사고(무한 루프·재시도 폭주)를 다른 층에서 막는다
- 🔗 필수 선행 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — '돌았나'를 보는 장치가 먼저 있고, 이 문서는 '멈춘 외부 호출'을 끊는다
- 🤝 함께 쓰기 (0.5): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 열린 서킷은 그 실행을 '부분 실패'로 끝내고 다음 실행에서 재개한다

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 무한 루프·연속 실패를 막는 서킷과 '지출 상한'은 다른 층에서 같은 사고를 막는다
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 외부 호출이 멈춘 채 끝나지 않는 것도 같은 '끝났나' 문제다

<!-- GRAPH_LINKS_END -->
