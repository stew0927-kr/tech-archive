# 쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: 4계층을 로드맵 Phase 0~4 중 어디에 붙이는지 정하는 순서표
  - type: synergy
    target: 2026-12-02-agent-instruction-layer.md
    weight: 0.7
    note: ① 지시 계층 상세
  - type: synergy
    target: 2026-12-02-agent-memory-ssot.md
    weight: 0.7
    note: ② 기억 계층 상세
  - type: synergy
    target: 2026-12-02-agent-verification-layer.md
    weight: 0.7
    note: ③ 검증 계층 상세
  - type: synergy
    target: 2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.7
    note: ④ 실행 계층 상세
  - type: synergy
    target: 2026-12-02-harness-anatomy-recommendations.md
    weight: 0.7
    note: 하네스 7개 하위시스템 — 4계층을 코드 수준 부품 목록으로 내린 지도
  - type: synergy
    target: 2026-12-02-model-routing-cache-boundary.md
    weight: 0.7
    note: 모델 분업·라우팅의 비용 근거(캐시 경계·스위치 세금)
  - type: synergy
    target: 2026-12-02-multi-agent-orchestration-topology.md
    weight: 0.7
    note: 여러 에이전트를 실제로 굴릴 때의 토폴로지·재개·프로토콜
  - type: synergy
    target: 2026-12-02-agentproof-task-contract.md
    weight: 0.7
    note: '증거 없으면 done 없다' — 작업 계약·위험등급의 실행 형식
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#리서치` `#에이전트` `#4계층` `#하네스` `#MCP` `#업무자동화` `#거버넌스` `#인덱스`

**한 줄** Threads 리서치를 **3갈래 13문서 + 추가 4갈래 12문서 = 25문서**로 정리했고, 갈래를 관통하는 결론은 "**무엇을 자동화할까보다 어디서 멈추고 누가 판단할까**" — 4계층은 ①지시 → ②기억 → ③검증 → ④실행 순으로 올리고, 그 위에 **하네스 부품·모델 캐시 경계·오케스트레이션**을 얹는다 · **읽을 때** 이 폴더에서 어느 문서부터 볼지 고를 때, 같은 방식으로 리서치를 또 돌릴 때

## 원본 질문 & 캡처

사용자 요청(2026-12-02): "Threads에서 사람들이 AI 에이전트를 어떻게 활용하는지 쭉 서치하고, **유용한 게시글 하나를 볼 때마다 그 게시글에 담긴 내용과 구체적인 방법을 추가로 검색해서 정리하는 과정**을 반복해 달라." — 읽기 전용(로그인·좋아요·댓글·팔로우 없음).

**다섯 번의 수집(모두 2026-12-02)**

| 회차 | 방식 | 산출 | 이 폴더에 들어온 문서 |
|---|---|---|---|
| 1차 | 비로그인 3갈래 병렬(아키텍처·개발/MCP·실무) | `threads_research_arch.md` · `dev.md` · `ops.md` | 13문서(개요 + 12) |
| 2차 | **로그인 상태** 심층(댓글·연속 스레드) + 1차 보완 | `threads_research_loggedin.md` | 4문서 |
| 3차 | 영어권 추가 4건 | `threads_research_extra.md` | 4문서 |
| 4차 | 영어권 하네스 6건(+부록) | `research_harness_global.md` | 3문서 |
| 5차 | 멀티에이전트 오케스트레이션 16글(6주제) | `research_orchestration_global.md` | 1문서(라우팅 주제는 2차 문서로 합침) |

- **원자료(작업 폴더, 저장소 밖)**: `downloads/`의 위 5개 파일. 이 폴더 문서들은 그것들을 **주제별로 다시 쪼개고 중복을 합친 결과**다(아래 '중복 처리' 표).
- **화면 캡처 없음** — 전부 텍스트 열람이다. 조회수·좋아요 수는 **2026-12-02 확인 값**이고 계속 변한다.
- **게시 날짜 표기**: 각 문서의 Threads 날짜는 화면 표시(현지 시간)를 옮긴 값이다. 비로그인 화면이 미국 시간으로 보이는 경우가 있어 **한국 시간으로는 하루 뒤인 글이 섞여 있다**(예: `02/17/26` 표시 → 2026-02-18).

