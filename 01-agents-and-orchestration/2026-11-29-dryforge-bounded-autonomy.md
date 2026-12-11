# Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-hermes-hook-harness.md
    weight: 0.7
    note: Dryforge는 마크다운 스킬이라 확률적 — 실제 강제는 훅이 맡는다
-->

**날짜** 2026-11-29 · **태그** `#agent` `#하네스` `#bounded-autonomy` `#dryforge` `#ClaudeCode` `#Codex` `#Hermes` `#훅` `#control-room` `#스킬`

**한 줄** Dryforge — "사용자가 정할 것만 묻고, 승인된 의도(`.dryforge/` 3-doc) 안에서만 구현·검증"하는 오픈소스 에이전트 하네스 플러그인 · **읽을 때** 에이전트에 승인 게이트·작업 순서 규약을 넣거나, 훅(코드 강제)과 프롬프트 규약의 역할을 나눌 때

## 원본 질문 & 캡처

1. **"드라이포지가 뭐야? 어떻게 사용할 수 있을까"**
2. **"내가 만드는 에이전트에 훅 방식처럼 드라이포지 방식도 쓸 수 있는거야?"**

(화면 캡처 없음 — 대화 중 저장소 파일 트리·SKILL.md를 직접 열어 대조한 내용을 정리했다. 한국어 설치·철학 안내: `https://dryforge.app/ko/plugin`)

## 기술 핵심 요약

### 정체와 출처 (2026-11-29 저장소 직접 확인)

| 항목 | 값 |
|---|---|
| 저장소 | `dryforge-ai/dryforge-plugin` — https://github.com/dryforge-ai/dryforge-plugin |
| 이전 위치 | `prekuter/dryforge` — v1.3.9(2026-11-29)에서 `dryforge-ai` 조직으로 이동 |
| 라이선스 | **Apache-2.0** (v1.3.5, 2026-09-25에 재라이선스) |
| 버전 | **v1.3.11** (2026-11-29, 같은 날 유지보수 릴리스) |
| 스타 | 452 (2026-11-29 확인) |
| 사이트 | https://dryforge.ai · 한국어 안내 https://dryforge.app/ko/plugin |

### 핵심 철학 — Bounded Autonomy (의도에 묶인 자율)

- **문제 규정**: 에이전트를 **너무 조이면** 워크플로·방법론이 되어 강한 모델의 성능을 깎고, **풀어 주면** 순정 에이전트가 되어 사용자가 뜻한 바를 제멋대로 추측한다.
- **세 번째 답**: 경계 안에서는 완전히 자유롭지만, **그 경계(사용자 의도)는 에이전트가 스스로 옮길 수 없다**.
- **권한 분리 원칙** (모든 설계가 여기서 파생):
  - 일에 걸린 모든 결정에는 주인이 있다. 사용자 결정은 어떤 모습으로 오든 사용자에게 돌아간다.
  - 알아낼 수 있는 건 묻지 않고, 사용자가 정할 것은 절대 짐작하지 않는다. (짐작할 바에는 **멈춘다**)
  - 출처끼리 말이 다르면(입력 ↔ 코드 ↔ 기존 문서) 아무거나 골라 넘어가지 않고 사용자에게 가져온다.
  - 어떤 프로세스도 사용자의 결정을 대신하지 않는다.
- **설계 규칙**: 천장이 아니라 **바닥**(꼭 지킬 것만 못 박고 추론은 열어 둠) · 추론은 믿되 **자기 채점은 믿지 않음**(끝났는지는 에이전트의 말이 아니라 실제로 돌린 증거가 정함) · **노력은 위험에 비례** · 대리 지표(체크리스트·게이트)가 아니라 목적.
- 비판 대상: "테스트부터 짤게요. 그런데 뭘 만드시려고요?" 같은 **순서 역전** — 방법이 의도를 정하는 워크플로, 무조건적 TDD, 말하지 않은 의도를 짐작하는 서브에이전트, 목표 없는 루프, 절차 때문에 하는 질문.

### 명령 3종 — 사용자가 나서는 순간은 두 번뿐

