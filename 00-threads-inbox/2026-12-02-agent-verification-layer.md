# 검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.9
    note: 검증을 '프롬프트'가 아니라 훅(Stop/SubagentStop exit 2)으로 강제하는 구현
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: 검증자를 늘리는 대신 승인 게이트로 되돌릴 수 없는 행동을 막는 안전장치
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.7
    note: 검증자 1개를 붙이는 패턴(HITL·오케스트레이터)의 상위 분류
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.6
    note: 도구 출력을 파일로 떨어뜨려 결정론적 검사(grep·스키마)로 검증하는 결합
-->

**날짜** 2026-12-02 · **태그** `#agent` `#검증계층` `#검증에이전트` `#verifier` `#훅` `#LLM-as-judge` `#평가셋` `#골든셋` `#maker-checker` `#CI` `#Threads`

**한 줄** 검증자를 계속 쌓으면 비용·지연만 곱해진다 → **만든 자와 검사한 자를 분리(다른 모델·원문 재열람), 검증 루프는 `Stop`/`SubagentStop` 훅으로 닫고, 실제 업무 투입 전에 가상 입력 골든셋으로 통과 기준을 미리 못 박는다** · **읽을 때** "AI가 개발·리뷰·검증까지" 같은 파이프라인을 설계할 때, 또는 검증 단계가 통과율 없이 늘어나기만 할 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **에이전트 아키텍처 4계층** 파트의 ③ 검증 계층. 화면 캡처 없음.

- `@ibjyng` — AI 개발/리뷰/배포 검증 (2026-10-22 · 조회 1.1만 · 좋아요 37 · 답글 46) — https://www.threads.com/@ibjyng/post/Deyaqjpoz5Y
  - 인용: "모든 기능을 AI가 개발한다 / 개발한 코드를 AI가 리뷰한다 / 배포한 기능도 AI가 검증한다 / 위 단계에서 불안한 부분이 있다면 **그 단계를 한번 더 검증하는 에이전트를 만든다.** 개발자들의 미래는 어떻게 될까?"
  - 댓글이 구조의 약점을 찌른다:
    - `@casper_timelord` (2026-10-22): "AI를 감독하는 감독관은 필요하죠. 회사에 직원을 관리하는 사장이 있잖아요. 똑같아요."
    - `@deniskim.dev` (2026-10-23): "검증하는 에이전트를 또 검증하는 날이 오겠네요 ㅋㅋ"
  - **글쓴이 본인 답글**: "나도 에이전트를 엄청 만들어서 쓰진 않는데 이론적으론 이게 맞을 것 같아" → 이 글은 **구현기가 아니라 방향 제시**로 읽어야 한다.
- `@jinwoojinlife` — 에이전트 둘을 연결하면 2배 빨라질까 (2026-11-06 · 좋아요 7) — https://www.threads.com/@jinwoojinlife/post/DfZPrCeiHcf
  - 인용: "꼭 그렇진 않아요. **둘 다 같은 잘못된 정보를 믿으면 오류가 2배로 복제**될 수도 있거든요. 하나는 자료 조사, 하나는 **반박·검증**에 집중시키세요. '같은 답을 두 번 듣는 것'과 '서로 다른 관점으로 확인하는 것'은 다릅니다."
- `@seokholeeeeee` — 발주 입력 자동화의 사전 비교 시험 (2026-11-29경 · 좋아요 4 · **답글 0**) — https://www.threads.com/@seokholeeeeee/post/DgT0VUzmfjV (**2026-12-02 로그인 상태에서 permalink 확정**, 추가 반론·댓글 없음)
  - 작은 팀이 발주서를 표로 옮기는 일을 자동화할 때의 **평가셋 설계**:
    1. **고객 정보 없는 가상 발주서**를 준비하고 담당자가 기준 결과를 만든다.
    2. AI 결과는 **별도 표에만 저장**하고 실제 발주·거래처 전송에는 연결하지 않는다.
    3. 비교 항목 3개: ① 품목·수량·납기가 빠지거나 달라졌는지 ② 정보가 부족한 건을 **확인 대상으로 남겼는지** ③ 담당자가 **무엇을 왜 고쳤는지**.
    4. 깔끔한 문서뿐 아니라 **수정 요청·누락 항목·서로 충돌하는 조건**을 섞어 본다. 차이가 나면 AI와 사람 결과를 **모두 원문에 대조**한다.
    5. **어떤 경우를 통과해야 실제 업무에 쓸지 미리 정해 둔다** → 성공한 예시만 보고 판단하는 일을 줄인다.

