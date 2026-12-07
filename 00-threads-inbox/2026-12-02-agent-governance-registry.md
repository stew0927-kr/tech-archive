# 에이전트 거버넌스 — 대장·중단 조건·비용 한도·섀도 탐지

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.8
    note: trust check·$5 체크인·작업 영수증이 이 문서의 '비용 한도'를 이미 구현한 사례
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 정책 집행은 문서가 아니라 실행 지점(훅)에서 한다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.7
    note: 토큰 절감의 실제 수단 — 모델 교체보다 반복 호출 제거·캐시·프롬프트 다이어트가 먼저
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.7
    note: 위험도에 따른 권한 분리(L0~L2)와 같은 규율
-->

**날짜** 2026-12-02 · **태그** `#거버넌스` `#agent-registry` `#대장` `#중단조건` `#FinOps` `#토큰비용` `#ShadowAI` `#레지스트리` `#AX` `#Threads`

**한 줄** 전사 확산이 끝난 뒤의 문제는 "누가 만들었고 뭘 하고 얼마 쓰고 어디 접근하는지"를 답할 수 있느냐다 → **에이전트 1개 = 대장 1행(중단 조건 칸 포함)**, 비용은 showback부터, 섀도 에이전트는 "대장에 없는 세션"으로 정의하고, 등록을 무겁게 만들지 않는다 · **읽을 때** 내 스택의 에이전트·스케줄이 10개를 넘었을 때, 비용·권한·폐기 기준을 정할 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **실무·업무 자동화** 파트 2번(기업 AX 거버넌스). 화면 캡처 없음.

- `@true.ax.f` (자기소개: "대기업 AX 담당자" — 소속·실명 비공개 → **검증 불가한 자기 위치 주장**) — 2026-11-27 3개 연속 글, 작성자 답글 2026-11-29 · 조회 406 · 좋아요 3 · 답글 6 — https://www.threads.com/@true.ax.f/post/DgPN4U_E_Nk
  - "[대기업 AX 담당자 입장에서 본 26년말 현실] 미국 기업이든 한국 주요 대기업이든 전사 AI 툴 확산은 이미 상당 부분 완료됐습니다. 이미 수많은 에이전트를 실전에 배치하고 있고 … **이제 진짜 문제는 그 다음**입니다. 수없이 생겨나는 에이전트들. **누가 만들었는지, 뭘 하는지, 얼마나 토큰을 쓰는지, 어디 데이터에 접근하는지** 제대로 관리가 안 되는 상황."
  - 핵심 과제 셋: **에이전트 토큰 사용량 최적화 / 에이전트 거버넌스·보안 관리 / Shadow AI 탐지·통제**.
  - "아직도 '우리 회사 전사 AI 어떻게 확산시키지?' 단계에 머물러 있는 기업들은 이미 개인 사용자들의 Shadow AI를 통해 **회사 주요 정보가 미국 AI회사들로 상당 부분 빠져나갔을 가능성**이 높습니다. 확산은 끝났어요. 이제는 통제와 최적화의 시대입니다."
  - "AX의 중요한 포인트는 단순히 여러 모델을 쓰게 해주고 기본적인 업무 지원을 하는 것이 아닙니다 … **기존 업무들을 AI가 수행할 수 있게 스킬화하고 다양한 에이전트들을 현업에 배치**하는 것입니다." + 보고서 작성처럼 토큰 소모가 크지만 가치 정량화가 어려운 일은 Copilot류 구독제로 비용을 세이브.
  - 댓글 질문("구체적 성공사례·정량 수치를 달라")에 대한 답: "회사 보안 문제로 구체적으로 답변이 가능하신 분은 없을 겁니다. 다들 생산성 증가까지는 확인하고 있고, 이를 **매출과 연결지을 수 있는 부분과 없는 부분으로 나눠 정량·정성 ROI로 연결**하는 것이 현재 주요 과제입니다."
