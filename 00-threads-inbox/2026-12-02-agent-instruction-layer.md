# 지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다

<!-- relations
relations:
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.9
    note: 4계층 중 ① 지시 계층 — 로드맵 Phase 0에서 정의 파일을 먼저 만드는 순서
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 파일에 적은 규칙을 훅(exit 2)으로 강제하는 짝
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: '하지 않을 일/승인 범위'를 문서 3장으로 고정하는 같은 발상
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md
    weight: 0.7
    note: AGENT.md·SKILLS.md 분량 한계의 실측 근거
-->

**날짜** 2026-12-02 · **태그** `#agent` `#지시계층` `#AGENT.md` `#위임` `#방임` `#컨텍스트엔지니어링` `#attention-budget` `#12-factor-agents` `#Threads` `#평가`

**한 줄** 에이전트 품질은 모델이 아니라 **넘기기 전에 기준을 파일로 만들었는가**에서 갈린다 — `AGENT.md`(정체성·금지·출력 계약·멈출 지점) + 위임 3줄(목표·산출물·중단 조건)이 최소 단위이고, "새 대화에서 같은 일을 두 번 시켜 결과가 같은가"가 그 기준이 파일에 있는지 보는 가장 싼 테스트다 · **읽을 때** 새 에이전트를 붙이기 직전, 또는 "말을 안 듣는다"는 느낌이 들 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **에이전트 아키텍처 4계층** 파트의 ① 지시 계층. 화면 캡처 없음(텍스트 열람만). 조회·좋아요 수는 2026-12-02 확인 값이다.

**원문 스레드 — 직접 본문·댓글 확인**

- `@yonghanjung` 「AI 에이전트 - 시작」 (2026-02-18 · 조회 6.2만 · 좋아요 416 · 답글 136) — https://www.threads.com/@yonghanjung/post/DU4n_SojF2r
  - 6개 포스트 연속 스레드. 핵심 주장: **"Agentic AI는 '내 컴퓨터에서 작동하는 LLM'"**.
  - 절차: ① 에이전트를 "인격 + 수행 능력"으로 정의(수업조교 예: 홈페이지에서 Syllabus 템플릿 받기 → 강의자료로 새로 만들기 → 특정인이 보낸 메일에 답장+첨부까지 스스로) ② 모델·과금 선택(Claude Code·Codex·Gemini Pro·Copilot Edu, **"한 번 쓰는 모델은 계속 주 모델로 쓰는 것이 좋습니다"**) ③ Google Antigravity 설치 후 **에이전트가 활동할 폴더**를 연다 ④ 그 안에 `.agent` 폴더를 만들고 `AGENT.md`(정체성·규칙) + `SKILLS.md`(할 수 있는 일)를 둔다 ⑤ 두 문서는 직접 써도 되고 ChatGPT에게 만들어 달라 해도 된다 ⑥ **작은 일부터 시키며 상호작용**해 "무엇을 할 수 있고 없는지" 감을 잡는다.
  - 저자 후기: "말을 안 듣는 것 같으면 AGENT·SKILLS 문서를 이리저리 만지면서 감을 잡았다."
- `@martinjang_1983` 위임/방임 회고 (2026-11-30 · 조회 451 · 좋아요 23 · 답글 18) — https://www.threads.com/@martinjang_1983/post/DgUwZGcmkuT
  - 인용: "머릿속에만 있는 걸 알아서 해주길 바랐고(…AI가 내 머릿속을 어떻게 알겠는가…) 맥락은 건너뛴 채 에둘러 지시했다. 결과물이 엉뚱하게 돌아올 때마다 황망했다. 돌아보니 **위임이 아니라 방임**이었다."
  - 같은 스레드 댓글(실전 보완책):
    - `@ai.ax.tani`: 넘기기 전에 **"네가 이해한 목표랑 끝났을 때 보여줄 것"을 세 줄로 먼저 말해보게** 하라. 내 머릿속과 다르면 시작 전에 고친다.
    - `@nexislab3000`: **"무엇을 하면 끝"보다 "무엇은 건드리지 말라"를 같이 적으니** 다시 시키는 일이 줄었다.
    - `@haru_shorts`: 기준이 문서에 있는지 확인하는 **가장 싼 테스트는 새 대화에서 같은 일을 한 번 더 시키는 것**. 결과가 거의 같으면 문서에 있는 것, 매번 다르면 아직 내 머릿속에 있는 것. 위임 전에 **① 끝났다고 판정하는 조건 ② 틀린 예시 하나 ③ 애매하면 멈출 지점**을 파일로 남긴다.
    - `@jjeonideuk`: 기준을 넘기고도 **끝나면 10분은 내가 직접 본다.** 그 10분 아끼려다 반나절 날린 적이 있다.
    - `@hustler_jo91`: 설명서가 없으면 시작하지 말고 **"스킬 없음" 한 줄로 먼저 묻도록** 규칙에 적어 뒀다.

