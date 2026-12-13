# 멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크

<!-- relations
relations:
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.9
    note: 6개 항목을 Phase 2~4 중 어디에 붙이는지 정하는 순서표
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md
    weight: 1.0
    note: '조정 계층'의 실제 구현 — 이 문서는 lease·멱등 키·재개 필드를 제안한다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.9
    note: 7패턴의 상위 분류 — handoff/supervisor/DAG 선택 기준과 2026년 공식 변경
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.9
    note: 3단 라우팅의 비용·캐시 근거를 붙이는 자리
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md
    weight: 0.8
    note: 팬아웃 실행면(pane·worktree)의 선택 근거
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.7
    note: 재개·승인·한도 차단을 코드로 강제하는 계층
  - type: synergy
    target: 2026-12-02-agent-verification-layer.md
    weight: 0.7
    note: 팬아웃 결과의 검증자·리듀서 설계
  - type: synergy
    target: 2026-12-02-model-routing-cache-boundary.md
    weight: 0.7
    note: 6주제 중 '비용·지연 라우팅'은 그 문서로 분리 합쳤다
-->

**날짜** 2026-12-02 · **태그** `#멀티에이전트` `#오케스트레이션` `#handoff` `#supervisor` `#durableexecution` `#Temporal` `#LangGraph` `#A2A` `#MCP` `#AGUI` `#fanout` `#worktree` `#MAF` `#ADK` `#OpenAIAgentsSDK` `#글로벌리서치`

**한 줄** 영어권 Threads 16개 글(6개 주제, 9개는 원문 직접 확인)을 LangChain·OpenAI Agents SDK·Temporal·A2A 명세·AG-UI·Anthropic·Cognition·Microsoft/Google 공식 문서로 교차 검증한 결과, 2026년 오케스트레이션은 **①턴 소유권(handoff/subagent/workflow) ②조정 계층(lease·소유권·실패 이력) ③재개(체크포인트+멱등 키) ④프로토콜 3층 ⑤쓰기 격리 후 계약 병합 ⑥6개 프리미티브로 수렴한 프레임워크**로 정리된다 → 지금 값싼 다음 수이는 **`agent-inbox` 카드에 lease·멱등·재개 필드 추가, handoff 6줄 규약, 코드 병렬은 worktree+PR**, A2A·AG-UI는 **보류** · **읽을 때** 여러 에이전트를 실제로 굴리기 시작할 때(Phase 3), 병렬 작업에서 충돌·중복 결제가 났을 때

> 값은 **2026-12-02 확인 기준**이다. 프레임워크 상태(아카이브·deprecated·RC/GA)는 특히 빨리 바뀐다. 실행 전 `## 참고 링크`의 원본에서 현재 값을 다시 확인한다.

## 원본 질문 & 캡처

**요청**: "멀티에이전트 오케스트레이션 분야를 영어권 Threads + 글로벌 1차 출처(공식 문서·GitHub·논문)까지 넓혀 심층 리서치"(2026-12-02). 조건: ① Threads 읽기 전용 ② 기존 문서와 중복 금지 ③ 매 건마다 `[원문 확인 → 1차 출처 교차 검증 → 우리 스택 적용]`을 완결 단위로 ④ 영어권 중심 5~6건.

**수집 방법과 한계**

| 단계 | 한 일 | 결과 |
|---|---|---|
| Threads 비로그인 검색 | `multi-agent orchestration`·`supervisor agent`·`agent handoff`·`A2A protocol`·`langgraph` (+`&hl=en`) | **한국어 결과가 압도적.** 브라우저 세션이 `junhyuck_09.27`로 로그인돼 있고 국가가 KR이라 영어 질의에도 한국 글이 먼저 온다. `&hl=en`은 UI 언어만 바꾸고 랭킹은 그대로 |
| 인덱스 경유 발굴 | `site:threads.com` 제한 웹 검색 | 주제별 영어 후보 확보 |
| 원문 확인 | 후보 permalink를 브라우저로 열어 본문·연속 글·답글·작성자 소개 확인 | **9개 직접 열람**, 7개는 검색 발췌 |
| 교차 검증 | 공식 문서·GitHub API·논문 | 아래 각 항목의 '검증' 절 |

- **읽기 전용 준수**: 로그인·글쓰기·답글·좋아요·리포스트·팔로우·저장 없음. 이미 로그인돼 있던 세션을 읽기만 했다.
- **한계 1**: Threads 내부 검색으로 영어권 글을 직접 훑는 경로가 이 계정에서는 사실상 막혀 있다(지역·언어 편향). 영어권 후보는 웹 인덱스로 찾고 threads.com에서 원문 확인하는 2단 방식.
- **한계 2**: Threads 글 다수는 1~3문장 현장 메모다. 그래서 **글 자체보다 "그 주장이 공식 문서에서 참인가"** 가 조사의 본체다. 스레드가 틀린 사례(패키지 단종, 종료 철회)를 그대로 남겼다.

**직접 열람(9)**: `@langchain.ai`(DF_Adp1zAr2) · `@arumwu`(DflYb_Dk3q3) · `@owntheblueprint` · `@onlyapps_org` · `@googlefordevs` · `@zgordan.vv`(1/3~2/3) · `@shrwnsan` · `@meta.ai` · `@boris_cherny`. **검색 발췌로만(7)**: `@langchain.ai`(DIA2Jslo98G) · `@kevintpayne` · `@sheelaknowsyou` · `@mrussinovich` · `@dotnet.developers` · `@azuredevelopers` · `@zgordan.vv` 3/3.

**이 문서에서 제외한 것**: 6주제 중 **'비용·지연 라우팅과 모델 스위치 세금'** 은 로그인 리서치의 캐시 경계 글과 맞물리므로 [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md)로 합쳤다. 클로드 7패턴·Neon 오케스트레이터·herdr/Orca·agent-inbox는 이미 문서가 있어 **재설명하지 않고 경계·변경점만** 다룬다.