## 기술 핵심 요약

### 1) 검증자를 코드로 강제할 수 있다 — Claude Code 훅

| 훅 | 시점 | 할 수 있는 것 |
|---|---|---|
| `PreToolUse` | 도구 호출 **전** | **차단 가능**(exit 2). 되돌리기 어려운 행동은 여기서 막는다 |
| `PostToolUse` | 호출 **성공 후** | 이미 실행됨. 차단 불가 — 린트·포맷·감사 로그용 |
| `Stop` | 응답이 끝나려 할 때 | **exit 2 또는 `decision:"block"`으로 "아직 안 끝났다"며 계속하게 만들 수 있다** |
| `SubagentStop` | 서브에이전트 종료 시 | **block으로 종료를 막고 피드백을 줄 수 있다.** `TaskCompleted`도 같은 계열 |

— https://code.claude.com/docs/en/hooks

→ "검증하는 에이전트를 또 만든다"의 **비용 폭발을 막는 방법**은 검증자를 무한히 쌓는 게 아니라 **검증을 종료 조건(Stop/SubagentStop)에 훅으로 걸고 통과 못 하면 같은 에이전트를 다시 돌리는 것**이다. 에이전트 수는 그대로, 루프만 닫힌다.

### 2) 제조사 말고 검사자를 따로 — maker ≠ checker

같은 모델이 자기 요약을 검증하면 관대해진다. 검증은 **원문(1차 출처)을 다시 열어** 주장과 대조해야 하고, 요약과 경고는 섞지 말고 `⚠️`로 분리해야 둘 다 흐려지지 않는다. Threads 밖의 실제 구현 사례: https://dbhyeong.github.io/blog/ai-news-digest-multi-agent-factcheck — `@jinwoojinlife`의 "하나는 조사, 하나는 반박"과 같은 결론.

### 3) LLM 심판은 편향된다 — 순서·자기선호

- **위치 편향**: 15개 judge, 22개 과제, 15만 평가 인스턴스에서 위치 편향이 우연이 아니며 judge·과제마다 크게 다르다. — https://arxiv.org/abs/2406.07791
- **자기선호**: 5개 모델 3,000회 블라인드 비교에서 **자기 글 선호 OR=1.26**(Gemini 2.09, Mistral 3.20, GPT는 반대로 0.43). **가장 큰 왜곡은 위치 편향(최대 φ=0.62)**. — https://doi.org/10.18267/j.aip.336
- **12가지 편향 정량화**: 후보가 3~4개로 늘면 대부분 judge의 견고성이 0.5 미만. **순서 무작위화**를 권고. — https://arxiv.org/abs/2410.02736

→ 실무 규칙: ① 같은 모델에게 쓰게 하고 검증시키지 않는다(가능하면 다른 회사 모델) ② A/B 순서를 바꿔 두 번 평가하고 평균 ③ 3명 중 2명 기각이면 기각(단, 셋이 같은 자료만 보면 독립 검증이 아님) ④ **"판단 불가"를 정식 결론으로 허용**.

### 4) 검증 → 평가의 순서를 CI에 고정

BMW/AWS 사례: 파이프라인에서 **검증(결정론적 회귀 테스트)이 먼저 게이트**로 서고, 통과한 빌드에만 **평가(비결정 출력을 정답 데이터셋에 점수화)**를 돌린다. "검증이 게이트라서 평가는 통과한 빌드에서만 실행된다." — https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/

