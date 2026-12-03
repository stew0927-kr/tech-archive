# 실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: 4계층 중 ④ 실행 계층 — 로드맵 Phase와 붙이는 위치
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: L0~L2 자율성 단계와 승인 게이트의 같은 결론
  - type: synergy
    target: ../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md
    weight: 0.7
    note: 격리 실행 환경을 얹을 ARM64 서버 후보(오라클 A1·GCP)
  - type: synergy
    target: 2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.8
    note: 병목이 옮겨가는 문제의 상세(TOC·대기열 산수)는 그 문서로 분리
  - type: guards
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.7
    note: 자체 샌드박스·Vault·작업 영수증으로 zero-secrets를 흉내 낸 구현
-->

**날짜** 2026-12-02 · **태그** `#agent` `#실행계층` `#하네스` `#sandbox` `#AgentComputeEngine` `#zero-secrets` `#bounded-autonomy` `#L0` `#L2` `#비용` `#METR` `#Threads`

**한 줄** 에이전트를 늘리는 것이 아니라 **일할 컴퓨터를 먼저 정한다** — 두뇌(모델 호출·행동 결정)와 손(코드·셸·브라우저 실행)을 분리하고, 장기 비밀 없이 세션 단명 자격만 주며, 자율성은 에이전트가 아니라 **단계별 L0~L2**로 배정한다 · **읽을 때** 에이전트에게 브라우저·셸을 쥐여 줄 때, 무인 실행 환경을 설계할 때, "도구는 빨라졌는데 리드타임은 그대로"일 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **에이전트 아키텍처 4계층** 파트의 ④ 실행 계층. 화면 캡처 없음.

- `@kswo6248` — Agent Compute Engine (2026-11-15 · 좋아요 25) — https://www.threads.com/@kswo6248/post/DfvXp30k-3O
  - 인용: "기존에는 사람이 직접 서비스에 접속하고 여러 기능을 사용하면서 목적을 달성했다면, 앞으로는 **사람이 AI에게 목적을 전달하고 AI가 여러 서비스를 이용해 업무를 수행**하는 방식으로 확장될 수 있다고. 구글은 … AI가 독립적으로 일할 수 있는 컴퓨터 환경을 만들고 있는데, **AI가 어디까지 접근하고 행동할 수 있는지 권한을 설정**하고, **이전에 하던 업무도 이어서 진행**할 수 있도록 하는 거래."
- `@peterkimpmp` — 현장 요구 637건 (2026-11-04 · 좋아요 339) — https://www.threads.com/@peterkimpmp/post/DfT1IBbEfz9
  - 원문(LinkedIn): https://kr.linkedin.com/posts/tykim_현장에서-모은-ai-에이전트-요구-637건-중-사내-챗봇은-5였습니다-activity-7523634556722200576-S3xE
  - 고객 17곳 워크숍·컨설팅에서 모은 요구 637건: **사내 문서 챗봇형 5.3%**, 검토·판정/문서 초안/검산/추적·알림이 **4분의 3 안팎**(원장 77.1%, 독립 재분류 73.8%), **기동 조건이 적힌 요구의 89.3%는 사람이 부르지 않아도 돌아야** 했고, **원장에 운영 중으로 기록된 22건은 두 곳에 모여 있었다**(= 대부분은 문서에만 있고 실제 운영되지 않음).
- `@build_alfie` — 브라우저 에이전트 채용 공고 (2026-11-27경 · 좋아요 13) — https://www.threads.com/@build_alfie/post/DgM-FzWgZNw
  - 체험단 플랫폼 운영사가 사내 AI OS·CS 자동화를 만들며 요구하는 스택: **Browser Agent, Computer Use, Playwright, MCP, Agentic Workflow**. 업무 예: 외부 플랫폼 체험단 검색·신청·취소, 블로그 원고 작성·포스팅, 구매 리뷰 작성·등록, 자연어 기반 브라우저 자동화.
  - 아키텍처 관점의 의미: **"웹을 사람 대신 조작하는 일"이 별도 직무·별도 실행 기반을 요구할 만큼 일반화**됐다는 신호(구현 세부는 브라우저·MCP 문서에서).

**이 문서에서 분리한 것** — `@levelupdigitallab`의 TOC 병목 사례는 실무 자동화 리서치와 정면으로 겹치므로 **`2026-12-02-automation-bottleneck-review-queue.md` 한 곳에만** 두고, 여기서는 "병목은 옮겨간다"는 결론만 인용한다.

## 기술 핵심 요약

### 1) harness(두뇌)와 sandbox(손)를 분리한다 — Google Agent Compute Engine

2026-10-22 Google Cloud 공식 블로그: — https://cloud.google.com/blog/topics/ai-infrastructure/agent-compute-engine-deep-dive

