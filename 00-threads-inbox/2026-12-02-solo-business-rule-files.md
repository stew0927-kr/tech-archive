# 1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다

<!-- relations
relations:
  - type: depends_on
    target: ../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md
    weight: 1.0
    note: 규칙 파일·MEMORY.md의 분량 상한 — 150줄·500줄 같은 숫자의 근거
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: 결제·전송·삭제는 초안까지만 — 되돌릴 수 없는 행동의 승인 게이트
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.7
    note: '기억하는 곳은 하나'(SSOT)의 구현 형태
  - type: synergy
    target: 2026-12-02-agent-instruction-layer.md
    weight: 0.7
    note: 위임 3줄·동일 작업 2회 테스트의 원형은 그 문서에 있다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.7
    note: 스킬·HITL 패턴을 1인 사업 업무에 배치하는 상위 분류
-->

**날짜** 2026-12-02 · **태그** `#1인기업` `#AI직원` `#규칙파일` `#CLAUDE.md` `#MEMORY.md` `#STATE.md` `#출력계약` `#스킬` `#검토시간` `#Threads`

**한 줄** 에이전트를 늘리면 **내 검토 시간이 늘어난다** → 규칙(`AGENTS.md`)·기억(`MEMORY.md`)·절차(`skills/`)·상태(`STATE.md`) 네 파일로 시작하고, 업무별 출력을 "표 한 장 + 결론 세 줄" 같은 형식으로 고정하며, 검토는 하루 두 번·되돌릴 수 없는 행동은 초안까지만으로 묶는다 · **읽을 때** 개인 업무를 에이전트에게 맡기기 시작할 때, 맡길수록 할 일이 늘어날 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **실무·업무 자동화** 파트 4번(1인 기업·생산성). 화면 캡처 없음. 지시 계층·기억 계층 문서와 겹치는 부분(위임 3줄, 동일 작업 2회 테스트, SSOT)은 **그 문서를 원형으로 두고 여기서는 반복하지 않는다**.

- `@shescoach_` (1인기업가·강사로 보이는 계정) — 2026-11-16 · **조회 527 · 좋아요 22 · 답글 9** — https://www.threads.com/@shescoach_/post/DfzAQCOk7mC
  - 원문: "오늘 Ai 에이전트와 함께한 일 1. 사업분야별 우선순위와 핵심목표 2. 최근 5년간 매출과 마진분석 3. 재고목록정리와 상품코드수정 4. 시스템에 주문장부 작성 5. 자산관리 파일 정리 후 분석 6. 오늘 해야할 글쓰기검토 7. 내일 강의안 점검 / 클로드 에이전트로 직원이 생겨서 그동안 미루고, 놓치고있던 부분들을 빠르게 정리해줘서 좋아. **그만큼 내가 할일도 늘어나지만** 1인기업가에겐 꼭 필요한것 같아^^"
  - **댓글이 이 글의 진짜 본문이다** — 다른 1인 사업자 셋이 각자 규칙을 공개했다.
    - `@dnjstjq0824`: "목록 보니 벌써 '직원'이 아니라 '실무자'네요. ① **숫자·정산(매출·마진·재고·주문장부)은 기준과 순서를 한 파일에 고정**해두고 매번 같은 방식으로 시키기 — 두 번째부터 오차가 확 줄어요 ② 강의안·글은 **'고칠 곳 세 개만, 이유 붙여서'**로 받고 최종 문장은 제가 ③ 아침엔 메일·일정·할 일 **다섯 줄 브리핑**, 저녁엔 오늘 한 일·내일 할 일 정리 ④ **결제·전송·삭제는 초안까지만** ⑤ **같은 지시를 세 번 반복하면 규칙 파일에 한 줄 추가**, 결과는 표 한 장에만 쌓기. 검토는 하루 두 번만."
    - `@hois264`: "결과물 형식을 먼저 고정해두면 검토가 확 빨라지더라고요. 매출·마진은 **'표 한 장 + 결론 세 줄'**, 재고는 **'바뀐 항목만'** … 일곱 개를 다 돌려도 제가 확인하는 시간은 **10분 안쪽**. 대신 글·강의안은 초안만 받고 마지막 문장은 꼭 제가 다듬습니다. **사람 냄새가 빠지면 티가 나서요.**"
    - `@kyk_kyo`: "**'내 할 일이 늘어난다'가 제일 크게 와닿네요** … 리뷰 시간 자체를 줄이는 쪽으로 바꿨어요. ③ 목록 중 3·4번(재고·주문장부)이 제일 위험해서 **'숫자가 안 맞으면 넘어가지 말고 알려줘'**를 꼭 넣어둡니다!"
