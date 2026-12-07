# n8n 워크플로를 Claude Code로 만들고 고치기 — n8n MCP

<!-- relations
relations:
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.7
    note: n8n을 실행 엔진으로 두는 전제
  - type: depends_on
    target: ../05-infra-and-device/2026-11-27-linux-server-docker-trina.md
    weight: 0.8
    note: 인스턴스 레벨 MCP를 켜려면 도커로 도는 n8n 인스턴스가 먼저 있다
  - type: guards
    target: ../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.8
    note: 두뇌(에이전트)와 손(n8n) 분리 — MCP로 워크플로를 고칠 수 있다는 것은 권한을 준다는 뜻
  - type: synergy
    target: 2026-12-03-hycli-deterministic-cli-mcp.md
    weight: 0.7
    note: 둘 다 '에이전트가 도구를 만드는' MCP 표면 — 만든 뒤 사람이 읽는 절차가 필요
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#n8n` `#MCP` `#ClaudeCode` `#워크플로생성` `#보안`

**한 줄** n8n **2.13.0 이상**에서 Settings > Instance-level MCP를 켜면 Claude Code가 `execute_workflow`로 실행하고 **워크플로 생성·편집**까지 할 수 있다(서버 URL `/mcp-server/http`, Starter €20/월 포함·Community 무료) — 다만 MCP 클라이언트별로 노출 워크플로를 나눌 수 없고, LLM이 만든 HTTP 노드에 비밀값이 평문으로 들어가는 사고가 흔하므로 **생성은 에이전트, 활성화는 사람**이 원칙이다 · **읽을 때** 반복 자동화를 n8n에 고정하고 새 자동화는 대화로 만들고 싶을 때, 이미 n8n을 돌리고 있을 때

## 원본 질문 & 캡처

- **@red._.code**, 2026-06-27 · https://www.threads.com/@red._.code/post/DaFUgTAjMp0
- 확인값: 조회·좋아요 **미확인**(본문만 확인)

**원문 요지(인용)**

> "올해 n8n 자동화 100개 이상을 만들었다. 안에 든 것: 90%를 만드는 **17개 노드**, **n8n MCP + Claude Code 세팅**, 프롬프트 라이브러리, **AI Clip Factory(영상 1개 → 클립 100개)**, 유튜브 리서치 자동화, 경쟁사 감시 + 콘텐츠 엔진."

> 이 글은 **리드 마그넷**이다("Repost + Connect + comment 'master'"). "17개 노드"·"6자리 수익"은 검증 불가한 주장이라 사례로 쓰지 않는다. 대신 글의 **실제 메커니즘인 n8n MCP + Claude Code**를 문서로 확인해 정리한다.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 8번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 연결 방법 (문서 기준)

1. **인스턴스 레벨 MCP** — n8n Settings > Instance-level MCP에서 활성화. 서버 URL은 `https://<n8n-domain>/mcp-server/http`.
2. **Claude Code 연결**

```bash
claude mcp add --transport http n8n https://<your-n8n-domain>/mcp-server/http
# API 키 방식
claude mcp add --transport http n8n-mcp https://<your-n8n-domain>/mcp-server/http \
  --header "Authorization: Bearer <YOUR_N8N_MCP_TOKEN>"
```

`claude` 실행 후 `/mcp`에서 n8n 선택 → OAuth 승인.

3. **할 수 있는 것** — ① 활성화한 워크플로 **실행** ② **워크플로 생성·편집**(n8n **2.13.0** 이상).
4. **MCP Server Trigger 노드(대안)** — 워크플로 하나를 그 자체로 MCP 서버로 노출. 툴 노드만 연결되고 인증은 None / n8n User Auth(OAuth2) / Bearer / Header.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 인스턴스 MCP | Settings > Instance-level MCP → Enable. 서버 URL `/mcp-server/http`. **모든 워크플로가 자동 노출되지 않고 워크플로별로 켠다** | docs.n8n.io/connect/connect-to-n8n-mcp-server |
| 실행 범위 | `execute_workflow`는 기본이 **production(게시본)** 실행, `manual` 모드로 미게시본 실행 가능 | 위 문서 |
| 클라이언트 격리 | MCP 클라이언트별로 노출 워크플로를 나눌 수 없다(연결된 모든 클라이언트가 같은 목록을 본다). 사용자 단위 가시성만 적용 | 위 문서 |
| 워크플로 빌드 | 편집·생성 툴은 **n8n 2.13.0 이상** | 위 문서 |
| 설정 화면 | Connection details/Access/Connected clients는 **2.33.0 이상** | 위 문서 |
| 요금 | MCP Server Trigger·MCP Client·Instance-level MCP는 **Starter(€20/월, 연 결제) 포함**. Community Edition(셀프호스트) 무료 | n8n.io/pricing |

