# Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩

<!-- relations
relations:
  - type: alternative
    target: 2026-11-30-claude-code-34-plugins.md
    weight: 0.5
    note: 같은 '클로드 코드에 무엇을 붙일까'를 34개 목록에서 골라 하나씩 붙이는 방식 vs ECC 한 팩을 통째로(또는 스킬만 발췌해) 붙이는 방식
  - type: alternative
    target: ../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md
    weight: 0.6
    note: ECC는 규칙·훅·서브에이전트를 '더하는' 쪽 — 안티패턴 9종은 '덜어내는' 쪽이라 같은 주제의 반대 방향
  - type: guards
    target: 2026-11-30-claude-code-local-limit-switch.md
    weight: 0.8
    note: ECC 풀 설치는 세션 시작 컨텍스트와 모델 호출 수를 늘린다 — 5시간/주간 한도가 먼저 바닥날 때 작업을 잇는 안전선
  - type: guards
    target: ../00-threads-automation-inbox/2026-12-04-claude-code-hooks-selective.md
    weight: 0.8
    note: ECC는 훅 프로필·환경변수로 훅을 켜고 끄게 해 준다 — '34개 중 값어치 있는 4개만'이라는 기준을 ECC 훅에 그대로 적용
  - type: synergy
    target: 2026-11-15-skills-install-paths.md
    weight: 0.7
    note: ECC에서 원하는 스킬만 뽑아 넣을 목적지가 이 문서의 설치 경로(~/.claude/skills vs 프로젝트 .claude/skills, 중첩 금지)
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.7
    note: 둘 다 '승인된 의도 안에서만 구현'을 훅·규칙·에이전트로 강제하는 하네스 — 작업 순서 규약과 훅/프롬프트 역할 분리를 서로 참고
-->

**날짜** 2026-12-12 · **태그** `#ECC` `#EverythingClaudeCode` `#ClaudeCode` `#하네스` `#스킬` `#instincts` `#AgentShield` `#플러그인` `#agent-toolkit`

**한 줄** `affaan-m/ECC`(Everything Claude Code, MIT, 2026-12-12 조회 **별 321,265·포크 47,043**, 최신 **2.2.3**)는 `plan → test → implement → review → verify → remember → improve` 루프를 **에이전트 72 · 스킬 328 · 명령 99 · 훅 · instincts(학습된 습관) · AgentShield(보안 스캐너)** 로 미리 만들어 `ecc@ecc` 플러그인 하나로 설치하는 **종합 하네스 팩**이고, OSS는 영구 무료지만 **ECC Pro($19/seat/mo)** 는 비공개 레포용 호스팅 GitHub App이다 — 우리 `agent-toolkit`(`guarded-step`·`dev-gate`·`hobble-audit`)·기존 훅과 **역할이 절반쯤 겹치고**, 통째로 깔면 세션 시작 컨텍스트와 모델 호출이 늘어 **Claude 5시간/주간 한도를 먼저 먹으므로** 지금은 *스킬 발췌*와 *AgentShield 단발 실행*만 값이 있다 · **읽을 때** "이 하네스 팩 통째로 깔까", "328개 스킬 중 내 작업용만 골라 쓰려면", "에이전트 설정 자체의 보안을 점검하고 싶다", "우리 agent-toolkit과 뭐가 겹치나"를 판단할 때

## 원본 질문 & 캡처

"ECC(Everything Claude Code)라는 게 별 30만 넘는다는데, 이게 뭐고 우리 환경(윈도우 PC + 클로드 코드 + Hermes + `agent-toolkit`)에 어떻게 쓸 수 있나"를 정리해 달라는 요청으로 만든 문서다. 스레드에서 본 소개 글을 계기로 들어왔고, **이번 요청에는 캡처가 없다.**

확인 시점은 **2026-12-12**이며, 수치는 그날 GitHub 저장소 페이지·`ecc.tools` 가격 페이지·npm 페이지에서 직접 읽었다. 저장소 **생성 2026-01-18**, 최신 릴리스 **2.2.3(2026-10-01)**, 오픈 이슈 308개, 최상위 기여자 `affaan-m`(1,780)·`haelyra`(974). 스타·포크는 이 저장소가 "하루 만에 30만"이 아니라 **2026년 한 해 동안 쌓인 값**이다.

