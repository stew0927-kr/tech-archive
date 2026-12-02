# Google Workspace MCP·CLI GA와 AI Tools Addendum — 2027-02-01부터 에이전트는 MCP로

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md
    weight: 0.7
    note: 구글 MCP를 포함한 MCP 4종 조사의 후속 — GA·규정·쿼터 변화
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.8
    note: Gmail·Drive 파생 요약을 장기 기억에 무기한 쌓는 설계에 걸리는 30일 보관·연결 해제 규칙
  - type: synergy
    target: ../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md
    weight: 0.5
    note: 같은 구글 계정 계열의 쿼터·과금 변화를 함께 볼 때
-->

**날짜** 2026-12-02 · **태그** `#MCP` `#GoogleWorkspace` `#Gmail` `#Drive` `#AIToolsAddendum` `#OAuth` `#is_agentic` `#쿼터` `#규정` `#gwscli` `#Threads`

**한 줄** 구글은 2026-11-24 Workspace MCP 서버·`gwscli`를 GA로 내고, **AI Tools Addendum**으로 2027-02-01부터 AI 에이전트는 REST 직접 호출 대신 MCP를 쓰도록 요구한다(집행은 차단이 아니라 **쿼터 제한**) — 지금 Gmail·Drive를 붙일 계획이면 처음부터 MCP 경로·`is_agentic` OAuth 클라이언트로 설계하고, 파생 요약은 TTL을 건다 · **읽을 때** 구글 계정 자동화를 붙이기 직전, 또는 에이전트가 읽은 메일·드라이브 내용을 기억에 쌓는 설계를 할 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **개발·코딩·MCP** 파트 2번. 화면 캡처 없음.

- `@metehanariman` — 2026-11-27 (조회 시 "5일 전" · 좋아요 5) — https://www.threads.com/@metehanariman/post/DgNY9Trm4qf
  - "Google made its Workspace MCP servers and CLI generally available. Its new AI Tools Addendum says agents must connect through them instead of the REST APIs, with enforcement starting February 1, 2027. If an agent of yours reads Gmail or Drive through the API, move it early. Create a separate OAuth client and tick the option that marks it for an AI agent. One gotcha from the docs: tools/list shows every tool, yet each call still needs its own scope, so a listed tool can still fail."
- 이어지는 답글은 구글 공식 블로그 링크("Google's announcement")를 포함한다.
- **2026-12-02 로그인 상태 재확인에서 댓글 스레드가 열렸다** — 스코프 함정에 대한 실행 처방이 하나 추가됐다.
  - **@dr.mohamed_tawfik** (인증 계정): *"I think a smoke test with the agent's own OAuth client is worth it here, a dev token with broader scopes could make everything look fine."*
  - **@metehanariman** (작성자 답글): *"a dev token usually carries every scope you granted while building, so the agent's first missing scope shows up in production. a smoke test under its own client catches that before launch."*

## 기술 핵심 요약

### 1) 무엇이 GA가 됐나 (2026-11-24)

- **Workspace MCP 서버**: 구글이 호스팅하는 원격 MCP. Gmail · Drive · Docs · Sheets · Slides · Calendar · Chat · Tasks GA, Keep은 "coming soon". 각 제품이 **자기 서버**를 가진다(`gmailmcp.googleapis.com`, `drivemcp.googleapis.com`, …, People은 `people.googleapis.com/mcp/v1`).
- **Workspace CLI(`gwscli`)**: 터미널·VM·컨테이너 샌드박스에서 쓰는 CLI. 패키지된 에이전트 스킬, 동적 커맨드 발견, 스코프 단위 로그인 제공.
- REST 대비 내세우는 3가지: **지속 개선**(스키마를 런타임에 발견하므로 구글 개선이 자동 반영), **토큰 효율**(원시 데이터 대신 Workspace 경계 안에서 합성된 요약 반환), **보안·컴플라이언스**(사용자 확인 내장, 감사 로그, 관리자 통제).

### 2) 규정 — AI Tools Addendum (Last modified 2026-11-24)

- **§1**: `GWS Access Tool`이 AI 에이전트·AI 하네스·AI 모델에 의해 구동된다면 **Google MCP를 사용해야 한다**. 분류를 피하거나 우회하는 난독화도 금지.
- **§2 금지행위**: ① API 정책이 금지한 방식의 사용자 데이터 저장 ② **Google Technical Information 30일 초과 보관** ③ 활성·사용자 승인 작업 외 목적 처리 ④ **연결 해제/권한 철회 후 보관** ⑤ 필요한 범위를 넘는 스크래핑·체계적 프로빙 ⑥ **모델 학습·파인튜닝·평가셋 구축·증류에 사용** ⑦ 유사 서비스 개발.
- **§3**: 위반이 합리적으로 의심되면 구글이 **즉시 접근 제한/정지** 가능.
- 정의상 "Google Technical Information"에는 **벡터 임베딩, 메모리 인덱스, 사용자 프로필, 조직 그래프, findings**가 포함되고 "사용자 데이터는 포함하지 않는다".

