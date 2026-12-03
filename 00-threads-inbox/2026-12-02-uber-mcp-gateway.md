# Uber MCP Gateway — '발견은 노출이 아니다', 등록부가 통제면이 되다

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.9
    note: Uber가 'Code Mode를 코딩 에이전트의 MCP 기본값'으로 채택 — Code Mode 결론의 실사례
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: 도구 노출도 승인 범위 안에서 — '기본 차단 + 소유자 승인' 규율
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.7
    note: Response Projection·점진적 발견은 출력·스키마 쪽 토큰 절감(입력 압축과 직교)
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md
    weight: 0.6
    note: MCP 서버 종류·운영 형태의 기본 분류
-->

**날짜** 2026-12-02 · **태그** `#MCP` `#MCPGateway` `#거버넌스` `#registry` `#CodeMode` `#AutoCrawler` `#토큰절감` `#Uber` `#Threads` `#에이전트도구`

**한 줄** Uber는 800개 MCP 서버·5,000개 툴을 **AutoCrawler로 자동 생성하되 전부 disabled로 등록**하고 소유 팀 승인 후에만 켠다("discovery doesn't imply exposure") — 5,000개 규모의 진짜 문제는 발견이 아니라 **컨텍스트 팽창**이라 Omni MCP(점진적 발견)·Response Projection(필드 선택)·Code Mode(셸+파일)로 푼다 · **읽을 때** 내 MCP/스킬 목록이 20개를 넘어가거나, 툴 설명이 곧 프롬프트라는 점을 설계에 넣을 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **개발·코딩·MCP** 파트 1번. 화면 캡처 없음.

- `@ikrambagban.dev` — 2026-11-30 (조회 시 "2일 전" · 좋아요 3 · 댓글 1) — https://www.threads.com/@ikrambagban.dev/post/DgWn-j2CQbz
  - "Uber's MCP Gateway write-up is the best agents-at-scale doc this quarter: an AutoCrawler reads the IDL registry and generates MCP servers and tool descriptions for thousands of services, but every one lands disabled-by-default until the owning team enables it. 800 servers, 5000 tools, and the governing rule is 'discovery doesn't imply exposure'. the registry became the control plane."
- 같은 글을 요약한 `@nik_kale12` (2026-11-10): "Credit to Uber Engineering for the most useful default in enterprise MCP so far: off. … Automate the discovery. Keep the exposure decision with a named owner."
- 게시글은 원문 요약 한 건이라, 아래 기술 내용은 **원문과 2차 분석 글을 직접 대조**해 채웠다. 게시글의 댓글 1개는 비로그인 상태에서 렌더되지 않아 읽지 못했다(본문은 확인).

## 기술 핵심 요약

### 1) 구조 — 통제면(Registry) + 데이터면(Proxy Gateway)

| 항목 | 값 (2026-12-02 확인) |
|---|---|
| 원문 | Uber Engineering, *Designing MCP Gateway: Uber's MCP Management Platform*, **2026-10-01** |
| 규모 | MCP 서버 **800+**, 툴 **5,000+** ("currently hosting over 800 MCP servers and over 5000 tools") |
| 통제면 | **MCP Registry** — 서버·툴 카탈로그, 발견·소유권·활성화의 단일 진실 |
| 데이터면 | **Proxy Gateway** — MCP 호출을 HTTP/gRPC/TChannel로 번역해 백엔드로 전달 |
| 하위 실행 | **Muttley**(Uber 서비스 메시 사이드카)로 실제 요청 수행 → 기존 라우팅·관측성 그대로 사용 |
| 인증 | 내부 접근제어로 **호출자 액터(사람/서비스/에이전트)** 별 charter policy, 서버 단위 + 툴 단위 오버라이드, 응답 PII 리댁션 기본 |

### 2) AutoCrawler — "손으로 5,000개 툴을 쓸 수는 없다"의 해법