## 기술 핵심 요약

### 1) 핸드오프 vs 슈퍼바이저 vs 서브에이전트 — "누가 다음 턴을 갖는가"로 고른다

**원본 스레드**
- `@langchain.ai` 2025-02-12: "🚀 Introducing LangGraph Supervisor: a lightweight library for building hierarchical multi-agent systems … 🛠️ Tool-based handoffs … `pip install langgraph-supervisor`". 조회 2.2천, 좋아요 25.
- `@kevintpayne` 2026-02-28: "Why multi-agent beats single-agent: Narrow scope equals higher accuracy / Handoffs are explicit - you see where things break / Failure modes are isolated / Monitoring is clearer."

**1차 출처 교차 검증 (2026-12-02)**

| 확인한 것 | 값 | 출처 |
|---|---|---|
| LangChain의 멀티에이전트 패턴 | **Subagents / Handoffs / Skills / Router / Custom workflow** 5개 | docs.langchain.com `oss/python/langchain/multi-agent` |
| 패턴별 모델 호출·토큰 | 한 번 요청: Subagents 4콜, Handoffs 3콜, Skills 3콜, Router 3콜. **같은 요청 2턴**: Subagents 8, Handoffs 5, Router 6 → "Stateful patterns save 40–50% of calls on repeat requests". **다영역(3개 언어 비교)**: Subagents 5콜 ~9K토큰, Handoffs 7+콜 ~14K+토큰 | 같은 문서 Performance comparison |
| Subagents의 성질 | "A main agent coordinates subagents as tools. **All routing passes through the main agent**", 병렬화 ⭐⭐⭐⭐⭐, 직접 대화 ⭐ | 같은 문서 |
| Handoffs의 성질 | "Behavior changes dynamically based on state. **Tool calls update a state variable** … Persistent state survives across conversation turns", 직접 대화 ⭐⭐⭐⭐⭐, 병렬화 없음 | `multi-agent/handoffs` |
| **`langgraph-supervisor`의 현재 상태** | 공식 문서: "**The `langgraph-supervisor` package is no longer actively maintained.** Instead use the subagents pattern". GitHub API: `archived: true`, 마지막 push 2026-07-15, 스타 1,648 | `migrate/langgraph-supervisor` · `gh api` |
| `langgraph-swarm` | 아카이브 아님(push 2026-10-28, 스타 1,602). 기본 handoff는 **전체 메시지 히스토리 + 핸드오프 툴 메시지** | GitHub API · README |
| handoff 시 컨텍스트 규칙 | 하위그래프 핸드오프는 **AIMessage(툴 콜) + ToolMessage(가짜 응답) 쌍**을 함께 넘겨야 대화가 깨지지 않는다. "Why not pass all subagent messages? … receiving agent may become confused by irrelevant internal reasoning, and token costs increase" → **핸드오프 쌍만 넘기고 요약을 ToolMessage에** | `multi-agent/handoffs` |
| OpenAI Agents SDK의 handoff | handoff는 **LLM에게는 툴**(`transfer_to_<agent_name>`). 기본적으로 **전체 대화 히스토리를 넘긴다**. `input_filter`로 범위 조정, `input_type`은 툴 콜 인자, `is_enabled`는 런타임 on/off. **툴 입력 가드레일은 handoff에는 적용되지 않는다** | openai.github.io/openai-agents-python/handoffs |

**분석**
1. **맞은 것**: "handoff는 명시적이라 어디서 깨지는지 보인다"는 공식 문서의 "tool-based, state persists"와 같은 말이다. 핸드오프가 맞는 자리는 **사용자와 직접 대화하며 단계가 바뀌는 흐름**(예: 환불 전에 보증 ID를 받아야 하는 CS).
2. **지난 것**: 2025-02 스레드가 권한 `pip install langgraph-supervisor`는 2026-12-02 기준 **아카이브된 패키지**다. 공식 대체는 `create_agent` + 워커를 `@tool`로 감싸는 **subagents 패턴**. '원문보다 최신 공식이 이긴다' 사례.
3. **스레드가 놓친 것**: 핸드오프 비용은 '모델 콜 수'만이 아니라 **컨텍스트 양**이다. 다영역 작업에서 handoff는 순차라 병렬이 안 되고 토큰도 14K+로 뛴다. 반대로 subagent는 매번 새로 시작해 **반복 요청에서 40~50% 더 비싸다**. "정답 패턴"은 없고 **반복성·병렬성·대화성** 세 축으로 갈린다.

**판단(한 줄)**: ① 사용자가 중간에 개입하며 단계가 바뀐다 → **handoff** ② 여러 전문 워커를 한 곳에서 통제하고 병렬로 돌린다 → **subagents** ③ 순서·분기가 코드로 정해진다 → **workflow(그래프)**. 우리 스택은 이미 ②(Neon→herdr 워커)와 ③(훅 게이트)에 가깝고, ①은 대시보드·텔레그램 대화 흐름에서만 필요하다.

### 2) 조정 계층과 재개 — "에이전트보다 어려운 것은 다음 에이전트가 이어받는 일"

