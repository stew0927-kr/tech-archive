# ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)

<!-- relations
relations:
  - type: synergy
    target: 2026-12-02-agent-verification-layer.md
    weight: 0.8
    note: '검증 통과한 것만 점수' — 검증 계층의 평가셋 원칙을 채점 설계로 확장
  - type: guards
    target: 2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.6
    note: 팬아웃·평가가 늘면 검수 대기열이 병목이 된다 — 처리량 상한과 함께 본다
  - type: synergy
    target: 2026-12-02-agent-code-review-capacity.md
    weight: 0.7
    note: 채점 기준(acceptance)을 사람이 읽는 단위·리뷰 용량과 맞물린다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.6
    note: 평가 하네스는 Phase 2 이후 '측정' 단계의 도구
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#ServerBench` `#에이전트평가` `#벤치마크` `#LLM서빙` `#검증` `#CMU`

**한 줄** 코딩 에이전트 11종이 LLM 서빙 시스템을 직접 설계한 벤치마크에서 **33회 중 22회만 검증을 통과하고 13회만 최강 베이스라인을 넘었다** — ServerBench의 값은 숫자가 아니라 **채점 설계**에 있다: 품질과 비용을 한 숫자로, 기준선은 실행 전에 동결, 최종본은 홀드아웃·새 환경에서 재검증, **검증을 통과한 시스템만 점수** · **읽을 때** 우리 작업의 '성공' 기준을 정할 때, 에이전트 평가 세트를 만들 때, 짧은 스모크 테스트로 "된다"고 판정하는 습관을 끊을 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 실전 사례 4건의 두 번째. arXiv 논문·GitHub README와 직접 대조했다(2026-12-02). 화면 캡처 없음.

**@omarsar0** · 2026-11-05 · 조회 301 · 좋아요 70 · 답글 6 · 리포스트 5
https://www.threads.com/@omarsar0/post/DfXLMP5m34- — 같은 날 3개 글이 이어진 스레드다.

> **1)** "Impressive paper from CMU. / Soon, we will have coding agents that can tune the entire stack, from prompts to token serving. / This work experiments with coding agents to tune an LLM serving stack. / They get Claude Sonnet 5.5 to build a serving system for Gemma E4B that delivers **4.87x the value per GPU dollar** of the vLLM reference."

> **2)** "ServerBench asks coding agents to design a complete, specialized serving system and decide how many concurrent sessions to run. The score is latency-qualified token value per dollar of GPU cost, measured by replaying real coding sessions with their dependencies intact. An independent check verifies the system works. / Across 11 coding-agent models and three deployments, **22 of 33 runs produced a verified system and 13 beat the strongest baseline.**"

> **3)** "**The best designs raised capacity and chose the load to match it. Failed runs often shipped optimizations whose new code paths were never tested.**"

같은 벤치마크를 다룬 다른 글:

- **@codewithnk** (2026-11-10): "Can a coding agent build the system that serves AI models? … The best run returned $2.97 for every dollar spent, 4.87x the vLLM reference. / **The catch: only 22 of 33 runs passed verification, and just 13 beat the strongest baseline. Agents can design faster systems, but someone still has to check them.**" *(개별 permalink 미확보 — 프로필 링크로 대신)*
- **@mcqueen0700** (2026-11-08, 관련 스레드): "Coding agents can beat expert-tuned serving stacks when you **stop grading their code and grade the deployed system**."

게시글의 숫자(11개 모델·33회·22/33·13·2.97·4.87×)는 **논문 초록과 정확히 일치**한다.

## 기술 핵심 요약

### 1) 무엇을 측정하나

| 항목 | 내용 |
|---|---|
| 논문 | *ServerBench: How can your coding agents design specialized LLM serving systems?* · arXiv **2611.06841** · 2026-11-04 · CMU(+USC) |
| 과제 | 최소 Transformers 서버(`S0`)에서 출발해, 고정된 모델·GPU·워크로드·SLA 안에서 **서빙 시스템 전체**(스케줄러·KV 캐시·배칭·커널·동시 세션 수)를 8시간 안에 설계 |
| 목표 함수 | **dollars per dollar** = 지연 목표를 만족한 토큰 가치 ÷ GPU 비용. 예: $3.65 가치 ÷ $0.83 GPU 비용 = **4.40** |
| 기준선 | SGLang 레시피 설정의 **p90 TTFT/TPOT**을 여러 시드로 재생해 **최댓값**을 목표로 **개발 전에 동결** |
| 워크로드 | AgentX로 기록한 **실제 코딩 에이전트 세션** 재생 — 멀티턴 의존, 공유 프리픽스, **병렬 서브에이전트 분기**, 턴 간 지연. 프롬프트 내용은 익명 재구성하되 길이·프리픽스·세션 토폴로지는 보존 |
| 최종 채점 | 개발은 8시간, 최종은 **1,800초 재생**. 개발에 쓰지 않은 **홀드아웃 시드**, **새 배포 환경에서 재빌드** 후 측정 |

