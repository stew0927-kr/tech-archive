# LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-prompt-cache-operations.md
    weight: 0.6
    note: 워밍은 돈을 쓰는 도구다 — 지출 상한이 함께 있어야 조용한 과금을 막는다
  - type: guards
    target: 2026-12-05-circuit-breaker-bulkhead.md
    weight: 0.7
    note: 무한 루프·연속 실패를 막는 서킷과 '지출 상한'은 다른 층에서 같은 사고를 막는다
  - type: synergy
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.6
    note: 장부를 SQLite 한 파일(WAL)로 두는 이유가 같다
  - type: alternative
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.4
    note: '어느 모델을 쓸까'(라우팅)와 '몇 달러까지 쓸까'(상한)는 다른 결정이다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#LiteLLM` `#예산가드` `#가상키` `#레이트리밋` `#과금` `#stdlib`

**한 줄** 예산 가드의 값은 "다 쓴 뒤 알림"이 아니라 **"쓰기 전에 거절"** 에서 나온다 — LiteLLM은 앱과 모델 사이 프록시에서 가상 키·스코프별 `max_budget`으로 그 지점을 옮겼고, 초과 시 **422 `budget_exceeded`** 를 돌려준다. 다만 **DB 없는 배포에서는 아무것도 막지 못하고**(fail-open), 개인 프로젝트에는 같은 규칙을 **SQLite 장부 60줄**로 두는 게 낫다 · **읽을 때** 청구서·한도가 예상보다 빨리 닳을 때, "프록시 한 층"을 들일지 판단할 때

## 원본 질문 & 캡처

- **원문**: @cs2pm_ghost · 2026-11-20(UTC 15:34, KST 11/21 00:34) · https://www.threads.com/@cs2pm_ghost/post/Df9_QkroGsk

> "AI 제품의 청구서 폭주는 모델이 비싸서가 아니라, **무한 루프에 빠진 테스트 스크립트**와 **회수하지 않은 API 키** 때문이다. … GitHub ★63,594의 오픈소스 AI 게이트웨이 LiteLLM: 앱과 모델 사이에 프록시 한 층을 두고, 코드는 OpenAI 형식만 쓰면 100종 이상의 클라우드·로컬 모델을 호출한다."

> (중문 원문) "AI 產品的帳單失控，常常不是模型太貴，而是一支寫進無窮迴圈的測試腳本、一把沒回收的 API Key 👻"

- **보조 원문**: @mcheung63 · 2026-10-14 — "When LLM Gateways Go Wrong: Findings from LiteLLM" 링크 공유. **원문 사이트 접속 실패(504) — 제목만 확인, 내용 미확인.**
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 **4회차 4번과 5회차 4번이 같은 게시글**이므로 1건으로 통합했다(26건 중복 제거의 근거). 원자료 `downloads/threads_20261205_4.md`·`downloads/threads_20261205_5.md`.

## 기술 핵심 요약

### 문서로 확인한 강제 지점(docs.litellm.ai)

| 항목 | 내용 |
|---|---|
| 예산 스코프 | 프록시 전체 / 조직 / 팀 / 팀원 / 프로젝트 / **가상 키** / 내부 사용자 / 고객 / 태그 / 모델 접근 그룹 / AI 도구 / **에이전트 세션** |
| 강제 시점 | "모든 예산을 **provider 호출 전에** 확인하고, 하나라도 소진되면 **거절**" |
| 초과 응답 | 기본 **422**, 오류 타입 `budget_exceeded`(코드 변경 가능) |
| 리셋 | `budget_duration` = `30s`/`30m`/`1h`/`30d`/`1w`/`1mo`. 없으면 **절대 리셋되지 않는다**. 달력 경계에 맞춰 떨어진다(`30d`·`1mo`는 매월 1일) |
| 다중 창 | 하루 $10 + 한 달 $100 동시 |
| 동시성 | `budget_reservation` — 요청의 **예상 비용을 미리 예약** |
| 장애 시 | `fail_closed_budget_enforcement: true`면 지출 확인 불가 시 **503**(기본은 통과) |
| 대안 동작 | `throttle_on_budget_exceeded`(감속), `budget_fallbacks`(모델 우회) |
| 가상 키 | `POST /key/generate`로 `models`·`max_budget`·`rpm_limit`·`tpm_limit`·`budget_duration` 발급. `max_budget: 0`은 **무료 모델 외 전부 차단** |
| 확인 수단 | `/key/info`의 `spend`·`total_spend`·`model_spend`·`budget_reset_at`, 응답 헤더 `x-litellm-key-spend`·`x-litellm-response-cost` |
| **DB 필수** | "예산은 DB에서 읽은 지출로 강제되므로 **DB 없는 배포에서는 아무것도 막지 못한다**(fail-open, 경고 1회)" |
| 저장소 | ★64,497(2026-12-05) · **License: Other**(OSI 표준 아님 — 코어 공개 + 엔터프라이즈) |