## 에이전트 적용 방안

1. **검증 루프를 훅으로 닫기**: shorts 렌더·발행 전 `Stop` 훅에서 ① 필수 필드 존재 ② 금지 표현 ③ 링크 유효성 ④ 숫자 일치(원장 대조)를 검사. 실패 시 `decision:"block"` + 이유. → [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)의 `H0~H3`에 **검증 단계(V계층)**를 추가하는 형태.

   ```json
   {
     "hooks": {
       "Stop": [
         { "hooks": [ { "type": "command", "command": ".claude/hooks/verify-before-finish.sh" } ] }
       ]
     }
   }
   ```

   ```bash
   # .claude/hooks/verify-before-finish.sh  (chmod +x, jq 필요)
   FAILED=$(.claude/hooks/verify-checks.sh)   # ①~④ 결과를 stdout으로 (성공 시 공백)
   [ -n "$FAILED" ] || exit 0                   # 통과 → 정상 종료
   jq -n --arg r "$FAILED" '{decision:"block", reason:("검증 실패 — " + $r)}'
   exit 0                                        # 블록도 exit 0 + JSON으로 돌려준다
   ```

   `Stop`은 응답이 끝나려 할 때 걸리므로 **최종 산출물이 사용자에게 건네지기 전**에 잡힌다. 다만 같은 턴의 툴 호출은 그 전에 이미 실행됐을 수 있으니, 돈·발행처럼 되돌릴 수 없는 호출은 집행 자체를 `PreToolUse`에서 `permissionDecision:"deny"`로 막는다(응답을 끝내는 차단과 호출을 막는 차단은 다르다).
2. **verifier는 만들되 1개만**: 조사 담당과 검증 담당을 분리하고, 검증 담당에게는 **원문 접근 권한**과 **기각 권한**만 준다(생성 권한 없음). 2차 검증이 필요하면 새 에이전트가 아니라 **다른 모델/다른 출처**로 같은 검증자를 재실행.
3. **평가셋 먼저**: `@seokholeeeeee` 방식으로 **실데이터 없이(가상 입력)** 골든셋을 만들고, 실제 전송·결제 경로와 분리. 통과 기준을 **실행 전에** 문서로 못 박는다.
4. **판정 3칸 강제**: `통과 / 기각 / 판단 불가`. "일부는 맞고 일부는 다를 수 있습니다" 같은 흐린 답을 금지(판정 불가는 대기 상태로 남긴다).
5. **순서 편향 제거**: A/B 비교가 필요한 평가(문구·썸네일·스크립트)는 **순서를 뒤집어 2회** 돌리고 평균. 평가 결과에 judge 모델명을 기록.

**주의점**

- **검증자를 계속 쌓으면 비용과 지연이 곱해진다.** "불안한 단계"에만 붙이고, 나머지는 결정론적 체크(스키마·린트·숫자 대조)로 대체한다.
- **자기 검증은 신뢰하지 않는다.** 같은 컨텍스트에서 "네가 한 게 맞아?"라고 물으면 대체로 맞다고 한다. 새 컨텍스트·원문 재열람이 조건.
- **훅은 만능이 아니다.** `PostToolUse`는 이미 실행된 뒤라 되돌릴 수 없다. 되돌리기 어려운 행동은 `PreToolUse`(차단) 또는 승인 게이트에서 막아야 한다.
- **평가셋이 실제 분포를 대표하지 않으면** 통과해도 현장에서 깨진다. "깔끔한 문서"만 넣지 말고 **충돌·누락·예외**를 섞어야 한다.

## 참고 링크

**Threads 원문**
- `@ibjyng` AI 개발/리뷰/배포 검증 (2026-10-22) — https://www.threads.com/@ibjyng/post/Deyaqjpoz5Y
- `@jinwoojinlife` 에이전트 둘의 역할 분리 (2026-11-06) — https://www.threads.com/@jinwoojinlife/post/DfZPrCeiHcf
- `@seokholeeeeee` 발주 입력 사전 비교 시험 (2026-11-29경) — https://www.threads.com/@seokholeeeeee/post/DgT0VUzmfjV

