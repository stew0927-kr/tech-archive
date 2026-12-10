# 자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md
    weight: 0.7
    note: 병목 계측(단계별 대기 건수·체류시간)의 실제 저장소가 agent-inbox 폴더 이동 타임스탬프
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: 승인 게이트에 무엇을 남길지의 기준을 '되돌릴 수 있나'로 정량화
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.7
    note: HITL(휴먼인더루프) 패턴이 병목이 되는 조건
  - type: synergy
    target: 2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.8
    note: 실행 계층의 '병목은 옮겨간다' 결론과 같은 사례를 이 문서가 상세히 다룬다
-->

**날짜** 2026-12-02 · **태그** `#업무자동화` `#병목` `#제약이론` `#TOC` `#대기열` `#LittlesLaw` `#검수` `#WIP상한` `#승인게이트` `#control-room` `#Threads`

**한 줄** 초안 생성만 빨라지면 일은 **검수자 책상으로 더 맹렬하게 쌓일 뿐**이다 → 단계별 대기 건수를 재고(중앙값·90분위) 가장 쌓이는 지점만 뚫고, WIP 상한 = 검토 처리량 × 목표 대기시간으로 도착을 줄이며, 병목이 옮겨간 뒤 다시 잰다 · **읽을 때** 자동화를 붙였는데 리드타임이 그대로일 때, 승인 카드가 아침에 20장씩 쌓일 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **실무·업무 자동화** 파트 1번. 화면 캡처 없음. 같은 사례가 아키텍처 리서치(실행 계층)에도 등장해 **이 문서로 합쳤다**(중복 제거).

- `@levelupdigitallab` — "AI 붙였는데 왜 안 빨라지지" (2026-11-20 · 같은 날 3개 연속 글 · 조회 45 · 좋아요 2~4 · 댓글 3~4) — https://www.threads.com/@levelupdigitallab/post/Df9XtJMFW4Q
  - "AI 상담 답변 자동화 붙였는데 고객 응대 대기 시간은 그대로라고 느끼는 대표님들 많지? … **제약이론상 병목 앞 단계만 빠르게 만들면 일은 그 뒤로 더 맹렬하게 쌓일 뿐**이야. 예를 들어 초안 작성을 1초 만에 끝내도, 결국 대표 최종 승인이나 담당자 1명의 검수 단계를 거쳐야 한다면?"
  - "병목이 고스란히 **검수자 책상으로 옮겨간 구조**야. 전체 처리 속도는 결국 그 한 사람의 속도에 묶이게 돼."
  - 제시한 3단계: ① **단계별 대기 건수 전수 측정**(접수/초안 생성/담당자 검수/최종 발송의 대기 티켓 수, 도입 전후) ② **가장 많이 쌓이는 지점 타겟팅**("검수 단계가 막힌다면 툴을 늘릴 게 아니라 **검수 기준을 대폭 간소화하거나 룰베이스로 자동 패스**시켜야 해") ③ **다음 병목 재측정**("한 곳을 뚫으면 반드시 다음 단계로 병목이 이동해. 다시 수치를 재고 차례대로 해소해야 진정한 무인화 엔진이 완성돼.")

**신뢰도 메모(중요)** — 이 계정은 대행사 마케팅 계정이다. 같은 계정의 다른 글에는 숫자 옆에 "(가상 수치임)"이라고 적은 사례가 있고, 글마다 "댓글에 '방어'라고 남겨줘 → 템플릿 보내줌" 식의 유도 CTA가 붙는다. **글의 뼈대(제약이론)는 문헌으로 검증되는 정설이지만, 이 글에 붙는 구체 수치는 가져오면 안 된다.** 아래 수치는 전부 별도 문헌에서 확인한 값이다.

## 기술 핵심 요약

### 1) 제약이론(TOC) 5단계를 AI 배치에 옮기면

