# Skills over MCP — 스킬 원본을 n8n 한곳에 두기

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-15-skills-install-paths.md
    weight: 0.8
    note: 스킬을 어디에 두고 누가 읽는가 — 설치 경로의 클라이언트별 중복 문제를 서버 한곳으로 모으는 답
  - type: alternative
    target: 2026-12-03-n8n-mcp-claude-code.md
    weight: 0.5
    note: n8n을 '워크플로 편집 도구'로 쓰는 안 vs '스킬 배포 채널'로 쓰는 새 기능
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md
    weight: 0.5
    note: '원본이 여러 곳에 복사되면 최신이 갈린다'는 같은 원칙 — 문서는 relations, 스킬은 Hub
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#n8n` `#MCP` `#Skills` `#SEP-2640` `#프리뷰` `#스킬배포`

**한 줄** n8n이 **2026-12-02** Skills over MCP를 미리보기로 공개 — 스킬을 n8n 한곳에 두고 지원 클라이언트가 MCP 연결로 읽는다. 단 **프리뷰**(운영 의존 비권장), 클라이언트별 자동 로드 편차, **스크립트는 보관만 하고 실행하지 않는다**, Enterprise 미지원 · **읽을 때** 같은 스킬·지시문을 여러 클라이언트에 복사해 관리하고 있거나, n8n을 스킬 배포 채널로 쓸지 판단할 때

## 원본 질문 & 캡처

- **원문**: @builder.moonz · 2026-12-03경("17시간 전") · https://www.threads.com/@builder.moonz/post/DgdtE-DErYt
- **참여(관찰 시점 값)**: 좋아요 4 · 답글 5(모두 작성자 6부작 스레드) · 공유 3 · 조회 미확인
- **본문 요지**

> "클라이언트마다 스킬 복사본을 따로 관리해야 했다면 n8n의 이번 발표가 눈에 띈다. **12월 2일** n8n이 스킬을 한곳에 두고 여러 지원 클라이언트에서 불러오는 **Skills over MCP**를 미리보기로 공개." 스킬은 특정 작업의 순서·참고 문서 묶음이고, n8n 한 곳에서 관리하므로 클라이언트마다 복사·재업로드가 필요 없다. **권한·범위는 그대로 적용**(개인 프로젝트는 본인만, 팀 프로젝트는 해당 프로젝트).

