# 캐시는 "따뜻하게 유지"할 수 있다 — prewarm과 TTL 갱신의 경제학

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-05-prompt-prefix-cache-contract.md
    weight: 0.8
    note: 워밍은 접두사가 완전히 같을 때만 의미가 있다 — 조립 규율이 전제 조건
  - type: guards
    target: ../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md
    weight: 0.6
    note: 모델을 바꾸면 캐시 키가 달라져 워밍이 낭비된다
  - type: synergy
    target: 2026-12-05-litellm-budget-gate.md
    weight: 0.6
    note: 워밍은 돈을 쓰는 도구다 — 예산 상한과 킬 스위치가 함께 있어야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#프롬프트캐시` `#TTL` `#prewarm` `#비용계산` `#토큰절감` `#에이전트운영`

**한 줄** 모델별 5분/1시간 캐시는 **작업이 길어지면 만료**된다 — 캐시를 "사용"하면 **무료로 연장**되므로, 다음 요청이 올 것이 확실한 구간에서만 한 번씩 워밍하면 손익분기(20k 접두사·워밍 12회 ≈ 미스 1회)가 맞는다. 상시 루프는 과금 위험 · **읽을 때** 긴 에이전트 세션에서 한도가 빨리 닳을 때, "캐시 유지" 제품 주장(98~99%)을 검증하려 할 때

## 원본 질문 & 캡처

- **원문**: @roach_log · 2026-07-30 06:17 UTC(KST 07-30 15:17, Threads 표기 `07/29/26`) · https://www.threads.com/@roach_log/post/DbaBsIvoIUS
- **참여(관찰 시점)**: 미확인
- **본문 요지**

> "기본적으로 모델마다 5m/1h 에 대한 캐시를 제공해주고, 이 캐시를 히트 했을때 가격을 절감해주고, 더 빠른 속도로 응답을 할 수 있게 되는데요. … 작업이 길어지다보면 이 5m 캐시가 깨지는 경우가 도로 있는데요. OmO Native 에서는 이를 관찰 하고 있다가 **캐시가 깨지지 않도록 자동으로 한번 요청을 보내서 캐시를 따뜻한 상태로 유지**해줍니다. 그래서 대부분의 상황에서 **98~99%** 를 유지하고 있어요."

- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 1회차 6번(`downloads/threads_20261205_1.md`).

## 기술 핵심 요약

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 5분/1시간 캐시가 있다 | Anthropic: 기본 **5분** TTL, **1시간** 옵션(쓰기 2×). OpenAI: GPT-5.6+ 기본 **30분**, Responses API 12시간(쓰기 2.5×) | [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [OpenAI](https://platform.openai.com/docs/guides/prompt-caching) |
| 캐시를 "사용"하면 연장된다 | Anthropic: "The cache is refreshed for **no additional cost** each time the cached content is used." OpenAI: "A 30-minute read refreshes coverage to at least 30 minutes after that read." | 위 두 문서 |
| TTL은 응답 시간도 먹는다 | Anthropic: TTL은 **요청 시작 시각**부터 — 4분짜리 응답이면 다음 요청은 약 1분 안에 와야 한다 | Anthropic 문서 |
| 미리 데울 수 있다 | OpenAI GPT-5.6+: `prompt_cache_options.prewarm: true` — **출력 생성 없이** 캐시만 준비 | OpenAI 문서 |
| "98~99% 유지" | ❌ **검증 불가**. `OmO Native`라는 제품·측정 방식이 공개 자료에서 확인되지 않음 | — |
| 무료인가 | 갱신 자체는 무과금이지만, 워밍 요청은 **캐시 읽기(0.1×) + 소량 출력**으로 과금된다. prewarm 호출의 과금 방식은 문서에 명시 확인 못함(캐시 쓰기와 동일 취급 가능성) | ⚠️ |

### 손익 계산 — 워밍이 이득인 구간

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

1. `OmO Native`의 동작·측정 조건은 확인 불가. TTL·갱신 메커니즘만 공식 문서로 확인.
2. prewarm 호출의 과금 방식(캐시 쓰기 동일 여부)은 미확인.
3. 긴 응답(4분+)이 잦으면 5분 TTL은 응답 시간에 잠식된다 → **1시간 TTL(쓰기 2×)** 이 오히려 쌀 수 있다.

## 에이전트 적용 방안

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

**shorts-pipeline** — 대본 생성이 장면 단위로 여러 번 호출되면 세션 동안 TTL이 유지되는지가 절감을 좌우한다. 4분 넘는 긴 생성이 섞이면 1시간 TTL로 올리는 판단을 손익 계산으로 한다.

**하지 말 것** — 무활동에도 도는 워밍 루프를 그냥 켜 두기. 이 도구는 **조용히 과금되는** 종류다. 기본값은 `--dry-run`, 예산 상한은 필수 인자.

## 참고 링크

- 원문 — https://www.threads.com/@roach_log/post/DbaBsIvoIUS
- Anthropic Prompt caching — https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- OpenAI Prompt caching — https://platform.openai.com/docs/guides/prompt-caching
- 이 아카이브의 연결 문서 — [prompt-prefix-cache-contract](2026-12-05-prompt-prefix-cache-contract.md) · [model-routing-cache-boundary](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [프롬프트 캐시는 "접두사 계약" — 도구 순서를 고정하고 변경은 뒤에 붙인다](2026-12-05-prompt-prefix-cache-contract.md) — 워밍은 접두사가 완전히 같을 때만 의미가 있다 — 조립 규율이 전제 조건
- 🛡️ 안전장치 (0.6): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) — 모델을 바꾸면 캐시 키가 달라져 워밍이 낭비된다
- 🤝 함께 쓰기 (0.6): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 워밍은 돈을 쓰는 도구다 — 예산 상한과 킬 스위치가 함께 있어야 한다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [프롬프트 캐시는 "접두사 계약" — 도구 순서를 고정하고 변경은 뒤에 붙인다](2026-12-05-prompt-prefix-cache-contract.md) — TTL 워밍은 접두사가 완전히 같을 때만 이득 — 이 문서의 규율이 그 전제다
- 🤝 이 문서와 함께 쓰기 (0.6): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 워밍은 돈을 쓰는 도구다 — 지출 상한이 함께 있어야 조용한 과금을 막는다

<!-- GRAPH_LINKS_END -->
