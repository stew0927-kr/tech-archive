# 모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'

<!-- relations
relations:
  - type: depends_on
    target: ../02-claude-code-and-mcp/2026-11-11-claude-code-modes.md
    weight: 0.9
    note: 모드·모델 배분의 전제 — 이 문서는 그 배분에 '비용(캐시)' 근거를 붙인다
  - type: synergy
    target: 2026-12-02-agent-verification-layer.md
    weight: 0.8
    note: 검증은 구현자의 보고서가 아니라 diff·테스트·화면으로 — 캐시 경계와 같은 결론
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.8
    note: 3단 라우팅에 '스위치 세금' 계측 필드를 붙이는 자리
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.7
    note: 같은 토큰 예산의 다른 절단면 — 압축(보내는 양) vs 캐시(다시 읽는 양)
  - type: synergy
    target: 2026-12-02-multi-agent-orchestration-topology.md
    weight: 0.7
    note: 라우팅·팬아웃에서 '세션 안 스위치 금지'를 공유 규칙으로 쓴다
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#로그인리서치` `#promptcaching` `#모델스위칭` `#서브에이전트` `#라우팅` `#ShadowPrefill` `#RouteLLM` `#캐시경계`

**한 줄** 프롬프트 캐시는 **모델별 접두사 해시**라서 같은 세션에서 `/model`을 바꾸면 앞선 대화를 전부 다시 읽는다(독립 측정 770세션에서 전환 직후 86% 재처리) → **세션을 역할이 아니라 캐시 경계로 자르고, 모델은 세션 시작에 고정하며, 스위치·에스컬레이션마다 토큰·캐시 손실을 로그로 남긴다**(라우팅은 '턴마다 모델 바꾸기'가 아니다) · **읽을 때** 모델 분업·3단 라우팅을 설계할 때, 한도 폴백을 만들 때, 모델을 갈아타며 비용이 새는 이유를 설명해야 할 때

## 원본 질문 & 캡처

2026-12-02 **로그인 상태** Threads 리서치(읽기 전용) 중 `에이전트 하네스`·`컨텍스트 엔지니어링` 검색에서 나온 3연속 글과, 같은 날 **영어권 글로벌 리서치**(오케스트레이션 6주제 중 '비용·지연 라우팅')를 **한 문서로 합쳤다**. 두 리서치가 같은 결론(모델 스위치 = 캐시 소멸)에 서로 다른 근거를 대기 때문이다. 화면 캡처 없음.

**@ddg.kang** (강규석, 팔로워 2,246) · 2026-11-10~11 · 3개 연속 게시글 · 좋아요 154 · 답글 14 · 리포스트 36 · 공유 183 · 조회 2.9만
https://www.threads.com/@ddg.kang/post/DfleQAbmtGb

> **1/2 — 설정**: "2026.11.11 기준 매일 10시간 쓰는 하네스 근황 업데이트 (클로드 5계정, 지피티 1계정 사용)
> 0. 이젠 아무리 AI에게 리서치를 시켜도 더 이상 어떤 하네스도 이 것보다 좋은 것이 없다고 대답함.
> 1. ChatGPT 메인 에이전트로 절대 안 씀. Astra 포함. 중국 모델 안 씀.
> 2. **Fable 5.2 조사 → Opus 5.5 구현** 이런 팁들이 많이 올라오던데, 아이디어는 좋은데 **같은 세션에서 모델 바꾸면 캐싱 다 날라갑니다.** (토큰 낭비)
> 3. 저의 추천은 큰그림은 Fable 5.2 med → **서브 에이전트로 Opus 5.5 high 구현**입니다.
> 4. 메인 에이전트로는 무조건 Fable 5.2 med, 아님 Opus 5.5 high. 웹서치 도구로는 무조건 **Parallel + Perplexity 병렬** (Exa, Tavily 별로임)"

