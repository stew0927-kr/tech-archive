# 결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode

<!-- relations
relations:
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 훅 1개를 '라이브러리'로 관리하고 실패 시 닫히게 만드는 확장
  - type: synergy
    target: 2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.8
    note: 실행 계층의 L0~L2·zero-secrets를 실제 권한 계산·샌드박스로 구체화
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.7
    note: 되돌릴 수 없는 행동을 승인 게이트 앞에서 코드로 막는 안전장치
  - type: guards
    target: 2026-12-02-agent-governance-registry.md
    weight: 0.7
    note: 무인 실행 에이전트 대장의 '중단 조건'을 훅 실패 동작과 맞춘다
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: Code Mode의 승인 층 변화 — MCP 쪽 조사와 에이전트 루프 쪽 조사의 접점
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#훅` `#게이팅` `#onFailure` `#샌드박스` `#deny규칙` `#CodeMode` `#자동모드` `#CHANGELOG`

**한 줄** "프롬프트 대신 코드로 강제"는 **훅을 걸었다**와 **훅이 실제로 막는다**가 다르다 — Claude Code 훅은 5종 핸들러 중 3종이 결정론적이고, **`onFailure`를 안 걸면 스크립트가 깨지는 순간 가드가 조용히 열리며**, 2.1.321은 경로·호스트·모드 **계산 실수**로 뚫린 권한 누수 4건을 고쳤다 → **막는 것은 command/http/mcp_tool로, 판단만 prompt/agent로; 경로는 정규화 후, 호스트는 리다이렉트 후, 모드는 실행 시점 값으로** · **읽을 때** 무인 실행·자동 모드를 켜기 전, 훅을 처음 설계할 때, Code Mode를 검토할 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 하네스 담론 6건의 3·4·6번. Claude Code Hooks reference·CHANGELOG·sandboxing 문서로 교차 검증했다. 화면 캡처 없음.

**@rodrigopdias.dev** (2026-11-26 무렵 · 조회 416) — https://www.threads.com/@rodrigopdias.dev/post/DgLhu1rD8yL

> "A Claude Code hook has **3 parts**: event(언제), matcher(무엇에), handler(무엇이 실행). **5 handler types**: `command`, `http`, `mcp_tool` — your own code runs, so it's **deterministic**; `prompt`, `agent` — a model decides, for judgment calls."
> "**If you can write it as an if, don't pay a model to decide it.**"
> "All of mine are command hooks, in TypeScript. Tip: **compile them to JavaScript first. My shell commands went from waiting 2.7 s on hooks to 0.6 s.**"
> 자기 훅 예: "block commands that can't be undone, like wiping files, **keep the agent inside the project** it's working on, and **log every action** … Most came from a mistake I didn't want to see twice."
> 운영 방식: "Per project, installed from one place. I built my own harness with the hooks inside, **versioned like a library** … **A check flags any project where someone changed the installed copy by hand**, so the next update doesn't quietly overwrite it."

답글:

- `@hikari06_17`: "hooks that only add context **always exit 0**, so a broken one never blocks work. **blocking is only for the stuff thats truly not allowed**" → `@rodrigopdias.dev`: "**context hooks fail open, blocking guards fail closed. A broken guard should stop the action, not wave it through.**"
- `@ai.lounge.ai`: "**One hook that blocks is worth ten instructions asking nicely.**"
- `@yukichi.emotisa`: "Deterministic checks first, model only where judgement is actually needed" — 자기 Hermes는 판단만 모델에, 루틴은 무료 티어(Cloudflare Workers AI)로 돌려 "inference was $0 last month"라고 주장(⚠️ 자기 보고).

**@basset.guendouz** (2026-11-11) — https://www.threads.com/@basset.guendouz/post/DflCT67nWnp

> "Claude Code 2.1.321 shipped on Nov 9 with a long list of fixes. **Three matter if your agent runs on its own**: 1. MCP sign-in could send **refresh tokens to another host** when a server redirected. 2. A **read-only Bash command could run outside the sandbox** without a prompt. 3. **Deny rules missed files that `cp` or `mv` wrote into a folder.** If you leave sessions in auto mode, **update first.**"