**한계 (원자료의 기록 그대로)**

1. **비로그인 열람 한계**: 검색 결과가 20~30건에서 끊기고("이 주제에 관련된 스레드를 더 보려면 로그인하세요"), 프로필 타임라인도 최근 글까지만 보인다. 로그인 상태에서도 **일부 답글을 "일부 추가 답글은 확인할 수 없습니다"로 숨긴다**.
2. **본문만 확인한 글**: 1차의 `@jinwoojinlife`·`@choigpt21`·`@gpt_minje`·`@drk.park`·`@kingezv`·`@seokholeeeeee`는 '관련 스레드' 목록에서 **본문 텍스트만** 확인했고 댓글은 읽지 못했다. 2차 로그인 리서치에서 `@kingezv`·`@seokholeeeeee`는 **permalink를 확정**하고 답글 범위를 밝혔다.
3. **작성자 주장과 사실의 구분**: 게시글은 작성자의 경험·주장이다. 수치는 가급적 1차 문헌(논문·조사·공식 문서)으로 대체했고, 벤더 블로그만 있는 수치는 "인용된 주장"으로 표시했다.
4. **대행사·마케팅 계정 주의**: `@levelupdigitallab`은 글마다 CTA가 붙는 대행사 계정이고 "(가상 수치임)" 표기가 있다. `@true.ax.f`는 "대기업 AX 담당자"를 자처하지만 소속이 비공개다. 3차의 `@sheelaknowsyou` "68% 절감"은 **출처 없는 마케팅 수치**로 인용하지 않았다.
5. **언어·지역 편향**: 5차에서 `&hl=en`을 줘도 이 계정(국가 KR)에서는 한국어 글이 먼저 랭킹된다. 영어권 후보는 **웹 인덱스로 찾고 threads.com에서 원문 확인**하는 2단 방식을 썼다.

**다시 돌릴 때 쓸 메모** — Threads 검색은 **정확 문구 매칭**에 가깝다(`MCP 에이전트`·`agent-browser`·`context compaction`·`agent sandbox` → 결과 0). `MCP server`, `browser agent`, `claude code`, `agent memory`, `code review` 같은 **영문 2단어** 조합이 가장 잘 걸린다. 비로그인 가입 유도 모달은 `Escape`로 닫고, 링크 주소는 페이지 스크립트로 **읽기만** 해서 확보한다(로그인·쓰기·좋아요·팔로우 없음).

## 기술 핵심 요약

### 1) 4계층 체크리스트 (1차 아키텍처 갈래의 결론)

| 계층 | 한 줄 원칙 | 최소 산출물 | 실패 신호 | 상세 |
|---|---|---|---|---|
| **① 지시** | 넘기기 전에 기준을 파일로 | `AGENT.md`(정체성/금지/출력/중단) + 위임 3줄 | 새 세션에서 결과가 매번 다름 | [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) |
| **② 기억** | 쓰기는 한 곳, 읽기는 뷰 | SSOT 1곳 + 요약 스키마(수치·출처 보존) | 매니저 봇이 숫자를 빼먹음 | [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) |
| **③ 검증** | 만든 자와 검사한 자를 분리, 루프는 훅으로 | verifier 1개 + `Stop`/`SubagentStop` 게이트 + 골든셋 | 검증자만 늘고 통과율은 그대로 | [`agent-verification-layer`](2026-12-02-agent-verification-layer.md) |
| **④ 실행** | 손과 두뇌를 분리, 자율성은 단계별 | 최소권한 자격 + 단계별 L0~L2 + 병목 측정 | 도구는 빨라졌는데 리드타임 그대로 | [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) |

**가장 중요한 한 문장**: 이 네 계층은 **순서가 있다.** ① 없이 ③을 붙이면 검증할 기준이 없고, ② 없이 ④를 붙이면 에이전트마다 다른 기억을 들고 돈다. [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)의 Phase와 맞춰 **①→②→③→④** 순으로 올리는 것이 안전하다.

