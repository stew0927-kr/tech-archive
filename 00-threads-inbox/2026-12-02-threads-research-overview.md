# 쓰레드 3갈래 리서치 — 에이전트 4계층·MCP 도구·실무 자동화 (2026-12-02)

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
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#리서치` `#에이전트` `#4계층` `#하네스` `#MCP` `#업무자동화` `#거버넌스` `#인덱스`

**한 줄** Threads에서 실제로 에이전트를 굴리는 글을 모아 **3갈래 13문서**로 나눠 정리했고, 갈래를 관통하는 결론은 "**무엇을 자동화할까보다 어디서 멈추고 누가 판단할까**" — 4계층은 순서가 있어 ①지시 → ②기억 → ③검증 → ④실행 순으로 올린다 · **읽을 때** 이 폴더에서 어느 문서부터 볼지 고를 때, 또는 같은 방식으로 리서치를 또 돌릴 때

## 원본 질문 & 캡처

사용자 요청(2026-12-02): "Threads에서 사람들이 AI 에이전트를 어떻게 활용하는지 쭉 서치하고, **유용한 게시글 하나를 볼 때마다 그 게시글에 담긴 내용과 구체적인 방법을 추가로 검색해서 정리하는 과정**을 반복해 달라." — 읽기 전용(로그인·좋아요·댓글·팔로우 없음).

**수집 방식**

- **3갈래 병렬 리서치.** ① 에이전트 아키텍처(지시·기억·검증·실행) ② 개발·코딩·MCP(도구 표면) ③ 실무·업무 자동화(병목·거버넌스·세일즈·1인 사업). 각 리서처가 Threads 검색 → 게시글 본문·댓글 열람 → 공식 문서·논문 교차 확인 → 정리까지 한 단위로 끝냈다.
- **원자료(작업 폴더, 저장소 밖)**: `downloads/threads_research_arch.md`, `downloads/threads_research_dev.md`, `downloads/threads_research_ops.md`. 이 폴더의 문서들은 그 3개를 **주제별로 다시 쪼개고 중복을 합친 결과**다(아래 '중복 처리' 표).
- **화면 캡처 없음** — 전부 텍스트 열람이다. 조회수·좋아요 수는 **2026-12-02 확인 값**이고 계속 변한다.
- **게시 날짜 표기**: 각 문서의 게시글 날짜는 Threads 화면 표시(현지 시간)를 옮긴 값이다. 비로그인 화면이 미국 시간으로 보이는 경우가 있어 **한국 시간으로는 하루 뒤인 글이 섞여 있다**(예: `02/17/26` 표시 → 2026-02-18). 날짜가 하루 틀리다고 인용이 틀린 것은 아니지만, 원문을 다시 열 때는 표시 날짜를 기준으로 본다.

**한계 (원자료의 기록 그대로)**

1. **비로그인 열람 한계**: 검색 결과가 20~30건에서 끊기고("이 주제에 관련된 스레드를 더 보려면 로그인하세요"), 프로필 타임라인도 최근 글까지만 보인다. 표본은 "검색 상위 + 게시글 상세의 관련 스레드"로 한정된다.
2. **본문만 확인한 글**: 아키텍처 파트의 `@jinwoojinlife`·`@choigpt21`·`@gpt_minje`·`@drk.park`·`@kingezv`·`@seokholeeeeee`는 '관련 스레드' 목록에서 **본문 텍스트만** 확인했고 댓글은 읽지 못했다(각 문서에 표시).
3. **링크 미확인 2건**: `@kingezv`(SSOT 반론), `@seokholeeeeee`(발주 입력 평가셋)는 게시글 URL을 확보하지 못했다.
4. **작성자 주장과 사실의 구분**: 게시글은 작성자의 경험·주장이다. 수치는 가급적 1차 문헌(논문·조사·공식 문서)으로 대체했고, 벤더 블로그만 있는 수치는 "인용된 주장"으로 표시했다(예: "숨은 여유 30%").
5. **대행사·마케팅 계정 주의**: `@levelupdigitallab`은 글마다 CTA가 붙는 대행사 계정이고 같은 계정 글에 "(가상 수치임)" 표기가 있다 — **프레임만 채택하고 수치는 인용하지 않았다.** `@true.ax.f`는 "대기업 AX 담당자"를 자처하지만 소속이 비공개다.