| 명령 | 언제 | 하는 일 | 남기는 것 / 안전장치 |
|---|---|---|---|
| `/migration` | 기존 코드베이스에 **최초 1회** | 코드를 읽어 코드로는 알 수 없는 것(비즈니스 규칙·보안 정책·의도된 것 vs 레거시)만 질문 → `docs/` 문서 7종·`tracking/`과 `CLAUDE.md`/`AGENTS.md` 정비 | 기존 문서도 그대로 믿지 않고 따져 본 뒤 무엇을 남기고 버렸는지 이유와 함께 보고. 기존 `CLAUDE.md`/`AGENTS.md`는 **백업·검토 후 승인받아** 재작성. 커밋은 사용자가, 끝나면 새 세션 |
| `/ready <자료>` | 새 프로젝트·새 기능 설계 | 한 줄 아이디어·브레인스토밍·PDF·메모·다른 도구가 짠 계획을 **지시가 아니라 재료**로 읽고, 결정이 필요한 것만 질문 → `.dryforge/`에 **3-doc(handoff + spec + plan)** 마크다운 | **승인 전에는 아무것도 만들지 않음**. `.dryforge/`는 로컬 전용. 저장소가 없으면 생성부터 제안 |
| `/go` | 승인 직후(같은 세션 권장) | 승인된 3-doc대로 구현·검증. 파도(wave) 단위 병렬 실행, 필요한 만큼만 테스트·리뷰 | 기존 프로젝트는 **별도 브랜치**, 끝나면 merge / PR / 그대로 두기 중 **사용자에게 질문**. **스스로 merge하지 않음**. 통과 판정은 캡처된 명령 종료 코드 기준 |

- Codex에서는 `$ready` `$go` `$migration`처럼 `$`를 붙인다.
- **전제 조건**: git 필수. `/go` 실행 전 **작업 트리가 clean**해야 하고(`.dryforge/` 밖에 미커밋·미추적 파일 없음), main이 원격을 추적 중이면 **미푸시 커밋이 없어야** 한다.
- 승인 후 세션이 끊겨도 새 세션의 `/go`가 `.dryforge/`의 승인된 의도를 이어받는다.

### 내부 구조 — 훅이 아니라 마크다운 스킬 (중요)

- 저장소 전체 파일 트리를 대조한 결과 **훅 정의·실행 스크립트가 없다**(`hook` 문자열 0건). 셸·파이썬은 `build/build.sh`, `ci/verify.py`(패키징·CI 검증용)뿐이다.
- 실체는 **마크다운 스킬 3개 + 참조 문서**:
  - `claude/skills/ready/SKILL.md` (+ `references/` 16개)
  - `claude/skills/go/SKILL.md` (+ `references/` 9개)
  - `claude/skills/migration/SKILL.md` (+ `references/` 3개)
  - 같은 스킬 소스를 `claude/` · `codex/` · `grok/` · `antigravity/` · `agent-plugin/` 패키지로 빌드해 여러 CLI에 배포한다.
- SKILL.md frontmatter: `disable-model-invocation: true` — **모델이 스스로 부르지 못하고 사용자가 호출할 때만** 실행. `allowed-tools: Read, Grep, Glob` — 설계 단계에서는 쓰기 도구가 아예 없다.
- **함의**: 강제력은 결국 **프롬프트 수준**이다. 모델이 규약을 건너뛰면 시스템이 물리적으로 막지는 못한다. 그래서 훅과의 결합이 의미를 갖는다(아래 적용 2).

### 지원 CLI와 설치

| CLI | 설치 | 자동 업데이트 |
|---|---|---|
| Claude Code | `/plugin marketplace add dryforge-ai/dryforge-plugin` → `/plugin install dryforge@dryforge` | 기본 꺼짐 (`/plugin` → Marketplaces → dryforge) |
| Codex | `codex plugin marketplace add dryforge-ai/dryforge-plugin` → `codex plugin add dryforge@dryforge` | 켜짐 |
| Grok Build | `grok plugin marketplace add dryforge-ai/dryforge-plugin` → `grok plugin install dryforge` | 켜짐 |
| GitHub Copilot CLI | `copilot plugin marketplace add dryforge-ai/dryforge-plugin` → `copilot plugin install dryforge@dryforge` | 기본 꺼짐(`extraKnownMarketplaces`에 `"autoUpdate": true`) |
| Antigravity CLI | `agy plugin install https://github.com/dryforge-ai/dryforge-plugin/tree/main/antigravity` | 미지원(재실행) |

### 프로젝트에 남는 것