- **Cadence** 기반 분산 워크플로. cron이 IDL 레지스트리를 스캔해 새 서비스·API·스키마 변경을 찾는다.
- 발견한 서비스마다: ① 가상 MCP 서버 upsert → ② protobuf/Thrift IDL 파싱(메서드·요청/응답 스키마·주석) → ③ **LLM으로 에이전트용 툴 설명 생성** → ④ 스키마를 JSON-RPC 2.0 호환으로 변환 → ⑤ **disabled 상태로** 레지스트리 등록.
- 네이티브 MCP 서버(MCPFx 프레임워크)는 **하트비트 지표**로 발견해 `listTools` 결과를 프록시하는 가상 서버를 역시 **disabled**로 만든다.
- 3rd-party(Jira·Google 등)도 같은 관문으로: 게이트웨이가 **사용자 토큰을 릴레이**하며 인가·레이트리밋·리댁션을 걸고, 3P 서비스가 내부 토큰을 외부 토큰으로 교환한다.

### 3) 거버넌스 — 핵심은 "discovery doesn't imply exposure"

- 모든 서버·툴은 **disabled로 시작**, 소유 팀이 검토·수정 후 **직접 활성화**.
- **툴 설명이 바뀌면 config diff가 생기고 소유자 승인 필요, 롤백 가능.** (툴 설명은 프롬프트의 일부이므로 설명 변경 = 동작 변경.)
- 데이터면은 이 설정을 고정 주기로 in-memory 갱신 → 재배포 없이 활성화/설명 변경이 반영. 가상 서버마다 `/mcp` 엔드포인트 하나.

### 4) 규모에서 드러난 진짜 문제 — 컨텍스트 팽창과 비용

툴이 5,000개가 되자 "작은 규모에선 없던 문제"가 나왔고, Uber의 답은 세 가지다.

1. **Omni MCP** — 게이트웨이 전체를 하나의 프록시로 노출하고 **점진적 발견**(`discover_server` → `discover_tools` → `get_tool_schema` → `invoke_tool`). MCP에는 서버 간 검색 개념이 없다는 공백을 메운 것.
2. **Response Projection** — 툴 요청 스키마에 필드를 하나 주입해, 모델이 필요한 필드 경로만 지정하면 게이트웨이가 응답을 잘라서 반환(GraphQL 유사).
3. **Code Mode** — `aifx` CLI(`aifx mcp list|search|call`)로 툴 호출을 셸에서 엮고 결과를 **파일로** 떨어뜨려 파일시스템 에이전트가 골라 grep. 원문: *"Code Mode is now the company default for MCP tool use in coding agents."*

### 5) 한계·주의 (2차 분석: platformengineering.com, 2026-10-12)

- **생성된 설명의 실패 모드**: LLM은 IDL에서 "무엇을 하는지"는 쓰지만 **운영 맥락**(어떤 파라미터를 추측해도 되는지, 되돌릴 수 없는 호출인지, 잘못됐을 때 파급 범위)은 모른다. 이건 스키마 파싱이 아니라 운영 지식의 인코딩에서 나온다.
- **하트비트 발견의 조용한 위험**: 네이티브 서버가 자기 스키마를 정확히 신고한다고 가정한다. 잘못 신고하거나 조용히 동작을 바꾼 툴도 등록·호출된다.
- **소규모에선 경제성이 뒤집힌다**: 툴이 수십 개라면 손으로 쓰는 비용 < 기계 생성본을 소유자가 하나씩 검수하는 비용.
- 이식 가능한 것은 프록시·크롤러가 아니라 **등록부 + 소유자 + 기본 차단 + 설명 변경 승인**이라는 규율.

## 에이전트 적용 방안