### 2) 기존 벤치마크의 세 구멍을 어떻게 막았나

1. **지나치게 단순한 워크로드** → 독립 요청·고정 배치로는 continuous batching·paged attention의 이점이 드러나지 않는다. 실제 코딩 세션(짧은 요청+긴 요청, 공유 컨텍스트, 서브에이전트 팬아웃)을 **폐루프로 재생**해 프리픽스 재사용·prefill/decode 간섭이 성능을 가르게 했다.
2. **속도만 보는 목표** → 속도 배수는 지연 요구와 GPU 비용을 무시한다. **지연을 통과한 토큰 가치 ÷ 비용**으로 바꿔, "더 많이 서빙"이 지연을 깨면 점수가 오르지 않게 했다.
3. **정답만 보는 검증** → 참조 구현과 출력 비교만으로는 speculative decoding·상태 재사용·커스텀 스케줄링이 만든 **새 실행 경로**를 못 잡는다. 검증을 넓혔다: 전체 프롬프트·출력 길이·스트리밍 일관성·체크포인트 충실도·홀드아웃 정답, 그리고 **금지된 지름길이 없는지 코드·행동 로그 사후 검토**. **검증을 통과한 시스템만 점수를 받는다.**

### 3) 결과 (논문 Table 1·저장소 리더보드)

| 배포 | 최강 베이스라인 | 최고 에이전트 서버 | 배수 |
|---|---|---|---|
| Qwen3.5 9B (2×L40) | SGLang 1.62 (c=1) | Claude Opus 5.5 **4.40** (c=16) | **2.72×** |
| Gemma E4B (1×L40) | vLLM 0.61 (c=8) | Claude Sonnet 5.5 **2.97** (c=32) | **4.87×** |
| Qwen3.8 27B INT4 (2×L40) | vLLM 1.47 (c=1) | Claude Opus 5.5 **2.64** (c=8) | **1.80×** |

- 11개 모델 × 3개 배포 = **33회**. 그중 **22회**가 검증된 시스템을 냈고, **13회**만 최강 베이스라인을 넘었다.
- 세 배포 모두에서 검증 통과한 모델은 6개, **세 배포 모두에서 베이스라인을 넘은 모델은 3개**뿐.
- 예: GPT 6.1 Sol은 Qwen3.5 9B에서 2.84를 냈지만 27B INT4에서는 **0.98**(베이스라인 1.47). Opus 5는 검증은 통과했지만 두 Qwen 기준선에 못 미쳤다.

### 4) 논문이 뽑은 세 가지 발견

1. **고성능 설계는 용량과 부하를 같이 조정한다** — Sonnet 5.5는 서버를 먼저 개선하고 나서 동시성을 올렸고, TPOT가 나빠지자 부하를 줄였다. 2배 이상 달성한 17개 런 중 7개가 이후 측정에서 부하 결정을 개선(베이스라인 미만 23개 중에는 2개).
2. **피드백은 워크로드 맥락에서 해석해야 한다** — 무작위 텍스트로 프로브하면 한 에이전트는 최적화를 **거부**했고, 실제 워크로드 응답을 보여주자 다른 에이전트는 **채택**했다.
3. **검증은 배포 워크로드와 일치해야 한다** — 짧거나 고립된 자체 검사는 **긴 컨텍스트 정지**와 **요청 간 크래시**를 놓친다. 알려진 결함이 제출본에서 남거나 수정 후 재발했다.

### 5) 논문이 스스로 밝힌 한계

- 폐루프 재생은 **개방 루프 프로덕션 수요와 다르다** — 다른 아키텍처·가속기·도착 패턴으로 일반화 제한.
- 상관·코드 검토·궤적 분석은 **인과를 확립하지 않는다**. 에이전트 변동성과 워크로드 변동성을 분리하려면 반복 실행이 필요.
- 고정 토큰 가격 기준이며 **개발 비용은 제외** — 실현 이익이 아니라 배포 효율 지표다.

## 에이전트 적용 방안