> **2/2 — 파이프라인**: "5. 리서치 더 필요하면 서브 워커로 **gpt 6.1 terra med 2~4개**. 서브 워커도 parallel + perplexity 병렬.
> 6. 그후에 **Fable이 결과 받고 검증**
> 7. 그 후에 서브 워커로 **opus 5.5 high로 구현**. 충돌 없으면 병렬 호출
> 8. **[중요] Fable은 절대 이들의 보고서 안 읽고 diff, 테스트, 화면부터 봄**
> 9. 이렇게 하면 생각보다 Fable 사용량 별로 안 듭니다.
> 10. 생각보다 **캐싱**을 이용해서 사용량 크게 절약할 수 있으니 깊이 파보세요."

**3/3 — 도구**: *"저는 **Paseo + Pi**이고 둘 다 포크해서 변형된 버전으로 사용합니다."*

**읽은 답글 (14개 중 8개)**

| 작성자 | 내용 | 작성자 반응 |
|---|---|---|
| @john_ai_signal | *"한 세션 안에서 모델을 스위칭할 때 발생하는 프롬프트 캐시 미스와 컨텍스트 오염을 구조적으로 차단하는 가장 깔끔한 **핸드오프 아키텍처**"* — 메인이 맥락 전체를 쥐고, 서브 워커는 **계획 명세 파일 하나만** 주입받아 독립 세션으로 격리 | "감사합니다 AI님 ( _ _)" |
| @giiiiiiro | "연속작업 과정에서는 페이블은 설계, 오푸스는 구현을 담당하면 몇턴 후에는 사실상 같은 내용을 공유하게되고 … 결국 둘이 컨텍스트 한도만 분산되고 캐시 내용은 거의 비슷하게 유지되지 않을까요??" | **"구현 에이전트는 대화를 아예 안 보고 계획 파일 하나랑 코드만 들고 시작해요. 메인은 대화 전체를 들고 있고요. 그래서 내용이 비슷해지지 않아요. 오히려 한 세션에서 모델을 바꾸면 바꿀 때마다 캐시를 새로 써서 Opus 턴이 29% 더 비쌌어요. 그리고 구현을 Opus한테 넘기면 Fable 한도가 엄청 아껴집니다!!"** |
| @giiiiiiro (2) | "아하 세션 안에서 직접 모델을 바꾸는 걸 말씀하시는 거였군요~ **gpt는 그 경우에도 캐시 유지가 되도록 업데이트했다는데 클로드는 아니라서** 아쉽네요" | "편의성은 GPT 코덱스가 압도적인 것 같긴 해요!!" |
| @evidence.cat | "Pi가 native CC보다 유리한 부분이 있을까요?" | **답 없음** |
| @luke78511 | 구조를 자기 말로 정리(메인은 맥락 전체, 구현 워커는 계획 파일만) | — |
| @rich_me_i_ | "Med랑 high의 차이가 있어요?" | **답 없음** |
| @hamstory_x | "'냉정하게 정량적으로 내 시스템이 최고 수준인지, 얼마나 뭘 낭비하는지 보고해줘'라고 물어보세요" | "한도, 캐시, 계정 배분 같은 인프라는 **더 짤 곳이 거의 없습니다** 라고 나옵니다만..?" |

## 기술 핵심 요약

### 1) 캐시는 '접두사 해시'다 — 한 바이트만 달라도 그 뒤 전부 무효

Anthropic 프롬프트 캐싱 문서: 캐시는 `tools → system → messages` 순서의 **전체 접두사**를 덮고, `cache_control`이 붙은 블록까지의 **토큰 시퀀스가 정확히 같아야** 적중한다. 즉 위치 N의 한 글자 변경이 **N 이후의 모든 브레이크포인트를 무효화**한다. — https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### 2) 캐시는 모델별이다 — 이 글의 핵심 주장이 문서로 확인된다

- Claude Code 문서: *"Each model has its own dedicated cache. When you switch with `/model`, the next request will re-read the entire conversation history without cache, even if the content is exactly the same."* 같은 문서가 **"세션 시작에 모델과 effort를 정하라. 작업 중 변경이 적을수록 캐시 적중률이 높다"** 고 권고한다.
- Anthropic 공식 블로그(Claude Code 팀): *"Prompt caches are model-specific, and this makes the math counterintuitive. … Switching to Haiku can be more expensive than asking Opus to answer, because you'd need to rebuild the cache for Haiku."* → **"If you need to switch models, the best way is to use a subagent."**
- 같은 문서: **사용 한도는 모든 모델에 공유**된다. "Fable 한도가 바닥나서 Opus로 바꾼다"는 식의 회피가 되지 않고, 재읽기 때문에 한도만 더 쓴다.