- `@ben.eum.v2` (Imperai 대표) — 한국 기업 AX의 3대 Execution Gap, 2026-11-23 — https://www.threads.com/@ben.eum.v2/post/DgD_ZRDIHtK (조회 98)
  - **기업 경영진·AX 의사결정자 54명 인터뷰(2026년 7~10월, 금융 27·제조 15 등)**. 표본 54명 자체가 작다는 한계를 글에서 스스로 밝힘.
  - 일부 업무에서 AI 운영 또는 부서 확장 **76%** ↔ 에이전트의 목적과 비용을 바로 파악 **17%**
  - "에이전트마다 권한·승인·기록 기준이 필요하다" **91%**, "위험도에 따라 권한을 달리해야" **83%** ↔ 정식 승인된 에이전트의 **현황**을 파악 39%, **목적·비용** 파악 17%
  - 기준이 필요하다고 답한 49명 중 **최소 82%(40명)**가 자기 회사 에이전트의 목적·비용을 바로 답하지 못함
  - 과제 종료 후 **성과와 투자금액을 연결해 설명 가능 11%** / 성과 연계 보고 희망 50%
  - **가장 눈에 띈 숫자 0%** — 과제를 멈추는 기준으로 "사전에 정한 중단 조건"이나 "담당 임원의 판단"을 고른 응답이 **하나도 없음**. "들어갈 기준은 있는데, 나올 기준은 없는 셈"
  - 진단 점수(100점 환산): 확산관리 **74** > … > 위험과 책임 **55**(최저). 경영진 63%는 성장 우선 → 넓히라는 압력이 이미 큰 상태에서 책임 체계가 가장 약하다.

## 기술 핵심 요약

글이 던진 세 과제는 2026년 하반기 클라우드·컨설팅 업계가 실제로 제품화한 순서와 겹친다. "무엇으로 하는가"를 붙이면 이렇다.

### 1) 인벤토리·레지스트리 — "관리할 수 없는 건 통제할 수 없다"

- **Microsoft Agent 365 Registry**(M365 관리센터 `Agents > All agents > Registry`): Microsoft·외부 파트너·사내 커스텀 에이전트를 한 목록으로(Entra agent identity가 없는 에이전트까지 포함). 플랫폼·채널(Copilot·Teams·Outlook·SharePoint)·**데이터 원본**(임베디드 지식/파인튜닝 모델) 필터, 항목 유형·게시 상태에 따라 `Delete`/`Remove`/`Block` 같은 관리자 조치, **소유자 없는(ownerless) 에이전트** 식별(만든 사람을 조직에서 삭제한 경우 — 집계 카드·원클릭 필터·실시간 갱신, 조치는 차단/삭제), 그리고 Entra·Defender 등 **여러 보안 플랫폼의 위험 신호를 에이전트(인스턴스)별로 모아 보는 위험 상세**. — https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-registry · 레지스트리 통합(Entra → Agent 365) 안내: https://learn.microsoft.com/en-us/entra/agent-id/agent-registry-convergence
- **AWS Agent Registry fleet view**(2026-12-01): 조직 전체 에이전트를 한 화면에, **위험 신호 + 원클릭 격리(quarantine)** + 디스커버리 정책. 같은 날 함께 나온 **Continuum for agents**는 EKS·서버리스에 컨테이너처럼 숨어 있는 **"아무도 등록하지 않은 섀도 에이전트"**를 태깅·코드 수정 없이 찾아내고, 각 에이전트가 **원래 맡은 일을 넘어서는 접근**을 표시한다. 에이전트별 **비용·사용량**도 레지스트리에 붙는다.
- **BCG(2026-08)**: 에이전트·MCP 서버·A2A 카드를 배포 시 **자동 등록**하는 중앙 카탈로그, 레지스트리 수준의 **토큰 예산·지출 한도(경보·서킷브레이커)**, 그리고 핵심은 **런타임 정책 집행** — "등록되지 않은 에이전트가 API/MCP를 호출하려 하면 **실행 지점에서** 막는다(서류가 아니라)". 섀도 에이전트는 기업 시스템에서 **행동은 못 하되 시도는 할 수 있게** 두어 골든 패스로 돌아오게 한다. — https://www.bcg.com/publications/2026/how-cios-govern-ai-agents-at-scale
- **Okta blueprint**: 섀도 AI 탐지 면을 **클라우드·네트워크 이그레스·엔드포인트·브라우저 세션·MDM·메일/협업 흐름**으로 나열. 특히 "사용자를 대신해 메일을 보내고 캘린더를 관리하는 에이전트"를 다른 로그보다 먼저 잡으라고 적는다. — https://www.okta.com/solutions/secure-ai/agentic-enterprise-blueprint/
- **의미**: "누가 만들었나"를 사람 기억에 두지 말고 **등록부**에 둔다. 등록의 경계가 곧 "발견된 에이전트"와 "통제되는 에이전트"의 경계다.