## 기술 핵심 요약

### 1) 정체 — 한 표

| 항목 | 값 |
|---|---|
| 저장소 | https://github.com/affaan-m/ECC (홈페이지 https://ecc.tools) |
| 라이선스 | **MIT** — "OSS는 영구 무료"(README 원문). 유료는 호스팅 GitHub App 쪽 |
| 최신 버전 | **2.2.3**(2026-10-01). npm `ecc-universal`이 이 버전을 따라간다 |
| 규모 | **에이전트 72 · 스킬 328 · 명령 99**(구 슬래시 명령 호환 shim) + 훅·규칙·기억 런타임 |
| 한 줄 정의 | "에이전트가 코드는 쓰는데, ECC는 그 위에 **계획·검증·리뷰·기억·개선의 공정**을 깔아 준다" |
| 배포 이름 3개 | GitHub `affaan-m/ECC` / 클로드 마켓플레이스·플러그인 `ecc@ecc` / npm `ecc-universal` — **서로 바꿔 쓸 수 없다**(README가 명시) |
| 요구사항 | Node.js **18+**, Claude Code **2.1+**, `git` (플러그인 경로) |

### 2) 파는 것은 기능 목록이 아니라 '루프'다

README가 제일 앞에 두는 문장이 이 루프다.

```text
plan -> test -> implement -> review -> verify -> remember -> improve
```

이걸 프롬프트로 매번 부탁하는 대신 **한 번 설치해 에이전트의 작업 방식으로 박아 두는 것**이 제품의 핵심이다. 그래서 구성 요소를 "무엇을 하는가"보다 "**어느 층인가**"로 나눠 놓았다.

| 층 | ECC의 것 | 컨텍스트에 언제 들어오나 |
|---|---|---|
| 규칙(Rules) | `rules/common`(코딩 스타일·git·테스트 80%·보안) + 언어별(TS·Python·Go·Swift·PHP·ArkTS) | **항상 로드** — 그래서 README도 "필요한 팩만 깔라"고 한다 |
| 스킬(Skills) | TDD·보안 리뷰·딥리서치·문서·프론트엔드·데이터·ML·운영 등 328 | 작업이 필요로 할 때만 |
| 에이전트(Agents) | planner·architect·tdd-guide·code-reviewer·security-reviewer·build-error-resolver·e2e-runner·refactor-cleaner·doc-updater + 언어별 리뷰어/빌드 해결사 | 위임할 때 별도 컨텍스트 |
| 훅(Hooks) | PreToolUse/PostToolUse/Stop/SessionStart — 시크릿 차단, 위험 명령 차단, 세션 요약·학습 저장 | **모델 컨텍스트 밖**에서 실행 |
| 기억(Instincts/Memory) | 세션에서 뽑은 '습관' + `ecc memory` 볼트(여러 하네스가 같은 마크다운을 읽음) | 관련 있을 때 회수 |

즉 **"항상 켜지는 것(규칙)"과 "필요할 때 부르는 것(스킬·에이전트)"을 분리**해 두고, 강제는 프롬프트가 아니라 훅으로 한다. 우리 `agent-toolkit`이 `hobble-audit`으로 "규칙·훅이 쌓이면 느려진다"를 실측한 그 축을, ECC는 반대편에서 "층을 나눠 쌓으면 안 느려진다"로 푼 셈이다.

### 3) 328개 스킬에는 개발이 아닌 것도 들어 있다

카탈로그에서 눈에 띄는 비개발 스킬(README의 주석 그대로):

- `article-writing` — "제공된 목소리로, AI 티 안 나는 롱폼 글쓰기"
- `content-engine` — 여러 플랫폼용 소셜 콘텐츠·재활용 워크플로
- `market-research` — 출처를 붙이는 시장·경쟁사·투자자 리서치
- `osint-investigation` — 경쟁 가설·반증·시각 증거 검증 방법론
- `investor-materials` / `investor-outreach` — 피치덱·원페이저·메모·재무모델, 맞춤 아웃리치
- `frontend-slides` — HTML 슬라이드·PPTX→웹 변환
- `videodb` — 영상·오디오 수집·검색·편집·생성·스트리밍
- `cost-aware-llm-pipeline` / `regex-vs-llm-structured-text` — LLM 비용 라우팅, 정규식 vs LLM 판단 틀