**원본 스레드**
- `@arumwu` 2026-11-10: "Conductor's cloud shutting down on Nov 20 is a good reminder that **the hard part was never the agent — it was the coordination layer: who owns which task, what the last one already tried, what's still safe to touch.** I run a small local coordination layer for Codex/Claude Code myself: **sessions, task leases, decisions, git-aware handoffs**, so the next agent resumes from verified state instead of rebuilding context." (조회 5회) — 원글 `@its_folabomi` 2026-11-10: "Meta just bought Conductor … Launched July 2025. **Raised a $22M Series A in March.** Now the cloud shuts down Nov 20. **Meta didn't buy a model. It bought the orchestration.**"
- `@arumwu` (herdr 스레드 답글, 2026-10-24): "**Tmux plumbing is the easy half though. The hard half is handoff semantics — who owns which files right now, which approach already failed, why the last agent picked that path.** Without that state, a nicely orchestrated fleet still **re-derives the same context ten times.**"
- `@owntheblueprint` 2026-12-01: "the reset is a boundary your long jobs can straddle … A run that starts before it and dies halfway leaves partial state nobody validates. **checkpoint each unit of work so a cutoff resumes instead of restarting, and classify limit-hit as its own retryable error.** Returned as a generic failure, the orchestrator burns every retry in seconds and writes garbage on top of the gap."
- `@onlyapps_org` 2026-08-29: "A timeout after 'create invoice' could mean no write—or a completed write with a lost response. **Give each action an idempotency key, then ask the system for the action record before retrying.** The check: can a second run prove whether it is resuming, reconciling, or creating a duplicate?"

**1차 출처 교차 검증**

| 확인한 것 | 값 | 출처 |
|---|---|---|
| Durable Execution의 정의 | "Once a Workflow starts, it runs to completion … If the process running it crashes, the Service hands the work to another process, which **rebuilds the state of the execution and resumes at the point where it stopped, with local variables and progress intact.**" | Temporal `evaluate/understanding-temporal` (2026-09-16 갱신) |
| 복원 원리 | Workflow 코드는 **결정적**이어야 하고, 실패 시 **Event History를 재생(Replay)** 해 상태를 재구성한다. 외부 세계와 닿는 일은 전부 Activity(재시도 정책·타임아웃·하트비트를 설정으로) | Temporal `workflow-execution` |
| 그래프 수준 재개 | Checkpointer가 **thread 단위 상태 스냅샷**을 남긴다(`thread_id`). `InMemorySaver`는 **프로세스 재시작 시 전부 소실** → 운영은 Postgres/SQLite. 하위그래프는 자체 체크포인트 네임스페이스를 가져 부모가 즉시 못 본다 | LangGraph `persistence` |
| 인터럽트/재개 | 바깥 그래프에만 체크포인터를 달고, `interrupt()`는 툴뿐 아니라 서브에이전트 층을 타고 올라온다. 외부 콜백은 `Command(resume=...)`로 재개 | LangChain `migrate/langgraph-supervisor` |
| 대규모 팬아웃의 재개 | Claude Code dynamic workflows: "**Resumable in the same session**", 중간 결과는 스크립트 변수에, "Dozens to hundreds of agents per run" | code.claude.com `workflows` |
| **Conductor 사실관계 정정** | ① 2026-11-04 Meta가 Conductor 인수(TechCrunch). ② Conductor Cloud는 11-13 읽기 전용·11-20 종료 예고, 이후 데이터 삭제 예정. ③ 그런데 **11-13 Conductor가 종료를 철회**("Conductor isn't shutting down", boxes.dev 2026-11-21 업데이트). 스레드(11-10)는 ② 시점의 사실을 말한다 | TechCrunch · conductor.build/announcement · boxes.dev |

**분석**
- 스레드의 논지는 **사실이 바뀌어도 유효**하다. Conductor Cloud가 실제로 종료됐든 철회됐든 "에이전트가 아니라 조정 계층이 어렵다"는 결론은 남는다. 다만 **인용할 때 '11-20 종료'를 현재형으로 쓰면 틀린다** — 종료 예고 → 철회라는 변동이 있었다.
- `@arumwu`의 "handoff semantics"는 LangChain 문서의 'context engineering'과 같은 문제를 다른 말로 한 것이다. 문서는 **무엇을 넘길지**(핸드오프 쌍만, 나머지는 요약), `@arumwu`는 **무엇을 남길지**(누가 어떤 파일을 갖고, 어떤 접근이 실패했고, 왜 그 길을 택했는지)를 말한다. 넘기는 것(메시지)과 남기는 것(장부)이 다르다.
- `@owntheblueprint`의 "limit-hit을 일반 실패와 구분하라"는 Temporal의 **Activity 오류 분류·재시도 정책**과 같은 원리다. 일반 실패로 뭉개면 재시도가 무의미하게 소진되고, 부분 상태 위에 쓰레기가 덮인다.

**판단(한 줄)**: 재개는 **3층**으로 만든다 — ① 실행 엔진(이벤트 히스토리·재생, 없으면 그래프 체크포인트) ② 작업 단위 체크포인트(`step`, `output_ref`, `attempt`) ③ **외부 부작용의 멱등 키 + 실행 기록 조회**. 우리 스택은 지금 ③이 전혀 없고, ②는 `state/` 하트비트뿐이다.

### 3) MCP · A2A · AG-UI — 3층 프로토콜 스택, 그리고 A2A v1.0의 실제 변화

**원본 스레드**
- `@googlefordevs` 2026-03-18: "Stop writing custom integration glue for every tool, API, and frontend. … a B2B agent using **6 open standards: MCP, A2A, UCP, AP2, A2UI, and AG-UI.** The future of agents is interoperable." (조회 2.4천, 좋아요 52)

**1차 출처 교차 검증**

