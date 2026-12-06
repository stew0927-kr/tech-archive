# 프롬프트 캐시 운영 — 접두사 계약(조립)과 TTL 워밍(유지)의 경제학

<!-- relations
relations:
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md
    weight: 0.7
    note: 세션 중 모델 스위치는 캐시를 소멸시킨다 — 원인(모델별 키)과 처방(세션 분리)이 다르고, 워밍도 낭비된다
  - type: synergy
    target: 2026-12-05-semantic-cache-guards.md
    weight: 0.6
    note: 접두사 캐시(입력 재처리)와 의미 캐시(응답 재사용)는 다른 층이다 — '캐시'로 뭉뚱그리면 가드가 엉뚱한 곳에 붙는다
  - type: synergy
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.5
    note: 모델을 바꾸는 라우팅보다 요청 조립을 고치는 쪽이 먼저다
  - type: synergy
    target: 2026-12-05-litellm-budget-gate.md
    weight: 0.6
    note: 워밍은 돈을 쓰는 도구다 — 예산 상한과 킬 스위치가 함께 있어야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#프롬프트캐시` `#접두사` `#TTL` `#prewarm` `#비용계산` `#토큰절감` `#에이전트운영` `#CI린트` `#OpenAI` `#Anthropic`

**한 줄** 프롬프트 캐시는 한 가지 레버의 두 면이다 — **① 접두사가 지난번과 같아야 적중**하고(도구 순서 고정·변경은 뒤에 추가·날짜는 맨 뒤), **② 5분/1시간 TTL은 "사용"하면 무료로 연장**되므로 다음 요청이 확실한 구간에서만 워밍한다(20k 접두사 기준 워밍 12회 ≈ 미스 1회). 개선은 `cached_tokens / input_tokens`를 매 호출 기록해야 보이고, **워밍 루프는 조용히 과금되는 도구**라 예산 상한 없이 켜지 않는다 · **읽을 때** API 비용·한도가 빨리 닳는데 원인이 짐작이 안 될 때, 도구 목록·시스템 프롬프트·모델 설정을 손볼 때, 긴 세션에서 "캐시 유지" 제품 주장(98~99%)을 검증하려 할 때

> **합친 문서다** — 조립 규율("접두사 계약")과 TTL 유지("워밍 경제학")는 같은 캐시를 다루는 앞뒤 단계라 한 장에 모았다. 조립이 틀리면 워밍은 무의미하고, 조립이 맞아도 세션이 길면 캐시가 만료된다.

## 원본 질문 & 캡처

### ① 접두사 계약 — "도구 순서를 고정하고 변경은 뒤에 붙인다" (2026-01-23)

- **원문**: @choi.openai · 2026-01-23 22:00 UTC(KST 01-24 07:00, Threads 표기 `01/23/26`) · https://www.threads.com/@choi.openai/post/DT3oMqmDJAT
- **형식**: 3부작 중 3/3. 1·2편은 이 permalink에서 직접 확인되지 않았다.
- **참여(관찰 시점)**: 미확인(공개 페이지에 수치 미표시) · **캡처 없음**(본문 텍스트만).

> "instructions나 tools 정의처럼 변하지 않는 앞부분(Prefix)이 이전 요청과 같다면 캐시를 적중(Cache Hit)시켜 연산을 건너뜁니다. 그래서 Codex 팀은 **도구의 나열 순서를 고정**하거나, **설정 변경 사항을 중간에 끼워 넣지 않고 뒤에 추가(Append)**하는 방식으로 캐시 적중률을 필사적으로 방어하고 있습니다."

### ② TTL 워밍 — "캐시를 따뜻하게 유지" (2026-07-30)

- **원문**: @roach_log · 2026-07-30 06:17 UTC(KST 07-30 15:17, Threads 표기 `07/29/26`) · https://www.threads.com/@roach_log/post/DbaBsIvoIUS
- **참여(관찰 시점)**: 미확인 · **캡처 없음**.

