# 리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다

<!-- relations
relations:
  - type: synergy
    target: ../06-tools-and-ui/2026-11-29-code-structure-for-review.md
    weight: 0.8
    note: '나중에 구조를 뜯어볼' 코드 원칙과 리뷰 용량은 같은 목표의 앞뒤
  - type: guards
    target: 2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.7
    note: 산출량을 리뷰 용량 안으로 제한하지 않으면 병목이 검수자 책상으로 온다
  - type: synergy
    target: 2026-12-02-agentproof-task-contract.md
    weight: 0.7
    note: 계약·증거 파일과 승인 스탬프를 같은 자리에 둔다
  - type: synergy
    target: 2026-12-02-serverbench-agent-eval.md
    weight: 0.7
    note: '무엇을 한 단위로 채점하나'를 사람 리뷰 단위와 맞춘다
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#코드리뷰` `#리뷰용량` `#Cisco` `#SmartBear` `#승인스탬프` `#에이전트커밋`

**한 줄** Meta 엔지니어가 에이전트 커밋을 **전 줄(line-by-line) 리뷰**하고 통과 전 게시를 금지하자 품질이 올랐다는 사례는, Cisco/SmartBear 2,500건 연구의 **리뷰 용량**(200~400줄·시간당 400~500줄·60분)과 함께 읽어야 의미가 있다 → **에이전트 산출량을 리뷰 용량 안으로 제한**(PR ≤400줄)하고, **승인 스탬프를 검토 증거로** 남긴다 · **읽을 때** 에이전트 커밋·PR을 어떻게 검수할지 정할 때, "다 봤다"는 말이 실제로는 못 본 상태일 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 실전 사례 4건의 네 번째. 화면 캡처 없음.

**@amyleecodes** (Amy Lee, Meta Reality Labs에서 디자인 시스템·UI 프레임워크 리드, 팔로워 약 5,600, 인증 계정) · 2026-11-30(조회 시 "2일 전") · 좋아요 107 · 답글 55
https://www.threads.com/@amyleecodes/post/DgVvqmYAet1

> **1)** "I've started doing complete line-by-line code reviews of my agents' commits while they're doing other things. It's now a mandatory step before publishing for review. / Leaving comments on lines, requesting changes, verifying architecture closely, etc. like I would with any other engineer. / The result is higher overall code quality than my past approach of evaluating the shape of the code but not the line-level implementation. It's a better use of my time, as well. Agents auto-fix and resubmit."

> **2)** "Once I've signed off on them: They receive a tag, are auto-published for review, and get this wonderful stamp of approval added so I can quickly see what I've already looked at and others can see that I scrutinized this commit more closely."

> **3)** "The downside is that at Meta all of our agents show up as their owner and comments are public, so it looks like I'm just talking to myself on commits. Small price to pay, I guess."

**답글에서 나온 핵심(55개 중)**

- **@ildannymoore**: "Isn't that a ton of code? How much of your time does that take?"
- **@amyleecodes** (작성자): "Yes, it's quite a bit of code. This also emphasizes the need to ensure agents are outputting **efficient, minimal code changes** to accomplish the goal. / I've found that no matter how many agents I'm running, I'm often waiting on them…or typing something akin to 'fix X' to them and then waiting for the result. / **An investment in the agents' ability to self-verify has given me more time waiting, which I now use to more closely review the code coming out of the agents.**"
- **@matt.hesketh**: "I'm so refreshed to see this, have been basically laughed at for doing this! Agents-only, imho, is an approach if you don't 100% care about the future of your codebase or your ability to build a mental model of it."

## 기술 핵심 요약

### 1) 실천 내용을 분해하면