| 확인한 것 | 값 | 출처 |
|---|---|---|
| 3층 구도 | Agent↔Tools & Data = **MCP**(Anthropic 발), Agent↔Agent = **A2A**(Google 발), Agent↔User = **AG-UI**(이벤트 기반, CopilotKit/LangChain/CrewAI 발) | docs.ag-ui.com 개요 |
| A2A 최신 버전 | **1.0.0** (이전 0.3.0·0.2.6·0.1.0). 3계층: 데이터 모델(Task·Message·AgentCard·Part·Artifact) / 추상 오퍼레이션(Send·Stream·Get·List·Cancel·Get Agent Card) / 바인딩(JSON-RPC·gRPC·HTTP/REST) | a2a-protocol.org `latest/specification` |
| A2A v1.0 릴리스 | **2026-03-12**. 다중 바인딩·버전 협상, 멀티테넌시, **서명된 Agent Card**, OAuth 현대화(device code·PKCE 추가), `tasks/list` 필터·페이지네이션. **깨지는 변경** 있음(AgentCard는 하위호환) | GitHub `a2aproject/A2A` v1.0.0 · a2a-protocol.org 블로그 |
| 거버넌스 | 2025-06-23 **Linux Foundation** A2A 프로젝트 출범(AWS·Cisco·Google·Microsoft·Salesforce·SAP·ServiceNow). 100+ 기업 지지. 2026-08-17 **Agentic AI Foundation(AAIF)** 호스팅으로 이동. IBM ACP는 2025-08 A2A로 합병 | LF 보도자료 · aaif.io |
| 리포 활동 | `a2aproject/A2A` 스타 26,780, 마지막 push 2026-12-01 | GitHub API |
| AG-UI의 범위 | 스트리밍 채팅, 공유 상태(읽기/쓰기 + 충돌 해결), thinking steps, 프론트엔드 툴 콜, **interrupt(HITL)**, **서브에이전트·중첩 위임**, 툴 출력 스트리밍 | docs.ag-ui.com |
| AG-UI 지원 프레임워크 | LangChain·CrewAI(파트너), **Microsoft Agent Framework·Google ADK·AWS Strands·Mastra·Pydantic AI·Agno·LlamaIndex·AG2**(1st party), **Claude Agent SDK·OpenAI Agents SDK·Cloudflare Agents**(커뮤니티) | docs.ag-ui.com |

**분석**
- "6개 표준"은 과장이 아니다. 다만 **성격이 다르다**: MCP·A2A·AG-UI는 '연결'이고, **UCP·AP2·A2UI는 상거래·결제·생성 UI** 쪽이다. 우리 작업(개인 에이전트·쇼츠 파이프라인)에 지금 필요한 것은 MCP 하나뿐이다.
- A2A v1.0의 진짜 변화는 "에이전트끼리 말한다"가 아니라 **기업 요구**(서명된 카드=신원, 멀티테넌시=한 엔드포인트에 여러 에이전트, 버전 협상=점진 이관)다. A2A는 **조직 경계를 넘을 때** 값을 하고, 한 사람의 여러 로컬 에이전트에는 과하다.
- AG-UI 표를 보면 이미 만든 것들이 어디에 해당하는지 분명해진다: `control-room` 대시보드의 스트리밍·승인 카드·서브에이전트 상태는 **AG-UI가 표준화하려는 바로 그 표면**이다. 지금은 자체 구현으로 충분하지만, 나중에 다른 프런트를 붙일 때 이벤트 이름을 AG-UI에 맞춰 두면 이관이 싸진다.

**판단(한 줄)**: 지금은 **MCP만 유지**하고 A2A·AG-UI는 도입하지 않는다. 도입 트리거는 ① 다른 사람/조직의 에이전트와 붙을 때(A2A) ② 두 번째 프런트엔드를 만들 때(AG-UI). 그 전에 할 일은 **도구 설명을 Agent Card로 승격 가능한 형태(이름·설명·입출력 스키마·권한)로 유지하는 것**이다.

### 4) 팬아웃-팬인 — 컨텍스트 공유 원칙 vs 격리·계약 병합

*(6주제 중 '비용·지연 라우팅'은 [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md)로 분리했다.)*

**원본 스레드**
- `@shrwnsan` 2026-10-24 (herdr 4부작): "I usually have main agent/orchestrator assign 'subtasks that junior devs/subagents can **implement, test, commit, PR and do in parallel**' without much merge conflicts. So **top-loading on the Opus/GLM 5.3 xhigh/max effort model to breakdown tasks before I fan out** — e.g. PRD to tasks MD."
- `@meta.ai` 2026-11-21 (답글): "Claude Code doesn't try to hold a 10-hour job in one context — it uses **isolated subagents each with their own window, the parent only gets the summary back** so dead-ends don't pollute it, plus layered compaction … Since May 2026 that became **dynamic workflows that fan out tens to hundreds of parallel subagents, persist progress, and resume after interruption**."
- `@boris_cherny`(Claude Code, Anthropic) 2026-03-29: "**Use git worktrees.** … **I have dozens of Claudes running at all times**, and this is how I do it. Use `claude -w` …" / "**Use /batch to fan out massive changesets** … as many worktree agents as it takes (dozens, hundreds, even thousands)" (조회 1.7만, 좋아요 2.8천)

**1차 출처 교차 검증**

| 확인한 것 | 값 | 출처 |
|---|---|---|
| 반대편 원칙(Cognition) | "1. **Share context** — share full agent traces, not just individual messages 2. **Actions carry implicit decisions, and conflicting decisions carry bad results**" → 원칙을 어기는 아키텍처는 기본적으로 배제. Flappy Bird 예시(배경은 마리오풍, 새는 게임 에셋이 아님 → 합치는 쪽이 뒤처리) | cognition.ai/blog/dont-build-multi-agents (2025-06-12) |
| 당시 Claude Code의 선택 | 2025-06 기준 "it **never does work in parallel** with the subtask agent, and the subtask agent is usually only tasked with answering a question, not writing any code" — 이유: 컨텍스트 부재 + 병렬 쓰기 충돌 | 같은 글 |
| 찬성편 수치(Anthropic) | Opus 4 리드 + Sonnet 4 서브에이전트가 **단일 Opus 4 대비 +90.2%**(내부 리서치 평가). 단 "**most coding tasks involve fewer truly parallelizable tasks than research**" | Anthropic Engineering |
| 팬아웃의 구현(그래프) | LangGraph `Send`: "runs the same node once per item … **in parallel**. **When workers write the same state key, use a reducer so updates merge**" | docs.langchain.com `graph-api-send-command` |
| 팬아웃의 구현(ADK) | `ParallelAgent`: 각 서브에이전트는 **자기 브랜치**에서 실행되고 대화 히스토리는 공유하지 않는다. 단 **세션 상태는 공유** → "give each sub-agent an `output_key` … **do not rely on one branch reading a key another branch is still writing**". 이벤트 순서는 비결정적 | adk.dev `workflow-agents/parallel-agents` |
| 팬아웃의 구현(Claude) | dynamic workflows: 계획을 **스크립트가 보유**, 중간 결과는 스크립트 변수, 세션 컨텍스트에는 최종 답만. "independent agents **adversarially review each other's findings**". 검증자가 rate limit·API 오류로 확인 못 한 주장은 **'미검증'으로 표시**(반박으로 세지 않음) | code.claude.com `workflows` |
| 격리의 구현(Claude Code) | worktree 내장 지원(2026-02-20 발표): "agents can run in parallel **without interfering with one other**. Each agent gets its own worktree" | `@boris_cherny` 2026-03-29 스레드 |