> "기본적으로 모델마다 5m/1h 에 대한 캐시를 제공해주고, 이 캐시를 히트 했을때 가격을 절감해주고, 더 빠른 속도로 응답을 할 수 있게 되는데요. … 작업이 길어지다보면 이 5m 캐시가 깨지는 경우가 도로 있는데요. OmO Native 에서는 이를 관찰 하고 있다가 **캐시가 깨지지 않도록 자동으로 한번 요청을 보내서 캐시를 따뜻한 상태로 유지**해줍니다. 그래서 대부분의 상황에서 **98~99%** 를 유지하고 있어요."

**수집 맥락** — 둘 다 2026-12-05 리서치 1회차(로컬 LLM·캐시·압축 6건)에서 편입. 원자료 `downloads/threads_20261205_1.md`. 검색으로 공개 글을 찾아 원문을 직접 열었고, 쓰기 UI는 누르지 않았다.

## 기술 핵심 요약

### 1) 접두사 계약 — 원리는 문서로 확인, "Codex 팀 관행"은 미확인

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 앞부분이 같으면 계산을 재사용한다 | 프롬프트 캐시는 **렌더링된 접두사 전체가 일치**해야 재사용된다. 토큰이 아니라 KV 상태를 보관한다 | [OpenAI Prompt caching](https://platform.openai.com/docs/guides/prompt-caching) |
| 도구(tools) 정의가 접두사에 포함된다 | 접두사 = OpenAI 제공 지시문 · 개발자 메시지 · **도구 정의** · 대화 이력 | 위 문서 |
| **도구 순서**가 캐시를 깬다 | `tools`는 이름·설명·스키마·**순서**·도구별 지시가 하나라도 바뀌면 접두사가 달라진다 | 위 문서 |
| 중간 삽입 대신 뒤에 추가 | 공식 최적화 지침에 **"Manage tools with append-only updates"** 절이 있다 — 새 도구는 `additional_tools`로 스레드 중간에 append, 호출 범위는 `tool_choice:"none"`·`allowed_tools`로 조절 | 위 문서 |
| 두 번째 호출부터 이득 | 캐시 쓰기 1.25×, 읽기 0.1×(일부 모델 0.05×) — GPT-5.6+ 기준. Anthropic은 5분 쓰기 1.25×, 1시간 2×, 읽기 0.1× | [OpenAI](https://platform.openai.com/docs/guides/prompt-caching) · [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| 최소 길이 조건 | OpenAI GPT-5.6+ 최소 캐시 접두사 **1,024 토큰**. Anthropic은 모델별 최소치 + **20블록 룩백 윈도** | 위 두 문서 |
| 캐시 구간을 직접 지정 | Anthropic `cache_control` 블록 단위(최대 **4개**), OpenAI `prompt_cache_breakpoint`(요청당 최대 4회 쓰기) | 위 두 문서 |
| "대화가 길어질수록 비용이 제곱으로 는다" | **표현 부정확.** 매 턴 전체 이력을 보낼 때 *턴당* 비용이 O(n), *누적*이 O(n²)인 것. 캐시가 있으면 누적은 O(n)에 가까워진다 | 산술(게시글 오류로 판단) |

**Anthropic 쪽 추가 확인**: 접두사는 `tools → system → messages` 순서로 계층을 이루고, 자동 캐싱은 "마지막 캐시 가능 블록"으로 브레이크포인트를 전진시킨다. TTL은 **요청 시작 시각**부터 재고, 응답 생성 시간도 TTL에 포함된다.

### 2) 요청 조립 규칙 5개 (코드보다 규칙이 먼저)

1. 정적 블록(시스템 지시·도구 정의·참고자료)을 **맨 앞**, 자주 바뀌는 값(날짜·사용자명·세션 ID)은 **맨 뒤**.
2. 도구 목록은 **정렬된 고정 순서**. 새 도구는 끝에 추가하고 기존 도구 설명·스키마는 건드리지 않는다.
3. 도구를 끄려면 **목록에서 빼지 말고** `tool_choice:"none"`(또는 `allowed_tools`)로 막는다.
4. 압축(compaction)·요약·절단은 **접두사 변경**이다 → 턴 경계에서, 가능하면 세션 단위로.
5. 추론 강도 같은 설정 변경은 다시 쓰지 말고 **append**(GPT-6+ `configuration_update`).

### 3) 흔한 파괴 지점 체크리스트

- [ ] 도구 배열을 `set`/`dict` 순회로 만드는가(순서 비결정)
- [ ] 시스템 프롬프트에 `datetime.now()`·랜덤 ID·요청별 카운터가 들어가는가
- [ ] 도구 설명에 버전 문자열·오늘 날짜를 넣는가
- [ ] 중간에 "추가 지시"를 user 메시지로 끼워 넣는가
- [ ] 모델을 세션 중간에 바꾸는가(캐시 키가 모델별)
- [ ] 압축 요약을 대화 중간에 삽입하는가

### 4) TTL — 캐시는 "사용"하면 공짜로 연장된다

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 5분/1시간 캐시가 있다 | Anthropic: 기본 **5분** TTL, **1시간** 옵션(쓰기 2×). OpenAI: GPT-5.6+ 기본 **30분**, Responses API 12시간(쓰기 2.5×) | [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [OpenAI](https://platform.openai.com/docs/guides/prompt-caching) |
| 캐시를 "사용"하면 연장된다 | Anthropic: "The cache is refreshed for **no additional cost** each time the cached content is used." OpenAI: "A 30-minute read refreshes coverage to at least 30 minutes after that read." | 위 두 문서 |
| TTL은 응답 시간도 먹는다 | Anthropic: TTL은 **요청 시작 시각**부터 — 4분짜리 응답이면 다음 요청은 약 1분 안에 와야 한다 | Anthropic 문서 |
| 미리 데울 수 있다 | OpenAI GPT-5.6+: `prompt_cache_options.prewarm: true` — **출력 생성 없이** 캐시만 준비 | OpenAI 문서 |
| "98~99% 유지" | ❌ **검증 불가**. `OmO Native`라는 제품·측정 방식이 공개 자료에서 확인되지 않음 | — |
| 무료인가 | 갱신 자체는 무과금이지만, 워밍 요청은 **캐시 읽기(0.1×) + 소량 출력**으로 과금된다. prewarm 호출의 과금 방식은 문서에 명시 확인 못함(캐시 쓰기와 동일 취급 가능성) | ⚠️ |

**손익 계산 — 워밍이 이득인 구간**

```
워밍 1회 비용 = 접두사토큰 × 캐시읽기단가
미스 1회 비용 = 접두사토큰 × 캐시쓰기단가(또는 비캐시 입력단가)
```

Anthropic Sonnet 4.6 실단가(공식 표): 기본 입력 $3/M, 5분 쓰기 $3.75/M, 읽기 **$0.30/M**.

| 접두사 | 워밍 1회 | 캐시 미스(재작성) 1회 | 손익분기 |
|---|---|---|---|
| 20,000 토큰 | **$0.006** | **$0.075** | 워밍 12회 < 미스 1회 |
| 100,000 토큰 | **$0.03** | **$0.375** | 워밍 12회 ≈ 미스 1회 |

즉 **"5분 안에 실제 요청이 올 것 같으면 워밍이 이득, 안 올 것 같으면 순손실"**. 그래서 워밍은 상시가 아니라 **작업 세션 동안만** 켠다.

### 한계·미확인

1. **"Codex 팀이 실제로 그렇게 방어한다"는 조직 내부 관행**은 외부에서 확인할 수 없다. append-only라는 *원리*만 공식 문서로 확인했다.
2. 수치는 모델·요율표 기준이며 2026-12-05 확인값이다. 실행 전 원본에서 다시 봐야 한다.
3. 캐시 적중률은 프로바이더가 usage 필드로만 알려주므로, **계측 없이는 개선도 회귀도 보이지 않는다**.
4. `OmO Native`의 동작·측정 조건은 확인 불가(TTL·갱신 메커니즘만 공식 문서로 확인). prewarm 호출의 과금 방식(캐시 쓰기 동일 여부)은 미확인.
5. 긴 응답(4분+)이 잦으면 5분 TTL은 응답 시간에 잠식된다 → **1시간 TTL(쓰기 2×)** 이 오히려 쌀 수 있다.

## 에이전트 적용 방안

### A. 계측이 먼저 — `log_cache.py`(표준 라이브러리만)

지표는 두 개면 충분하다: 히트율(`cached_tokens / input_tokens`)과 **미스 직전 요청과의 도구 순서 해시 비교**.

```python
import json, hashlib

def fingerprint(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]

def log_call(path, *, model, system, tools_json, usage):
    rec = {"model": model,
           "prefix": fingerprint(system + tools_json),
           "tools_order": fingerprint(tools_json),
           # OpenAI: prompt_tokens_details.cached_tokens / Anthropic: cache_read_input_tokens
           "cached_tokens": usage.get("cached_tokens", 0),
           "input_tokens": usage.get("input_tokens", 0)}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
```

히트율이 떨어진 날 `tools_order`가 바뀌었는지 보면 원인이 바로 나온다.

### B. 조립 규칙을 코드가 아니라 설정 파일로

**control-room** — `prompts/base.md`(시스템) + `tools.json`(정렬 고정) + `context/{날짜}.md`(맨 뒤). 세션 시작 시 `prefix` 해시를 기록해, 같은 세션에서 해시가 바뀌면 경고를 남긴다. `inbox_task`의 실행 로그에 `cached_tokens`를 필수 필드로 넣으면 "왜 한도가 빨리 닳았나"를 추정이 아니라 표로 답할 수 있다.

**shorts-pipeline** — 대본 생성처럼 같은 시스템 프롬프트를 반복 호출하는 단계에서 이득이 크다. 반대로 **항목마다 다른 참고자료를 시스템 프롬프트에 넣는 구조**면 접두사가 매번 달라져 캐시가 아예 안 걸린다 → 참고자료는 user 턴으로 내린다. 대본이 장면 단위로 여러 번 호출되면 세션 동안 TTL이 유지되는지가 절감을 좌우하고, 4분 넘는 긴 생성이 섞이면 1시간 TTL로 올리는 판단을 손익 계산으로 한다.

**tech-archive / 문서 작업** — 이 저장소의 `CLAUDE.md`·`README.md`를 매번 읽는 대신, 접두사로 한 번 올리고 문서 본문만 뒤에 붙이는 형태가 자연스럽다.

### C. 워밍은 손익분기를 먼저 계산하고 켠다

**규칙(control-room·morning-radar 공통)**

1. **세션 시작 시 1회** prewarm(가능하면 공식 `prewarm`) 또는 최소 출력 워밍 호출.
2. **마지막 실제 호출 후 N분 무활동이면 워밍 루프 종료** — `--max-warms` 예산 상한 필수.
3. 접두사 해시가 바뀌면 **워밍 중단·경고**(바뀐 접두사를 데우면 돈만 쓴다).
4. TTL·단가를 입력받아 **손익분기 횟수를 먼저 출력**하고, 그 수를 넘으면 멈춘다.

```python
# cachekeep.py (stdlib) — 골격. 실제로는 no-idle 종료·예산 상한을 감싼다
import json, os, time, urllib.request

TTL_S, WARM_AT, MAX_WARMS = 300, 0.8, 24

def warm(prefix: str) -> dict:
    body = json.dumps({
        "model": "claude-sonnet-4-6",      # 모델 ID는 공식 모델 목록에서 확인
        "max_tokens": 1,                   # 출력 최소화 = 비용 최소화
        "system": [{"type": "text", "text": prefix, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": "ok"}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"content-type": "application/json",
                 "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2026-10-21"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["usage"]
```

**morning-radar** — 예약 실행은 보통 **한 번에 끝나므로 워밍이 무의미**하다. 대신 같은 아침 작업이 5분 안에 여러 단계(수집→요약→브리핑)로 이어지는 구조면, **첫 호출에서 접두사를 캐시하고 이후 단계는 캐시 읽기로** 가는 것이 목표다(워밍이 아니라 조립).

### D. CI 린트로 강제(`prefix-guard` 아이디어)

프록시나 하네스가 요청 스냅샷 JSONL을 덤프하면, `json`·`hashlib`·`difflib.SequenceMatcher`만으로 "접두사가 갈라진 지점 + 분류(tools-order / system-edit / mid-insert / model-switch / compaction)"를 지적하는 린터를 만들 수 있다(1~2일, API 키 불필요·오프라인). 사람이 규칙을 지키는 대신 **PR 단계에서 막는** 자리다.

**하지 말 것** — 캐시를 늘리려고 대화 압축을 중간에 끼워 넣기(접두사가 죽어 절감이 상쇄된다 — 압축은 턴 경계에서). 무활동에도 도는 워밍 루프를 그냥 켜 두기(이 도구는 **조용히 과금되는** 종류다 — 기본값은 `--dry-run`, 예산 상한은 필수 인자).

## 참고 링크

- 원문 — https://www.threads.com/@choi.openai/post/DT3oMqmDJAT · https://www.threads.com/@roach_log/post/DbaBsIvoIUS
- OpenAI Prompt caching — https://platform.openai.com/docs/guides/prompt-caching
- Anthropic Prompt caching — https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- 이 아카이브의 연결 문서 — [model-routing-cache-boundary](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) · [semantic-cache-guards](2026-12-05-semantic-cache-guards.md) · [litellm-budget-gate](2026-12-05-litellm-budget-gate.md) · [context-compression-llmlingua](2026-12-05-context-compression-llmlingua.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.7): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) — 세션 중 모델 스위치는 캐시를 소멸시킨다 — 원인(모델별 키)과 처방(세션 분리)이 다르고, 워밍도 낭비된다
- 🤝 함께 쓰기 (0.6): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 워밍은 돈을 쓰는 도구다 — 예산 상한과 킬 스위치가 함께 있어야 한다
- 🤝 함께 쓰기 (0.6): [의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75](2026-12-05-semantic-cache-guards.md) — 접두사 캐시(입력 재처리)와 의미 캐시(응답 재사용)는 다른 층이다 — '캐시'로 뭉뚱그리면 가드가 엉뚱한 곳에 붙는다
- 🤝 함께 쓰기 (0.5): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 모델을 바꾸는 라우팅보다 요청 조립을 고치는 쪽이 먼저다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75](2026-12-05-semantic-cache-guards.md) — 접두사 캐시는 '같은 요청', 의미 캐시는 '비슷한 질문' — 후자만 값·부정 가드가 필요하다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 토큰 갈래의 정본 — 접두사 계약(조립)과 TTL 워밍(유지), `cached_tokens` 계측
- 🤝 이 문서와 함께 쓰기 (0.6): [압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가](2026-12-05-context-compression-llmlingua.md) — 압축은 접두사 변경이라 캐시와 상충한다 — 압축할 곳(검색 문맥)과 캐시할 곳(시스템·도구)을 나눈다
- 🤝 이 문서와 함께 쓰기 (0.6): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 워밍은 돈을 쓰는 도구다 — 지출 상한이 함께 있어야 조용한 과금을 막는다

<!-- GRAPH_LINKS_END -->