**다시 돌릴 때 쓸 메모** — Threads 검색은 **정확 문구 매칭**에 가깝다(`MCP 에이전트`·`agent-browser`·`Workspace MCP` → 결과 0). `MCP server`, `browser agent`, `claude code` 같은 **영문 2단어** 조합이 가장 잘 걸린다. 비로그인 상태에서 가입 유도 모달이 뜨면 `Escape`로 닫으면 되고, 게시글·프로필 링크 주소는 페이지 스크립트로 **읽기만** 해서 확보한다(로그인·쓰기·좋아요·팔로우 없음).

## 기술 핵심 요약

### 1) 4계층 체크리스트 (아키텍처 갈래의 결론)

| 계층 | 한 줄 원칙 | 최소 산출물 | 실패 신호 | 상세 |
|---|---|---|---|---|
| **① 지시** | 넘기기 전에 기준을 파일로 | `AGENT.md`(정체성/금지/출력/중단) + 위임 3줄 | 새 세션에서 결과가 매번 다름 | [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) |
| **② 기억** | 쓰기는 한 곳, 읽기는 뷰 | SSOT 1곳 + 요약 스키마(수치·출처 보존) | 매니저 봇이 숫자를 빼먹음 | [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) |
| **③ 검증** | 만든 자와 검사한 자를 분리, 루프는 훅으로 | verifier 1개 + `Stop`/`SubagentStop` 게이트 + 골든셋 | 검증자만 늘고 통과율은 그대로 | [`agent-verification-layer`](2026-12-02-agent-verification-layer.md) |
| **④ 실행** | 손과 두뇌를 분리, 자율성은 단계별 | 최소권한 자격 + 단계별 L0~L2 + 병목 측정 | 도구는 빨라졌는데 리드타임 그대로 | [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) |

**가장 중요한 한 문장**: 이 네 계층은 **순서가 있다.** ① 없이 ③을 붙이면 검증할 기준이 없고, ② 없이 ④를 붙이면 에이전트마다 다른 기억을 들고 돈다. [`agent-architecture-roadmap`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)의 Phase와 맞춰 **①→②→③→④** 순으로 올리는 것이 안전하다.

### 2) 갈래를 관통하는 세 문장

1. **경계가 성과를 가른다** — 병목은 검수자 책상으로 옮겨가고, 고객은 '누가 말하는지'에 반응하며, 자율성은 단계별로 줘야 한다. "무엇을 자동화할까"보다 "어디서 멈추고 누가 판단할까".
2. **도구 표면은 기본 차단으로 관리한다** — MCP 서버·툴·스킬은 발견됐다고 노출하지 않는다(`discovery doesn't imply exposure`). 툴 설명은 프롬프트의 일부라서 설명 변경 = 동작 변경이다.
3. **기록이 없으면 개선도 없다** — 대기 건수·중단 조건·비용·멱등 키 로그. 측정 없는 자동화 확장은 비용만 늘린다.

## 에이전트 적용 방안

### 읽는 순서 (바쁠 때)

| 순서 | 무엇을 정할 때 | 문서 |
|---|---|---|
| 1 | 에이전트 환경을 어떤 순서로 붙일지 | 이 문서 → [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) → [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) |
| 2 | 검증·승인을 어디에 걸지 | [`agent-verification-layer`](2026-12-02-agent-verification-layer.md) → [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) |
| 3 | 왜 안 빨라지는지 진단 | [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md) |
| 4 | 에이전트가 10개를 넘었을 때 | [`agent-governance-registry`](2026-12-02-agent-governance-registry.md) |
| 5 | 고객에게 나가는 문장을 AI가 쓸지 | [`sales-cs-human-touch`](2026-12-02-sales-cs-human-touch.md) → [`solo-business-rule-files`](2026-12-02-solo-business-rule-files.md) |
| 6 | 도구(MCP)·브라우저를 붙일 때 | [`uber-mcp-gateway`](2026-12-02-uber-mcp-gateway.md) → [`google-workspace-mcp-addendum`](2026-12-02-google-workspace-mcp-addendum.md) → [`claude-code-mcp-tasks`](2026-12-02-claude-code-mcp-tasks.md) → [`agent-browser-cli`](2026-12-02-agent-browser-cli.md) |