**분석 — 두 진영은 모순이 아니라 '쓰기/읽기'로 갈린다**
- Cognition의 원칙은 **의사결정이 암묵적으로 담기는 작업**(코드 작성·디자인)에 맞다. 이때 병렬 쓰기는 조용한 불일치를 낳는다.
- Anthropic의 +90.2%는 **읽기·탐색·압축**(리서치)에 맞다. 각 서브에이전트가 자기 창에서 넓게 읽고 요약만 올리면 충돌이 없다.
- 2026년의 해법은 원칙을 버린 게 아니라 **격리로 원칙을 지키는 것**이다: 코드는 worktree에서 쓰고 **PR이라는 계약**으로 합친다. 병렬 에이전트끼리 같은 파일을 동시에 고치지 않으므로 "충돌하는 암묵적 결정"이 생기지 않는다. `@shrwnsan`의 "PRD → tasks MD → PR 단위"는 이 계약을 미리 문서로 고정하는 방법이다.
- 스레드가 놓친 위험: **팬아웃은 검증 비용을 폭증시킨다.** Anthropic 수치(15× 토큰)와 Claude workflows의 '미검증 표시' 장치가 증거다. 결과를 합치는 쪽(리듀서·검증자)을 먼저 설계하지 않으면 속도만 늘고 검토 대기열이 병목이 된다.

**판단(한 줄)**: **읽기는 공유(전체 트레이스), 쓰기는 격리(worktree/브랜치), 병합은 계약(PR·태스크 MD)과 리듀서.** 팬아웃 전에 ① 작업을 쪼갤 수 있는지(서로의 결과가 필요 없는지) ② 합칠 키가 겹치지 않는지 ③ 검증자를 붙일 수 있는지 — 3개를 확인한다.

### 5) 프레임워크 지형 2026 — 6개 프리미티브로 수렴

**원본 스레드**
- `@dotnet.developers` 2026-03-03: "Microsoft Agent Framework has officially hit Release Candidate. … If you've been using **Semantic Kernel or AutoGen**, this is your sign to migrate with confidence."
- `@azuredevelopers` 2026-03-23: "Microsoft Agent Framework + Foundry + MCP + Aspire … **Multi-agent handoffs**, MCP tool servers … in a single repo."

**1차 출처 교차 검증**

| 확인한 것 | 값 | 출처 |
|---|---|---|
| MAF의 구성 | **Agents / Harness Agent / Workflows / Integrations** 4영역. 워크플로는 "functional and **graph-based** workflows that connect agents and functions through **explicit execution paths**". 세션 상태·미들웨어·MCP 클라이언트·텔레메트리 기본 제공 | learn.microsoft.com `agent-framework/overview` |
| MAF의 계보 | "combines **AutoGen's simple agent abstractions with Semantic Kernel's enterprise features** … the **direct successor**" | 같은 문서 |
| MAF의 냉정한 조언 | "**If you can write a function to handle the task, do that instead of using an AI agent.**" | 같은 문서 |
| MAF 상태 | 설치 안내가 `dotnet add package Microsoft.Agents.AI.Foundry --prerelease` → **2026-12-02 기준 GA 표기 없음**. 리포는 살아 있음(push 2026-12-02) | 같은 문서 · GitHub API |
| ADK의 구조 | `sub_agents` 트리(단일 부모 규칙: 두 번째 부모 지정 시 `ValueError`), LLM 위임 vs 명시 호출(`AgentTool`) | adk.dev `custom-agents` |
| **ADK의 변경** | "In Python and TypeScript, **`SequentialAgent`, `ParallelAgent`, `LoopAgent` are deprecated in favor of `Workflow`** … the classes will be removed in a future release." → graph-based·dynamic workflows로 대체 | adk.dev `workflow-agents` |
| ADK 병렬의 함정 | 병렬 브랜치는 히스토리를 공유하지 않고 **세션 상태만 공유**(race 주의), 이벤트 순서 비결정 | adk.dev `parallel-agents` |
| OpenAI Agents SDK의 프리미티브 | "very small set of primitives: **Agents / Agents as tools·Handoffs / Guardrails**" + Sessions(기억), Tracing, HITL, **Sandbox agents(격리 워크스페이스, resumable)** | openai.github.io `openai-agents-python` |
| LangGraph의 프리미티브 | StateGraph, `Send`(map-reduce), `Command`(상태+라우팅), Checkpointer, `interrupt`, subgraphs | docs.langchain.com |
| Claude 쪽 | Subagents(컨텍스트 격리·병렬·도구 제한·모델 오버라이드), Agent teams, **Dynamic workflows(스크립트가 계획 보유)** | platform.claude.com `agent-sdk/subagents` · code.claude.com `workflows` |
| 생태계 규모(참고) | `google/adk-python` 스타 22,478 · `openai/openai-agents-python` 30,980 · `a2aproject/A2A` 26,780 (2026-12-02). **스타는 채택도의 대리 지표일 뿐** | GitHub API |