**관련 글 — 본문 텍스트만 확인(댓글 미열람)**

- `@choigpt21` (2026-11-23 · 좋아요 339 · 답글 152): "상담해보면 **90%가 똑같은 실수**를 합니다. 본인 업무 프로세스도 정리가 안 됐는데 'AI가 알아서 척척 해주겠지' 하고 맡기십니다. **AI는 마법사가 아니라 인턴입니다.** … '사람이 예외 처리하는 기준'부터 문서화하세요." — https://www.threads.com/@choigpt21/post/DgEayPwj2nF
- `@gpt_minje` (2026-11-10 · 좋아요 5): "**다음 행동을 누가 정하느냐**가 차이예요. 순서를 사람이 짰으면 워크플로예요. … 시작한다면 작게, 사람 승인과 함께." — https://www.threads.com/@gpt_minje/post/Dfjv7s1kTRr

**이 문서에서 다루지 않는 것** — 기억(SSOT)은 `2026-12-02-agent-memory-ssot.md`, 검증은 `2026-12-02-agent-verification-layer.md`, 1인 사업용 규칙 파일 4종 세트는 `2026-12-02-solo-business-rule-files.md`로 분리했다(중복 방지).

## 기술 핵심 요약

### 1) 왜 "폴더 + 정의 파일"이 최소 단위인가 — 컨텍스트를 사람이 소유해야 한다

HumanLayer의 「12-Factor Agents」는 에이전트를 **"프롬프트 + switch문 + 누적 컨텍스트 + for 루프"**로 해부하고 **Factor 3: Own your context window**, **Factor 8: Own your control flow**를 요구한다. 프레임워크가 컨텍스트를 불투명하게 감싸면 (i) 정보 밀도를 높일 수 없고 (ii) 오류가 해결된 뒤에도 실패한 호출을 컨텍스트에서 숨길 수 없고 (iii) 민감정보를 걸러낼 수 없고 (iv) 형식을 실험할 수 없다. — https://www.humanlayer.com/blog/12-factor-agents

→ `AGENT.md`/`SKILLS.md`를 **내가 만든 폴더에 두는 것**은 이 "소유"를 파일 수준에서 하는 가장 싼 방법이다. Antigravity 같은 도구는 그 폴더를 작업 루트로 열어 줄 뿐이고, 핵심은 **모델이 매 실행마다 읽는 고정 문서**가 있다는 점이다.

### 2) 지시문은 짧고 고신호여야 한다 — attention budget

Anthropic 「Effective context engineering for AI agents」: 컨텍스트가 길어질수록 정확히 회수하는 능력이 떨어지는 **context rot**이 모든 모델에서 나타나고, LLM은 **attention budget**을 소모한다. self-attention은 n개 토큰에 n² 관계라 길이가 늘면 관계 포착이 얇아진다. 그래서 좋은 컨텍스트 엔지니어링은 **"원하는 결과 확률을 최대화하는 가장 작은 고신호 토큰 집합"**을 찾는 일이다. — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

