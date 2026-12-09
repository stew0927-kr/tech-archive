# 하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: 로드맵 Phase 위에 '부품 목록'을 얹는 지도 — 감사 체크리스트
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.7
    note: 확장성·안전 하위시스템의 실제 구현(훅) — 권고 11의 실행면
  - type: synergy
    target: 2026-12-02-agent-instruction-layer.md
    weight: 0.7
    note: 지시 계층은 '규칙·문서' 부품 — 하네스 7개 중 루프·컨텍스트와 맞물린다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.6
    note: 오케스트레이션 하위시스템의 패턴 쪽 분류
  - type: synergy
    target: 2026-12-02-harness-adoption-pstack.md
    weight: 0.8
    note: 이 지도 위에서 '직접 만들 부품'과 '사서 쓸 완제품'을 가른다
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#하네스` `#HarnessEngineering` `#arXiv` `#서브시스템` `#스턱감지` `#OMH` `#oh-my-hermes`

**한 줄** "에이전트 = 모델 + 하네스"를 **7개 하위시스템**(루프·LLM 통합·도구·기억·안전·오케스트레이션·확장)으로 쪼갠 소스코드 연구(arXiv 2609.00006)가 있고, 여기에 **멈춤의 설계**(재시도 상한은 추측, **실패 시그니처 수렴이 증거**)를 더하면 "우리 하네스가 어디가 약한가"가 표로 남는다 → 실무 순서는 **중단 조건 → 압축 정책 → 가드 → 도구 표면** · **읽을 때** Hermes/control-room 구조를 감사할 때, 에이전트가 같은 실패를 반복하며 예산을 태울 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 하네스 담론 6건의 1번(지도)과 5번(멈춤), 그리고 부록(OHM). 1차 출처는 arXiv·GitHub README로 대조했다. 화면 캡처 없음.

**@felix_c888** — "Harness engineering may become one of the most important ideas in AI coding." (2026-06-22 · 조회 6.2천 · 좋아요 28 · 답글 10) — https://www.threads.com/@felix_c888/post/DZ4nb2dG0A3
6개 글로 이어진 스레드. 핵심 문장:

> "But a coding agent is not just a model. It has two layers. The model is the reasoning layer."
> "**The harness is everything around the model.** Context. Tools. Rules. Memory. Workflows. Hooks. MCP servers. Subagents. Testing. Review steps. This is where a lot of leverage comes from."
> "When an agent makes a mistake, the answer should not always be: The model is bad. Sometimes the harness is weak. If the agent forgets a coding convention, add a rule. If the agent runs a risky command, add a hook to block it. … **Every mistake should become a system upgrade.**"

**@davidcm01** — "Harness Engineering for developers" (2026-11-20 · 조회 25) — https://www.threads.com/@davidcm01/post/Df803xnkSq5

> "The formula is **Agent = Model + Harness**. … **Six pieces**: guides (standing rules), sensors (tests and linters), agentic loop, external memory, least-privilege permissions and observability."
> 5계층: "prompt engineering (one call), context engineering (the context window), harness engineering (a full run), loop engineering (iterating toward a goal) and graph engineering (several coordinated agents)" — "When an agent fails, locate the layer. If it edits a file it shouldn't touch, the error isn't wording: it's a harness with no allowlist."
> Claude Code에서 하네스를 실체화하는 **7개 파일**: `CLAUDE.md`(200줄 이하) · `settings.json`(권한) · `hooks/`(결정론적 거버넌스) · `agents/`(검증자 등 서브에이전트) · `skills/` · `.mcp.json` · `MEMORY.md`. "**Start with 2 or 3. A permission the agent lacks is a wall; 'please don't touch X' is just a wish.**"
> 프로덕션 3대 실패: ① 자신을 채점하는 "confident garbage" ② 컨텍스트 부패(context rot) ③ 같은 실패 전략을 반복하는 "Ralph Wiggum loop" → 처방은 "log the discarded paths".