### 원문과 문서가 다른 점 / 주의

1. **보안이 가장 큰 이슈** — MCP로 연결하면 LLM이 워크플로를 **만들고 고칠 수 있다**. 운영 중인 자동화에 붙일 때는 ① 별도 프로젝트 ② 편집 권한 최소화 ③ `Allowed callback URLs` 제한을 먼저.
2. **"17개 노드" 같은 수치는 재현 불가** — 대신 **노드 수를 줄이는 원칙**(트리거 1 + 소스 1 + 변환 1 + 검증 1 + 출력 1)으로 접근한다.
3. **OAuth 토큰 만료는 조용히 실패**한다. `/mcp`로 상태를 주기적으로 확인하고, 만료 시 "재연결 필요" 알림을 붙인다.
4. **자격증명 노드 강제** — LLM이 HTTP 노드에 토큰을 평문으로 넣는 사고가 흔하다. "n8n 자격증명 노드를 쓸 것"을 지시문에 넣고, 생성된 워크플로를 활성화 전에 사람이 읽는다.

## 에이전트 적용 방안

**구조** — `control-room`이 n8n을 "실행 엔진"으로 쓰고, **워크플로 자체는 Claude Code가 만들고 고치는** 형태. 즉 **에이전트(Hermes) → MCP → n8n(결정적 실행)**. 반복 작업은 n8n에 고정하고, 새 자동화는 대화로 만든다. 이 아카이브의 [실행 계층](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md)(두뇌/손 분리)과 같은 철학이다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | n8n 2.13.0+ 확인, 별도 프로젝트·워크플로 폴더에서 시작 | 버전 |
| 1 | 읽기 전용 워크플로 1개만 MCP 노출, `execute_workflow`로 실행 | 실행 1회 |
| 2 | Claude Code로 **초안 생성**(자격증명 참조만), 사람이 화면에서 검토 | 활성화는 사람 |
| 3 | 새 자동화는 "대화로 생성 → 사람 리뷰 → 활성화" 3단 고정 | 리뷰 로그 |
| 4 | `/mcp` 상태·토큰 만료 감시 | 주 1회 확인 |
| 5 | 만든 워크플로 목록을 대장으로 관리(누가·언제·무엇) | 대장 |

- **난이도 ★★★** — n8n 인스턴스(도커) + MCP 활성화 + Claude Code 연결. 반나절. **이미 n8n이 돌고 있으면 30분.**
- **비용** — n8n Community 0원 + Claude 구독(이미 있음).
- **하지 말 것** — 운영 중 워크플로에 편집 권한을 바로 주기, LLM 생성 워크플로를 검토 없이 활성화, 클라이언트 격리가 된다고 가정하기.

## 참고 링크

- 원문 — https://www.threads.com/@red._.code/post/DaFUgTAjMp0
- n8n MCP 연결 문서 — https://docs.n8n.io/connect/connect-to-n8n-mcp-server
- n8n MCP Server Trigger — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger
- n8n 요금 — https://n8n.io/pricing/
- Model Context Protocol — https://modelcontextprotocol.io/
- 이 아카이브의 연결 문서 — [실행 계층](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) · [n8n Nod](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) · [HyCLI](2026-12-03-hycli-deterministic-cli-mcp.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) — 인스턴스 레벨 MCP를 켜려면 도커로 도는 n8n 인스턴스가 먼저 있다
- 🛡️ 안전장치 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) — 두뇌(에이전트)와 손(n8n) 분리 — MCP로 워크플로를 고칠 수 있다는 것은 권한을 준다는 뜻
- 🔗 필수 선행 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — n8n을 실행 엔진으로 두는 전제
- 🤝 함께 쓰기 (0.7): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](2026-12-03-hycli-deterministic-cli-mcp.md) — 둘 다 '에이전트가 도구를 만드는' MCP 표면 — 만든 뒤 사람이 읽는 절차가 필요

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.5): [Skills over MCP — 스킬 원본을 n8n 한곳에 두기](2026-12-04-skills-over-mcp-n8n.md) — n8n을 '워크플로 편집 도구'로 쓰는 안 vs '스킬 배포 채널'로 쓰는 새 기능

<!-- GRAPH_LINKS_END -->