- **신뢰도 메모** — 원글은 사용 소감에 가깝고 검증된 수치는 없다. 그러나 **댓글 3인의 규칙이 서로 독립적으로 같은 구조**(규칙 파일 고정 / 출력 형식 고정 / 검토 횟수 제한 / 되돌릴 수 없는 행동은 초안까지)에 도달했다는 점이 이 글을 리서치 대상으로 만든다. 아래 방법론은 이 구조를 공식 문서·실제 운영 사례로 검증한 것이다.

## 기술 핵심 요약

### 1) "세션은 대화를 기억하지 않고 파일을 기억한다" — 여섯 칸 골격

1인 사업용 클로드 운영 체계의 대표적인 골격은 대략 여섯 칸이다. **여섯 칸 전체를 그대로 보여주는 것은 Solo, Not Small의 공개 사례**이고(규칙 파일·기억·스킬·번호 폴더·상태 파일·`Do This/`), business-brain은 같은 발상을 `CLAUDE.md`(헌법)·`.claude/rules/`·`skills/`·`hooks`·`decisions/log.md`로, Operator Stack은 `00_SYSTEM/MEMORY.md` 같은 번호 폴더 + 스킬 프로토콜로 각자 조금씩 다르게 구성한다. 공통분모는 **규칙·기억·절차·상태를 파일로 나누고, 반복되는 것은 스킬로**다.

- `CLAUDE.md`(**규칙 파일**): 말투·한계·**허락 없이 절대 하지 말 것**. 예문 그대로: "과제에 필요한 게 하나라도 빠져 있으면 **한 줄로 즉시 말하고** 나에게 요청할 것. 실제 데이터만, 숫자를 지어내지 말 것. 무엇이든 목록에 올리고 내가 '예'라고 하기 전엔 삭제·폐기하지 말 것."
- `MEMORY.md`(**기억**): 짧은 사실 한 줄씩. 상한을 둔다(예: 루트 150줄, 항목당 1~2문장, **같은 세션에서 검증되지 않은 DONE은 쓰지 말 것**).
- `skills/`(**반복 업무 절차**): 한 가지 일을 한 번 잘 써 두는 파일. 수십 개를 두고, 요청에 맞는 스킬을 **작업 전에 한 줄로 먼저 말하게** 한다("이 작업에 쓸 스킬: X, Y, Z").
- `STATE.md`(**상태**): 진행 중 프로젝트마다 1개. "무엇이 결정됐고, 무엇이 대기 중이고, 다음 단계는 무엇인지" — 새 세션이 한 번 읽고 이어받는다.
- **번호 폴더**(00 시스템 ~ 99 아카이브): 파일마다 집이 하나. 루트에 새 폴더를 만들지 않는다.
- `Do This/`(**사람만 할 수 있는 일**): 보낼 파일, 눌러야 할 목록, 붙여넣을 문장. 날짜별 폴더, `LEFT TO DO`/`DONE`, 각 줄에 걸리는 시간과 "끝나고 클로드에게 말할 것".
- 하루 흐름: 단어 하나 입력 → 규칙·기억·상태를 읽고 **한 줄로 어디까지 했는지** 보고 → 스킬 이름 통보 → 내가 초안/결정 → 모든 답변이 **`You need to do / Already handled / Critical`** 세 제목으로 끝남.

### 2) 왜 파일로 나눠야 하나 — 컨텍스트 비용(공식 문서)

Anthropic의 Agent Skills 문서가 이 구조의 경제성을 설명한다. **3단계 점진 공개**: ① 메타데이터(`name`+`description`, 스킬당 약 100토큰)는 항상 로드 ② `SKILL.md` 본문(5k 토큰 이하)은 **트리거될 때만** ③ 참고 파일·스크립트는 필요할 때만. 그래서 스킬 100개를 깔아도 유휴 시 비용이 거의 없고, 본문은 **500줄 이하**로 유지하고 넘으면 파일을 쪼개라. `description`이 곧 검색 키이므로 "무엇을 하는지 + 언제 쓰는지"를 3인칭으로 쓴다. — https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