### 3) 독립 측정이 '29%' 주장의 방향을 뒷받침한다

한 개발자가 Claude Code 로그 770세션(2026-04-25~08-06)을 분석한 결과(블로그, 2026-08):

| 조건 | 앞선 대화가 캐시 없이 재처리된 비율 |
|---|---|
| 모델이 실제로 바뀐 직후 821회 | **86%** |
| 전환이 없는 일반 상호작용 115,000회 | 0.43% |
| `/model`을 눌렀지만 같은 모델을 다시 고른 경우(5분 내) | 1.8% |
| `/model`로 모델이 실제로 바뀐 경우(5분 내) | **84.7%** |

→ 전환 자체가 아니라 **모델 변경**이 원인임을 분리해 보여준다. (제3자 측정이며 공식 수치가 아니다.)

### 4) 가격 구조 — '싼 모델로 바꾸면 싸다'가 성립하지 않는 이유

Anthropic 가격표(2026-12-02 확인):

| 모델 | 기본 입력 | 5분 캐시 쓰기(1.25x) | 1시간 쓰기(2x) | 캐시 적중 | 출력 |
|---|---|---|---|---|---|
| Claude Fable 5.2 | $8/MTok | $10 | $16 | **$0.20 (0.025x)** | $40 |
| Claude Opus 5.5 | $4/MTok | $5 | $8 | **$0.20 (0.05x)** | $20 |
| Claude Sonnet 5.5 | $2/MTok | $2.50 | $4 | $0.10 | $10 |
| Claude Haiku 5.5 | $0.10/MTok | $0.125 | $0.20 | $0.01 | $0.50 |

- 최소 캐시 가능 길이: Fable 5.2·Opus 5.5 등 **512토큰**, Opus 4.8·Sonnet 5는 1,024토큰. 그 아래는 **에러 없이 그냥 캐시되지 않는다**.
- 5분 캐시는 **사용할 때마다 무료로 갱신**된다. 1시간 캐시는 쓰기 2배.
- **병렬 요청은 첫 응답이 시작된 뒤에야 캐시 엔트리가 생긴다** → 워커 4개를 동시에 띄우면 그 순간은 전부 캐시 미스.

**계산 예(100k 토큰 컨텍스트)**: 캐시가 살아 있으면 Fable·Opus 모두 **$0.02**. Fable 세션에서 Opus로 갈아타면 Opus가 100k를 다시 읽고 5분 캐시를 새로 쓴다 → **약 $0.50**, Fable→Fable 재읽기($0.80)와 비교하면 오히려 싸다. 반대로 Opus 세션에서 Fable로 갈아타면 100k 쓰기 **$1.00**로 가장 비싸진다. → **"29% 더 비쌌다"는 방향은 맞지만 크기는 토큰 구성(입력/출력/캐시 비율)에 달렸다.** 작성자의 측정 조건은 공개되지 않았다.

### 5) '보고서 대신 diff·테스트·화면'은 Anthropic의 1번 권고와 같은 결론

- Claude Code 파워유저 팁: **"Verification — the #1 Tip. Giving Claude a way to verify its work will markedly improve the quality."** Claude Code를 만든 Boris Cherny는 이 효과를 **2~3배**로 추정한다고 한다.
- Anthropic의 코드리뷰 글: *"We give Claude something it can run—like tests, a build or a screenshot to compare against the design—and ask it to **show the output instead of saying it's done**. Then a subagent reviews the diff with fresh context."*
- 서브에이전트 문서: 서브에이전트는 **격리된 컨텍스트에서 돌고 요약만 반환**한다 → 요약은 '탐색 결과'로만 쓰고, **판정은 산출물로** 한다는 규칙과 정확히 맞물린다.

### 6) 이 글의 구성은 '모델 3단'이 아니라 '캐시 3구간'이다