### 게시글 주장 검증

| 주장 | 확인 결과 | 출처 |
|---|---|---|
| 청구서 폭주 원인은 스크립트 루프·키 회수 누락 | ⚠️ 경험적 진단. 문서 기능(키별 예산·rpm/tpm)이 정확히 그 두 원인을 겨냥 → **방향은 일치** | 예산·가상 키 문서 |
| 100종 이상 모델을 OpenAI 형식으로 | ✅ "Call 100+ LLM APIs in OpenAI format" | README |
| ★63,594 | ✅ 게시글 시점 주장, 2026-12-05 저장소 **64,497** | GitHub |
| "오픈소스" | ⚠️ **License: Other** — 코어는 공개지만 OSI 표준 라이선스가 아니다 | GitHub |
| 예산 초과 시 막힌다 | ✅ "provider 호출 전 확인 후 거절", 422 | 예산 문서 |

### 주의 — 프록시가 만드는 장애면

1. **Postgres가 없으면 동작하지 않는다**(문서 명시). 개인 프로젝트에 게이트웨이+DB를 새로 띄우는 건 **가드가 만드는 장애면**이 더 클 수 있다.
2. **계수는 단가표에 의존** — `completion_cost()`는 `model_prices_and_context_window.json`을 쓴다. 신모델·프로모션 가격이 늦게 반영되면 **장부가 틀린다** → "정확한 청구서"가 아니라 **"폭주 차단기"**.
3. **취소해도 이미 쓴 토큰은 과금된다.** 스트리밍 중단은 "앞으로 생성될 토큰"만 막는다.
4. **`fail_closed`는 트레이드오프** — DB/Redis가 흔들리면 전부 503. 개인 파이프라인은 `fail_open` + 로컬 장부 + 알림이 현실적.
5. **다중 워커에서 헤더 값이 뒤처진다** — `/key/info`가 권위 값.
6. **예산은 "멈추는" 장치이지 "줄이는" 장치가 아니다.** 루프 원인은 따로 막아야 한다.

## 에이전트 적용 방안

**판단: 지금은 도입 보류.** control-room·morning-radar는 단일 프로세스·단일 키라 프록시가 과하다. 대신 같은 규칙을 **60줄 장부**로 둔다.

**규칙 4개**(LiteLLM의 강제 지점을 축소)

| 규칙 | 구현 | 근거 |
|---|---|---|
| 호출 전 확인 | `spend(today) + estimate(request) > limit` 이면 **호출하지 않고 종료** | "provider 호출 전 확인" |
| 다중 창 | 일 한도 + 월 한도 동시 | "여러 창 동시" |
| 동시성 예약 | 호출 전 `reserve` 행 삽입, 종료 시 `actual`로 확정 | `budget_reservation` |
| 연속 실패 차단 | 같은 작업 3회 연속 실패 → 쿨다운 | 루프 원인 차단 |

```python
import sqlite3, time, uuid
from decimal import Decimal

SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger(
  id TEXT PRIMARY KEY, job TEXT NOT NULL, model TEXT NOT NULL,
  state TEXT NOT NULL,            -- reserved | settled | void
  est_usd TEXT NOT NULL, actual_usd TEXT,
  created_at INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_ledger_time ON ledger(created_at);
"""

def connect(path="budget.db"):
    con = sqlite3.connect(path, isolation_level=None)
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript(SCHEMA)
    return con

def spent_since(con, since_ts: int) -> Decimal:
    row = con.execute(
        "SELECT COALESCE(SUM(CAST(COALESCE(actual_usd, est_usd) AS REAL)),0)"
        " FROM ledger WHERE created_at>=? AND state!='void'", (since_ts,)).fetchone()
    return Decimal(str(row[0] or "0"))

def gate(con, job, model, est: Decimal, *, day_limit: Decimal, month_limit: Decimal):
    now = int(time.time())
    if spent_since(con, now - 86400) + est > day_limit:        return None, "day_limit"
    if spent_since(con, now - 30*86400) + est > month_limit:   return None, "month_limit"
    rid = uuid.uuid4().hex
    con.execute("INSERT INTO ledger VALUES(?,?,?,?,?,?,?)",
                (rid, job, model, "reserved", str(est), None, now))
    return rid, "ok"
```