| 요소 | 내용 | 왜 효과가 있나 |
|---|---|---|
| **타이밍** | 에이전트가 **다음 작업을 하는 동안** 리뷰 | 리뷰가 직렬 대기가 아니라 **겹치는 작업**이 된다. "에이전트를 기다리는 시간"을 리뷰로 전환 |
| **단위** | 커밋 단위 **전 줄** 읽기 | "코드의 모양(shape)"만 보던 방식은 아키텍처는 보되 **줄 단위 결함**을 놓친다 |
| **수단** | 줄 코멘트·수정 요청·아키텍처 확인 — **사람 엔지니어에게 하듯** | 에이전트가 코멘트를 읽고 **자동 수정 후 재제출**하는 루프가 이미 있다 |
| **게이트** | 리뷰 통과 전 **게시 금지(필수 단계)** | "리뷰는 하면 좋은 것"이 아니라 **상태 전이 조건** |
| **흔적** | 통과 시 태그 + 자동 게시 + **승인 스탬프** | 본인이 이미 본 커밋을 즉시 식별, 다른 사람에게도 "정밀 검토됨"이 보인다 |
| **부작용** | Meta에선 에이전트가 **소유자 계정으로** 표시되고 코멘트가 공개 → 혼잣말처럼 보임 | 도구가 에이전트 정체성을 구분해주지 못하는 조직의 현실 |

### 2) 리뷰 "용량"에 대한 기존 연구 — 왜 전 줄 리뷰가 가능한가/어디서 무너지나

Cisco + SmartBear의 대규모 사례 연구(**2,500 리뷰 · 320만 줄 · 개발자 50명 · 10개월**, 2006):

| 항목 | 결론 |
|---|---|
| 한 번에 리뷰할 양 | **200줄 이하 권장, 400줄 절대 상한.** 200줄을 넘으면 결함 밀도가 급락, 250줄 초과 리뷰는 1,000줄당 37개를 넘긴 적이 없음 |
| 리뷰 속도 | **시간당 400~500줄이 상한.** 시간당 450줄보다 빠르면 87%에서 평균 이하. 1,000줄/시간 이상은 "읽지 않은 것" |
| 세션 길이 | **60분 이내, 최대 90분.** 그 후 결함 발견률 급락("reviewers wear out") |
| 기대 효과 | 200~400줄을 60~90분에 리뷰하면 **결함의 70~90%** 발견 |
| 평균 | 리뷰 1,000줄당 **32개 결함**, 리뷰의 61%는 결함 0건, 시간당 약 13개 발견 |
| 작성자 준비 | **주석·설명을 붙인 리뷰**가 결함이 훨씬 적다(작성자가 자기검토를 하게 되므로) |

이 수치로 계산하면: 에이전트가 하루 **1,000줄**을 내면 전 줄 리뷰에 **2~3시간**(300~400줄/시간 기준)이 든다. 하루 **3,000줄**이면 리뷰가 **하루 일과 전체**가 된다. 즉 "전 줄 리뷰"는 **에이전트 산출량을 리뷰 용량 안으로 제한**할 때만 지속 가능하다 — 작성자가 "efficient, minimal code changes"를 강조한 이유가 여기에 있다.

### 3) 이 사례의 위치 — "리뷰 루프가 제품"이라는 흐름

- **@vsypac_** (2026-11-20): "90% of devs use AI coding agents weekly… But only 6.6% trust AI for important decisions. So the job isn't writing code anymore — it's verifying it. **The review loop is the product.**" *(인용된 통계의 출처는 게시글에 없음 — 미확인)*
- **@__ericelliott** (2026-11-04): "An expert-designed code review process delivers higher quality, more thorough code reviews from AI than I ever saw from humans: yet it's the part that **requires the most expertise to design, maintain, and improve**."
- **@leocardz** (2026-11-15): "I keep seeing people hand Claude a whole milestone before bed and wake up to it finished. My guess is very few of them read every line it wrote overnight."

## 에이전트 적용 방안