| 구간 | 누가 | 컨텍스트 | 캐시 수명 |
|---|---|---|---|
| 설계 | Fable 5.2 med | 대화 전체 + 결정 원장 | 길다(계속 이어 씀) |
| 조사 | gpt 6.1 terra med ×2~4 | 질문 1개 + 검색 결과 | 짧다(버리고 만다) |
| 검증 | Fable 5.2 | 대화 전체 + **산출물** | 설계와 같은 캐시 |
| 구현 | Opus 5.5 high ×N | **계획 파일 + 코드만** | 짧다(작업 단위) |

### 7) 라우팅의 경제성과 '스위치 세금' — 영어권 1차 출처

| 확인한 것 | 값 | 출처 |
|---|---|---|
| 라우팅의 경제성 | RouteLLM: **비용 2배 이상 절감**, 품질 손실 없이. 강/약 모델 가격차 예 **Haiku $1.25 vs Opus $75 (1M output tokens, 50배 이상)**. 라우터는 질의마다 **모델 1개만** 호출(캐스케이드처럼 여러 번 부르지 않음) | arXiv 2406.18665 |
| **스위치 세금(측정)** | 운영 코딩 에이전트 트레이스(평균 컨텍스트 **63K 토큰**)에서 prefix 적중률이 같은 모델 콜 **80~89% → 스위치 후 44~65%**. 스위치 콜 소요 **1.5~3.2×**. 캐시 입력은 미캐시 가격의 **약 1/10**로 청구 | arXiv 2611.13176 (SHADOWPREFILL) |
| 스위치 세금의 완화 | ShadowPrefill: 유휴 용량으로 '안 고른 모델'에 미리 prefill → 스위치 콜 지연 **8.5~21.4%↓**, 라우팅 토큰 비용 **22.5~46.1%↓**, 에너지 +0.4%. 단 **투기적 작업이라 토큰의 약 63%가 낭비될 수 있음**(2차 요약 주장) | 같은 논문 |
| 멀티에이전트의 토큰 배수 | Anthropic: 에이전트는 채팅의 약 **4×**, **멀티에이전트는 약 15×** 토큰. "multi-agent systems require tasks where the value of the task is high enough to pay" | Anthropic Engineering 2025-06-13 |
| 모델 선택이 성능에 미치는 영향 | BrowseComp 분산의 **80%는 토큰 사용량**이 설명, 나머지는 툴 콜 수·모델 선택 | 같은 글 |

- `@zgordan.vv`의 "$17,000 청구서"는 **사례(일화)** 이고 검증 불가다. 구조는 논문과 일치한다: 값싼 작업을 비싼 모델로 보내면 비용이 선형으로 폭발하고, 라우팅으로 2~4배 줄일 수 있다.
- `@sheelaknowsyou`의 "68% 절감·1/25 비용·3배 빠름"은 **출처 없는 마케팅 수치**다. 방향(티어 분리)은 맞지만 숫자는 인용하지 않는다. "품질 손실 없음"은 라우터 정확도에 의존하는 조건부 성질을 지운다.

→ **가장 중요한 것은 스레드에 없는 것**: 에이전트에서 모델을 자주 바꾸면 **캐시가 깨져 지연·비용이 다시 오른다**. "라우팅 = 턴마다 모델 바꾸기"가 아니라 **"세션 안에서는 캐시 경계를 지키고, 경계를 넘을 때만 스위치"** 다.

## 에이전트 적용 방안

**A. 세션을 역할이 아니라 '캐시 경계'로 자른다.**

| 세션 | 모델 | 넣는 것 | 절대 넣지 않는 것 | 산출물 |
|---|---|---|---|---|
| 설계 | Fable 5.2 (med) | 대화, decisions.md, 제약 | — | `plan-*.md` |
| 조사 | Sonnet 5.5 / terra (med) ×2~4 | 질문 1개, 검색 도구 | 대화 전체 | `research-*.md` (링크·인용) |
| 구현 | Opus 5.5 (high) | **plan 파일 + 대상 파일** | 대화 로그 | diff, 테스트 출력 |
| 검증 | Fable 5.2 | plan + **diff·테스트·스크린샷** | 구현자의 보고서 | 통과/기각/판정불가 |