**@owntheblueprint** (2026-11-03, @ksenia_turingpost 글의 답글) — https://www.threads.com/@owntheblueprint/post/DfPqNlBlGQ1

> "The thread none of these ten quite pull: **when to give up**. Verification and self-improvement both assume the task is achievable, so the loop treats **'not passing yet' and 'impossible' identically**, and spends the budget on the second one."
> "Cheap fix: **key the stopping rule on failure novelty, not attempt count. Hash the failure signature each round, abort when rounds converge on the same one.** Repetition is evidence the repertoire is exhausted; **a retry cap is a guess.**"

*(@ksenia_turingpost "하네스 공부용 10선" 2026-11-02 · 조회 4.6만 · 좋아요 91 — 10건 중 arXiv 2609.00006만 직접 확인했고 나머지 9건은 링크 허브를 확보하지 못해 **미확인**이다.)*

## 기술 핵심 요약

### 1) 논문 신원과 정의

**T. Darrigol et al., "Harness Engineering: Anatomy, Architecture, and Evolution of Coding Agents — A Source-Code Study of Eleven Systems", arXiv:2609.00006 (2026-07-15, Wavestone AI Lab)** — https://arxiv.org/abs/2609.00006

- 정의: "**An agent is a model plus a harness**: the runtime that couples an LLM to the world through a loop, tools, context management, safety controls, orchestration, and extension surfaces."
- 대상: Claude Code, Codex CLI, Gemini CLI, Mistral Vibe, OpenHands, Aider, Mini-SWE-Agent, **Hermes(Nous Research)**, Pi, OpenCode, OpenClaw + 메타하네스 Omnigent(Databricks) 대조.
- 방법: **벤치마크가 아니라 소스코드 해부**. 약 400만 줄(Python·TypeScript·Rust)을 읽고 7개 하위시스템별 최소·최대 구현, 13개 횡단 관찰 + 29개 반복 설계 패턴 + **18개 권고** + **90줄 최소 하네스 스캐폴드**.

### 2) 7개 하위시스템 — "하네스"를 체크리스트로 바꾸는 표

| 하위시스템 | 역할 | 최소 구현(관찰) | 최대 구현(관찰) |
|---|---|---|---|
| **에이전트 루프** | 추론↔행동 교대, **중단 조건과 실패 복구를 소유** | Mini-SWE-Agent: bash 하나 위의 선형 while | OpenHands: 영속 이벤트 로그 위 이벤트 소싱 |
| **LLM 통합** | 제공자 프로토콜, 프롬프트 조립, 캐시·thinking·라우팅 | Mini-SWE-Agent: LiteLLM 1콜 + Jinja 1개 | Hermes: 자체 전송 5종 + 제공자 프로파일 29개 |
| **도구·행동** | 무엇을 할 수 있고 어떻게 실행하나(파일 편집 최우선) | bash 하나 | Claude Code: **타입 지정 툴 43개 + 지연 로딩** |
| **기억·컨텍스트** | 창 배분, 턴·세션 넘는 지식 | 무제한 선형 이력 | Codex: 세션 간 기억 파이프라인 / Gemini CLI: 그래프 기반 증류 |
| **안전·권한** | 무엇을 실행/질문/금지, 실행 격리 | 비용·스텝 상한 | Codex: 정책 규칙 + LLM 승인 리뷰어 + **3플랫폼 OS 샌드박스** |
| **오케스트레이션** | 서브에이전트 생성·조정 | Aider: 없음(단일 설계) | Claude Code: 재귀 조합 / Omnigent: 벤더 간 |
| **확장성** | 설정·훅·스킬·플러그인·MCP | 구조적 타이핑 | Pi: 전부 확장 런타임 / Codex: 마켓 배포 플러그인 |

### 3) 두 개의 "부재"가 말해주는 것