→ `AGENT.md`에 회사 소개·인사말·예외 100개를 몰아넣으면 역효과다. **정체성(누구) · 경계(무엇은 하지 않음) · 출력 계약(무엇을 보여줄지)** 세 덩어리로 제한하는 편이 낫다. 분량 한계의 실측은 아카이브 [`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) 참고.

### 3) "세 줄 먼저 말해보게"는 실제로 표준 기법이다 — 계획 확인 후 실행

- Anthropic의 정의: **워크플로 = 코드가 경로를 정함**, **에이전트 = LLM이 동적으로 프로세스·도구 사용을 결정**하며, 필요하면 사람에게 정보·판단을 요청하고 체크포인트에서 멈춘다. — https://www.anthropic.com/engineering/building-effective-agents
- 12-Factor는 여기에 **"도구 선택과 도구 호출 사이에서 멈추고 재개할 수 있어야 한다"**를 더한다(승인 없이 실행되는 것을 막는 유일한 지점). 이 지점이 없으면 ① 프로세스가 끊기면 처음부터 다시 ② 저위험 작업만 맡기기 ③ 그냥 운에 맡기기 중 하나를 고르게 된다.
- `@gpt_minje`의 한 줄("다음 행동을 누가 정하느냐")은 이 정의와 같은 말이다 — 경로를 코드가 정하면 워크플로, 모델이 정하면 에이전트.

### 4) "같은 일 두 번 시키기"는 지시가 파일화됐는지 보는 평가다

같은 입력에 같은 출력이 나오는지를 보는 **반복 안정성(repetition stability)**은 LLM 평가에서도 쓰이는 지표다(검증 계층 문서에서 인용한 judge 편향 논문들이 반복 안정성을 지표로 사용). 실무적으로는 **새 세션·새 대화에서 같은 작업을 재실행해 결과 편차를 보는 것**이 가장 싼 회귀 테스트다.

### 5) 위임 프롬프트의 최소 3줄 (댓글에서 수렴한 형식)

1. **목표** — 네가 이해한 목표 (내 말을 되풀이하지 말고 요약)
2. **산출물** — 끝났을 때 보여줄 것(형식·길이)
3. **멈출 지점** — 애매하거나 기준이 없으면 진행하지 말고 물어볼 조건

여기에 `@nexislab3000`의 **"건드리지 말 것"** 목록을 붙이면 재작업이 줄어든다. `@haru_shorts`의 3줄(판정 조건 / 틀린 예시 / 멈출 지점)은 같은 형식의 파일판이다.

## 에이전트 적용 방안

| 이 사례의 요소 | 지금 스택에서 대응 | 할 일 |
|---|---|---|
| 에이전트별 작업 폴더 | `control-room` 프로젝트 디렉터리, shorts `projects/` | 새 에이전트는 **폴더 하나 = 책임 하나**로 시작. 여러 책임을 한 폴더에 넣지 않는다 |
| `AGENT.md` | `AUTONOMY.md`(권한), `CLAUDE.md`/`AGENTS.md`(지시) | 정체성 3줄 + 하지 않을 일 3줄 + 출력 계약 3줄. 나머지는 스킬 파일로 분리 |
| `SKILLS.md` | `skills/` 카탈로그, Dryforge 3-doc | 스킬 목록은 **이름·언제 쓰는지(description)·입출력**만. 자동 발동을 막을 스킬은 `disable-model-invocation` |
| "세 줄 먼저 말해보게" | Hermes `H0~H3` 훅, `결정` 탭 | 위임 프롬프트 표준 머리말로 고정: "시작 전에 ① 목표 ② 끝났을 때 보여줄 것 ③ 멈출 지점을 세 줄로 먼저 써라" |
| "건드리지 말 것" | Dryforge 승인 범위, `AUTONOMY.md` | 작업별 **금지 목록**(예: `migrations/`, `.env`, 고객 DB 쓰기)을 파일로 |
| "10분 직접 보기" | — | 자동화 성공률이 낮은 작업은 **검수 시간을 예산에 넣는다**. 검수 30분이면 자동화 이득이 0인 경우가 많다 |

**바로 붙일 것**

1. `AGENT.md` 템플릿 한 장: `## 정체성`(3줄) / `## 하지 않을 일`(3줄) / `## 출력 계약`(형식·길이·반드시 포함할 것) / `## 멈출 지점`.
2. 위임 프롬프트 머리말 3줄(목표·산출물·중단 조건)을 `control-room`의 모든 위임 호출에 공통 적용.
3. **신규 에이전트 온보딩 체크**: "새 대화에서 같은 일을 두 번 시켜 결과가 같은가?" → 다르면 기준이 아직 파일에 없다.

**주의점**

- **폴더를 나누는 것 자체가 목적이 아니다.** 직무별로 방을 가르면 "어느 방에 뭘 말해뒀는지"를 사람이 계속 들고 있어야 한다(SSOT 문서의 `@kingezv` 반론). 폴더는 **컨텍스트를 좁히는 장치**이지 조직도가 아니다.
- **모델을 자주 바꾸면 기준 파일의 효과를 측정할 수 없다.** "주 모델 고정" 조언은 평가 관점에서도 맞다 — 변수를 하나만 바꿔야 한다.
- `AGENT.md`에 비밀값·고객 실데이터를 넣지 않는다. 넣는 순간 그 파일이 유출 경로가 된다.
- 조회수·좋아요는 품질 지표가 아니다. 이 스레드는 6.2만 조회지만 검증된 것은 **절차의 뼈대**뿐이고 "이렇게 하면 잘 된다"는 보장은 없다.

## 참고 링크

**Threads 원문**
- `@yonghanjung` 「AI 에이전트 - 시작」 (2026-02-18) — https://www.threads.com/@yonghanjung/post/DU4n_SojF2r
- `@martinjang_1983` 위임/방임 회고 (2026-11-30) — https://www.threads.com/@martinjang_1983/post/DgUwZGcmkuT
- `@choigpt21` "AI는 마법사가 아니라 인턴" (2026-11-23) — https://www.threads.com/@choigpt21/post/DgEayPwj2nF
- `@gpt_minje` 워크플로 vs 에이전트 판단법 (2026-11-10) — https://www.threads.com/@gpt_minje/post/Dfjv7s1kTRr

**공식 문서·글**
- Anthropic, Building effective agents — https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Effective context engineering for AI agents — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- HumanLayer, 12-Factor Agents — https://www.humanlayer.com/blog/12-factor-agents
- Google Antigravity (본문에서 언급된 도구) — https://antigravity.google

**이 아카이브의 연결 문서**
- 적용 순서: [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)
- 훅 강제: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)
- 승인 범위: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 지시 파일 분량: [`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.9): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 4계층 중 ① 지시 계층 — 로드맵 Phase 0에서 정의 파일을 먼저 만드는 순서
- 🤝 함께 쓰기 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — '하지 않을 일/승인 범위'를 문서 3장으로 고정하는 같은 발상
- 🤝 함께 쓰기 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 파일에 적은 규칙을 훅(exit 2)으로 강제하는 짝
- 🤝 함께 쓰기 (0.7): [에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) — AGENT.md·SKILLS.md 분량 한계의 실측 근거

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md) — 지시 계층 문서는 규칙을 어디에 둘지를, 이 문서는 그 규칙을 언제 지울지를 다룬다
- 🤝 이 문서와 함께 쓰기 (0.7): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](2026-12-02-harness-anatomy-recommendations.md) — 지시 계층은 '규칙·문서' 부품 — 하네스 7개 중 루프·컨텍스트와 맞물린다
- 🤝 이 문서와 함께 쓰기 (0.7): [1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다](2026-12-02-solo-business-rule-files.md) — 위임 3줄·동일 작업 2회 테스트의 원형은 그 문서에 있다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — ① 지시 계층 상세
- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 어느 에이전트가 들어와도 같은 규칙 파일에서 시작하는 지시 계층의 실제 구현
- ↔️ 비교/대안으로 참조함 (0.5): [도구 호출은 실행 전에 "사용자가 시킨 일인가"를 묻는다 — Gemini Semantic governance policies](../00-threads-automation-inbox/2026-12-05-semantic-governance-tool-gate.md) — 지시 계층(프롬프트 규칙)과 실행 계층 게이트 — 프롬프트만으로는 강제되지 않는다

<!-- GRAPH_LINKS_END -->