### 2) 갈래를 관통하는 세 문장 (1차)

1. **경계가 성과를 가른다** — 병목은 검수자 책상으로 옮겨가고, 고객은 '누가 말하는지'에 반응하며, 자율성은 단계별로 줘야 한다.
2. **도구 표면은 기본 차단으로 관리한다** — MCP 서버·툴·스킬은 발견됐다고 노출하지 않는다. 툴 설명은 프롬프트의 일부라서 설명 변경 = 동작 변경이다.
3. **기록이 없으면 개선도 없다** — 대기 건수·중단 조건·비용·멱등 키 로그.

### 3) 추가 4갈래가 더한 것 — 다섯 문장

1. **모델 밖의 것이 결과와 비용을 정한다** — 결정 원장(순응성 방지)·캐시 경계·검증 스킬·기억 파일이 모델 교체보다 크게 작동한다(2차).
2. **"일이 끝났다는 증거"의 형식이 신뢰를 만든다** — 작업 계약·채점기·노트 선별·사람이 읽는 양이 각각 같은 말을 한다(3차).
3. **하네스는 취향이 아니라 부품 목록이다** — 7개 하위시스템으로 나누면 "우리가 어디가 약한지"가 표로 남는다(4차).
4. **기본값이 사고를 만든다** — 400K 자동 컴팩션, `onFailure` 없는 훅, `cp/mv`를 놓친 deny 규칙. **헤드리스에는 창을 명시하고, 가드는 실패 시 닫히게** 한다(4차).
5. **오케스트레이션은 '누가 다음 턴을 갖는가'와 '다음 에이전트가 무엇을 이어받는가'로 갈린다** — 톱로지보다 **조정 계층·재개·멱등 키**가 어렵다(5차).

## 에이전트 적용 방안

### 읽는 순서 (바쁠 때)

| 순서 | 무엇을 정할 때 | 문서 |
|---|---|---|
| 1 | 에이전트 환경을 어떤 순서로 붙일지 | 이 문서 → [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) → [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) |
| 2 | 검증·승인을 어디에 걸지 | [`agent-verification-layer`](2026-12-02-agent-verification-layer.md) → [`agentproof-task-contract`](2026-12-02-agentproof-task-contract.md) |
| 3 | 하네스가 어디가 약한지 | [`harness-anatomy-recommendations`](2026-12-02-harness-anatomy-recommendations.md) → [`harness-adoption-pstack`](2026-12-02-harness-adoption-pstack.md) |
| 4 | 모델 분업·비용·캐시 | [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md) → [`compaction-policy-folding`](2026-12-02-compaction-policy-folding.md) |
| 5 | 무인 실행·자동 모드 안전 | [`deterministic-gating-sandbox`](2026-12-02-deterministic-gating-sandbox.md) → [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) |
| 6 | 여러 에이전트를 굴릴 때 | [`multi-agent-orchestration-topology`](2026-12-02-multi-agent-orchestration-topology.md) → [`async-agent-inbox-protocol`](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) |
| 7 | AI에게 내 결정을 검토시킬 때 | [`decision-review-anti-sycophancy`](2026-12-02-decision-review-anti-sycophancy.md) |
| 8 | 기억에 무엇을 남길지 | [`agent-memory-salience`](2026-12-02-agent-memory-salience.md) → [`knowledge-layers-learning-word`](2026-12-02-knowledge-layers-learning-word.md) |
| 9 | 리뷰·채점 기준 | [`agent-code-review-capacity`](2026-12-02-agent-code-review-capacity.md) → [`serverbench-agent-eval`](2026-12-02-serverbench-agent-eval.md) |
| 10 | 왜 안 빨라지는지 진단 | [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md) → [`agent-governance-registry`](2026-12-02-agent-governance-registry.md) |
| 11 | 고객에게 나가는 문장을 AI가 쓸지 | [`sales-cs-human-touch`](2026-12-02-sales-cs-human-touch.md) → [`solo-business-rule-files`](2026-12-02-solo-business-rule-files.md) |
| 12 | 도구(MCP)·브라우저를 붙일 때 | [`uber-mcp-gateway`](2026-12-02-uber-mcp-gateway.md) → [`google-workspace-mcp-addendum`](2026-12-02-google-workspace-mcp-addendum.md) → [`claude-code-mcp-tasks`](2026-12-02-claude-code-mcp-tasks.md) → [`agent-browser-cli`](2026-12-02-agent-browser-cli.md) |