- **어떤 프로덕션 하네스도 범용 에이전트 프레임워크를 import하지 않는다.** LangChain·LangGraph·AutoGen 등 12종 이상 포함, **Gemini CLI는 구글 자체 프레임워크조차 쓰지 않는다**(0/11).
- **코드 검색에 벡터 임베딩을 쓰는 시스템이 하나도 없다**(0/11). 실제 검색은 `ripgrep`·`glob`·tree-sitter·파일 순회 같은 **결정론적** 수단이다.
- 확장 표준의 승자: **`SKILL.md` 스킬 9/11 > MCP 8/11**, ACP는 6개 시스템. "행동 정책이 프롬프트 산문에서 **설정(configuration)으로 이동**"했고, Codex는 **Claude Code의 훅 어휘를 그대로 채택**했다(수렴이 모방이 된 단계).

### 4) 18개 권고 중 지금 우리에게 유효한 6개

1. **권고 1** — 선형 while 루프로 시작하고, **독립적 턴 정책이 3개 이상** 생기면 미들웨어 파이프라인으로 승격(턴 상한·비용 상한·자동 압축·컨텍스트 경고·읽기 전용 모드가 그 예).
2. **권고 3** — bash 하나로 시작, **관찰된 실패 모드에 반응해서만** 도구 추가(출력 잘림→read/write, 검색 불편→grep/glob, 전체 쓰기 낭비→search_replace).
3. **권고 4** — **툴이 15개를 넘으면 지연 로딩**. Claude Code는 `shouldDefer`+ToolSearchTool로 초기 프롬프트를 약 40% 줄였고, Hermes는 MCP 카탈로그가 컨텍스트 10%를 넘으면 **BM25 검색되는 브리지 툴 3개**로 접는다.
4. **권고 6** — 계층형 Markdown 컨텍스트 파일 자동 발견, **이웃 생태계 파일명도 읽기**(Hermes: 자기 파일 → `AGENTS.md` → `CLAUDE.md` → `.cursorrules`).
5. **권고 11** — 안전 규칙은 **코드가 아니라 데이터/정책 파일**로. YOLO 모드를 둘 거면 **그 아래 바닥(floor)**을 깔아라 — Hermes는 12개 하드라인 패턴이 `--yolo`에서도 살아남고, 우회 플래그를 **모듈 import 시점에 동결**한다.
6. **권고 15·16·17** — 런타임에 범용 프레임워크 금지, 코드용 벡터 RAG 금지, SaaS API 1:1 툴 래핑 금지.

### 5) 멈춤의 설계 — 권고 18과 실제 구현 대조

> "**Do not over-engineer stuck detection—but do ship the cheap caps**, which cost a dozen lines. **Claude Code and Codex still ship no automated stuck detection** and deliver production-quality agents. The floor moved, though: even **Mini-SWE-Agent** now caps **consecutive malformed responses and wall-clock time**, **OpenCode's doom-loop check is a three-identical-calls counter routed to a permission ask**, and **Hermes hashes call signatures but ships the hard stop disabled**, trusting warnings. **OpenHands' five-scenario StuckDetector** and **Gemini CLI's hybrid hash+LLM service** remain platform-tier investments."

| 구현 | 무엇을 세나 | 임계 동작 | 시사점 |
|---|---|---|---|
| Claude Code·Codex | **없음** | — | 스턱 감지 없이도 프로덕션 품질이 나온다 |
| Mini-SWE-Agent | 연속 형식 오류, 월클록 | 중단 | **최소 하한선** |
| OpenCode | **동일 호출 3회** | **권한 질문으로 라우팅** | "멈춤" 대신 "사람에게 넘김" |
| **Hermes** | **호출 시그니처 해시** | **하드 스톱은 꺼져 있음**(경고만) | **이미 해시는 있다. 켜는 게 문제.** |
| OpenHands | 5개 시나리오 | 중단 | 플랫폼급 투자 |
| Gemini CLI | 해시 + LLM | 중단 | 하이브리드 |