> **미확인**: 브리프에 있던 "SEO" 스킬은 카탈로그에서 개별 이름으로 확인하지 못했다(콘텐츠·리서치 계열에 묶여 있을 것으로 보나 확인 전). 숫자 328은 README 표기이고, 개별 폴더를 전수 세어 확인하지는 않았다.

### 4) 기억 — instincts는 '요약'이 아니라 '신뢰도 붙은 습관'이다

`continuous-learning-v2`(v2.1.0)가 세션마다 프롬프트·툴 호출을 훅으로 관찰해 **원자적 습관(instinct)** 을 만든다.

- 형식: `trigger`(언제) · `action`(무엇을) · `confidence` **0.3~0.9** · `domain` · `evidence`(관찰 근거) · `scope`(project/global)
- 관찰은 **PreToolUse/PostToolUse 훅**에서(100% 신뢰), 분석은 **백그라운드 Haiku 에이전트**가 한다 → 본 세션 컨텍스트를 안 먹는다.
- v2.1에서 **프로젝트 스코프**가 생겨 "React 프로젝트의 습관이 Python 프로젝트로 새는" 오염을 막고, 2개 이상 프로젝트에서 반복되면 `/promote`로 전역 승격.
- 회수는 세션 시작에 **최대 6개**(`ECC_MAX_INJECTED_INSTINCTS`), 신뢰도 **0.7 이상**(`ECC_INSTINCT_CONFIDENCE_THRESHOLD`)만, 프로젝트·스택 관련도 순으로 정렬.
- 명령: `/instinct-status` `/evolve`(군집→스킬·명령·에이전트) `/instinct-export` `/instinct-import` `/promote` `/projects`

별도로 **Memory Vault**(`ecc memory init/handoff/search/read/doctor`)가 `.ecc/memory/`(프로젝트)·`~/.ecc/memory/`(사용자)에 `ecc.memory.v1` 마크다운을 두고 **클로드·Codex·Hermes·Kimi가 같은 파일을 읽는다.** README가 스스로 "기억은 실행 가능한 정책이 아니라 **검토 안 된 컨텍스트**"라고 못 박은 점이 중요하다 — 우리 `bridge-mem`·`memory/` 규칙과 같은 결론(원문·출처 우선)이다.

### 5) AgentShield — 이 팩에서 우리가 당장 쓸 수 있는 유일한 조각

| 항목 | 값 |
|---|---|
| 패키지 | `ecc-agentshield` **1.6.0**(2026-09-10), MIT, 주간 다운로드 약 15,397 |
| 실행 | `npx ecc-agentshield scan` (설치 없이) / `--path .` / `--format json` / `--fix` / `--evidence-pack` |
| 검사 범위 | **268개 규칙·15개 모듈** — 시크릿(Anthropic·OpenAI·AWS·GitHub PAT·Slack·JWT…), 권한(`Bash(*)`, deny 목록 없음, `--dangerously-skip-permissions`), **훅**(셸 보간 주입, `curl -X POST` 유출, `2>/dev/null`로 조용히 통과), MCP 서버, 에이전트 프롬프트 인젝션 |
| 출력 | A~F 등급 + 0~100점, 카테고리별 감점(치명 25·높음 15·중간 5·낮음 2), **'인정된 방어'는 감점하지 않음** |
| 선택 | `--opus`는 **Anthropic API 키 필요**(3-에이전트 적대 분석) — 구독만으로는 안 된다 |

README가 "에이전트 설정 자체가 공격 표면"이라고 말하는 근거로 든 수치(2026-01 스킬 마켓 12% 악성, Moltbook 150만 토큰 유출)는 **AgentShield 쪽 자체 주장**이라 우리 사고와 무관하게 받아들일 필요는 없지만, "훅이 조용히 실패하면 보안 게이트가 꺼진 것"이라는 지적은 `hobble-audit`·`claude-code-hooks-selective`와 같은 결론이다.