### 3주 적용 순서 (실무 갈래의 제안)

1. **1주차 — 계측과 대장(측정 없이 확장 금지).** ① `agent-inbox` 단계별 대기 건수·체류시간 기록 시작 ② `agents.md` 대장에 현재 돌아가는 에이전트·스케줄 전부 1행씩, **중단 조건 칸 비워 두지 않기**. 이 두 개만으로 "지금 뭐가 병목이고 뭐가 섀도인지" 답할 수 있게 된다.
2. **2주차 — 경계와 형식.** ① 업무 3분류 표(`AI 단독 / AI 초안+사람 발신 / 사람 단독`) ② 주요 스킬의 출력 형식을 "표 한 장 + 결론 세 줄"로 고정 ③ 승인 카드에 `되돌릴 수 있나` 한 줄 추가.
3. **3주차 — 상한과 재측정.** ① 검토 WIP 상한(`하루 검토 가능 건수 × 0.5`) ② 예산 70/85/100% 알림·정지 규칙 ③ 주 1회 15분 재측정 — 승인율·건당 검토시간·대기 90분위. 승인율이 100%에 붙으면 표본 감사.

### 중복 처리 (같은 사례가 두 갈래에 나온 경우)

| 사례 | 원래 등장 | 정본(이 폴더) | 다른 문서에서의 처리 |
|---|---|---|---|
| `@levelupdigitallab` TOC 병목 | 아키텍처 사례 4 + 실무 #1 | [`automation-bottleneck-review-queue`](2026-12-02-automation-bottleneck-review-queue.md) | 실행 계층은 "병목은 옮겨간다"만 인용하고 링크 |
| `@martinjang_1983` 위임/방임 + 댓글 규칙 | 아키텍처 사례 1 + 실무 #4·부록 | [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) | 1인 사업 문서는 "위임 3줄"을 링크로만 참조 |
| `@haru_shorts` 동일 작업 2회 테스트 | 아키텍처 사례 1 + 실무 #4 | [`agent-instruction-layer`](2026-12-02-agent-instruction-layer.md) | 1인 사업 문서에서 재설명하지 않음 |
| `@kingezv` SSOT 반론 | 아키텍처 사례 2 + 실무 #4 | [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md) | 1인 사업 문서는 "역할 분할 주의"로 요약 + 링크 |
| BMW/AWS L0~L2 | 아키텍처 사례 4 + 거버넌스 | [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md) | 거버넌스 문서는 "위험도별 권한"으로만 언급 |
| `@b_nam_bmw` '사람 냄새' | 실무 #3 + 1인 사업 댓글 | [`sales-cs-human-touch`](2026-12-02-sales-cs-human-touch.md) | 1인 사업 문서는 "마지막 문장은 내가"로만 |

**이 폴더의 상태** — `00-threads-inbox/`는 **검수 대기**다. 사용자가 읽고 확인한 뒤 `01-`~`06-` 원래 카테고리로 옮길 예정이며, 이동할 때는 ① 문서 상단 `relations`의 `target` 경로 ② 본문 상대 링크(`../01-...`·이 폴더의 형제 문서)를 새 위치 기준으로 고치고 ③ `python3 scripts/build_graph.py`를 다시 실행해야 한다.

## 참고 링크

**원자료 (저장소 밖 작업 폴더)**
- `downloads/threads_research_arch.md` — 에이전트 아키텍처 4계층
- `downloads/threads_research_dev.md` — 코딩·MCP·브라우저 자동화 4건
- `downloads/threads_research_ops.md` — 실무·업무 자동화 4건

**1차 문헌(공통)**
- Anthropic, Building effective agents — https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Effective context engineering for AI agents — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- HumanLayer, 12-Factor Agents — https://www.humanlayer.com/blog/12-factor-agents
- Claude Code Hooks — https://code.claude.com/docs/en/hooks
- Google Cloud, Agent Compute Engine deep dive — https://cloud.google.com/blog/topics/ai-infrastructure/agent-compute-engine-deep-dive
- AWS ML Blog, BMW Group agent governance — https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/
- METR, Q4 2026 capability update — https://metr.org/blog/2026-11-20-q4-2026-capability-update/
- TOC Institute, Five Focusing Steps — https://www.tocinstitute.org/five-focusing-steps.html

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

<!-- GRAPH_LINKS_END -->