| 단계 | 원래 의미 | AI 배치에서의 의미 (Praxes, 2026-11) |
|---|---|---|
| Identify | 산출을 제한하는 한 단계 찾기 | 한 건의 일을 끝까지 따라가 **어디서 가장 오래 기다리는지** 기록 |
| Exploit | 그 단계에서 최대한 뽑기 | 병목인 사람에게서 판단이 필요 없는 일(요약·1차 확인·맥락 모으기)을 떼어냄 |
| Subordinate | 나머지를 병목 속도에 맞춤 | AI가 대기열을 **홍수처럼 채우지 않게** 배치·정렬을 작게 유지 |
| Elevate | 그때서야 용량 추가 | 결정 규칙 자체를 바꿈(되돌릴 수 있는 결정은 위임, 승인자 추가, 검사 자동화) |
| Repeat | 병목은 이동한다 | 승인이 흐르기 시작하면 **새로 느려진 곳**을 찾음 |

TOC Institute의 경고: "1~3단계를 제대로 하면 첫 몇 달 안에 **최소 30%(인용된 주장)**의 숨은 여유가 드러난다. 2·3단계를 끝내기 전에 4단계(증설)로 뛰지 말라." — https://www.tocinstitute.org/five-focusing-steps.html

### 2) 왜 그런가 — 대기열 산수(Little's Law)

대기 중인 건수 = **도착률 × 대기시간**. 승인 대기가 필요한 액션이 하루 1,200건, 결정까지 평균 4시간이면 **상시 200건이 떠 있는 상태**(Tian Pan, 2026-04). 에이전트 성공의 자연스러운 궤적은 도착률 3배인데, 그러면 "대기열이 폭발하거나 결정 시간이 붕괴하거나" 둘 중 하나다. 세 번째는 없다. 그래서 해법은 대개 승인자 증원이 아니라 **도착 쪽 감축**(사전 검증 강화, 사람이 볼 필요 없는 것의 정책 정리, 안전한 90%를 대기열에서 빼는 confidence gate)이다.

### 3) 검토자의 물리적 한계 — 리뷰는 코딩처럼 압축되지 않는다

- 사람이 신뢰성 있게 검토할 수 있는 양은 자기 생산량의 **3~5배**까지. 10배가 되면 읽지 않고 도장을 찍기 시작한다(Chi Cong, 2026-09 — PR 생성 10배, 머지 속도는 그대로/일부 하락, 대기 2~3건 → 20건+, 최초 리뷰까지 1시간 → 하루 이상).
- 리뷰 연구 인용: 2,500건 리뷰 분석에서 **400줄을 넘으면 결함 검출률이 급감**(Cisco/SmartBear, Jon Moshier 경유). AI가 산출물을 크게 만들수록 병목의 "산출"이 나빠진다.
- **러버스탬프 상전이**: 한 시간에 10건은 읽을 수 있고 200건은 못 읽는다. 증상은 "**건당 검토 시간은 급감하는데 승인율은 그대로이거나 오히려 상승**". 승인율이 대기열 구성과 분리돼 100%에 붙으면 사람은 더 이상 필터가 아니라 인증 도장이다.

### 4) 평균이 줄어도 시스템은 느려진다 — '분산 쐐기'

2026-05 arXiv 논문 「Queue & AI」는 AI가 빠른 초안을 주면 평균 처리시간은 줄지만, **일부 오류가 검토를 빠져나가 비싼 재작업으로 꼬리에 붙으면서** 시스템 전체 지연이 오히려 늘 수 있음을 대기행렬 모형으로 보인다. 결론 두 가지: ① 혼잡할 때 검토자는 합리적으로 "확인 기준"을 올려 **가장 중요할 때 검토를 줄인다** ② AI가 도움이 되려면 (i) AI가 처리하는 비중이 임계값을 넘고 (ii) 검토+재작업에 드는 사람의 주의가 수작업보다 **낮아야** 한다 — "빨리 초안 쓰기"보다 훨씬 엄격한 조건이다. — https://arxiv.org/html/2605.27202

### 5) 실무 공식 — WIP 상한