- 에이전트를 **harness("brain": 모델을 호출하고 다음 행동을 결정)**와 **sandbox("hands": 코드·셸·브라우저를 실행)**로 나눈다. Gemini 팀과 Gemini for business 팀이 각자 이 구조를 택했다.
- 각 에이전트에 **하드웨어 격리된 마이크로VM**을 주고, 컨테이너 속도와 VM 격리를 동시에 얻는다.
- **zero-secrets**: 게스트 환경에 장기 비밀·OAuth refresh token·서비스 계정 키를 두지 않는다. 대신 **세션 범위 SPIFFE 인증서 + 단명 토큰**만 주고, 장기 자격은 호스트 밖에서 **Agent Gateway가 mTLS 신원과 egress 정책을 검증한 뒤** 그때그때 교환한다.
- **대부분의 에이전트는 대기 상태**다(모델 응답 대기·사용자 답 대기). 그래서 툴 호출이 끝나 "생각 중"으로 들어가면 **체크포인트 후 idle로 전환**해 활성 자원을 0에 가깝게 만들고, 다음 호출에 빠르게 복원한다. 스냅샷/포크/되감기 지원.
- 정적 페이지·런타임은 호스트 전체에서 **DAX + Copy-on-Write로 메모리 중복 제거**.

### 2) 자율성은 에이전트 단위가 아니라 "단계" 단위로 준다 — BMW/AWS

- **L0 Human-in-the-loop**: 모든 행동에 명시적 승인(신규·고위험의 시작점)
- **L1 Human-on-the-loop**: 자율 실행하되 비동기 사람 검토에 올림(중간 위험)
- **L2 Autonomous within guardrails**: 정책 경계 안에서 독립 실행. **경계는 프롬프트가 아니라 결정론적 코드로 강제**
- "**신뢰 수준은 에이전트가 아니라 단계별로 배정**한다. 한 워크플로에 세 수준이 다 있을 수 있다."
- 거버넌스는 **통합 계층(MCP 게이트웨이·중앙 레지스트리)**에서 강제해 프레임워크·모델 교체에도 살아남게 한다.

— https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/

### 3) 비용은 "능력"이 아니라 "긴 작업"에서 터진다 — METR

2026-11-20 METR: 시간 지평이 **3.61개월마다 2배**(TH1.1+TH2), 단순 외삽하면 200시간 과제 50% 성공이 2027년 7월. 그러나 **lifecycle cost가 높은 과제 집합에서는 같은 길이에서 성능이 2.9배 나쁘고(1.5 doubling 손해)**, 비용이 2배가 되면 50% 도달이 **약 4.6개월 늦어진다**. — https://metr.org/blog/2026-11-20-q4-2026-capability-update/

→ "에이전트가 똑똑해지고 있으니 다 맡기자"가 아니라, **비용이 큰 작업(긴 컨텍스트·다단계·검증 반복)에서 정확도가 먼저 무너진다**는 뜻. 실행 계층 설계(샌드박스 재사용·idle 비용·캐시)가 성능만큼 중요하다.

### 4) 수요는 챗봇이 아니다 — 637건 데이터

검토·판정/초안/검산/추적이 4분의 3, 챗봇형은 5.3%. "기동 조건이 적힌 요구의 89.3%는 사람이 부르지 않아도 돌아야" 한다는 것은 **실행 계층이 스케줄·이벤트 기반으로 서 있어야** 한다는 뜻이다. 반면 원장에 "운영 중"으로 남은 22건이 두 곳에 몰려 있다는 관찰은 **등록과 실제 운영의 간극**(거버넌스 문서 주제)을 보여준다.

## 에이전트 적용 방안

| 계층 | 지금 | 권장 변경 |
|---|---|---|
| **두뇌** | Neon(`agy`) + 3단 라우팅 | 유지. **라우팅 결정과 이유를 로그로**(BMW의 "routing telemetry") |
| **손** | herdr pane / WSL2 / Playwright·Playwriter | **신뢰 수준별로 실행 환경 분리**: 탐색·초안=L1(격리 브라우저), 쓰기·발행=L0(승인) |
| **신원** | 계정 세션 재사용 | 에이전트별 **최소권한 자격**. 장기 토큰을 프롬프트·스킬 파일에 두지 않는다 |
| **대기 비용** | 상시 프로세스 | 배치·스케줄 작업은 **idle 시 종료/스냅샷**. `scheduled-actions`의 `check.sh`가 이 역할 |
| **병목** | — | 파이프라인 단계별 **대기 건수**를 먼저 센다(접수→생성→검수→발행). 검수가 병목이면 에이전트 추가 금지, 검수 기준 간소화/룰 통과 |

**바로 할 진단 (30분)**

1. shorts/control-room 파이프라인의 각 단계에서 **"지금 대기 중인 항목 수"**를 적는다.
2. 가장 큰 숫자가 **사람이 승인/검수하는 단계**인지 확인. 그렇다면 자동화 추가는 역효과.
3. 그 단계의 **통과 기준을 3줄로** 줄이고, 룰로 통과시킬 수 있는 유형을 분리(L2 후보).
4. 2주 뒤 같은 측정. 병목이 옮겨갔는지 본다.