### 2) 토큰·비용 — 보고가 아니라 통제

- **FinOps for AI**: 모든 소스를 모으고(클라우드 청구·모델 제공자 사용 export·SaaS 인보이스·관측 데이터), 태그 스킴을 고정(`Project / Environment / Workload / Team / CostCenter / Purpose / Criticality / ShutdownEligible`), **먼저 showback**(보여주기) 후 chargeback. 이상 징후는 일일 지출이 아니라 **분당 토큰**으로 본다 — 에이전트 루프, 프롬프트 변경으로 토큰 2배, 모델 교체로 단가 변동. — https://www.finops.org/wg/finops-for-ai-overview/
- **Bain(2026-11-23) 설문**: 고비용·고위험 액션에 대한 **사람 승인**을 완전히 갖춘 곳 40%, **에이전트 지출 한도** 30%, 한도 도달 시 **자동 감속·정지** 17%, **팀·에이전트별 실시간 비용 추적** 13%. "어제 쓴 돈을 보여주는 대시보드는 설명은 해도 예방은 못 한다." — https://www.bain.com/insights/ai-agents-are-spending-are-cfos-in-control
- **Accenture(2026-07, 750명 설문)**: **chargeback(사용한 팀이 낸다)을 시행하는 곳은 7%** — 12곳 중 1곳에 못 미친다. 그런데 이게 비용·가치를 설명하는 **가장 강한 신호 중 하나**다: 토큰 지출을 재무 결과로 설명할 수 있는 비율이 무배분 5% → 비공식 보고 13% → showback 23% → **chargeback 32%**로 올라간다. 권고의 출발점은 제도 이름이 아니라 **워크로드 단위의 명명된 소유자 + 그 단위의 관측성**이고, 운영 워크로드마다 **명명된 사업부 스폰서**가 결과·성공지표·경제성을 설명해야 한다는 것이 보고서의 사례다. — https://www.accenture.com/content/dam/accenture/final/accenture-com/document-fy27/q1/ACN-CIO-Guide-AI-Tokenomics-Report.pdf
- **Langfuse**: 게이트웨이 키 메타데이터에 `cost_center`를 박아 요청 헤더로 못 바꾸게 하고, **단위 비용(문의 1건당·해결 티켓 1건당)**으로 환산해야 "AI 비용이 비즈니스 대화"가 된다.

### 3) Shadow AI — 뿌리는 기술이 아니라 기준

- 보조 관찰(`@fashion.ai.log`, 2026-11-02): 대기업이 AX를 못 하는 이유로 "**DX 시절에 만든 보안 기준을 AI에 그대로 갖다 대는 것**"을 든다. 그 기준으로 보면 AI는 전부 막아야 할 외부 서비스라 검토만 길어지고, 결국 **현업이 회사 몰래 쓴다**. 통제 강화가 섀도를 키우는 역설.
- 그래서 실무 순서는 "차단 → 감시"가 아니라 **"쓸 수 있는 길(골든 패스)을 먼저 깔고, 그 밖을 탐지"**다(BCG의 표현: 섀도 에이전트가 기업 시스템에서 행동하지 못하게 하되, 시도는 하게 두어 되돌아올 길을 남긴다).