### 3주 적용 순서 (1차 실무 갈래의 제안)

1. **1주차 — 계측과 대장(측정 없이 확장 금지).** ① `agent-inbox` 단계별 대기 건수·체류시간 기록 시작 ② `agents.md` 대장에 현재 돌아가는 에이전트·스케줄 전부 1행씩, **중단 조건 칸 비워 두지 않기**.
2. **2주차 — 경계와 형식.** ① 업무 3분류 표(`AI 단독 / AI 초안+사람 발신 / 사람 단독`) ② 주요 스킬의 출력 형식을 "표 한 장 + 결론 세 줄"로 고정 ③ 승인 카드에 `되돌릴 수 있나` 한 줄 추가.
3. **3주차 — 상한과 재측정.** ① 검토 WIP 상한(`하루 검토 가능 건수 × 0.5`) ② 예산 70/85/100% 알림·정지 규칙 ③ 주 1회 15분 재측정 — 승인율·건당 검토시간·대기 90분위.

### 중복 처리 (같은 사례·주제가 여러 갈래에 나온 경우)

| 사례·주제 | 원래 등장 | 정본(이 폴더) | 다른 문서에서의 처리 |
|---|---|---|---|
| `@levelupdigitallab` TOC 병목 | 1차 아키텍처 사례 4 + 실무 #1 | [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md) | 실행 계층은 "병목은 옮겨간다"만 인용 |
| `@martinjang_1983` 위임/방임 | 1차 아키텍처 사례 1 + 실무 #4 | [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) | 1인 사업 문서는 "위임 3줄" 링크만 |
| `@kingezv` SSOT 반론 | 1차 아키텍처 + 실무 + 2차 보완 | [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) | '방을 나눠도 되는 3조건'도 여기로 |
| BMW/AWS L0~L2 | 1차 아키텍처 + 거버넌스 | [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) | 거버넌스는 "위험도별 권한"만 |
| **모델 스위칭·캐시 경계** | 2차 사례 2 + 5차 주제 4(SHADOWPREFILL) | [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md) | 5차 문서는 라우팅 절을 빼고 링크만 |
| **압축(compaction)** | 1차 기억 문서 1줄 + 4차 사례 2 | [`compaction-policy-folding`](2026-12-02-compaction-policy-folding.md) | 기억 문서는 "보존 목록" 한 줄만 |
| **하네스 부품/채택** | 2차 사례 3(pstack) + 4차 사례 1(7개 하위시스템) | 각각 [`harness-adoption-pstack`](2026-12-02-harness-adoption-pstack.md) · [`harness-anatomy-recommendations`](2026-12-02-harness-anatomy-recommendations.md) | 지도(anatomy)와 완제품(pstack)으로 역할 분리, 상호 링크 |
| **'증거 없으면 done 없다'** | 3차 agentproof + 4차 OMH 4단계 | [`agentproof-task-contract`](2026-12-02-agentproof-task-contract.md) | 하네스 문서 부록은 OMH 상태 4단계만 |
| **기억 선별 vs 저장 위치** | 3차 Anthropic 기억 + 1차 SSOT | [`agent-memory-salience`](2026-12-02-agent-memory-salience.md) · [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) | 위치(SSOT)와 선별(무엇을)로 분리 |
| **리뷰 용량** | 3차 @amyleecodes + 1차 병목 문서 | [`agent-code-review-capacity`](2026-12-02-agent-code-review-capacity.md) | 병목 문서는 TOC·WIP 상한만 |

### 이 폴더의 상태