`WIP 상한 = 검토 처리량(μ) × 목표 대기시간`. 예: 검토 30분×4명·하루 90분이면 μ=12건/일, 목표 대기 1일 → **미승인 진행 건을 팀 전체 12건으로 제한**. 활용률(λ/μ)은 1에 가까워질수록 대기가 폭발하므로 **75% 선**을 목표로 잡는다. 상한은 PR 생성 "전"이 아니라 **에이전트 디스패치 전**에 걸어야 한다(생성 자체를 막으면 일이 로컬 브랜치에 숨는다). — developertoolkit

### 6) 보조 근거

이 글의 주제(에이전트를 늘리는 것이 품질을 보장하지 않는다)는 Anthropic 「Building effective AI agents」와 같은 방향이다: 대부분의 성공 사례는 복잡한 프레임워크가 아니라 **단순한 조합(워크플로우)**이며, 에이전트는 지연·비용을 대가로 자율성을 산다. "가장 단순한 해법부터, 필요할 때만 복잡도 올리기."

## 에이전트 적용 방안

**→ 그래서 우리는 (Hermes·control-room·Pickle 구조에 붙이면)**

1. **계측을 먼저, 도구는 나중.** 새 SaaS를 붙이지 말고 이미 있는 로그로 세 가지를 매일 남긴다: ① 접수 ② 승인 대기(내 결정을 기다리는 건수) ③ 완료. 각 단계 체류시간은 평균이 아니라 **중앙값과 90분위**로. `control-room` `agent-inbox/`의 폴더 이동 타임스탬프가 그대로 이 계측이 된다([`async-agent-inbox-protocol`](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md)이 폴더 이동으로 상태를 표현하니 추가 개발이 거의 없다).
2. **병목에 이름을 붙인다.** 1인 구조에서 병목은 거의 항상 "내 승인"이다. 이름이 붙으면 그다음 결정이 쉬워진다 — 도구를 더 사는 게 아니라 **내 승인 기준을 바꾸는 것**.
3. **Subordinate를 코드로.** `승인 대기 ≥ N`이면 새 위임 생성(스케줄·서브에이전트 스폰)을 멈추는 규칙. N은 `하루 내가 실제로 검토 가능한 건수 × 0.5`부터. 밤새 에이전트가 돌아 아침에 카드 20장이 쌓이는 구조는 "빠른 파이프 → 느린 배수구"의 교과서적 사례다.
4. **Exploit — 승인 카드의 정보 밀도를 올린다.** 카드에 `무엇을·얼마를·누구에게·되돌리는 방법·근거 링크`가 없으면 매번 원문을 다시 읽어야 하고, 그 시간이 곧 병목의 처리시간이다. 반대로 **되돌릴 수 있는 것**(초안 저장, 라벨 변경, 파일 이동)은 자동 통과시키고 **되돌릴 수 없는 것**(발송·결제·삭제·외부 공개)만 승인으로 남긴다. 이건 [`dryforge`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)·[`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)의 승인 게이트 철학과 같지만, **무엇을 게이트에 남길지의 기준**을 "되돌릴 수 있나"로 정량화했다는 점이 추가분이다.
5. **Elevate는 마지막, 그리고 규칙 변경으로.** 승인자 추가(1인이라 불가) 대신 금액·수신자 임계값으로 위임 범위를 넓히는 것.
6. **Repeat — 주 1회 15분 재측정.** 병목은 반드시 이동한다. 승인이 뚫리면 다음은 "검증"이나 "배포/발행"에서 막힌다.

**주의점**

- **승인율 100%가 6주 이상 지속되면 그건 성과가 아니라 경보**다. 건당 검토 시간이 줄면서 승인율이 오르면 사람이 읽지 않고 있다는 뜻이다. 이때 필요한 건 더 많은 자동화가 아니라 **표본 감사(무작위 10건 재검토)**.
- "무인화 엔진" 같은 표현을 목표로 삼지 말 것. 위 문헌들이 말하는 목표는 **무인화가 아니라 처리량과 안전의 동시 개선**이다.
- 계측 없는 자동화 확장은 비용만 늘린다. 특히 새벽 스케줄을 늘리기 전에 "아침에 내가 그 결과를 볼 시간"이 있는지부터 확인.
- 이 글의 모(母)계정은 상업적 마케팅 계정이다. 글의 프레임은 채택하되 **수치·사례는 인용하지 않는다**.

## 참고 링크

**Threads 원문**
- `@levelupdigitallab` TOC와 자동화 병목 (2026-11-20) — https://www.threads.com/@levelupdigitallab/post/Df9XtJMFW4Q

**제약이론·대기열**
- TOC Institute, Five Focusing Steps — https://www.tocinstitute.org/five-focusing-steps.html
- Praxes, "Theory of constraints: why AI hits the same bottleneck" (2026-11-25) — https://www.praxes.co.za/blog/theory-of-constraints
- OperatorRadar, "Theory of Constraints for AI Automation" (2026-07-22) — https://operatorradar.com/insights/the-goal-bottlenecks-ai
- Tian Pan, "Human-in-the-Loop Is a Queue" (2026-04-23) — https://tianpan.co/blog/2026/04/23/hitl-queue-dynamics-approver-fatigue
- Chi Cong, "Why More Agent Output Didn't Speed Up Shipping" (2026-09-05) — https://chicong115.com/blog/we-10x-d-agent-output-and-shipped-zero-percent-faster-here-s-where-the-bottlenec-20260905
- Jon Moshier, "AI SDLC Bottleneck" (2026-07-11) — https://jonmoshier.com/notes/ai-sdlc-bottleneck/
- "Queue & AI: When Faster Tasks Slow Down the Workflow" (arXiv 2605.27202, 2026-05) — https://arxiv.org/html/2605.27202
- developertoolkit, "Running the review queue when agents open the pull requests" — https://developertoolkit.ai/en/teams/review-queue/
- Anthropic, Building effective AI agents — https://www.anthropic.com/engineering/building-effective-agents

**이 아카이브의 연결 문서**
- 승인 게이트: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 작업 창구 계측: [`async-agent-inbox-protocol`](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 승인 게이트에 무엇을 남길지의 기준을 '되돌릴 수 있나'로 정량화
- 🤝 함께 쓰기 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — 실행 계층의 '병목은 옮겨간다' 결론과 같은 사례를 이 문서가 상세히 다룬다
- 🤝 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) — 병목 계측(단계별 대기 건수·체류시간)의 실제 저장소가 agent-inbox 폴더 이동 타임스탬프
- 🤝 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — HITL(휴먼인더루프) 패턴이 병목이 되는 조건

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시](../00-threads-automation-inbox/2026-12-03-airtable-instagram-publish.md) — 게시 승인 상태를 사람이 바꾸는 1단계 — 자동 게시의 안전장치
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](../00-threads-automation-inbox/2026-12-03-threads-api-make-publish.md) — 자동 발행의 병목은 생성이 아니라 사람 검수 — 승인 상태일 때만 발행
- 🤝 이 문서와 함께 쓰기 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — 병목이 옮겨가는 문제의 상세(TOC·대기열 산수)는 그 문서로 분리
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다](2026-12-02-agent-code-review-capacity.md) — 산출량을 리뷰 용량 안으로 제한하지 않으면 병목이 검수자 책상으로 온다
- 🤝 이 문서와 함께 쓰기 (0.7): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](../00-threads-automation-inbox/2026-12-05-unattended-run-recovery.md) — 병목이 승인 대기인지 앞단 실패인지 구분하는 진단
- 🤝 이 문서와 함께 쓰기 (0.7): [HTML 갤러리 보드 — 카드뉴스·이미지 세트를 번호 붙은 한 화면으로 검수하기](../06-tools-and-ui/2026-12-10-html-gallery-board-card-review.md) — 자동화의 병목은 검수자 책상 — 보드는 검수 왕복(클릭·지칭)을 줄이는 쪽의 도구
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](2026-12-02-serverbench-agent-eval.md) — 팬아웃·평가가 늘면 검수 대기열이 병목이 된다 — 처리량 상한과 함께 본다

<!-- GRAPH_LINKS_END -->