- 작성자 평가: "혼자 일하는 운영자에게는 **작업 기준의 원본을 한 곳**에 둘 수 있다는 게 가장 실용적. 클라이언트를 바꿀 때마다 같은 지시를 고쳐 쓰면 어느 쪽이 최신인지 헷갈린다. 지금은 **중요도 낮은 작업 하나로 먼저 시험**하는 편이 안전."
- **캡처 없음**(본문·연속 스레드 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 7번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### 무엇이 바뀌나

| 항목 | 내용 |
|---|---|
| 저장 | n8n 프로젝트 안에 스킬(`SKILL.md` + Markdown 참고 문서) |
| 소비 | 지원 클라이언트는 목록에서 **설명을 보고 필요할 때 자동 로드** |
| 미지원 클라이언트 | n8n MCP의 `search_n8n_skills`·`get_skill` 도구로 **검색·열람**은 가능(자동 로드는 아님) |
| 갱신 | 새 스킬은 클라이언트별 목록 처리 방식이 달라 **바로 안 보일 수 있음** → 이미 연결돼 있었다면 **다시 연결** |
| 범위 | 개인 프로젝트=본인만, 팀 프로젝트=해당 프로젝트 |

### 검증 결과 — 공식 발표와 일치

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 12/2 n8n Skills over MCP 미리보기 | n8n 블로그 **2026-12-02** 게시(Liam Hampton). "Preview feature … skills extension is still in Beta in the MCP spec" | [n8n blog](https://blog.n8n.io/skills-over-mcp-support-in-n8n/) |
| MCP 확장 규격 | **SEP-2640** Skills extension, MCP spec에서 **Beta** | 위 블로그 · [SEP-2640](https://modelcontextprotocol.io/seps/2640-skills-extension) |
| 지원 클라이언트는 자동 로드, 미지원은 도구로 | 블로그: 지원 클라이언트는 목록에 표시되고 설명이 맞으면 로드. 미지원은 `search_n8n_skills`·`get_skill` | 위 블로그 |
| 다시 연결해야 함 | "If it's already connected, reconnect it so it picks up the new skill" | 위 블로그 |
| SKILL.md + Markdown, 스크립트 미지원 | n8n 문서: `SKILL.md` + `references/` Markdown. **2.51.0부터** 다른 파일(스크립트·이미지)도 경로에 보관하지만 **n8n은 스크립트를 절대 실행하지 않는다** | [n8n docs: Skills](https://docs.n8n.io/build/agentic-context-management/skills/) |
| 제공 플랜 | Cloud Starter·Pro / self-hosted Community·Registered Community·Business, **Enterprise 미지원** | 블로그·문서 동일 |
| 버전 | Skills 2.45.0+, **MCP skills extension 2.46.0+**, `Enable for MCP clients` 2.47.0+, 파일 가져오기 2.51.0+. 블로그는 "2.45.0+"로 뭉뚱그림 | n8n docs |
| 스킬이 워크플로를 직접 호출 | 공식 문서상 **향후 계획** | n8n docs |

### 한계·미확인

1. **프리뷰**다. 블로그가 "avoid relying on it in production"이라고 명시.
2. 클라이언트 지원이 계속 바뀌고 **새 스킬이 즉시 안 보일 수 있다.** 자동 로드 여부는 클라이언트마다 다르다.
3. 게시글의 "스크립트·템플릿 미지원"은 **2.51.0 이전 기준**과 정확히 맞고, 2.51.0 이후에는 파일을 보관하되 실행하지 않는다 — 표현이 약간 낡았다.
4. n8n이 사용자 스택에 있는지 **미확인**(현재 확인된 예약 작업·저장소에는 n8n이 없다).

## 에이전트 적용 방안

**tech-archive — "스킬 원본 한 곳" 원칙은 지금도 유효하다.**

- 이 폴더가 문서 123개를 4섹션 형식으로 유지하는 것과 같은 이유다: **원본이 여러 곳에 복사되면 최신이 갈린다.** `relations` → `build_graph.py`가 그 역할을 한다.
- Agent Skills 형식(`SKILL.md` + `references/`)은 클라이언트 독립적이므로, 나중에 n8n·Claude Code·Hermes에 같은 스킬을 배포할 때 **파일 구조를 그대로** 쓸 수 있다.

**control-room — 스킬 해시 게이트의 외부판.**

- control-room은 이미 "스킬(해시 대조·자동 복원)" 게이트가 있다. Hub의 **scope(개인/팀/전역)** 개념을 참고해 `skills/` 디렉터리에 `owner_scope`·`hash`·`version`을 둔다.
- n8n 도입은 **보류**. 프리뷰이고 현재 파이프라인은 파이썬·MCP 도구로 충분하다. 도입한다면 **중요도 낮은 스킬 1개**로 먼저.

## 참고 링크

- 원문 — https://www.threads.com/@builder.moonz/post/DgdtE-DErYt
- n8n 블로그(2026-12-02) — https://blog.n8n.io/skills-over-mcp-support-in-n8n/
- n8n Skills 문서 — https://docs.n8n.io/build/agentic-context-management/skills/
- MCP SEP-2640 — https://modelcontextprotocol.io/seps/2640-skills-extension
- 이 아카이브의 연결 문서 — [스킬 설치 경로](../02-claude-code-and-mcp/2026-11-15-skills-install-paths.md) · [n8n MCP](2026-12-03-n8n-mcp-claude-code.md) · [지식 그래프 관계](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점](../02-claude-code-and-mcp/2026-11-15-skills-install-paths.md) — 스킬을 어디에 두고 누가 읽는가 — 설치 경로의 클라이언트별 중복 문제를 서버 한곳으로 모으는 답
- 🤝 함께 쓰기 (0.5): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md) — '원본이 여러 곳에 복사되면 최신이 갈린다'는 같은 원칙 — 문서는 relations, 스킬은 Hub
- ↔️ 비교/대안 (0.5): [n8n 워크플로를 Claude Code로 만들고 고치기 — n8n MCP](2026-12-03-n8n-mcp-claude-code.md) — n8n을 '워크플로 편집 도구'로 쓰는 안 vs '스킬 배포 채널'로 쓰는 새 기능

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.5): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 배포 갈래 — 스킬 원본을 한곳에

<!-- GRAPH_LINKS_END -->