**왜 "실패 시그니처"가 재시도 상한보다 나은가**
- 재시도 상한은 **과제 난이도와 무관한 상수**다: 쉬운 과제엔 낭비, 어려운 과제엔 조기 포기.
- **시그니처 수렴**은 "같은 실패를 반복하고 있다"는 **정보**다. 수렴은 ① 접근법 소진 ② 환경/도구 결함 ③ 과제 불가능 — 셋 다 **사람에게 넘길 신호**다.
- 구현 비용이 낮다: 오류 텍스트 정규화(숫자·경로·해시 마스킹) + 도구명 + 인자 + 종료코드 → SHA-256 → **윈도 내 중복 카운트**.

### 6) 부록 — oh-my-hermes(OMH): "Evidence before claims"를 제품 규칙으로

- 정체(README): "**You keep talking to Hermes.** OMH puts a coworker with its own skill and model on each lane, in parallel." — Hermes Agent **위의 운영 계층**이며 Hermes를 대체하지 않는다.
- **상태 4단계(가장 참고할 부분)** — "OMH never reports that work happened unless it watched it happen."

| 표시 | 의미 |
|---|---|
| `Plan · not run` | 프롬프트/계획만 있음. **아무것도 실행 안 됨** |
| `Code · running` | 실행 중, OMH가 지켜보는 중 |
| `Code · reported done` | 실행자가 끝났다고 **말함**. 아무도 확인 안 함 |
| `Test · verified` | 테스트/리뷰/CI 게이트가 **실제로 통과** |

- **가드레일**: "Toolcall rules that **block an off-script call with your own rule text**, a **completion-integrity gate** that refuses stubs and skipped tests as evidence, and an **approval tier** for risky actions."
- **결정론적 카탈로그**: 100개 이상 스킬을 한 소스에서 생성, **drift gates that fail CI on a single divergent byte** → 훅 라이브러리 버전관리와 같은 발상.
- **레인/모델 라우팅**: 레인마다 업무 카테고리(`ultrabrain`, `deep`, `visual-engineering`, `quick`)가 모델 체인·추론 강도를 고른다.
- **maestro**: 외부 코딩 CLI(Claude Code·Codex·opencode)로 **명시적으로 고른 경우에만** 핸드오프.

### 7) 이 논문의 한계 — 반드시 같이 읽을 것

- **벤치마크가 아니다.** "it does not benchmark or rank". SWE-Bench 74% 같은 수치는 **자기 보고**다.
- **시점 스냅샷**이다(2026-07). 이후 버전에서 바뀐 것이 많다(컴팩션·게이팅 문서의 CHANGELOG가 증거).
- **논문의 Hermes = Nous Research Hermes**다. 준혁님이 쓰는 Hermes와 **동일 제품인지 확인하지 못했다**(⚠️). 다만 OMH가 "Hermes Agent가 필요하다"고 명시하므로 같은 계열일 가능성이 높다 — 적용 전 `hermes --version`과 플러그인 체계로 대조할 것.

## 에이전트 적용 방안

### A. 30분 감사: 7개 하위시스템을 우리 것으로 채워보기

| 하위시스템 | 우리 현황(아는 것) | 이 논문 기준 빈칸 | 첫 조치 |
|---|---|---|---|
| 에이전트 루프 | Hermes + 클로드 코드 위임 | **중단 조건이 프롬프트 산문** | 아래 '실패 시그니처 중단'을 코드로 |
| LLM 통합 | Neon 3단 라우팅 | 라우팅 결정·이유 로그 없음 | 라우팅 로그 1줄 추가 |
| 도구·행동 | MCP + 브라우저 | 툴 수가 늘면 프롬프트 비대 | 15개 초과 시 지연 로딩/브릿지 툴 |
| 기억·컨텍스트 | SSOT 1곳 + headroom | **압축 정책이 기본값 방치** | 컴팩션 문서의 창·버퍼 명시 |
| 안전·권한 | 승인 카드·L0~L2 | `cp/mv` 같은 우회 경로 | 결정론적 게이팅 문서의 deny 보강 |
| 오케스트레이션 | 서브에이전트(background) | 검증자를 **다른 모델**로? | 검증자 모델 분리 검토 |
| 확장성 | skills/ + plugins | 스킬 신뢰 등급 없음 | 설치 스킬 격리·검수 규칙 |