## 에이전트 적용 방안

**→ 그래서 우리는 (1인·소규모 구조에도 그대로 축소 적용)**

1. **에이전트 1개 = 대장 1행.** `agents.md`(또는 `registry.md`) 한 파일에 열을 고정: `이름 / 소유자(=나) / 목적 한 줄 / 쓰는 모델 / 붙은 도구·MCP / 읽는 데이터 / 쓰는(행동하는) 권한 / 월 예산 / 중단 조건 / 마지막 실행일`. Pickle·Hermes·서브에이전트·스케줄 액션까지 전부 포함. **"누가 만들었나"가 아니라 "무엇을 대신 결정할 수 있나"를 적는 게 핵심 열**이다.
2. **중단 조건을 만들 때부터 적는다.** Imperai 조사에서 "멈추는 기준" 응답이 0%였다는 건, 우리 쪽에서도 가장 빠뜨리기 쉬운 칸이라는 뜻. 예: "월 3회 이상 오탐 → 폐기", "월 비용 $X 초과 → 일시 정지", "30일 실행 0건 → 삭제". "최근 30일 실행 0건 툴은 그달에 폐기" 같은 SaaS 규칙과 같은 발상이다.
3. **비용은 showback부터.** 세션·스케줄별 토큰·비용을 이미 남기고 있으니(작업 영수증), 주 1회 "에이전트별 지출 상위 5"만 보면 된다. 정지 규칙은 **모델이 아니라 코드**: 예산 70%·85%에서 알림, 100%에서 그 작업 스케줄 비활성화. [`n8n-nod`](../01-agents-and-orchestration/2026-12-01-n8n-nod.md)의 `$5 체크인`(한 작업이 $5 넘으면 다음 단계 전에 멈춤)이 좋은 참조 구현이다.
4. **섀도 에이전트 = "등록 안 된 세션".** 내 환경에서 섀도는 남의 회사가 아니라 **내가 만든 뒤 잊은 것**이다. 탐지 방법은 탐지 제품이 아니라 **주기적 대조**: 실행 로그에 찍힌 세션 이름 ↔ 대장의 이름. 안 맞는 게 섀도다. 주 1회 돌리는 한 줄이면 충분하다(대장 표의 첫 열을 `이름`으로 고정).

   ```bash
   # 대장(agents.md) 이름 열 vs 실행 로그 세션 이름 — 대장에 없는 것만 출력
   grep -oE '^\| *[a-z0-9._-]+ *\|' agents.md | tr -d '| ' | sort -u > /tmp/known.txt
   grep -hoE 'session[=: ]+[a-z0-9._-]+' runs/*.log | sed -E 's/.*[=: ]//' | sort -u | comm -23 - /tmp/known.txt
   ```
5. **레지스트리가 무거우면 우회가 생긴다.** Okta가 "등록을 가볍게 하라, 무거우면 팀이 공유 사람 계정으로 우회한다"고 적은 그대로다. 1인 구조에서는 Markdown 표 한 장이면 충분하고, 강제는 문서가 아니라 **실행 지점**(키·토큰 발급 시 대장 행 요구)에서 한다.

**주의점**