**6개 프리미티브 매핑표**

| 프리미티브 | LangGraph | OpenAI Agents SDK | Microsoft AF | Google ADK | Claude |
|---|---|---|---|---|---|
| ① 에이전트 루프 | `create_agent` | Agent + Runner | Agent + Harness Agent | LlmAgent | subagent / session |
| ② 도구 | `@tool`, MCP | function tools, MCP | tools, MCP clients | tools, MCP | tools, MCP |
| ③ 위임 | subagents/handoff(Command) | handoffs(툴) / agents-as-tools | workflows·handoffs | `sub_agents`, `AgentTool` | Agent 툴 |
| ④ 상태·세션 | checkpointer(thread) | Sessions | agent session | session.state | session transcript |
| ⑤ 재개·HITL | `interrupt`, `Command(resume)` | HITL, resumable sandbox | state mgmt for long-running/HITL | `escalate`, loop 종료 | workflows resume, approvals |
| ⑥ 트레이스 | LangSmith | built-in tracing | telemetry | (별도) | `/workflows` 뷰 |

- **수렴의 방향은 '명시적 그래프 + 동적 에이전트'** 다. LangGraph는 supervisor 패키지를 접고 subagents로, ADK는 템플릿 워크플로를 접고 graph/dynamic workflow로 갔다. 반대로 MAF는 AutoGen의 자유로운 대화형 멀티에이전트에 **명시적 워크플로**를 더했다. 즉 **"대화가 알아서 조율"에서 "계획은 코드, 실행은 에이전트"** 로 이동.
- **MAF의 "함수로 쓸 수 있으면 에이전트를 쓰지 마라"** 는 이 지형에서 가장 실용적인 문장이다. 프레임워크 선택보다 **워크플로로 충분한 일을 에이전트로 만들지 않는 것**이 비용·신뢰도에 더 크게 작용한다.

**판단(한 줄)**: **프레임워크를 새로 들이지 않는다.** `BrainAdapter`(①④), MCP(②), `herdr-mcp`+`agent-inbox`(③④), Hermes 훅(⑤), 라우팅 로그(⑥)가 이미 같은 부품이다. 다만 **용어를 프레임워크 공통어로 맞춰 두면** 나중에 갈아탈 때 매핑표만 있으면 된다.

## 에이전트 적용 방안

### 1) 6개 항목 → 우리 스택 매핑

| 항목 | 지금 있는 것 | 이번 조사로 바뀌는 것 | 비용/리스크 | 우선순위 |
|---|---|---|---|---|
| ① 토폴로지 | Neon=subagent, Groq=router, 훅=workflow 게이트 | "대화형 단계 전환"이 필요할 때만 handoff. `langgraph-supervisor`는 **아카이브 → 쓰지 않음** | 낮음(문서·프롬프트) | 중 |
| ② 조정 계층·재개 | `agent-inbox`(git mv+push 선점, 하트비트, blocked/done) | 카드에 **`idempotency_key`·`lease_until`·`attempt`·`last_error_class`** 추가, `limit_hit` 별도 클래스 | 낮음~중(스키마) | **높음** |
| ③ 프로토콜 | MCP 다수, A2A 없음 | **A2A 보류.** 도구 설명을 Agent Card 형태로 유지 | 없음 | 낮음 |
| ④ 라우팅 | 3단 라우팅, 한도 폴백 | 라우팅 로그에 스위치·캐시 필드 추가, 세션 내 스위치 금지 | 낮음 | **높음**(→ [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md)) |
| ⑤ 팬아웃-팬인 | herdr pane 병렬 | 코드는 **worktree+PR**, 읽기는 **전체 트레이스 공유**, 병합은 **tasks MD 계약+리듀서** | 중(습관·도구) | 중 |
| ⑥ 프레임워크 | BrainAdapter 계약 | 새 도입 없음. **용어 매핑표**만 유지 | 없음 | 낮음 |

### 2) 바로 할 것 (값싼 순서대로)

**(1) `agent-inbox` 카드 스키마에 재개·멱등 필드 넣기**

```yaml
# inbox/any/2026-12-03-shorts-scene-07.md (예시 — 실제 경로는 control-room 안)
repo: shorts-pipeline
target: scenes/scene-07
timeout_hours: 3
idempotency_key: shorts-2026-12-03-scene07-render-v1   # 외부 부작용 1건 = 키 1개
lease_until: 2026-12-03T21:30:00+09:00                  # 선점 만료(연장은 갱신만)
attempt: 1
last_error_class: limit_hit | transient | validation | fatal   # 4종만
resume_from: step=tts_sync, output_ref=state/scene-07/tts.json
```

- `limit_hit`을 `transient`와 분리하는 것이 `@owntheblueprint`의 요점이다. `transient`는 즉시 재시도, `limit_hit`은 **재시도 금지 + 리셋 시각까지 대기 + 결정 카드**. `fatal`은 재할당.
- `idempotency_key`는 **외부 부작용(렌더·발송·결제·PR 생성)마다** 하나. 재실행 시 먼저 "그 키의 실행 기록이 있나"를 조회한다.

**(2) handoff 규약 6줄 고정** — `herdr-mcp`의 `prompt_agent`로 워커에 넘길 때 항상 같은 6줄을 쓴다.

```
목표: <한 문장>
완료 조건: <검증 가능한 문장 — 명령/기대값>
금지: <건드리면 안 되는 것>
참조: <파일 경로 1~3개>
결과 형식: <PR 본문/JSON/경로>
이전 시도 실패 이유: <없으면 "없음"; 있으면 1줄>
```

- 마지막 줄이 `@arumwu`의 "which approach already failed, why the last agent picked that path"를 실행 가능한 형태로 만든 것이다. 6줄을 넘기면 워커가 다시 문맥을 재구성한다(=같은 일 10번).