### 6) 설치 경로 4개와 가격

| 경로 | 명령 | 쓰는 자리 |
|---|---|---|
| **권장: 안내형** | `npx ecc-universal@2.2.3 setup` | 전역/프로젝트/로컬 스코프 + 훅 프로필을 골라 `ecc@ecc` 설치·이동 |
| 클로드 네이티브 | `/plugin marketplace add https://github.com/affaan-m/ECC` → `/plugin install ecc@ecc` | 클로드 코드 안에서 두 줄 |
| 선별(저컨텍스트) | `npx ecc-universal@2.2.3 install --profile minimal --target claude` / `--skills tdd-workflow,security-review` | 훅 런타임 없이 규칙·스킬만 |
| 수동 복사 | `git clone` 후 `cp -r .agents/skills/* ~/.claude/skills/`, `cp -r rules/common ~/.claude/rules/ecc/` | 스킬 몇 개만 발췌 |

- **같은 하네스에 두 방법을 겹치면 안 된다**(README가 반복 경고). 스킬·명령·훅이 중복 실행된다.
- **규칙(rules)은 플러그인으로 배포되지 않는다** → 클로드 플러그인을 써도 규칙 팩은 손으로 `~/.claude/rules/ecc/`에 복사해야 한다. "시작은 `common` + 실제로 쓰는 언어 하나"가 공식 권고.
- 기본 MCP 커넥터는 **`chrome-devtools` 하나**뿐이고 나머지는 opt-in(CLI/REST를 감싼 스킬). 2026-06 감사에서 기본 6개를 걷어냈다.
- **가격**: OSS 무료 / GitHub App **Free**(공개 레포, 월 10회 분석) / **Pro $19/seat/mo 또는 $190/yr**(비공개 레포·PR 감사·AgentShield 스캔·50회/seat) / **Team $39/seat/mo**(3석 최소) / Enterprise 별도. Pro는 "레포를 사는 것"이 아니라 **GitHub App 운영층**이다.

### 7) 하네스 지원과 한계 — 우리에게 걸리는 부분

| 하네스 | 상태 | 걸리는 점 |
|---|---|---|
| **Claude Code** | **Stable primary** | 플러그인이 **설치된 카탈로그를 모델에게 광고**한다 → "컨텍스트가 중요하면 선별/수동 프로필"이라고 README가 직접 적는다 |
| Codex | 네이티브 플러그인 | 훅은 **사용자가 신뢰를 명시**해야 하고 클로드 훅 프로필과 다르다 |
| Kimi Code | 관리형 프로젝트 설치 | 훅·모델·인증은 ECC가 설정하지 않는다 |
| Cursor | Beta | 에이전트 로딩이 Cursor 빌드에 따라 다르다 |
| Gemini·Zed·Qwen·**Hermes**·OpenClaw·Copilot 등 | 실험/최소 어댑터 | 파일 배치는 되지만 클로드와 기능 동등 아님. Hermes는 `--target hermes` 최소 설치 |