### B. "문서 7종"을 우리 저장소 구조로 옮기기

| Claude Code | 우리 대응 | 지금 상태 | 할 일 |
|---|---|---|---|
| `CLAUDE.md`(<200줄) | `repos/tech-archive/CLAUDE.md` | 있음(48줄) | 유지. 늘리지 말 것 |
| `settings.json`(권한) | 허용/승인 규칙 | 앱 권한 설정에 분산 | **한 파일로 모아 인용 가능하게** |
| `hooks/` | Hermes 플러그인 훅 | 1개(`pre_gateway_dispatch`) | 게이팅 문서의 가드 3종 추가 |
| `agents/` | 서브에이전트(핸드오프) | 있음 | 검증자 역할 고정 |
| `skills/` | `skills/*/SKILL.md` | 있음 | 신뢰 등급(자작/외부) 표기 |
| `.mcp.json` | MCP 연결 설정 | 있음 | 노출 최소화(발견≠노출) |
| `MEMORY.md` | `memory/USER.md` 등 | 있음 | 압축 시 보존 규칙 명시 |

### C. 실패 시그니처 중단 — 최소 구현(12~30줄)

```python
import hashlib, json, re

def sig(tool: str, args: dict, err: str) -> str:
    e = re.sub(r'\b[0-9a-f]{7,}\b', '<hash>', err)       # 커밋/해시
    e = re.sub(r'\d+', '<n>', e)                          # 숫자
    e = re.sub(r'(/[\w.\-]+)+', '<path>', e)              # 경로
    return hashlib.sha256(f"{tool}|{json.dumps(args, sort_keys=True)}|{e[:500]}".encode()).hexdigest()[:16]

# 같은 시그니처 3회 연속 → 중단하고 사람에게 보고
# 서로 다른 시그니처가 계속 나오면 → "아직 시도 중" (계속)
```

- **중단은 실패가 아니라 에스컬레이션**으로 취급: `status: blocked`, `signature`, `시도한 접근 3개`, `다음 후보`를 남긴다.
- 함께 켜는 **싼 상한 3개**: ① 월클록(예: 30분) ② 비용/토큰 ③ **연속 압축 횟수**.

| 자리 | 지금 | 붙일 것 |
|---|---|---|
| 핸드오프 `plan.md` | 완료 조건만 | **중단 조건**(시그니처 수렴·예산·권한 거부) |
| `log.md` | 진행 기록 | **폐기 경로 기록** |
| 서브에이전트 반환 | 결과 요약 | `attempts: [{sig, outcome}]` |
| 스케줄 실행 | 성공/실패 | `blocked` 상태 추가(사람 호출) |

### D. 하지 말 것

- **LangChain류 도입 재검토는 손해다.** 0/11이 안 쓴다. 필요한 건 "프레임워크"가 아니라 **루프 + 정책 미들웨어 + 관측**이다.
- **코드 검색용 벡터 DB를 새로 깔지 말 것.** 0/11. `ripgrep`+tree-sitter로 먼저 증명할 것.
- **서브에이전트를 기본값으로 두지 말 것.** 멀티에이전트는 채팅 대비 **약 15배 토큰**이고, 코딩은 "진짜 병렬izable한 구간이 리서치보다 적다". 넓은 탐색 구간이 실제로 있을 때만.

**주의점**