### 3) 집행(enforcement)의 실제 의미 — 게시글보다 한 칸 정확하게

| 날짜 | 내용 (developers.google.com/workspace/guides/quota-usage-tiers) |
|---|---|
| 2026-11-24 | Standard / Scaled 티어 출시 (Gmail·Drive·Calendar부터, MCP·CLI 포함) |
| 2027-02-01 | **AI Tools Addendum 발효** + MCP 요구 집행 시작 |
| 2027-04-01 | Scaled 티어 과금 시작. **REST API는 일일 무료 한도 초과분부터** 과금되고, **Scaled 티어의 Gmail·Calendar·Drive MCP는 일일 무료 한도가 없어 첫 요청부터** 과금된다(블로그는 "무료 한도 초과분만"이라고만 적고, 쿼터 문서가 MCP 예외를 명시한다). 미선택 시 공개 쿼터로 스로틀 |

- 집행 방식은 "차단"이 아니라 **쿼터 제한**: *"external AI agents … that call Google Workspace REST APIs directly instead of MCP are limited to Standard Tier quotas, regardless of the tier selected."*
- **내부(internal) 에이전틱 사용은 MCP 강제가 아니다** — 고객이 REST/MCP/`gwscli` 중 선택 가능. 즉 **"개인 프로젝트가 내부 사용에 해당하는가"는 미확인 영역**이고, 개인용 OAuth 클라이언트로 남의 서비스에 붙는 형태는 외부로 분류될 여지가 크다(해석이 갈리는 지점 — 실제 전환 전 재확인 필요).

### 4) 설정 디테일 (실무에서 걸리는 것들)

- **OAuth 클라이언트 분리**: Google Auth Platform > Clients에서 **"Use this client for an AI-powered agent"(`is_agentic`)**를 켠 클라이언트를 따로 만들고, 일반 기능은 다른 클라이언트를 쓴다. 기존 클라이언트에서 이 설정을 못 바꾸면 새로 만든다.
- **개인용 빠른 설정**: "Personal mode onboarding"이 프로젝트 생성 + API/MCP 서비스 활성화 + OAuth 클라이언트 생성을 한 화면에서 처리(앱 검증·동의화면 별도 설정 불필요). 리다이렉트 URI: Antigravity `https://antigravity.google/oauth-callback`, Claude `https://claude.ai/api/mcp/auth_callback`.
- **엔드포인트 2종**: `/mcp/v1`(폼 elicitation으로 사용자 승인) vs `/mcp/v1self`(elicitation 미지원 호스트용 self 모드). **툴 집합이 다르다** — 예를 들어 Gmail `v1self`에는 `send_message`·`forward`·`reply`·`apply_sensitive_*_label`이 없다. "전송"이 필요 없으면 self 모드가 더 안전한 기본값이 된다.
- **스코프 함정(게시글의 그 gotcha)**: `tools/list`는 툴을 전부 보여주지만 호출에는 **툴별 스코프**가 필요하다. 실제 예: Gmail `create_filter`는 `gmail.settings.basic`이 추가로 필요하고, Drive/Docs/Sheets/Slides는 각각 `drive.readonly`/`drive.file` + 제품 스코프 조합을 요구한다 → 목록에 있던 툴이 실패할 수 있다.
  - **개발 토큰으로는 이 함정이 안 보인다.** 빌드 중 부여한 스코프를 개발 토큰/클라이언트가 전부 갖고 있어서다. 그래서 스코프 누락은 **프로덕션에서만** 드러난다.
  - 출시 전 **에이전트 전용 OAuth 클라이언트(`is_agentic`)로 실제 호출 목록을 1회씩 실행하는 스모크 테스트**를 둔다 — "출시 전에 그 클라이언트로 한 번 돌려 보는 것"이 이 항목의 실행 처방이다. (`@dr.mohamed_tawfik` 지적 → `@metehanariman` 확인, 2026-12-02 로그인 상태 열람)
- **매시간 재로그인**: Web OAuth 클라이언트는 `access_type=offline` 또는 `offline_access`를 요청해야 시간당 로그인 프롬프트를 피한다.
- **보안 문서 항목**: *"Important security consideration: Indirect prompt injection"*, *"Handle user approvals with form elicitation"*, 관리자 통제·거버넌스 섹션이 별도로 있다.
- **덤**: Developer Knowledge MCP 서버(`search_documents`, `get_documents`, `answer_query`) — 구글 공식 문서를 실시간 검색하는 원격 MCP. Workspace 작업용 서버와 별개로 붙일 수 있다.