**공식 문서·논문**
- Claude Code Hooks reference — https://code.claude.com/docs/en/hooks
- Anthropic, Building effective agents — https://www.anthropic.com/engineering/building-effective-agents
- AWS ML Blog, BMW Group agent governance (2026-11-19) — https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/
- Shi et al., Position bias in LLM-as-a-Judge — https://arxiv.org/abs/2406.07791
- Brückner et al., Self-preference or position bias (2026-11-14) — https://doi.org/10.18267/j.aip.336
- Ye et al., Justice or Prejudice? (12 biases) — https://arxiv.org/abs/2410.02736
- dbhyeong, 다중 에이전트 팩트체크 파이프라인 (maker≠checker 구현) — https://dbhyeong.github.io/blog/ai-news-digest-multi-agent-factcheck

**이 아카이브의 연결 문서**
- 훅 하네스: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)
- 승인 범위: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.9): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 검증을 '프롬프트'가 아니라 훅(Stop/SubagentStop exit 2)으로 강제하는 구현
- 🛡️ 안전장치 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 검증자를 늘리는 대신 승인 게이트로 되돌릴 수 없는 행동을 막는 안전장치
- 🤝 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 검증자 1개를 붙이는 패턴(HITL·오케스트레이터)의 상위 분류
- 🤝 함께 쓰기 (0.6): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — 도구 출력을 파일로 떨어뜨려 결정론적 검사(grep·스키마)로 검증하는 결합

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.9): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](2026-12-02-agentproof-task-contract.md) — 검증 계층의 '증거·골든셋' 원칙을 작업 단위 계약서·CLI로 구체화한 구현
- 🤝 이 문서와 함께 쓰기 (0.8): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](../00-threads-automation-inbox/2026-12-04-eval-context-isolation.md) — maker≠checker의 전제 — 검증자가 작업자의 context를 물려받으면 같은 착각을 검증한다
- 🤝 이 문서와 함께 쓰기 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](../00-threads-automation-inbox/2026-12-05-unattended-run-recovery.md) — 만든 자와 검사한 자를 나누는 검증 계층 — 여기는 '검사할 것이 왔는가'를 감시
- 🤝 이 문서와 함께 쓰기 (0.8): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md) — "검증자를 쌓으면 비용만 곱한다"의 공식 실측 — 중간 품질 검토를 빼고 완료 기준에 대한 최종 검사만 남긴다
- 🤝 이 문서와 함께 쓰기 (0.8): [결정 검토 — AI를 결정 심판이 아니라 반대변인으로 쓰는 3규칙과 그 반론](2026-12-02-decision-review-anti-sycophancy.md) — 검증 대상이 '산출물'에서 '내 결정'까지 확장된다 — 같은 maker≠checker 원칙
- 🤝 이 문서와 함께 쓰기 (0.8): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](2026-12-02-model-routing-cache-boundary.md) — 검증은 구현자의 보고서가 아니라 diff·테스트·화면으로 — 캐시 경계와 같은 결론
- 🤝 이 문서와 함께 쓰기 (0.8): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](2026-12-02-serverbench-agent-eval.md) — '검증 통과한 것만 점수' — 검증 계층의 평가셋 원칙을 채점 설계로 확장
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙](2026-12-02-harness-adoption-pstack.md) — 이식 전에 eval로 '순정보다 나은지'를 재야 한다 — 효과 주장의 안전장치
- 🤝 이 문서와 함께 쓰기 (0.7): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](2026-12-02-multi-agent-orchestration-topology.md) — 팬아웃 결과의 검증자·리듀서 설계
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — ③ 검증 계층 상세
- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 같은 모델이 짜고 채점하지 않게 Codex Plus를 교차 검증 전담으로 둔 분리

<!-- GRAPH_LINKS_END -->