**주의점**

- **"에이전트에게 컴퓨터를 준다"는 곧 공격면을 준다.** ACE도 zero-secrets·세션 인증서·egress 정책으로 방어한다. 우리 환경에서 흉내 낼 최소선: **장기 토큰 미보관, 세션 단위 단명 자격, 발신 대상 allowlist**.
- **검수 기준을 풀면 품질 사고가 난다.** L2로 올릴 때는 **평가 데이터(검증 계층 문서)로 근거를 만든 뒤** 올린다(BMW도 "가정이 아니라 측정된 평가 데이터"를 요구).
- **병목 측정 없이 "자동화 도입"을 보고하면** 대표 승인 단계가 병목인 채로 티켓만 쌓인다. 도입 전후 **대기 건수**를 같은 방식으로 재야 한다.
- **챗봇형 요구는 5.3%뿐**이라는 데이터는 "사내 챗봇 만들기"가 대표 사례처럼 보이는 착시를 깬다. 우리도 **검토·검산·추적** 쪽이 실제 수요일 가능성이 높다.

## 참고 링크

**Threads 원문**
- `@kswo6248` Agent Compute Engine (2026-11-15) — https://www.threads.com/@kswo6248/post/DfvXp30k-3O
- `@peterkimpmp` 현장 요구 637건 (2026-11-04) — https://www.threads.com/@peterkimpmp/post/DfT1IBbEfz9
- `@build_alfie` 브라우저 에이전트 스택 (2026-11-27경) — https://www.threads.com/@build_alfie/post/DgM-FzWgZNw

**공식 문서·논문**
- Google Cloud, Agent Compute Engine deep dive (2026-10-22) — https://cloud.google.com/blog/topics/ai-infrastructure/agent-compute-engine-deep-dive
- AWS ML Blog, BMW Group agent governance (2026-11-19) — https://aws.amazon.com/blogs/machine-learning/how-the-bmw-group-governs-hundreds-of-agents-across-thousands-of-developers/
- METR, Q4 2026 capability update (2026-11-20) — https://metr.org/blog/2026-11-20-q4-2026-capability-update/

**이 아카이브의 연결 문서**
- 승인 범위·단계별 자율성: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 자체 샌드박스 개인 비서: [`n8n-nod`](../01-agents-and-orchestration/2026-12-01-n8n-nod.md)
- 브라우저 실행 기반: [`playwright-vs-playwriter`](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md), [`agent-browser-cli`](2026-12-02-agent-browser-cli.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — L0~L2 자율성 단계와 승인 게이트의 같은 결론
- 🤝 함께 쓰기 (0.8): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](2026-12-02-automation-bottleneck-review-queue.md) — 병목이 옮겨가는 문제의 상세(TOC·대기열 산수)는 그 문서로 분리
- 🤝 함께 쓰기 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 4계층 중 ④ 실행 계층 — 로드맵 Phase와 붙이는 위치
- 🛡️ 안전장치 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — 자체 샌드박스·Vault·작업 영수증으로 zero-secrets를 흉내 낸 구현
- 🤝 함께 쓰기 (0.7): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — 격리 실행 환경을 얹을 ARM64 서버 후보(오라클 A1·GCP)

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [n8n 워크플로를 Claude Code로 만들고 고치기 — n8n MCP](../00-threads-automation-inbox/2026-12-03-n8n-mcp-claude-code.md) — 두뇌(에이전트)와 손(n8n) 분리 — MCP로 워크플로를 고칠 수 있다는 것은 권한을 준다는 뜻
- 🤝 이 문서와 함께 쓰기 (0.8): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](2026-12-02-automation-bottleneck-review-queue.md) — 실행 계층의 '병목은 옮겨간다' 결론과 같은 사례를 이 문서가 상세히 다룬다
- 🤝 이 문서와 함께 쓰기 (0.8): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](2026-12-02-deterministic-gating-sandbox.md) — 실행 계층의 L0~L2·zero-secrets를 실제 권한 계산·샌드박스로 구체화
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](2026-12-02-threads-research-overview.md) — ④ 실행 계층 상세
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"](2026-12-02-compaction-policy-folding.md) — 무인 실행의 '조용한 실패'를 막는 상한(압축 루프·예산)과 함께 본다
- 🤝 이 문서와 함께 쓰기 (0.6): [Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판](2026-12-02-agent-browser-cli.md) — 손(sandbox) 계층의 브라우저 실행 기반 후보
- ↔️ 비교/대안으로 참조함 (0.5): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](../00-threads-automation-inbox/2026-12-04-eval-context-isolation.md) — 도커·Dev Container 격리 대신 설정 폴더·플래그만으로 기억 섞임을 끊는 가벼운 경로

<!-- GRAPH_LINKS_END -->