**Code Mode를 둘러싼 글** (2026-11-23~24)

- `@abusalem_411`: "Claude Code 2.1.323 adds Code Mode, an experimental opt-in, off by default. … Claude writes JavaScript that makes several tool calls in one step." — https://www.threads.com/@abusalem_411/post/DgFrnSQEeE5
- `@ivastintech`: "In auto mode **the classifier reviews that code, not each call**, and **can't see values computed at run time**, like a path from search output. Anthropic's docs: keep rules or hooks for calls you must control. Mine: 1. deny and ask rules 2. a **PreToolUse hook on REPL, reading `tool_input.code`**" — https://www.threads.com/@ivastintech/post/DgD72y1Dw3H
- `@nik_kale12`: "Each tool call in the code **still goes through your deny and ask rules and PreToolUse hooks, under the tool's usual name**." — https://www.threads.com/@nik_kale12/post/DgD_SYUGXXj

## 기술 핵심 요약

### 1) 훅 5종 핸들러 — 공식 문서로 확인

Claude Code **Hooks reference** (https://code.claude.com/docs/en/hooks): "Each object in the inner `hooks` array is a hook handler: the shell command, HTTP endpoint, MCP tool, LLM prompt, or agent that runs when the matcher matches. **There are five types**":

| 타입 | 무엇이 실행되나 | 결정성 | 비용/지연 |
|---|---|---|---|
| `command` | 셸 스크립트(stdin JSON, exit code/JSON으로 응답) | **결정론적** | 프로세스 스폰(가장 빠름) |
| `http` | 이벤트 JSON을 POST | **결정론적**(서버 로직) | 네트워크 |
| `mcp_tool` | MCP 서버의 툴 호출 | **결정론적**(툴이 결정) | 서버 상태 의존 |
| `prompt` | Claude 단일 턴 평가 | 확률적 | 모델 콜 |
| `agent` | 서브에이전트(Read/Grep/Glob 사용) | 확률적 | 가장 무거움(실험적) |

- 매칭된 훅은 **병렬 실행**, `prompt`/`agent`가 12개를 넘으면 12개씩 배치. `if` 조건으로 **프로세스 스폰 전에** 걸러낼 수 있다(`"if": "Bash(rm *)"`).

### 2) "조용히 통과"하는 기본값 — 여기가 핵심

- 공식 문서: "**On most events, when a hook fails or times out, Claude Code still carries out the action.** A policy hook with a wrong path or a crashing script then lets everything through. To block the action instead, set **`\"onFailure\": \"block\"`** on a `command`, `http`, or `mcp_tool` hook. Requires Claude Code v2.1.295 or later."
- exit code 표: `exit 0` + 유효 JSON = 성공 / `exit 2` = **차단(블로킹 오류)** / 그 외 = **비블로킹 오류(→ 실행 진행)**.
- `PreToolUse`의 미묘한 규칙: "The hook can deny the call, but **staying silent doesn't approve it**" — 침묵은 승인이 아니고, 동시에 **거부도 아니다**(정상 권한 흐름으로 감).
- 즉 **"가드"를 만들었는데 `onFailure`를 안 걸면, 스크립트가 깨지는 순간 가드가 사라진다.** 커뮤니티의 "a guard that quietly lets things through is worse than no guard"가 정확히 이 기본값을 말한다.

### 3) 스킬 로딩 시점의 게이트 — 2.1.332

- CHANGELOG 2.1.332: "Added skills from MCP servers (beta)… **Added a `PreSkillShellCommand` hook event that can refuse a skill or command's inline shell commands as it loads**".
- 의미: 남이 만든 스킬(특히 MCP 서버가 제공)을 로드할 때, **스킬 안에 박힌 셸 명령을 실행 전에 거부**할 수 있다. `@electrichead.ai`: "If you load skills you didn't write, the hook is the part to read." — https://www.threads.com/@electrichead.ai/post/DgLeaxgj1P9
- **훅 출력이 매우 크면 2.1.332에서 약 5만 자 초과분이 잘린다** → 컨텍스트 주입형 훅은 잘림을 전제로 설계한다.

### 4) 정책은 코드가 아니라 데이터로 — 논문 권고 11

- "**codify safety rules as data or dedicated policy files rather than as imperative code** — and if you support a YOLO mode, **keep a floor beneath it**."
- 사례: Codex의 **Starlark execpolicy**(규칙 안에 `match`/`not_match` 예제를 넣고 **파싱 시점에 검증**), Claude Code의 `PreToolUse` 훅, Gemini CLI의 모드별 TOML, OpenCode의 last-match-wins. **Hermes의 교훈**: 12개 하드라인 패턴이 `--yolo`에서도 살아남고, **우회 플래그를 모듈 import 시점에 동결**한다.

### 5) 2.1.321이 고친 권한 누수 4건

같은 릴리스에서 자율 실행과 직결되는 항목(게시글은 3개만 골랐다):

1. "Fixed MCP OAuth requests **sending secrets such as refresh tokens to another host when a server redirected them**" — OAuth 리다이렉트를 따라가며 **다른 호스트로 토큰을 보냈다**.
2. "Fixed a case where a **read-only Bash command ran outside the sandbox without a permission prompt**" — 읽기 전용으로 분류된 명령이 **샌드박스 밖에서 무프롬프트** 실행.
3. "Fixed a case where **Bash permission checks judged a file write from the wrong folder** and didn't prompt" — 쓰기 대상 폴더를 잘못 판정해 **프롬프트 없이 통과**.
4. "Fixed **deny rules and protected-file prompts not applying to the file that a `cp` or `mv` into a directory writes**" — `cp`/`mv`로 디렉터리에 **새로 생긴 파일**에는 deny 규칙이 안 걸렸다.

→ 네 가지의 공통 구조: **정적 규칙(deny/allow)은 "경로·호스트·모드"를 계산하는 지점에서 계산 실수 하나로 뚫린다.**

### 6) Claude Code의 3층 권한 구조 — 논문 §10.1

- **Layer 3** 상호작용 다이얼로그(승인/거부/편집) — 가장 느리고 가장 신뢰.
- **Layer 2** LLM 기반 권한 분류기(allow/ask/deny).
- **Layer 1** 정적 훅 규칙(`PreToolUse` 패턴 매칭) — 가장 빠르고 컨텍스트 소모 없음.
- **백그라운드·포크된 서브에이전트는 Layer 1–2만** 쓸 수 있고, 승인 프롬프트는 **거부로 해소**된다. 거부 횟수를 세다가 **N회 이후 프롬프트로 폴백**.
- → **무인 실행에서 Layer 3가 없다는 것 = "물어볼 사람이 없다"는 것.** 그래서 Layer 1이 실질적 마지막 방어선이다(`onFailure:"block"`이 여기 붙는다).

### 7) Codex의 4층 + OS 샌드박스 / Claude Code 샌드박스의 실제 형태

- **Codex**: Layer 1 **Starlark 실행 정책**(`prefix_rule(pattern=[...], decision="allow|prompt|forbidden", match=[...], not_match=[...])`), Layer 2 LLM 승인 리뷰어, Layer 3 승인 UX, Layer 4 **3플랫폼 OS 샌드박스**(Linux Bubblewrap, macOS Seatbelt, Windows restricted tokens).
- **Claude Code sandboxing**: "Claude Code builds the sandbox on the open source **`@anthropic-ai/sandbox-runtime`** package." **네트워크 허용목록(allowlist)** 기반: 승인한 호스트만 egress. 샌드박스 밖에서 도는 것이 남아 있으므로(문서의 "What runs outside the sandbox"), "샌드박스 켰다"로 끝내지 말고 **무엇이 밖에 있는지** 확인해야 한다.

### 8) Code Mode — 한 번에 여러 툴, 승인은 한 겹 얇아진다

Claude Code **Code Mode** 문서(https://code.claude.com/docs/en/code-mode):

- "Code Mode is **experimental and off by default**. It may change or be removed in any release." 활성화: `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`(v2.1.323+, 프로젝트 설정에서는 무시 → **클론한 저장소가 켤 수 없다**).
- 동작: Claude가 JS를 쓰고 세션에서 실행. `$\`rg -l ...\``로 검색 → 결과를 다음 호출에 사용 → 마지막 줄이 Claude에게 반환. 대화에는 **툴 콜은 보이고 코드는 안 보인다**(`Ctrl+O`로 transcript viewer에서 확인).
- **권한**: "To control tool calls in the code, write `deny` and `ask` permission rules and `PreToolUse` hooks under the tool's usual name" + "**a classifier reviews each piece of code before it runs, not each tool call. It doesn't see values computed at run time**, such as a path taken from search output, so **keep rules or hooks for calls you must control**."
- **한계**: 코드 실행은 **10분** 후 중단, Remote Control·Claude in Chrome·computer use **사용 불가**, Code Mode 세션은 Code Mode로만 재개, 게이트웨이 경유 불가, 훅 동작이 다름.
- CHANGELOG 후속 수정: 2.1.334 "Fixed Code Mode **counting a script's tool calls toward the context size, which caused early compaction**" / "Fixed some cases of Code Mode scripts **overwriting an outside edit of a file after `/compact`**".

| 질문 | 기존(툴 1개씩) | Code Mode |
|---|---|---|
| 승인 단위 | **호출 1건** | **코드 덩어리 1개** |
| 분류기가 보는 것 | 각 호출의 인자 | **코드 텍스트** |
| 런타임 계산 값 | 인자에 그대로 보임 | **안 보임**(검색 결과에서 뽑은 경로 등) |
| deny/ask 규칙 | 호출마다 적용 | **여전히 적용**(툴 이름 기준) |
| PreToolUse 훅 | 호출마다 | **여전히 적용** + `REPL` 훅으로 `tool_input.code` 검사 가능 |
| 사람이 읽는 것 | 호출 로그 | **코드**(transcript viewer) |

## 에이전트 적용 방안

### A. 우리 규칙을 "훅 후보"로 분류하기 (프롬프트 → 코드)

| 지금 프롬프트/스킬에 있는 규칙 | 성격 | 옮길 곳 | 실패 시 |
|---|---|---|---|
| "발행·결제 전 승인" | **가드** | `PreToolUse` command 훅(도구명 매칭) + `onFailure:"block"` | **닫힘(차단)** |
| "프로젝트 밖 파일 수정 금지" | 가드 | 경로 정규화 후 프로젝트 루트 검사 | 닫힘 |
| "삭제·rm -rf 금지" | 가드 | 명령 파싱 후 deny | 닫힘 |
| "작업 전 최신 대시보드 조회" | **컨텍스트 주입** | `UserPromptSubmit` 훅 stdout | **열림(exit 0)** |
| "모든 도구 호출 로그" | 관측 | `PostToolUse` 훅(비동기) | 열림 |
| "이모지·금지 표현 제거" | 판단 아님 | command 훅(정규식) | 열림 |

**원칙 한 줄**: **막는 것은 command/http/mcp_tool로, 판단만 prompt/agent로.** 판단이 필요 없다면 모델 콜을 쓰지 않는다.

### B. 훅을 "라이브러리"로 관리

1. 훅을 **한 저장소**에서만 수정하고, 각 프로젝트는 **버전 핀**으로 설치.
2. 설치본이 손으로 바뀌면 **체크가 플래그**하고, 다음 업데이트가 덮어쓰기 전에 알린다.
3. 훅마다 `owner`, `왜 있나(어떤 사고에서 나왔나)`, `실패 시 동작`, `지연(ms)`을 메타로 남긴다.

### C. Hermes 쪽 대응

- 지금 있는 `pre_gateway_dispatch` 훅은 **컨텍스트 주입형**이다 → **fail-open이 맞다**. 차단이 필요한 규칙은 **별도 가드**로 분리.
- 신규 가드 3종(권장): ① 발행/결제 도구 **차단형** ② 프로젝트 밖 쓰기 차단 ③ 외부 스킬 로드 시 인라인 셸 명령 거부(`PreSkillShellCommand`에 해당하는 자리).

### D. 무인 실행 체크리스트

| 항목 | 확인 질문 | 조치 |
|---|---|---|
| **버전** | 무인 실행 호스트가 2.1.321 이상인가 | 핀 + "보안 패치 릴리스는 자동 반영" 예외 |
| **deny 규칙 커버리지** | `cp`/`mv`로 **새로 생기는 파일**까지 덮나 | 규칙을 "쓰기 대상 경로" 기준으로 재작성 |
| **읽기 전용 ≠ 무해** | read-only 명령이 샌드박스 밖에서 도나 | 샌드박스 강제 확인 |
| **MCP OAuth** | 리다이렉트 시 토큰이 다른 호스트로 가나 | 2.1.321+ 확인, MCP 서버 allowlist |
| **egress** | 에이전트가 어디로 나갈 수 있나 | 호스트 allowlist, 기본 차단 |
| **승인 계층** | 무인 실행에 Layer 3가 없는데 Layer 1이 실효적인가 | 가드 `onFailure:"block"` + 실패 로그 |

### E. "경계는 계산이다" — 규칙을 데이터로 옮길 때의 3원칙

1. **경로는 정규화 후 비교**(symlink·`..`·대소문자·UNC/WSL 경로). 2.1.321의 3·4번이 정확히 이 계산의 실패다.
2. **호스트는 리다이렉트 후에 판정**(OAuth·MCP). 초기 URL만 보면 뚫린다.
3. **모드는 실행 시점의 실제 모드로 판정**(read-only 플래그 ≠ 샌드박스). "분류기 통과"와 "샌드박스 안"은 다른 층.

### F. Code Mode — 쓸 곳과 아닌 곳, 켠다면 최소 안전장치

| 작업 | 적합? | 이유 |
|---|---|---|
| 여러 파일에 같은 변경 반복 | ✅ | 코드 한 덩어리로 루프 |
| 검색 결과를 필터링한 뒤 읽기 | ✅ | 런타임 값으로 다음 호출 구성 |
| 독립 명령 병렬 실행 | ✅ | 지연 단축 |
| **발행·결제·삭제** | ❌ | 승인 단위가 커지고 런타임 값이 안 보임 |
| 무인 스케줄 실행 | ❌(현재) | 실험 기능 + 10분 제한 + 재개 제약 |
| 디버깅이 필요한 실패 | ❌ | 코드가 대화에 안 보임(뷰어 필요) |

1. **deny/ask 규칙을 "툴 이름" 기준으로 재점검**(코드 안에서도 같은 이름으로 적용됨).
2. **`REPL`에 `PreToolUse` 훅**을 걸어 `tool_input.code`를 검사(금지 패턴: `rm -rf`, 프로젝트 밖 경로, 시크릿 읽기, 네트워크 호출).
3. **세션 로그에 코드 전문 저장**(transcript viewer는 사람이 볼 때만; 사후 감사에는 파일이 필요).

**주의점**

- **보안 패치를 피하려고 버전을 오래 묶지 말 것.** "기능 릴리스는 핀, 보안 릴리스는 자동"으로 **두 갈래**를 만든다.
- **YOLO/자동 모드를 "편해서" 기본값으로 두지 말 것.** 논문 권고 11: YOLO를 두더라도 **바닥(floor) 12줄**은 남긴다.
- **"프롬프트에 적었으니 안전"이라고 보고하지 말 것.** 이 사례의 4건은 모두 **프롬프트가 아니라 코드 경로**의 문제였다.
- **"자동 모드니까 분류기가 다 본다"고 믿지 말 것.** Code Mode 문서가 명시한다: 분류기는 **코드**를 보고 **런타임 값은 못 본다**.
- 훅 지연은 실제 비용이다(게시글 주장: TS 직접 실행 2.7s → JS 컴파일 후 0.6s).

## 참고 링크

**Threads**
- @rodrigopdias.dev 훅 5종 (2026-11-26경) — https://www.threads.com/@rodrigopdias.dev/post/DgLhu1rD8yL
- @electrichead.ai PreSkillShellCommand (2026-11-26경) — https://www.threads.com/@electrichead.ai/post/DgLeaxgj1P9
- @basset.guendouz 2.1.321 권한 누수 (2026-11-11) — https://www.threads.com/@basset.guendouz/post/DflCT67nWnp
- @abusalem_411 · @ivastintech · @nik_kale12 Code Mode (2026-11-23~24) — https://www.threads.com/@abusalem_411/post/DgFrnSQEeE5 · https://www.threads.com/@ivastintech/post/DgD72y1Dw3H · https://www.threads.com/@nik_kale12/post/DgD_SYUGXXj

**1차**
- Claude Code Hooks reference — https://code.claude.com/docs/en/hooks
- Claude Code Sandboxing — https://code.claude.com/docs/en/sandboxing · `@anthropic-ai/sandbox-runtime` — https://github.com/anthropics/sandbox-runtime
- Claude Code Permissions — https://code.claude.com/docs/en/permissions
- Claude Code Code Mode — https://code.claude.com/docs/en/code-mode
- Claude Code CHANGELOG 2.1.321·2.1.332·2.1.333·2.1.334 — https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md
- arXiv:2609.00006 §10.1–10.2, 권고 10·11 — https://arxiv.org/abs/2609.00006

**이 아카이브의 연결 문서**
- 훅 하네스: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)
- 실행 계층: [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md)
- 승인 범위: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- Code Mode(MCP): [`mcp-code-mode`](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 훅 1개를 '라이브러리'로 관리하고 실패 시 닫히게 만드는 확장
- 🤝 함께 쓰기 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — 실행 계층의 L0~L2·zero-secrets를 실제 권한 계산·샌드박스로 구체화
- 🛡️ 안전장치 (0.7): [에이전트 거버넌스 — 대장·중단 조건·비용 한도·섀도 탐지](2026-12-02-agent-governance-registry.md) — 무인 실행 에이전트 대장의 '중단 조건'을 훅 실패 동작과 맞춘다
- 🛡️ 안전장치 (0.7): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 되돌릴 수 없는 행동을 승인 게이트 앞에서 코드로 막는 안전장치
- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — Code Mode의 승인 층 변화 — MCP 쪽 조사와 에이전트 루프 쪽 조사의 접점

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](../00-threads-automation-inbox/2026-12-04-claude-code-hooks-selective.md) — '결정론적 게이트'를 훅 이벤트·JSON 응답으로 구현하는 실제 레퍼런스
- 🤝 이 문서와 함께 쓰기 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](../00-threads-automation-inbox/2026-12-04-done-line-rollback.md) — 완료 조건을 기계적으로 강제하는 Stop hook·권한 deny가 이 문서의 실행 층
- 🤝 이 문서와 함께 쓰기 (0.7): [도구 호출은 실행 전에 "사용자가 시킨 일인가"를 묻는다 — Gemini Semantic governance policies](../00-threads-automation-inbox/2026-12-05-semantic-governance-tool-gate.md) — 실행 직전 게이트라는 발상이 같다 — 이 문서는 그 게이트가 무엇을 판정하는지를 벤치마크로 보여준다
- 🤝 이 문서와 함께 쓰기 (0.5): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](../00-threads-automation-inbox/2026-12-04-pr-link-html-ci-gate.md) — LLM 없이 규칙으로 잡을 수 있는 검사를 먼저 CI로 옮기는 원칙
- ↔️ 비교/대안으로 참조함 (0.5): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](../00-threads-automation-inbox/2026-12-04-claude-security-ci-gate.md) — LLM 스캔 대신 SQL·rm 같은 위험 명령을 규칙으로 막는 결정론적 게이트와 역할이 다르다

<!-- GRAPH_LINKS_END -->