- **윈도우 네이티브**: 코어는 지원하지만 **`continuous-learning-v2` 관찰 데몬과 Memory Vault 쓰기에 윈도우 네이티브 결함이 열려 있다**(#2489, #2626). 셸 기반 선택 기능은 Git Bash/WSL 필요. → 준혁님 PC(윈도우)에서는 **WSL 쪽에서 쓰는 편이 안전**하다.
- macOS: GAN 셸 경로가 시스템 Bash 3.2와 충돌(#2674).
- `npx ecc-install`은 **없는 패키지**다(`ecc-install`은 `ecc-universal` 안의 바이너리 이름). README가 "공식 경로만 쓰라"고 경고를 맨 위에 박아 둔 이유가 이것 — 제3자 미러는 악성일 수 있다.

## 에이전트 적용 방안

### 1) 우리 구성과 어디가 겹치나

| 층 | ECC | 우리 것 | 판정 |
|---|---|---|---|
| 훅 강제 | `hooks/` (PreToolUse 차단·PostToolUse 감사·Stop 요약, 프로필 4단계) | `agent-toolkit/agent-hooks`(CLAUDE.md 규칙→결정론 차단), `claude-code-hooks-selective`의 훅 4개 원칙 | **거의 같은 일** — 둘 다 깔면 중복 실행 |
| 개발 루프 게이트 | `tdd-workflow`·`verification-loop`·`/quality-gate`·`exec-critic`류 사고 | `dev-gate`(PASS/WARN/BLOCK/NEEDS_HUMAN + `caught_by`), `exec-critic`(테스트 동결·격리 실행) | **철학은 같고 구현이 다름** — 우리 건 파이썬 표준 라이브러리·오프라인·증거 SHA-256, ECC는 프롬프트+훅 |
| 한 단계 실행 보호 | `guarded-step`에 대응하는 층 없음(재시도·서킷·예산은 없음) | `guarded-step`, `circuit-guard`, `budgetctl`, `run-journal` | **ECC에 없는 것** — 그대로 유지 |
| 안티패턴 감사 | 없음(오히려 규칙·훅을 많이 넣는 쪽) | `hobble-audit`(부스터·검증 리추얼·강제 위임 추출) | **우리 것만 있음** — ECC 도입 전 감사 도구로 필요 |
| 머지 전 위험 판정 | `code-reviewer`·`security-reviewer` 에이전트 | `merge-gate`(시크릿·범위 이탈·격리 오염 4게이트) | 겹치되 우리 건 **결정론**, ECC는 모델 판단 |
| 승인 게이트 하네스 | 훅+규칙으로 "계획 확정 후 구현" | Dryforge(승인된 의도 `.dryforge/` 안에서만) | 같은 자리 — 하나만 |
| 보안 스캐너 | **AgentShield**(268규칙·A~F 등급) | `skills`의 보안 감사 스킬(시점만 정함), `merge-gate`의 시크릿 검사 | **ECC만 있는 전문 스캐너** |
| 스킬 카탈로그 | 328개(글쓰기·리서치·투자자료·슬라이드 포함) | 내 `skills/` + `skills-src` 소수 | **참고용 레퍼런스로 값 있음** |
| 기억 | instincts(신뢰도 습관) + `ecc memory` 볼트 | `memory/`·`bridge-mem`·`MEMORY.md` | 겹침 — 우리 체계가 SSOT |
| 플러그인·MCP 목록 | 1개 기본 + opt-in | `claude-code-34-plugins`(34개 중 6개 선별) | 같은 판단을 이미 했다 |

**결론: ECC는 "우리가 이미 만든 것을 더 큰 규모로, 더 예쁘게 포장해 파는 팩"이다.** 새 능력은 ① 도메인 스킬 카탈로그(글쓰기·리서치·슬라이드·비용 라우팅) ② **AgentShield** ③ instincts의 신뢰도·프로젝트 스코프 설계 ④ 여러 하네스가 같은 기억을 읽는 볼트 형식 — 이 네 가지다.

### 2) 왜 통째로 깔지 않나 (한도 산수)

README 스스로 인정하는 비용 구조:

- 플러그인은 **설치된 카탈로그를 모델에게 광고**한다 → 스킬 328·에이전트 72·명령 99의 이름·설명이 세션 컨텍스트에 상주.
- `SessionStart` 훅이 추가 컨텍스트를 넣는다(기본 상한 **8,000자**) + instincts **최대 6개** 주입.
- 규칙은 **항상 로드** — `rules/common`만 깔아도 매 세션 고정 비용.
- 루프 자체가 **plan→test→review→verify**로 서브에이전트를 여러 번 부른다. 한 작업에 모델 호출이 3~5배.

즉 풀 설치는 "기능이 많아서"가 아니라 **세션마다 내는 고정세 + 작업마다 내는 호출세**가 붙는다. Claude Pro의 5시간/주간 한도에서 이건 취향 문제가 아니라 **작업량 문제**다. (구체적 토큰 수치는 우리 계정에서 재지 않았으므로 **미확인** — 위는 README가 밝힌 구조에서 나온 추정이다.)

### 3) 그래서 이렇게 쓴다 — 3단

**1단(지금, 공짜·부작용 없음): AgentShield만 단발 실행.**

```bash
# 1) 먼저 읽기 — 스캔이 무엇을 보는지, 결과를 어디에 쓰는지
npx ecc-agentshield scan --path ~/.claude --format json > /tmp/agentshield.json
npx ecc-agentshield scan --path .            # 이 저장소·캠포 레포 설정도
```

- `--fix`는 **시크릿을 환경변수 참조로 바꾸는** 자동 수정만 한다 → 실행 전 `git status`로 원본 보존(우리 `overwrite-guard` 규칙).
- 결과는 `agent-toolkit/merge-gate`의 시크릿 게이트와 **교차 확인**한다. 둘 다 잡으면 확실, 한쪽만 잡으면 규칙 차이를 기록.
- `--opus`는 API 키가 필요하니 쓰지 않는다(크레딧).

**2단(필요해질 때): 카탈로그에서 스킬만 발췌.**

```bash
git clone --depth 1 https://github.com/affaan-m/ECC.git
# 예: 글쓰기·리서치·슬라이드·비용 라우팅만
cp -r ECC/skills/article-writing ECC/skills/market-research \
      ECC/skills/frontend-slides ECC/skills/cost-aware-llm-pipeline \
      ~/.claude/skills/
```

- **중첩 금지**: `~/.claude/skills/<스킬>/SKILL.md`가 되어야 클로드 코드가 찾는다(`~/.claude/skills/ecc/...`는 안 읽힌다 — `skills-install-paths` 문서와 같은 규칙).
- 발췌한 스킬은 **내 문체·내 환경에 맞게 고쳐 쓴다.** ECC 스킬은 "영어권 개발자" 기본값이라 그대로 쓰면 우리 문서 톤(반말·한국어·증거 우선)과 어긋난다.
- 훅은 **가져오지 않는다.** `agent-hooks`가 이미 그 자리를 결정론으로 막고 있고, 둘을 같이 켜면 같은 도구 호출에 두 번 판정한다.

**3단(나중에, 팀·여러 하네스로 갈 때): 설치하더라도 `minimal` + `--skills`로.**

```bash
npx ecc-universal@2.2.3 install --profile minimal --target claude --skills tdd-workflow,security-review
```

- 훅 런타임 없이 규칙·스킬·에이전트만. 훅이 필요해지면 `--modules hooks-runtime --enable-hooks`를 **나중에** 따로.
- 윈도우 네이티브 결함(#2489·#2626) 때문에 **WSL 안에서** 설치·실행.
- ECC Pro는 **살 이유가 없다** — 비공개 레포 GitHub App 분석이 필요한 팀 단위가 아니고, OSS 설치와 별개다.

### 4) 참고할 만한 설계 3개(그대로 베끼지 말고 형태만)

1. **instinct의 `confidence + evidence`** — 우리 `memory/`가 "기억"만 쌓는다면, "이 습관을 몇 번 관찰했고 사용자가 어느 날 고쳐 줬다"를 남기는 형식은 `hobble-audit`의 결정 원장과 잘 붙는다.
2. **`project`/`global` 스코프 분리** — 캠포 습관이 tech-archive 작업에 새지 않게 하는 구분. 우리 `TOPIC.md` 체계에 그대로 대응한다.
3. **`ecc.memory.v1` 마크다운 볼트 + `handoff --from hermes --target claude`** — Hermes(오라클)와 클로드 코드 사이에 문맥을 넘기는 형식. 우리 `bridge-mem`·`run-journal`과 겹치니 **형식만** 참고.

### 하지 말 것

- **`--profile full`로 통째 설치** — 컨텍스트·호출·한도를 먼저 먹고, 우리 훅과 중복 판정한다.
- **같은 하네스에 두 설치 경로 겹치기**(플러그인 + 수동 전체) — 스킬·훅 중복 실행.
- **훅을 `settings.json`에 손으로 복사** — 플러그인 경로면 클로드 2.1+가 자동 로드한다. 중복·`${CLAUDE_PLUGIN_ROOT}` 오류.
- **`rules/`를 전부 복사** — 항상 로드되는 고정 비용. `common` + 쓰는 언어 하나.
- **`npx ecc-install`** — 존재하지 않는 패키지. `ecc-universal`만.
- **미러·재업로드에서 설치** — README가 악성 가능성을 직접 경고.
- **`--opus` 스캔을 습관처럼** — API 키·크레딧이 나간다.
- **ECC 기억을 SSOT로 삼기** — README도 "검토 안 된 컨텍스트"라고 말한다. 우리 `memory/`가 정본.

## 참고 링크

- ECC 저장소(README·구성·설치·지원 매트릭스·환경변수): https://github.com/affaan-m/ECC
- ECC 사이트(개요·GitHub App·Control Pane·Memory): https://ecc.tools
- ECC 가격(Free·Pro $19/seat/mo·Team·Enterprise): https://ecc.tools/pricing
- ECC 보안(AgentShield 소개): https://ecc.tools/security
- `ecc-universal` npm(버전·릴리스): https://www.npmjs.com/package/ecc-universal
- AgentShield npm(1.6.0·268규칙·명령·출력): https://www.npmjs.com/package/ecc-agentshield
- AgentShield 소스: https://github.com/affaan-m/agentshield
- AgentShield GitHub Action: https://github.com/marketplace/actions/agentshield-security-scan
- continuous-learning-v2(instinct 모델·스코프·명령): https://github.com/affaan-m/ECC/blob/main/skills/continuous-learning-v2/SKILL.md
- ECC GitHub App: https://github.com/apps/ecc-tools
- 이 저장소의 관련 문서: [플러그인 34개](2026-11-30-claude-code-34-plugins.md) · [한도 소진 시 갈아타기](2026-11-30-claude-code-local-limit-switch.md) · [스킬 설치 경로](2026-11-15-skills-install-paths.md) · [하네스는 덜어낼 때 빨라진다](../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md) · [훅 34개 중 4개](../00-threads-automation-inbox/2026-12-04-claude-code-hooks-selective.md) · [Dryforge bounded autonomy](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 우리 쪽 비교 대상: https://github.com/stew0927-kr/agent-toolkit (`guarded-step` · `dev-gate` · `agent-hooks` · `hobble-audit`)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](../00-threads-automation-inbox/2026-12-04-claude-code-hooks-selective.md) — ECC는 훅 프로필·환경변수로 훅을 켜고 끄게 해 준다 — '34개 중 값어치 있는 4개만'이라는 기준을 ECC 훅에 그대로 적용
- 🛡️ 안전장치 (0.8): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](2026-11-30-claude-code-local-limit-switch.md) — ECC 풀 설치는 세션 시작 컨텍스트와 모델 호출 수를 늘린다 — 5시간/주간 한도가 먼저 바닥날 때 작업을 잇는 안전선
- 🤝 함께 쓰기 (0.7): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 둘 다 '승인된 의도 안에서만 구현'을 훅·규칙·에이전트로 강제하는 하네스 — 작업 순서 규약과 훅/프롬프트 역할 분리를 서로 참고
- 🤝 함께 쓰기 (0.7): [클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점](2026-11-15-skills-install-paths.md) — ECC에서 원하는 스킬만 뽑아 넣을 목적지가 이 문서의 설치 경로(~/.claude/skills vs 프로젝트 .claude/skills, 중첩 금지)
- ↔️ 비교/대안 (0.6): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md) — ECC는 규칙·훅·서브에이전트를 '더하는' 쪽 — 안티패턴 9종은 '덜어내는' 쪽이라 같은 주제의 반대 방향
- ↔️ 비교/대안 (0.5): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](2026-11-30-claude-code-34-plugins.md) — 같은 '클로드 코드에 무엇을 붙일까'를 34개 목록에서 골라 하나씩 붙이는 방식 vs ECC 한 팩을 통째로(또는 스킬만 발췌해) 붙이는 방식

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.3): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — ECC는 통째로 깔는 하네스 팩, 이 글은 한 사람이 직접 굴리며 개편한 범용 하네스 사례

<!-- GRAPH_LINKS_END -->