- **게시글의 "확산은 끝났다"는 한국 전체에 대한 검증된 사실이 아니다.** 작성자는 대기업 담당자를 자처하지만 소속이 공개되지 않았고, 조회 406회·좋아요 3의 개인 관찰이다. 반면 Imperai 조사(54명)는 방법과 한계를 밝힌 1차 자료이므로 **수치는 후자만 인용**한다.
- **거버넌스 제품을 사는 것이 거버넌스가 아니다.** 위 자료들의 공통점은 "먼저 등록·명명·예산"이고, 제품은 그다음이다. 소규모에서 제품 도입은 비용 대비 효과가 거의 없다.
- **보안 강화가 섀도를 키운다.** 새 도구를 막는 규칙을 만들 때는 반드시 "대신 쓸 수 있는 승인된 경로"를 같이 깐다. 안 그러면 사용자는 몰래 쓴다(그리고 그게 더 위험하다).
- 토큰 절감은 "싼 모델로 바꾸기"보다 **반복 호출 제거·캐시·프롬프트 다이어트**가 먼저다. 모델 교체는 마지막 카드.

## 참고 링크

**Threads 원문**
- `@true.ax.f` 26년말 AX 현실 (2026-11-27) — https://www.threads.com/@true.ax.f/post/DgPN4U_E_Nk
- `@ben.eum.v2` 한국 기업 AX의 3대 Execution Gap (2026-11-23) — https://www.threads.com/@ben.eum.v2/post/DgD_ZRDIHtK
- `@harulog.story` SK텔레콤 사내 에이전트 5,000개 보도 요약 (2026-11-03) — https://www.threads.com/@harulog.story/post/DfTA3ziEvZB

**거버넌스·비용**
- Microsoft, Agent registry in Microsoft Agent 365 (M365 관리센터 레지스트리) — https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-registry
- Microsoft, Agent Registry convergence with Microsoft Agent 365 (2026-11-17 갱신) — https://learn.microsoft.com/en-us/entra/agent-id/agent-registry-convergence
- AWS, "Agent Registry fleet view" (2026-12-01) — https://aws.amazon.com/about-aws/whats-new/2026/12/aws-agent-registry-fleet-view-governance/
- AWS, "Continuum for agents" (2026-12-01) — https://aws.amazon.com/about-aws/whats-new/2026/12/aws-continuum-for-agents-gated-preview/
- Okta, Agentic Enterprise Blueprint — https://www.okta.com/solutions/secure-ai/agentic-enterprise-blueprint/
- BCG, "Enterprise AI Control Plane: The CIO's Guide to Governing and Accelerating AI Agents" (페이지 제목 "How CIOs Can Govern AI Agents at Scale in 2026", 2026-08-14) — https://www.bcg.com/publications/2026/how-cios-govern-ai-agents-at-scale
- Bain, "AI Agents Are Spending. Are CFOs in Control?" (2026-11-23) — https://www.bain.com/insights/ai-agents-are-spending-are-cfos-in-control
- FinOps Foundation, FinOps for AI Overview — https://www.finops.org/wg/finops-for-ai-overview/
- Accenture, "The CIO's guide to AI tokenomics" — https://www.accenture.com/content/dam/accenture/final/accenture-com/document-fy27/q1/ACN-CIO-Guide-AI-Tokenomics-Report.pdf
- Langfuse, "FinOps for AI" — https://langfuse.com/resources/engineering/finops-for-ai

**이 아카이브의 연결 문서**
- 작업 영수증·$5 체크인: [`n8n-nod`](../01-agents-and-orchestration/2026-12-01-n8n-nod.md)
- 토큰 압축: [`headroom-token-compression`](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md)
- 실행 지점 집행: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 정책 집행은 문서가 아니라 실행 지점(훅)에서 한다
- 🤝 함께 쓰기 (0.8): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — trust check·$5 체크인·작업 영수증이 이 문서의 '비용 한도'를 이미 구현한 사례
- 🤝 함께 쓰기 (0.7): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 위험도에 따른 권한 분리(L0~L2)와 같은 규율
- 🤝 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 토큰 절감의 실제 수단 — 모델 교체보다 반복 호출 제거·캐시·프롬프트 다이어트가 먼저

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](2026-12-02-deterministic-gating-sandbox.md) — 무인 실행 에이전트 대장의 '중단 조건'을 훅 실패 동작과 맞춘다

<!-- GRAPH_LINKS_END -->