```text
your-project/
├── AGENTS.md / CLAUDE.md     # 에이전트가 가장 먼저 읽는 진입점
├── docs/
│   ├── architecture.md       # 시스템 구조
│   ├── business-rules.md     # 제품이 지켜야 할 동작
│   ├── security.md           # 권한과 보호 대상
│   ├── standards.md          # 어기면 안 되는 규칙
│   ├── engineering-notes.md  # 함정, 코드만 봐서는 모르는 동작
│   ├── operations.md         # 설치·빌드·배포
│   ├── contracts.md          # 입출력 계약
│   └── tracking/             # 진행 상황과 그 뒤의 결정
├── <module>/AGENTS.md        # 모듈별 규칙
└── .dryforge/                # 3-doc 작업 기록, 로컬 전용(저장소에 안 들어감)
```

- 기록은 도구 속이 아니라 **저장소의 평범한 마크다운**으로 남는다 → 에이전트를 바꿔도 프로젝트가 따라오고, **플러그인을 지워도 문서는 남는다**. 루프를 돌수록 질문은 줄고 문서는 또렷해진다.

## 에이전트 적용 방안

### 역할 분리 — 훅(코드 강제) vs 드라이포지(순서 규약)

| 층 | 담당 | 강제력 | 예 |
|---|---|---|---|
| **코드 훅** | 시스템이 호출을 가로채 차단·주입 | 결정론적 (100%) | `pre_gateway_dispatch`로 최신 상태 선조회, 승인 기록 없으면 코드 수정·PR 툴 차단 |
| **드라이포지** | 생각하고 일하는 **순서** 규약 | 확률적 (프롬프트) | 짐작 대신 질문 → `.dryforge/` 3-doc 승인 → 승인 범위만 구현·검증 |

둘은 대체가 아니라 **층위가 다르다**. 훅만 있으면 "무엇을 만들지"가 비어 있고, 드라이포지만 있으면 모델이 규약을 건너뛸 수 있다.

### 적용 1 — 스킬 이식 (가장 쉬움, 단독으로는 약함)

- Apache-2.0이므로 `ready`·`go`·`migration`의 SKILL.md와 `references/`를 **Hermes 스킬로 복사·각색**할 수 있다(라이선스·출처 고지 유지).
- 주의: 이 규약은 "똑똑한 모델의 추측을 막는" 용도라 **무료·저성능 모델에 넣으면 단계를 빼먹기 쉽다**. 설계는 상위 모델/호두/클로드가 잡고 **실행만 Hermes에 맡기는 분업**이 맞다.
- 이식 시 최소 세트: `ready`의 ELICIT(질문) 단계 + 3-doc 출력 형식, `go`의 "승인 없이 main 수정 금지 · 스스로 merge 금지 · 증거로 완료 판정", `migration`의 "기존 문서를 그대로 믿지 않기".

### 적용 2 — 훅 + `control-room` `결정` 탭 결합 (권장)

1. 에이전트가 `/ready` 결과(질문 + `.dryforge/` 3-doc 초안)를 **`control-room` `결정` 탭**에 올리고 멈춘다.
2. 훅이 "**승인 기록이 없음**"을 확인하면 코드 수정·PR 생성 도구 호출을 **차단**한다.
3. 사용자가 대시보드에서 승인 → 승인 기록 생성 → 그때 `/go`로 구현·테스트 실행. merge/PR 선택은 다시 사용자 몫.

- 효과: 말로만 약속하는 드라이포지가 아니라, **승인 없이는 물리적으로 못 움직이는 하네스**가 된다.
- 같은 창구를 `async-agent-inbox-protocol`의 `decisions`·claim 규약과 공유하면 피클·클로드·Hermes가 같은 승인 기록을 본다.

### 언제 쓰고 언제 안 쓰나

| 쓸 때 | 안 쓸 때 |
|---|---|
| 새 기능·새 프로젝트 설계(의도가 아직 말로만 있음) | 1~2줄 수정, 오타·설정값 변경 |
| `shorts-pipeline` · `control-room` 구조 개편 | 핫픽스(장애 대응 중 승인 왕복은 과한 오버헤드) |
| 상위 모델 리팩토링 전 **의도 고정** | 이미 분명한 작은 변경 — Dryforge 문서도 "작고 이미 분명한 수정엔 필요 없다"고 명시 |
| 기존 코드베이스 최초 문서화(`migration`) | git 저장소가 아니거나 작업 트리를 clean으로 못 만드는 상황 |

- 도입 비용: git·clean 트리 전제 + 3-doc 승인 왕복 2회(의도 승인, 결과 수락).

## 참고 링크