→ **"규칙 파일은 짧게, 절차는 스킬로, 세부는 필요할 때"**가 규칙 파일이 200줄을 넘지 않아야 하는 이유다(분량 실측은 [`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md)).

### 3) 말이 아니라 코드로 강제 — business-brain 저장소의 설계

- `CLAUDE.md` = 헌법(역할·최우선순위·**하드 게이트**·문서 우선순위), 항상 로드되는 토큰은 전부 품질 비용으로 간주해 **코드처럼 리뷰**.
- `.claude/rules/learned-rules.md` = **교정이 쌓이는 자산**. 내가 준 모든 교정을 "훅 / 스크립트 / 스킬 수정 / 1~3줄 규칙" 중 어디로 보낼지 라우팅. 6개월 뒤 이 파일이 "같은 실수를 반복하지 않게" 만든다.
- `tools/hooks/` = **결정적 가드레일**(예: 배포 가드가 위험 명령을 **코드로** 차단). "에이전트는 훅과 협상할 수 없다."
- `decisions/log.md` = append-only 결정 기록(`날짜 | 결정 | 이유 | 맥락`). 대체된 결정은 지우지 않고 표시.
- **WAT 분리**: Workflow(SOP, 마크다운) / Tool(결정적 스크립트) / Agent(그 사이의 유연한 추론). **"매번 똑같이 일어나야 하는 것은 프롬프트가 아니라 코드다."**

— https://github.com/BenPrem/business-brain

### 4) 1인 사업자의 실제 실패 모드

세 댓글이 같은 지점을 찌른다: **에이전트를 늘리면 내 검토 시간이 늘어난다.** 해법도 셋이 같다: ① 출력 형식 고정(표 한 장 + 결론 세 줄) ② 검토를 하루 두 번으로 제한 ③ 되돌릴 수 없는 행동(결제·전송·삭제)은 초안까지만. 그리고 **위험한 업무(숫자)에는 "틀리면 멈추고 알려라"를 명시**한다 — 이 한 줄이 조용한 오류를 막는 가장 싼 장치다.

### 5) 역할 분할에 대한 반론

`@kingezv`(2026-11-28경)는 "AI를 재무 봇·기획 봇·일정 봇으로 쪼개고 매니저 봇을 두라"는 조언을 정면으로 반박한다: 방이 나뉘면 **내 머릿속에서 라우팅**을 해야 하고, 매니저 봇이 요약 전달하다 숫자를 빠뜨린다. "기억하는 곳은 반드시 하나여야 한다(SSOT)." — 역할 분할은 조직도 모방이 아니라 **내 라우팅 노동을 사는 것**이라는 경고. 상세는 [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md).

## 에이전트 적용 방안

**→ 그래서 우리는 (Pickle·Hermes를 'AI 직원'으로 쓸 때)**

1. **파일 4개로 시작한다.** ① 규칙(`AGENTS.md`/`CLAUDE.md`) — 말투, 금지 행동(허락 없이 발송·결제·삭제 금지), 데이터가 없으면 **한 줄로 즉시 요청** ② 기억(`MEMORY.md`) — 항목당 1~2문장, 상한 명시 ③ 절차(`skills/<업무>/SKILL.md`) — 이미 있는 스킬 체계를 그대로 ④ 상태(`STATE.md`) — 프로젝트별 "결정/대기/다음". 이 넷이 없으면 매 대화가 첫날로 돌아간다.
2. **출력 계약을 정한다.** 업무별로 "표 한 장 + 결론 세 줄", "바뀐 항목만", "고칠 곳 세 개 + 이유"처럼 **형식을 고정**하면 검토 시간이 10분 안쪽으로 떨어진다(댓글 실측). 형식이 없는 자유 서술은 검토를 무한정 늘린다.
3. **검토를 시간표에 묶는다.** 하루 두 번(아침·저녁)만. 이건 병목 문서의 WIP 상한과 같은 원리의 개인판이다 — 검토 용량을 정해 두고 그 안에 들어오게 만든다.
4. **되돌릴 수 없는 행동은 초안까지.** 결제·전송·삭제·외부 발급은 항상 승인 카드로. 이 한 줄이 "AI 직원"과 "사고"를 가른다.
5. **위임 품질 테스트(3줄).** 새 업무를 맡기기 전에 ① **끝났다고 판정하는 조건** ② **틀린 예시 하나** ③ **애매하면 멈출 지점**을 파일로 남기고, **새 대화에서 같은 일을 한 번 더 시켜 본다** — 결과가 거의 같으면 기준이 문서에 있는 것이다(원형: [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md)).
6. **교정을 자산으로.** 같은 지시를 세 번 반복하고 있다면 그건 규칙 파일에 한 줄 들어갈 신호다. 이 라우팅을 `learned-rules.md`처럼 **한 파일에 모아** 두면 6개월 뒤 에이전트가 내 일하는 방식을 실제로 배운다.

**주의점**

- **파일이 늘면 관리 비용이 는다.** 1인 구조에서 상한이 없으면 "규칙을 정리하는 일"이 새로운 잡무가 된다. 150줄·500줄 같은 **숫자 상한**을 지킬 것.
- **역할별 봇 분할은 신중히.** 대화가 하나면 맥락이 자동으로 쌓이지만, 방을 나누면 라우팅·요약 손실이 생긴다. 나눌 기준은 "데이터 접근 권한이 다를 때"이지 "역할이 다를 때"가 아니다.
- **'내 할 일이 늘어난다'는 정상이고, 그게 문제다.** 자동화의 목표를 "일 줄이기"로 잡으면 실패하고, "**검토 시간 줄이기 + 미뤄 둔 일 꺼내기**"로 잡으면 성공한다(원글도 "그만큼 내가 할 일도 늘어나지만"이라고 인정한다).
- 댓글의 수치(10분, 하루 두 번)는 각자 사업 규모의 값이다. **우리 업무량으로 다시 재서 정할 것.**

## 참고 링크

**Threads 원문**
- `@shescoach_` AI 에이전트와 함께한 일 7개 (2026-11-16) — https://www.threads.com/@shescoach_/post/DfzAQCOk7mC
- `@martinjang_1983` 위임/방임 회고 (2026-11-30) — https://www.threads.com/@martinjang_1983/post/DgUwZGcmkuT
- `@songlife2026` 운영의 경계 (2026-11-27) — https://www.threads.com/@songlife2026/post/DgOcGUoDOyz
- `@inhyukworld` "에이전틱 플로우 사기꾼들" — 반대편 검증 기준 4징후(① 시각적 것만 강조 ② 목표 없이 역할만 ③ 얼마나 잘하는지 안 보여줌 ④ "알아서 된다"만 강조) (2026-10-25) — https://www.threads.com/@inhyukworld/post/De7QLpBkjNC

**1인 사업 운영 체계**
- Solo, Not Small, "How I Run a One-Person Business With AI" — https://solonotsmall.com/one-person-business/run-it-with-ai/
- business-brain (CLAUDE.md·rules·skills·hooks 구조) — https://github.com/BenPrem/business-brain
- Operator Stack, "Business Operating System with Claude" — https://zbdos.com/blog/build-business-os-with-claude/
- Anthropic, Agent Skills 개요 — https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Anthropic, Agent Skills 작성 모범 사례 — https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices

**이 아카이브의 연결 문서**
- 지침 파일 분량: [`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md)
- 승인 게이트: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 공용 기억: [`basic-memory-mcp`](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) — 규칙 파일·MEMORY.md의 분량 상한 — 150줄·500줄 같은 숫자의 근거
- 🛡️ 안전장치 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 결제·전송·삭제는 초안까지만 — 되돌릴 수 없는 행동의 승인 게이트
- 🤝 함께 쓰기 (0.7): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](2026-12-02-agent-instruction-layer.md) — 위임 3줄·동일 작업 2회 테스트의 원형은 그 문서에 있다
- 🤝 함께 쓰기 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — '기억하는 곳은 하나'(SSOT)의 구현 형태
- 🤝 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 스킬·HITL 패턴을 1인 사업 업무에 배치하는 상위 분류

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 규칙·기억·상태를 폴더마다 파일로 두는 7종 표준 파일과 같은 계열

<!-- GRAPH_LINKS_END -->