`00-threads-inbox/`는 **검수 대기**다(2026-12-02 기준 **25문서**). 사용자가 읽고 확인한 뒤 `01-`~`06-` 원래 카테고리로 옮길 예정이며, 이동할 때는 ① 문서 상단 `relations`의 `target` 경로 ② 본문 상대 링크(`../01-...`·이 폴더의 형제 문서)를 새 위치 기준으로 고치고 ③ `python3 scripts/build_graph.py`를 다시 실행해야 한다.

## 참고 링크

**원자료 (저장소 밖 작업 폴더)**
- `downloads/threads_research_arch.md` — 에이전트 아키텍처 4계층(1차)
- `downloads/threads_research_dev.md` — 코딩·MCP·브라우저 자동화(1차)
- `downloads/threads_research_ops.md` — 실무·업무 자동화(1차)
- `downloads/threads_research_loggedin.md` — 로그인 상태 보완·신규 4건(2차)
- `downloads/threads_research_extra.md` — 영어권 추가 4건(3차)
- `downloads/research_harness_global.md` — 영어권 하네스 6건(4차)
- `downloads/research_orchestration_global.md` — 멀티에이전트 오케스트레이션 6주제(5차)

**1차 문헌(공통)**
- Anthropic, Building effective agents — https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Effective context engineering for AI agents — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- HumanLayer, 12-Factor Agents — https://www.humanlayer.com/blog/12-factor-agents
- Claude Code Hooks — https://code.claude.com/docs/en/hooks
- T. Darrigol et al., Harness Engineering (arXiv 2609.00006) — https://arxiv.org/abs/2609.00006
- Tam et al., Folding vs Compaction (arXiv 2611.28244) — https://arxiv.org/abs/2611.28244
- ServerBench (arXiv 2611.06841) — https://arxiv.org/abs/2611.06841
- Anthropic, The components of agent memory — https://www.anthropic.com/research/components-of-agent-memory
- agentproof (MIT) — https://github.com/whoisthisadam/agentproof
- AWS ML Blog, BMW Group agent governance — https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/

**이 아카이브의 연결 문서**
- 적용 순서: [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)
- 지식 그래프 규칙: [`knowledge-graph-relations`](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 4계층을 로드맵 Phase 0~4 중 어디에 붙이는지 정하는 순서표
- 🤝 함께 쓰기 (0.7): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](2026-12-02-agent-instruction-layer.md) — ① 지시 계층 상세
- 🤝 함께 쓰기 (0.7): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](2026-12-02-agent-memory-ssot.md) — ② 기억 계층 상세
- 🤝 함께 쓰기 (0.7): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — ④ 실행 계층 상세
- 🤝 함께 쓰기 (0.7): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](2026-12-02-agent-verification-layer.md) — ③ 검증 계층 상세
- 🤝 함께 쓰기 (0.7): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](2026-12-02-agentproof-task-contract.md) — '증거 없으면 done 없다' — 작업 계약·위험등급의 실행 형식
- 🤝 함께 쓰기 (0.7): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](2026-12-02-harness-anatomy-recommendations.md) — 하네스 7개 하위시스템 — 4계층을 코드 수준 부품 목록으로 내린 지도
- 🤝 함께 쓰기 (0.7): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](2026-12-02-model-routing-cache-boundary.md) — 모델 분업·라우팅의 비용 근거(캐시 경계·스위치 세금)
- 🤝 함께 쓰기 (0.7): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](2026-12-02-multi-agent-orchestration-topology.md) — 여러 에이전트를 실제로 굴릴 때의 토폴로지·재개·프로토콜

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](../00-threads-automation-inbox/2026-12-03-threads-automation-overview.md) — 앞선 25문서 리서치 인덱스 — 에이전트 구조 쪽, 여기는 실행·발행 쪽
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](../00-threads-automation-inbox/2026-12-04-threads-automation-overview.md) — 에이전트 구조(4계층) 리서치 — 이번 회차의 '검증자 격리·완료 기준'은 그 3계층의 실행판

<!-- GRAPH_LINKS_END -->