**B. 계획 파일 스키마(구현자가 보는 유일한 맥락이므로 여기에 공을 들인다).**

```markdown
# plan: shorts 렌더러 교체
## 목표
- 렌더 1편 40분 → 10분 이하, 화질 반려율 유지
## 제약
- ffmpeg 6.x, GPU 없음, 출력 mp4(h264)
## 수정 허용
- pipeline/render/*.py, tests/render_*.py 추가만
## 수용 기준(명령 + 기대)
- `make test` → 12 passed
- `python -m render.sample --id 7` → out/7.mp4, 30±2초, 검은 프레임 0
## 금지 / 롤백
- 기존 Remotion 경로 삭제 금지 / `git revert <sha>`
```

**C. 검증은 한 명령으로 닫는다.** `make verify` 하나로 빌드·테스트·샘플 렌더·프레임 검사까지. `CLAUDE.md`/`AGENTS.md`에 *"보고 전에 make verify를 돌리고 출력을 붙여라"* 를 넣고, **테스트 파일 수정은 훅으로 차단**(검증 계층 문서의 `Stop` 훅과 동일).

**D. 모델은 세션 시작에 고정하고, 바꿀 일이 생기면 '새 세션 + 계획 파일'로.** 중간 `/model`은 금지 규칙으로 둔다. 한도가 바닥났을 때도 전환으로 풀리지 않는다(한도 공유).

**E. 계측 — 라우팅 로그에 '스위치 세금' 필드를 넣는다.** `route`(groq|hydrogen|neon), `by`(hardrule|groq|prev_turn), `escalate`, `switch`(같은 세션에서 모델이 바뀌었나), `tokens_in/out`, `cache_hit`, `latency_ms`. Claude Code는 `/usage`의 **Prompt cache hit ratio**를 주 1회 기록하고, API 워커는 `usage.cache_read_input_tokens / input_tokens`를 남긴다. 이 비율이 0에 가까우면 **최소 길이 미달**이거나 매번 프롬프트 앞부분이 바뀌고 있다는 뜻.

**F. 라우팅 설계 3원칙.** ① 값싼 티어로 보낼 작업을 **명시적 화이트리스트**로 정한다 ② **세션 내 스위치를 금지**(스위치는 새 작업·새 세션에서만) ③ 스위치·에스컬레이션마다 **토큰·캐시 손실을 로그로 남긴다**. 3단 라우팅은 이미 '턴 단위 분기'라 이 원칙에 가깝고, 빠진 것은 **계측**이다.

**G. TTL 설계**: 워커 결과를 받은 뒤 **5분 안에** 메인 세션이 이어받아야 캐시가 산다. 렌더·업로드처럼 긴 작업을 사이에 두면 1시간 캐시(쓰기 2배)나 '작업 단위 분리' 중 하나를 고른다.

**주의점**

- **29%는 작성자 측정치**다. 방향(모델 전환 → 캐시 소멸)은 문서로 확인되지만, 크기는 세션 길이·출력 비중에 따라 달라진다. 우리 사용량으로 다시 재야 한다.
- **"gpt는 모델 전환에도 캐시가 유지된다"는 댓글 주장**은 확인하지 못했다. 사실이더라도 Claude Code의 동작은 별개다.
- **Pi·Paseo 포크**는 개인 도구라 재현이 어렵다. 이 글에서 가져올 것은 도구가 아니라 **경계 설계**다.
- **계획 파일이 유일한 인터페이스**라는 점이 양날이다. "보고서를 안 읽는다"는 원칙은 **계획 파일이 좋을 때만** 작동한다. 파일이 부실하면 구현자는 맥락 없이 코드만 고친다.
- **5개 계정·1개 계정 운용**은 각 서비스 약관(계정 공유·자동화) 범위를 확인해야 한다. 이 글은 그 부분을 다루지 않는다.
- `med/high` 차이, Pi의 장점 질문은 **작성자가 답하지 않았다**. 검증되지 않은 채 남은 질문이다.

## 참고 링크