- **control-room**: `agent-inbox`(폴더 이동 선점·하트비트)와 같은 사상이다. 여기에 **툴 등록부 한 장**을 얹어라 — `서버 · 툴 · 소유자 · 활성여부 · 마지막 승인 diff`. 5,000개는 못 봐도, 지금 쓰는 20~30개는 사람이 전부 읽을 수 있어야 한다(분석 글의 결론이 오히려 더 엄격하다: *"A control plane can track 5,000 tools. A team can only vouch for the ones it has actually read."*).
- **Hermes**: 새 MCP/스킬/브라우저 도구는 **기본 off + 소유자 승인 후 on**. `dryforge`·`hermes-hook-harness`의 결론과 같은 방향인데, Uber 사례는 그걸 **툴 설명 텍스트 단위 diff 승인**까지 내려서 보여준다.
- **점진적 발견 3단**: Hermes가 툴을 고를 때 전체 스키마를 한 번에 넣지 말고 `서버 찾기 → 툴 목록 → 스키마 1개 → 호출`. `headroom`(입력 토큰 압축)과 직교하는 **출력/스키마 쪽 절감**이라 같이 쓰면 효과가 겹치지 않는다.
- **Response Projection 사고방식**: MCP 응답을 다 받아 프롬프트에 넣는 대신, 호출 시점에 필요한 필드만 요구하도록 래퍼를 만든다(예: 캘린더 이벤트에서 `summary/start`만).
- **shorts-pipeline**: 렌더·업로드 같은 파이프라인 단계는 "도구"로 노출할 때 **설명에 되돌릴 수 없음/비용 발생을 명시**해야 한다. AutoCrawler처럼 설명을 자동 생성하면 이 정보가 빠진다 → 사람이 쓴 한 줄이 자동 생성 설명보다 안전한 이유.

**주의점**

- AutoCrawler(수천 서비스 자동 크롤)는 **이식하지 말 것**. 캠포·쇼츠는 서비스가 수십 개 규모라 검수 비용이 더 크다. 대신 "기본 차단 + 등록부 + diff 승인" 세 가지만 가져온다.
- 툴 설명을 자동 생성하는 순간 **운영 맥락(비용·비가역성)이 사라진다**. 위험한 툴은 설명을 사람이 쓴다.
- **미확인**: Uber AutoCrawler·Omni MCP의 실제 코드/공개 여부 — 원문은 설계 설명뿐이고 오픈소스가 아니다.

## 참고 링크

**Threads 원문**
- `@ikrambagban.dev` Uber MCP Gateway 요약 (2026-11-30) — https://www.threads.com/@ikrambagban.dev/post/DgWn-j2CQbz

**원문·분석**
- Uber Engineering, *Designing MCP Gateway* (2026-10-01) — https://www.uber.com/us/en/blog/designing-mcp-gateway/
- InfoQ 요약 (2026-11-02) — https://www.infoq.com/news/2026/11/uber-mcp-gateway-ai-agents/
- 비판·이식 분석 (2026-10-12) — https://platformengineering.com/features/what-ubers-800-server-mcp-gateway-means-for-platform-teams/
- Cadence (AutoCrawler 기반 워크플로) — https://cadenceworkflow.io/

**이 아카이브의 연결 문서**
- Code Mode: [`mcp-code-mode`](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md)
- 승인 범위: [`dryforge-bounded-autonomy`](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md)
- 입력 토큰 압축: [`headroom-token-compression`](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.9): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — Uber가 'Code Mode를 코딩 에이전트의 MCP 기본값'으로 채택 — Code Mode 결론의 실사례
- 🛡️ 안전장치 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 도구 노출도 승인 범위 안에서 — '기본 차단 + 소유자 승인' 규율
- 🤝 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — Response Projection·점진적 발견은 출력·스키마 쪽 토큰 절감(입력 압축과 직교)
- 🤝 함께 쓰기 (0.6): [MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame](../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md) — MCP 서버 종류·운영 형태의 기본 분류

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정](../00-threads-automation-inbox/2026-12-04-webapp-mcp-server-stateless.md) — 툴 표면은 최소로, 기본은 차단 — 노출 도구 수를 정하는 선행 원칙

<!-- GRAPH_LINKS_END -->