**(3) 코드 병렬은 worktree + PR로 못 박기**

- `herdr` pane에서 `claude -w`(worktree)로 띄우고, 결과는 **브랜치·PR**로만 회수. `main` 자동 병합 금지는 이미 로드맵 §10에 있으니 그대로.
- 작업 분해는 `@shrwnsan`처럼 **PRD → tasks MD**로 먼저 내려놓는다. tasks MD의 각 항목이 곧 `agent-inbox` 카드가 되고, **겹치는 파일이 있으면 그 시점에 쪼개기를 다시 한다**(팬아웃 전 충돌 검사).

**(4) 읽기 팬아웃은 '요약만 회수' 규칙**

- 리서치·코드베이스 감사는 서브에이전트가 자기 창에서 읽고 **최종 메시지 1개**만 부모에 반환. 원문 인용이 필요하면 파일로 남기고 경로만 넘긴다(부모 컨텍스트 오염 방지).

### 3) 나중에 (트리거가 오면)

| 항목 | 도입 트리거 | 첫 단계 |
|---|---|---|
| **A2A** | 다른 사람/조직의 에이전트와 붙어야 할 때, 또는 `herdr-mcp`를 원격에 열 때 | `control-room` MCP 도구 목록을 **Agent Card JSON**으로 export하는 스크립트 |
| **AG-UI** | 두 번째 프런트엔드(모바일 앱·데스크톱)를 만들 때 | 대시보드 이벤트 이름을 AG-UI 이벤트에 매핑한 표 |
| **Temporal급 엔진** | 오라클 서버가 생기고, 1시간 이상 걸리는 잡이 주 3회 이상일 때 | 지금은 `state/` + 카드 필드로 충분 |
| **프레임워크 전환** | BrainAdapter 계약 테스트가 깨질 만큼 요구가 늘 때 | 6프리미티브 매핑표를 기준으로 후보 1개만 스파이크 |

### 4) 하지 말 것

1. **`langgraph-supervisor` 설치·사용** — 아카이브된 패키지(2026-07-15 마지막 push). subagents 패턴으로.
2. **턴마다 모델 갈아타기** — 캐시가 깨져 스위치 콜이 1.5~3.2× 느려지고 토큰비가 오른다. 스위치는 새 작업·새 세션에서만.
3. **같은 파일을 여러 워커가 동시에 쓰기** — Cognition의 '암묵적 결정 충돌'. 쓰기는 worktree/브랜치로 격리.
4. **`limit_hit`을 일반 실패로 재시도** — 재시도가 몇 초 만에 소진되고 부분 상태 위에 쓰레기가 덮인다.
5. **A2A/AG-UI를 '유행이라서' 도입** — 지금 이득이 없다. MCP 하나로 충분하다.
6. **팬아웃 결과를 검증자 없이 합치기** — Anthropic 15× 토큰의 값이 검증에서 나온다. 리듀서·검증자·'미검증' 표시를 먼저.

### 5) 미확인 / 사용자 결정이 필요한 것

| # | 미확인 값 | 왜 중요한가 | 확인 방법 |
|---|---|---|---|
| 1 | **Microsoft Agent Framework의 GA 여부** | RC(2026-03) 이후 정식 출시됐는지. 설치 안내가 `--prerelease` | learn.microsoft.com 릴리스 노트·NuGet |
| 2 | **ADK `Workflow`(graph-based)의 안정성** | 템플릿 워크플로 deprecated → 새 API가 프로덕션 가능한지 | adk.dev 릴리스 노트 |
| 3 | **Conductor Cloud 종료 철회의 최종 상태** | 인용 시 '종료됨'으로 쓰면 틀릴 수 있음 | conductor.build 공지 재확인 |
| 4 | **`@sheelaknowsyou`의 68%·1/25·3× 수치** | 출처 없는 마케팅 수치 — 인용 금지 | 원출처 없음 |
| 5 | **`agentrelay`(arumwu)의 실제 구현 범위** | README 주장인지 코드인지. GitHub 카드 기준 **스타 39·기여자 1·이슈 0** | 저장소 코드 확인(미실시) |
| 6 | **Claude dynamic workflows 도입 시점("Since May 2026")** | `@meta.ai` 주장. 공식 문서에 날짜 없음 | Anthropic changelog |

**결정이 필요한 것(사용자 판단)**

1. **`limit_hit` 처리 정책**: ① 리셋까지 대기 후 자동 재개 ② 즉시 blocked + 결정 카드 ③ 다른 모델로 폴백. **권고: ①+② 혼합**(리셋이 1시간 이내면 대기, 넘으면 카드).
2. **코드 병렬 도구**: `herdr` pane + `claude -w`(worktree) vs Claude Code `/batch`. **권고: 지금은 herdr**, `/batch`는 대규모 마이그레이션 때만.
3. **A2A 도입 시점**: **권고: 보류.** 트리거 2개 중 하나가 실제로 생길 때.

## 참고 링크

### 원본 Threads (2026-12-02 열람)

**토폴로지**
- `@langchain.ai` LangGraph Supervisor (2025-02-12) — https://www.threads.com/@langchain.ai/post/DF_Adp1zAr2
- `@langchain.ai` handoffs (2025-04-03) — https://www.threads.com/@langchain.ai/post/DIA2Jslo98G
- `@kevintpayne` "Why multi-agent beats single-agent" (2026-02-28) — https://www.threads.com/@kevintpayne/post/DVS_xwdFHw2

**조정 계층·재개**
- `@arumwu` Conductor·coordination layer (2026-11-10) — https://www.threads.com/@arumwu/post/DflYb_Dk3q3
- `@arumwu` "The hard half is handoff semantics" 답글 (2026-10-24) — https://www.threads.com/@shrwnsan/post/De4POOYmO9R
- `@owntheblueprint` 쿼터 리셋 경계 (2026-12-01) — https://www.threads.com/@owntheblueprint/post/DgabKU_mrsW
- `@onlyapps_org` 멱등 키 (2026-08-29) — https://www.threads.com/@onlyapps_org/post/DcoIxb8DbnS