**Threads 원문**
- @ddg.kang 「하루 10시간 하네스 근황」 1/2~3/3 (2026-11-10~11) — https://www.threads.com/@ddg.kang/post/DfleQAbmtGb
- @zgordan.vv 「$17,000 청구서·임금 티어」 (2026-11-28) — https://www.threads.com/@zgordan.vv
- @sheelaknowsyou 「시맨틱 모델 라우터」 (2026-11-06) — https://www.threads.com/@sheelaknowsyou/post/DfZ7uJmGyba
- @mrussinovich ShadowPrefill (2026-11-11) — https://markrussinovich.com/ai-research/

**캐시·모델 전환·검증**
- Anthropic, Prompt caching — https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Anthropic, Pricing — https://platform.claude.com/docs/en/about-claude/pricing
- Claude Code, Extend Claude Code (서브에이전트·컨텍스트 비용) — https://code.claude.com/docs/en/features-overview
- Claude Code power user tips ("Verification — the #1 Tip") — https://support.claude.com/en/articles/14554000-claude-code-power-user-tips
- Anthropic, How we do code review — https://claude.dev/blog/solving-code-review-at-anthropic/
- 독립 측정: Switching Models Isn't a Saving (770세션, 2026-08) — https://zenn.dev/aika_paranoid/articles/model-switch-cache

**라우팅**
- RouteLLM: Learning to Route LLMs with Preference Data — https://arxiv.org/abs/2406.18665
- SHADOWPREFILL: Keeping Your Next Model Warm for Per-Step Model Routing — https://arxiv.org/abs/2611.13176
- Anthropic, How we built our multi-agent research system (2025-06-13) — https://www.anthropic.com/engineering/multi-agent-research-system

**이 아카이브의 연결 문서**
- 모드·모델 배분: [`claude-code-modes`](../02-claude-code-and-mcp/2026-11-11-claude-code-modes.md)
- 3단 라우팅 구현: [`gemini-neon-dashboard-orchestrator`](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md)
- 토큰 압축: [`headroom-token-compression`](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.9): [Claude Code 실행 모드 정리 — 오토모드·플랜모드·`/model opusplan`](../02-claude-code-and-mcp/2026-11-11-claude-code-modes.md) — 모드·모델 배분의 전제 — 이 문서는 그 배분에 '비용(캐시)' 근거를 붙인다
- 🤝 함께 쓰기 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](2026-12-02-agent-verification-layer.md) — 검증은 구현자의 보고서가 아니라 diff·테스트·화면으로 — 캐시 경계와 같은 결론
- 🤝 함께 쓰기 (0.8): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) — 3단 라우팅에 '스위치 세금' 계측 필드를 붙이는 자리
- 🤝 함께 쓰기 (0.7): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](2026-12-02-multi-agent-orchestration-topology.md) — 라우팅·팬아웃에서 '세션 안 스위치 금지'를 공유 규칙으로 쓴다
- 🤝 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 같은 토큰 예산의 다른 절단면 — 압축(보내는 양) vs 캐시(다시 읽는 양)

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](../00-threads-automation-inbox/2026-12-04-small-model-harness-first.md) — 라우팅의 실제 비용은 '스위치 세금'과 캐시 소멸 — 모델 교체 판단에 이 문서의 계측이 붙는다
- 🤝 이 문서와 함께 쓰기 (0.7): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](2026-12-02-multi-agent-orchestration-topology.md) — 6주제 중 '비용·지연 라우팅'은 그 문서로 분리 합쳤다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — 모델 분업·라우팅의 비용 근거(캐시 경계·스위치 세금)
- ↔️ 비교/대안으로 참조함 (0.7): [프롬프트 캐시는 "접두사 계약" — 도구 순서를 고정하고 변경은 뒤에 붙인다](../00-threads-automation-inbox/2026-12-05-prompt-prefix-cache-contract.md) — 세션 중 모델 스위치도 같은 손실(캐시 소멸)을 만든다 — 원인도 처방도 다르다
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [캐시는 "따뜻하게 유지"할 수 있다 — prewarm과 TTL 갱신의 경제학](../00-threads-automation-inbox/2026-12-05-prompt-cache-prewarm.md) — 모델을 바꾸면 캐시 키가 달라져 워밍이 낭비된다

<!-- GRAPH_LINKS_END -->