- **우리 평가 하네스에 그대로 옮길 3요소**: ① **품질과 비용을 한 숫자로** — "검수를 통과한 결과물 수 ÷ 그 주에 쓴 모델·GPU·API 비용". ② **기준선은 실행 전에 동결** — 지난주 사람이 만든 결과물의 통과율·소요시간을 먼저 재고, 에이전트 결과를 그 위에 얹는다(나중에 고르면 자기 채점이 된다). ③ **최종본은 새 환경·홀드아웃 과제로 재검증** — 에이전트가 개발 중 본 과제로 채점하면 벤치마크가 아니라 암기가 된다.
- **"검증 통과한 것만 점수"** 를 control-room 규칙으로: 작업 카드가 `done`이 되려면 acceptance 각 항목에 `check / expected / observed`가 채워져야 하고, 비어 있으면 **점수 없음(0)** 으로 집계. agentproof의 `no evidence, no done`과 같은 규칙을 수치 쪽에서 닫는 셈이다.
- **Hermes의 "짧은 테스트가 못 잡는 결함"**: ServerBench의 3번 발견은 우리에게 더 직접적이다. Hermes는 **긴 세션·큰 inbox·많은 도구**에서만 드러나는 정지가 있다. 평가 세트에 (a) 30분 이상 걸리는 실제 리서치 과제, (b) 서브에이전트 2~3개가 동시에 도는 과제, (c) 도구가 중간에 실패하는 과제를 반드시 넣어라. 짧은 스모크 테스트만으로 "된다"고 판정하지 말 것.
- **shorts-pipeline**: 렌더 1건이 아니라 **최종 영상 1편 + 업로드 + 공개 상태**를 한 단위로 채점. "렌더 성공"은 ServerBench로 치면 "출력 길이만 맞음" 수준이다.
- **비용 지표 해석**: 우리는 구독형(무료 플랜)이라 토큰 단가가 고정이 아니다. 그럴 땐 "토큰당"이 아니라 **"쓸 수 있는 결과물 1건당 실제 지출(구독료·API·GPU 시간)"** 로 바꿔야 비교가 된다.

**주의점**

- 이 벤치마크는 **LLM 서빙 시스템** 특화다. 숫자(4.87× 등)를 우리 업무에 인용하지 말고, **설계 원리**만 가져온다.
- 33회 중 22회 통과는 "모델이 못한다"기보다 **검증이 어렵다**는 증거로 읽어야 한다.
- 저자 자신이 인과를 주장하지 않았으므로 "부하를 먼저 올리면 점수가 오른다" 같은 처방으로 바꾸지 말 것.

## 참고 링크

**Threads 원문**
- @omarsar0 ServerBench 소개 (2026-11-05) — https://www.threads.com/@omarsar0/post/DfXLMP5m34-
- @codewithnk 같은 벤치마크 소개 (2026-11-10) — https://www.threads.com/@codewithnk (개별 permalink 미확보)

**1차**
- 논문: arXiv 2611.06841 (2026-11-04) — https://arxiv.org/abs/2611.06841 · HTML — https://arxiv.org/html/2611.06841
- 저장소(Apache-2.0, ★15) — https://github.com/Infini-AI-Lab/Server-Bench
- 프로젝트 페이지 — https://infini-ai-lab.github.io/Server-Bench/

**이 아카이브의 연결 문서**
- 검증 계층: [`agent-verification-layer`](2026-12-02-agent-verification-layer.md)
- 병목·검수 대기열: [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md)
- 리뷰 용량: [`agent-code-review-capacity`](2026-12-02-agent-code-review-capacity.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](2026-12-02-agent-verification-layer.md) — '검증 통과한 것만 점수' — 검증 계층의 평가셋 원칙을 채점 설계로 확장
- 🤝 함께 쓰기 (0.7): [리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다](2026-12-02-agent-code-review-capacity.md) — 채점 기준(acceptance)을 사람이 읽는 단위·리뷰 용량과 맞물린다
- 🛡️ 안전장치 (0.6): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](2026-12-02-automation-bottleneck-review-queue.md) — 팬아웃·평가가 늘면 검수 대기열이 병목이 된다 — 처리량 상한과 함께 본다
- 🤝 함께 쓰기 (0.6): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 평가 하네스는 Phase 2 이후 '측정' 단계의 도구

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](../00-threads-automation-inbox/2026-12-04-merge-ready-eval-set.md) — 같은 '기준선을 동결하고 품질÷비용으로 본다' 계열 — ServerBench는 지표, 이 문서는 채점 3축
- 🤝 이 문서와 함께 쓰기 (0.7): [리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다](2026-12-02-agent-code-review-capacity.md) — '무엇을 한 단위로 채점하나'를 사람 리뷰 단위와 맞춘다

<!-- GRAPH_LINKS_END -->