- **PR 크기 상한을 규칙으로**: `≤400줄(권장 200)` — 넘으면 에이전트가 **쪼개서** 올린다. 이건 리뷰어 배려가 아니라 **결함 발견률** 문제다(Cisco 데이터).
- **리뷰 세션 타이머 60분**: 60분이 지나면 새 PR을 열지 말고 멈춘다. "오늘 3시간 리뷰"는 품질이 아니라 피로다.
- **"리뷰 통과 전 게시 금지"를 상태 전이로**: control-room 작업 카드에서 `reviewed_by_human` 플래그가 없으면 `publish` 단계로 못 가게. agentproof의 Tier 2 승인과 같은 자리에 놓는다.
- **승인 스탬프 = 검토 증거**: 커밋/PR에 `reviewed: <날짜> <범위>` 태그. 나중에 "이건 내가 봤나?"를 기억에 의존하지 않게 한다(기억 선별 문서의 "기억은 다시 읽을 수 없는 것만" 원칙과도 통한다).
- **에이전트 self-verify를 먼저 올려라**: 작성자의 표현대로, self-verify에 투자하면 **대기 시간이 생기고** 그 시간을 리뷰에 쓴다. 순서가 반대(리뷰부터 늘리기)면 사람이 병목이 된다 — `automation-bottleneck-review-queue`의 TOC 결론(병목이 검수자 책상으로 이동)과 정확히 같은 현상이다.
- **에이전트 정체성 분리**: "에이전트 커밋이 소유자로 표시돼 혼잣말처럼 보인다"는 문제는 우리 쪽에선 **커밋 author·PR 라벨에 에이전트를 명시**하는 것으로 해결된다. 나중에 감사(audit)할 때 "누가 만들고 누가 승인했나"가 남는다.
- **shorts-pipeline**: 렌더 스크립트·업로드 스크립트 변경은 줄 단위 리뷰 대상. 반대로 대본 문구·썸네일 문안은 결함률보다 취향 문제라 **샘플 리뷰**로 충분하다 — 모든 변경에 같은 강도를 쓰면 용량이 먼저 바닥난다.

**주의점**

- 이 글은 **한 엔지니어의 자기 보고**다. 결함률·시간 절감 수치는 없다.
- Meta 내부 도구(Phabricator, 에이전트가 소유자 계정으로 표시) 전제라 그대로 이식되지 않는다.
- "전 줄 리뷰"는 **에이전트 산출량이 리뷰 용량보다 작을 때만** 성립한다.
- 스타일·포맷은 린터에 맡기고, 사람은 **아키텍처·경계·불변식**에 시간을 써야 70~90% 발견률이 의미를 갖는다.

## 참고 링크

**Threads 원문**
- @amyleecodes 에이전트 커밋 전 줄 리뷰 (2026-11-30) — https://www.threads.com/@amyleecodes/post/DgVvqmYAet1

**1차**
- Cisco/SmartBear 사례 연구 — https://static1.smartbear.co/support/media/resources/cc/book/code-review-cisco-case-study.pdf
- 요약 — https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/

**이 아카이브의 연결 문서**
- 코드 구조 원칙: [`code-structure-for-review`](../06-tools-and-ui/2026-11-29-code-structure-for-review.md)
- 병목·검수 대기열: [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md)
- 작업 계약·증거: [`agentproof-task-contract`](2026-12-02-agentproof-task-contract.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): ["나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기](../06-tools-and-ui/2026-11-29-code-structure-for-review.md) — '나중에 구조를 뜯어볼' 코드 원칙과 리뷰 용량은 같은 목표의 앞뒤
- 🛡️ 안전장치 (0.7): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](2026-12-02-automation-bottleneck-review-queue.md) — 산출량을 리뷰 용량 안으로 제한하지 않으면 병목이 검수자 책상으로 온다
- 🤝 함께 쓰기 (0.7): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](2026-12-02-agentproof-task-contract.md) — 계약·증거 파일과 승인 스탬프를 같은 자리에 둔다
- 🤝 함께 쓰기 (0.7): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](2026-12-02-serverbench-agent-eval.md) — '무엇을 한 단위로 채점하나'를 사람 리뷰 단위와 맞춘다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](../00-threads-automation-inbox/2026-12-04-claude-security-ci-gate.md) — 사람이 다 읽지 못하는 PR을 막는 두 번째 그물 — 리뷰 용량 문제의 자동화된 하한선
- 🤝 이 문서와 함께 쓰기 (0.7): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](2026-12-02-agentproof-task-contract.md) — 증거(evidence.md)를 사람이 읽는 단위 — 리뷰 용량과 맞물린다
- 🤝 이 문서와 함께 쓰기 (0.7): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](2026-12-02-serverbench-agent-eval.md) — 채점 기준(acceptance)을 사람이 읽는 단위·리뷰 용량과 맞물린다
- ↔️ 비교/대안으로 참조함 (0.4): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](../00-threads-automation-inbox/2026-12-04-merge-ready-eval-set.md) — 저 문서는 리뷰 용량(사람이 몇 줄까지 읽나), 이 문서는 기계 채점 기준 — 병목의 앞뒤

<!-- GRAPH_LINKS_END -->