- https://github.com/dryforge-ai/dryforge-plugin (v1.3.11, Apache-2.0, 2026-11-29)
- https://dryforge.app/ko/plugin — 한국어 설치·철학 안내
- https://dryforge.ai
- CHANGELOG: https://github.com/dryforge-ai/dryforge-plugin/blob/main/CHANGELOG.md
- 스킬 원문: `claude/skills/ready/SKILL.md` · `claude/skills/go/SKILL.md` · `claude/skills/migration/SKILL.md`
- 이전 저장소 경로: https://github.com/prekuter/dryforge (`dryforge-ai` 조직으로 이동)
- 관련 문서: [`hermes-hook-harness`](2026-11-29-hermes-hook-harness.md)(훅으로 코드 강제), [`async-agent-inbox-protocol`](2026-11-29-async-agent-inbox-protocol.md)(`decisions` 창구)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](2026-11-29-hermes-hook-harness.md) — Dryforge는 마크다운 스킬이라 확률적 — 실제 강제는 훅이 맡는다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 3 경계 자율성 설계
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) — L0~L2 자율성 단계와 승인 게이트의 같은 결론
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — 검증자를 늘리는 대신 승인 게이트로 되돌릴 수 없는 행동을 막는 안전장치
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) — 승인 게이트에 무엇을 남길지의 기준을 '되돌릴 수 있나'로 정량화
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [결정 검토 — AI를 결정 심판이 아니라 반대변인으로 쓰는 3규칙과 그 반론](../00-threads-inbox/2026-12-02-decision-review-anti-sycophancy.md) — 승인 게이트 앞단에서 '판단 오염(순응성·앵커링)'을 막는 장치
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다](../00-threads-inbox/2026-12-02-solo-business-rule-files.md) — 결제·전송·삭제는 초안까지만 — 되돌릴 수 없는 행동의 승인 게이트
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Uber MCP Gateway — '발견은 노출이 아니다', 등록부가 통제면이 되다](../00-threads-inbox/2026-12-02-uber-mcp-gateway.md) — 도구 노출도 승인 범위 안에서 — '기본 차단 + 소유자 승인' 규율
- 🤝 이 문서와 함께 쓰기 (0.8): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — '하지 않을 일/승인 범위'를 문서 3장으로 고정하는 같은 발상
- 🤝 이 문서와 함께 쓰기 (0.8): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](../00-threads-inbox/2026-12-02-agentproof-task-contract.md) — 위험등급별 자율성(Tier 0·1·2)을 작업 파일에 적는 bounded autonomy의 실행 형식
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — 되돌릴 수 없는 행동을 승인 게이트 앞에서 코드로 막는 안전장치
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [클로드 트레이더 스킬(Trader Skill) — SEC 공시·실적·의원 거래를 공개 자료로 직접 읽기 (learn.bizni.us 원문 수록)](../02-claude-code-and-mcp/2026-11-30-claude-trader-skill-sec.md) — 이 묶음의 risk/broker 게이트(주문 하나마다 '예')는 승인 범위 안에서만 실행하는 하네스의 실제 사례
- 🤝 이 문서와 함께 쓰기 (0.7): [에이전트 거버넌스 — 대장·중단 조건·비용 한도·섀도 탐지](../00-threads-inbox/2026-12-02-agent-governance-registry.md) — 위험도에 따른 권한 분리(L0~L2)와 같은 규율
- 🤝 이 문서와 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — 승인 기록을 inbox에 남겨 Dryforge 승인 게이트와 연결
- 🤝 이 문서와 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 승인 범위 안에서만 실행하는 bounded autonomy와 같은 결론
- 🤝 이 문서와 함께 쓰기 (0.7): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — 스냅샷은 곧 프롬프트다 — 전송·결제·삭제 직전에 사람 승인 게이트를 두는 문법
- 🤝 이 문서와 함께 쓰기 (0.7): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md) — 둘 다 '승인된 의도 안에서만 구현'을 훅·규칙·에이전트로 강제하는 하네스 — 작업 순서 규약과 훅/프롬프트 역할 분리를 서로 참고
- 🤝 이 문서와 함께 쓰기 (0.6): [판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계](../04-video-and-content-ai/2026-12-01-shorts-customer-persona-review.md) — 평가 결과를 '자동 폐기'가 아니라 '사람에게 올리는 트리거'로 쓰는 승인 게이트 문법

<!-- GRAPH_LINKS_END -->