## 에이전트 적용 방안

- **연결 시점 설계를 지금 정하라.** 이 계정은 현재 `google_workspace` **미연결**이다. 나중에 Gmail·캘린더·Drive를 붙일 때 "REST 래퍼 먼저, 나중에 MCP"가 아니라 **처음부터 MCP 서버(또는 `gwscli`) 경로**로 잡는 게 2027-02-01 이후 재작업을 없앤다.
- **개인용이면 Personal mode + `is_agentic` 웹 클라이언트** 하나로 시작(별도 앱 검증 없음). 일반 용도 클라이언트와 **분리** — 안 나누면 "일반 기능이 에이전트 클라이언트로 분류"되는 문제가 생긴다.
- **메모리 설계에 직접 영향**: Addendum §2가 **"Google Technical Information 30일 초과 보관 금지" + "연결 해제 후 보관 금지"**를 건다. `USER.md`·`topics/`·`episodes/` 같은 **장기 기억에 Gmail/Drive에서 파생한 요약·인덱스를 무기한 쌓는 설계는 위험**하다. 필요한 건 "만료일 있는 캐시"로 두고, 원문·파생 요약은 TTL을 건다.
- **Hermes**: 24시간 에이전트가 메일을 읽어 요약·알림을 만든다면 (a) MCP 경로 사용 (b) 파생물 보관 TTL (c) 연결 해제 시 삭제 훅 — 이 세 줄을 `hermes` 설정에 박아두면 나중에 규정 대응이 아니라 **처음부터 맞는 구조**가 된다.
- **shorts-pipeline·campo**: Drive/Docs/Sheets를 자동화한다면 툴 이름이 `drive.search_files`·`docs.read_doc`·`sheets.get_values` 식으로 고정돼 있으니, 스크립트를 REST 엔드포인트가 아니라 **MCP 툴 이름 기준**으로 써 두면 전환이 쉽다.

**주의점·미확인**

- ① `create_filter` 같은 툴은 스코프 누락으로 실패(목록에 있다고 다 되는 게 아님) ② offline access 없으면 매시간 로그인 ③ `v1self`는 전송 계열 툴이 없음(의도된 안전장치일 수 있으니 필요 여부를 먼저 판단).
- **미확인**: 개인 1인 사용이 "external AI agent"로 분류되는지, 그리고 픽클 쪽 `gog` 연동이 REST 기반인지 여부. 연결 전에 두 가지를 확정해야 한다.
- 이 문서의 요금·일정은 2026-12-02 확인 값이다. 실제 전환 전 `quota-usage-tiers`와 Addendum 원문에서 날짜를 다시 확인한다.

## 참고 링크

**Threads 원문**
- `@metehanariman` Workspace MCP GA + AI Tools Addendum (2026-11-27) — https://www.threads.com/@metehanariman/post/DgNY9Trm4qf

**구글 공식**
- 구글 공식 발표 (2026-11-24) — https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html
- AI Tools Addendum 원문 (Last modified 2026-11-24) — https://workspace.google.com/terms/ai-tools/
- 쿼터·티어·집행 일정 — https://developers.google.com/workspace/guides/quota-usage-tiers
- MCP 서버 설정 가이드 — https://developers.google.com/workspace/guides/configure-mcp-servers
- Gmail MCP 레퍼런스(툴셋·`tools/list`) — https://developers.google.com/workspace/gmail/api/reference/mcp
- Workspace CLI — https://developers.google.com/workspace/guides/workspace-cli

**이 아카이브의 연결 문서**
- MCP 4종 조사: [`mcp-4kinds`](../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md)
- 장기 기억 설계: [`basic-memory-mcp`](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md), [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — Gmail·Drive 파생 요약을 장기 기억에 무기한 쌓는 설계에 걸리는 30일 보관·연결 해제 규칙
- 🤝 함께 쓰기 (0.7): [MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame](../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md) — 구글 MCP를 포함한 MCP 4종 조사의 후속 — GA·규정·쿼터 변화
- 🤝 함께 쓰기 (0.5): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — 같은 구글 계정 계열의 쿼터·과금 변화를 함께 볼 때

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [지식의 네 층 — '학습'이라는 단어가 감추는 수명 차이](2026-12-02-knowledge-layers-learning-word.md) — Gmail·Drive 파생 지식의 30일 보관·연결 해제 규칙 — 기억 파일에 TTL이 필요한 근거

<!-- GRAPH_LINKS_END -->