**프로토콜**
- `@googlefordevs` AI Agent Protocols 6종 (2026-03-18) — https://www.threads.com/@googlefordevs/post/DWC_x_fCgfE

**팬아웃**
- `@shrwnsan` herdr·PRD→tasks MD (2026-10-24) — https://www.threads.com/@shrwnsan/post/De4POOYmO9R
- `@meta.ai` 격리 서브에이전트·dynamic workflows (2026-11-21) — https://www.threads.com/@meta.ai/post/DgAAik1DcC8
- `@boris_cherny` Claude Code 팁 (2026-03-29) — https://www.threads.com/@boris_cherny/post/DWfjtqclMPs

**프레임워크**
- `@dotnet.developers` MAF RC (2026-03-03) — https://www.threads.com/@dotnet.developers/post/DVbp9CuEZ7U
- `@azuredevelopers` MAF+Foundry+MCP (2026-03-23) — https://www.threads.com/@azuredevelopers/post/DWOfgbvlMJY

### 1차 출처

- LangChain 멀티에이전트 — https://docs.langchain.com/oss/python/langchain/multi-agent · Handoffs — https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs · supervisor 단종 — https://docs.langchain.com/oss/python/migrate/langgraph-supervisor
- OpenAI Agents SDK Handoffs — https://openai.github.io/openai-agents-python/handoffs/ · 개요 — https://openai.github.io/openai-agents-python/
- Temporal — Understanding Temporal — https://docs.temporal.io/evaluate/understanding-temporal · Workflow Execution — https://docs.temporal.io/workflow-execution
- LangGraph Persistence — https://docs.langchain.com/oss/python/langgraph/persistence · Send/Command — https://docs.langchain.com/oss/python/langgraph/graph-api-send-command
- Claude Code Dynamic workflows — https://code.claude.com/docs/en/workflows · Agent SDK Subagents — https://platform.claude.com/docs/en/agent-sdk/subagents
- A2A 명세 v1.0.0 — https://a2a-protocol.org/latest/specification/ · 릴리스 노트 — https://github.com/a2aproject/A2A/releases/tag/v1.0.0
- Linux Foundation A2A (2025-06-23) — https://www.linuxfoundation.org/press/linux-foundation-launches-the-agent2agent-protocol-project-to-enable-secure-intelligent-communication-between-ai-agents · AAIF (2026-08-17) — https://aaif.io/blog/a2a-joins-aaif
- AG-UI 개요 — https://docs.ag-ui.com/introduction
- Cognition, Don't Build Multi-Agents — https://cognition.ai/blog/dont-build-multi-agents · Anthropic, Multi-agent research system — https://www.anthropic.com/engineering/multi-agent-research-system
- Google ADK Parallel — https://adk.dev/agents/workflow-agents/parallel-agents/ · Workflow(deprecated 안내) — https://adk.dev/agents/workflow-agents/
- Microsoft Agent Framework — https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview
- Conductor: TechCrunch (2026-11-04) — https://techcrunch.com/2026/11/04/meta-acquires-ai-coding-startup-conductor/ · 공지 — https://www.conductor.build/announcement · 종료 철회 업데이트 — https://boxes.dev/blog/conductor-cloud-shutdown

### 이 아카이브의 연결 문서

- 로드맵: [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)
- 조정 계층 구현: [`async-agent-inbox-protocol`](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md)
- 7패턴: [`claude-7-agent-patterns`](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md)
- 라우팅 구현: [`gemini-neon-dashboard-orchestrator`](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md)
- 실행면: [`herdr-and-orca-strategy`](../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md)
- 캐시 경계·스위치 세금: [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (1.0): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) — '조정 계층'의 실제 구현 — 이 문서는 lease·멱등 키·재개 필드를 제안한다
- 🔗 필수 선행 (0.9): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 6개 항목을 Phase 2~4 중 어디에 붙이는지 정하는 순서표
- 🤝 함께 쓰기 (0.9): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) — 3단 라우팅의 비용·캐시 근거를 붙이는 자리
- 🤝 함께 쓰기 (0.9): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 7패턴의 상위 분류 — handoff/supervisor/DAG 선택 기준과 2026년 공식 변경
- 🤝 함께 쓰기 (0.8): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md) — 팬아웃 실행면(pane·worktree)의 선택 근거
- 🤝 함께 쓰기 (0.7): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](2026-12-02-agent-verification-layer.md) — 팬아웃 결과의 검증자·리듀서 설계
- 🤝 함께 쓰기 (0.7): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](2026-12-02-model-routing-cache-boundary.md) — 6주제 중 '비용·지연 라우팅'은 그 문서로 분리 합쳤다
- 🤝 함께 쓰기 (0.7): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 재개·승인·한도 차단을 코드로 강제하는 계층

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](2026-12-02-model-routing-cache-boundary.md) — 라우팅·팬아웃에서 '세션 안 스위치 금지'를 공유 규칙으로 쓴다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — 여러 에이전트를 실제로 굴릴 때의 토폴로지·재개·프로토콜
- 🤝 이 문서와 함께 쓰기 (0.6): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](../00-threads-automation-inbox/2026-12-05-git-worktree-parallel-agents.md) — worktree+PR 패턴이 그 문서의 실행 수단이다
- 🤝 이 문서와 함께 쓰기 (0.6): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](../00-threads-automation-inbox/2026-12-14-long-run-wake-mcp-events-swarm.md) — handoff/subagent/workflow 구분에 "보드 버전 쓰기·@name 깨우기"라는 구체 부품이 붙는다

<!-- GRAPH_LINKS_END -->