- 호출 흐름: `gate()` → `None`이면 `blocked`로 종료(로그에 사유) → 호출 → `settle()`(실패면 `void()`).
- **킬 스위치**: 파일 하나(`STOP`)가 있으면 모든 `gate()`가 거절. 사람이 만드는 중단 장치.
- **`est`와 `actual`의 차이를 로그에 남기면** 단가표가 얼마나 틀리는지 알 수 있다.

**LiteLLM으로 옮길 시점** — ① 프로세스가 2개 이상 ② 같은 키를 여러 작업이 공유 ③ 대시보드가 필요. 그때는 **Postgres를 전제**로 다시 판단하고, 키를 용도별(`nightly-agent`/`dev-test`/`chat`)로 쪼갠다.

**결정적 한계(설계상 추론)** — 토큰 사용량은 **응답을 받은 뒤에만** 알 수 있다 → 로컬 장부는 "다음 실행 차단"까지만 되고 **초과를 예방하지 못한다**. 예방이 필요하면 요청 전에 막는 프록시가 필요하다.

## 참고 링크

- 원문 — https://www.threads.com/@cs2pm_ghost/post/Df9_QkroGsk
- 보조 — https://www.threads.com/@mcheung63/post/DeemktNE2xb (내용 미확인, 사이트 504)
- LiteLLM 문서 — https://docs.litellm.ai/docs/proxy/budgets · https://docs.litellm.ai/docs/proxy/key_budgets · https://docs.litellm.ai/docs/proxy/proxy_budget · https://docs.litellm.ai/docs/proxy/virtual_keys
- 저장소 — https://github.com/BerriAI/litellm
- 이 아카이브의 연결 문서 — [circuit-breaker-bulkhead](2026-12-05-circuit-breaker-bulkhead.md) · [sqlite-durable-workflow-state](2026-12-04-sqlite-durable-workflow-state.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.7): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 무한 루프·연속 실패를 막는 서킷과 '지출 상한'은 다른 층에서 같은 사고를 막는다
- 🤝 함께 쓰기 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 장부를 SQLite 한 파일(WAL)로 두는 이유가 같다
- 🤝 함께 쓰기 (0.6): [프롬프트 캐시 운영 — 접두사 계약(조립)과 TTL 워밍(유지)의 경제학](2026-12-05-prompt-cache-operations.md) — 워밍은 돈을 쓰는 도구다 — 지출 상한이 함께 있어야 조용한 과금을 막는다
- ↔️ 비교/대안 (0.4): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — '어느 모델을 쓸까'(라우팅)와 '몇 달러까지 쓸까'(상한)는 다른 결정이다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [오류를 안 내고 멈춘 외부 API가 30분 뒤 전체를 죽인다 — 타임아웃·서킷 브레이커·벌크헤드](2026-12-05-circuit-breaker-bulkhead.md) — 지출 상한과 실패 상한 — 같은 사고(무한 루프·재시도 폭주)를 다른 층에서 막는다
- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Duet 실행·검증·비용 — 22종과 안티패턴 10종](../07-claude-duet-and-muse/2026-12-12-claude-duet-execution-and-cost.md) — 호출 전 예산 게이트 — 듀엣은 작업 단위 비용이 안 보이므로 밖에서 원장을 잡는다
- 🤝 이 문서와 함께 쓰기 (0.6): [프롬프트 캐시 운영 — 접두사 계약(조립)과 TTL 워밍(유지)의 경제학](2026-12-05-prompt-cache-operations.md) — 워밍은 돈을 쓰는 도구다 — 예산 상한과 킬 스위치가 함께 있어야 한다
- 🤝 이 문서와 함께 쓰기 (0.5): ["돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기](2026-12-05-langfuse-otlp-tracing.md) — 비용은 장부에서 막고, 트레이스에서 설명한다

<!-- GRAPH_LINKS_END -->