- **flaky 테스트**를 같은 시그니처로 오판하지 말 것: 시그니처에 **오류 클래스**를 포함하고, "동일 명령·동일 오류"일 때만 센다.
- **Hermes는 이미 해시가 있다**(논문). 새로 만들기 전에 **하드 스톱을 켤지**부터 결정.
- **"멈춤"을 실패로 보고하지 말 것.** "접근 3개를 소진했고, 다음 후보는 X"가 유용하다.
- **OMH 상태 4단계를 그대로 이식할 가치가 크다.** 특히 `Code · reported done`(실행자가 완료 보고)와 `Test · verified`(게이트 통과)를 **분리 표시**하는 것 — agentproof의 "증거 없으면 done 없다"와 같은 결론이다.

## 참고 링크

**Threads**
- @felix_c888 (2026-06-22) — https://www.threads.com/@felix_c888/post/DZ4nb2dG0A3
- @davidcm01 (2026-11-20) — https://www.threads.com/@davidcm01/post/Df803xnkSq5
- @ksenia_turingpost 논문 10선 (2026-11-02) — https://www.threads.com/@ksenia_turingpost/post/DfN1cFUmJjn
- @owntheblueprint 멈춤의 설계 (2026-11-03) — https://www.threads.com/@owntheblueprint/post/DfPqNlBlGQ1

**1차**
- T. Darrigol et al., Harness Engineering (arXiv 2609.00006, 2026-07-15) — https://arxiv.org/abs/2609.00006
- oh-my-hermes README — https://github.com/rlaope/oh-my-hermes · Releases(v5.0.2, 2026-12-01) — https://github.com/rlaope/oh-my-hermes/releases
- Anthropic 4부작: Building effective agents — https://www.anthropic.com/research/building-effective-agents · Effective context engineering — https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents · Multi-agent research system — https://www.anthropic.com/engineering/multi-agent-research-system

**이 아카이브의 연결 문서**
- 로드맵: [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)
- 훅 하네스: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)
- 하네스 채택(pstack): [`harness-adoption-pstack`](2026-12-02-harness-adoption-pstack.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙](2026-12-02-harness-adoption-pstack.md) — 이 지도 위에서 '직접 만들 부품'과 '사서 쓸 완제품'을 가른다
- 🤝 함께 쓰기 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 로드맵 Phase 위에 '부품 목록'을 얹는 지도 — 감사 체크리스트
- 🤝 함께 쓰기 (0.7): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](2026-12-02-agent-instruction-layer.md) — 지시 계층은 '규칙·문서' 부품 — 하네스 7개 중 루프·컨텍스트와 맞물린다
- 🤝 함께 쓰기 (0.7): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 확장성·안전 하위시스템의 실제 구현(훅) — 권고 11의 실행면
- 🤝 함께 쓰기 (0.6): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 오케스트레이션 하위시스템의 패턴 쪽 분류

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](../00-threads-automation-inbox/2026-12-10-unhobbling-agent-harnesses.md) — 7개 하위시스템 지도는 "무엇을 갖출까" — 이 문서는 같은 지도에서 "무엇을 덜어낼까"를 측정으로 정한다
- 🤝 이 문서와 함께 쓰기 (0.8): [하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙](2026-12-02-harness-adoption-pstack.md) — 7개 하위시스템 지도 위에 얹는 '완제품' — 어디를 사고 어디를 직접 만드는지
- 🤝 이 문서와 함께 쓰기 (0.7): [컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"](2026-12-02-compaction-policy-folding.md) — 기억·컨텍스트 하위시스템의 구체 정책 — 미들웨어 파이프라인 승격 사례
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — 하네스 7개 하위시스템 — 4계층을 코드 수준 부품 목록으로 내린 지도
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [AI가 "사용자"가 되어 UX를 재는 방식 — 페르소나 에이전트 시뮬레이션](../00-threads-automation-inbox/2026-12-05-ai-ux-simulation-agents.md) — 시뮬레이션도 하네스다 — 고정 뷰포트·재현 가능 실행·결과 아티팩트 규칙을 따른다

<!-- GRAPH_LINKS_END -->
