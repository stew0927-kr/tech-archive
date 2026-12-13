# Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)

<!-- relations
relations:
  - type: synergy
    target: 2026-11-30-knowledge-graph-relations.md
    weight: 0.7
    note: 같은 '문서를 잇는 지식 그래프'지만 이쪽은 가중치·관계 타입이 없는 [[링크]] 수준 — 대체가 아니라 역할 분담
  - type: synergy
    target: 2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: Phase 2~3에서 모델을 갈아탈 때 세션 맥락을 넘기는 자리에 이 MCP를 놓을 수 있는지
  - type: synergy
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.7
    note: Claude 한도 소진 후 agy·Neon으로 넘어갈 때 '작업 맥락'을 들고 가는 통로
  - type: synergy
    target: 2026-11-30-claude-7-agent-patterns.md
    weight: 0.5
    note: 도구·스킬 패턴에 '기억'을 더하는 층 — MCP 서버 한 개로 붙는 가장 싼 형태
  - type: alternative
    target: 2026-11-29-async-agent-inbox-protocol.md
    weight: 0.4
    note: 에이전트끼리 상태를 넘기는 두 방식 — 폴더 이동(우리 쪽) vs MCP 읽기·쓰기(Basic Memory)
-->

**날짜** 2026-11-30 · **태그** `#BasicMemory` `#MCP` `#기억` `#마크다운` `#Obsidian` `#tech-archive` `#control-room` `#ClaudeCode` `#로컬`

**한 줄** Basic Memory는 `~/basic-memory` 같은 **내 마크다운 폴더**를 MCP(`bm_search`·`bm_read`·`bm_write`)로 노출해 Claude Desktop·Claude Code·Cursor·ChatGPT가 같은 노트를 읽고 쓰게 하는 무료 오픈소스 도구로, 대화 중 저장한 결정·버그가 다음 세션·다른 모델에서 그대로 이어진다(로컬 무료 / 클라우드는 유료) · **읽을 때** Claude 한도 소진 뒤 `agy`·OpenRouter로 넘어갈 때 세션 맥락을 들고 가고 싶을 때, 또는 `tech-archive`와 기억 저장소를 어떻게 나눌지 정할 때

## 원본 질문 & 캡처

`https://claude.ai/artifact/3ipT5JwyjJ6yTVB1RJt3ZD#13d11fd6-43be` — Claude 아티팩트 「**Basic Memory 세팅 가이드**」(제목: "Claude한테 47번 설명하다 지친 개발자의 Basic Memory 세팅법"). 사용자가 열어 둔 아티팩트를 브라우저 로그인 세션으로 열어 **전문**을 읽고 정리했다. 아티팩트는 릴스 댓글에 "기억"을 남긴 사람들에게 배포하는 형태의 실습 가이드이고, 본문은 설치 → AI 앱별 연결 → 말 거는 법 → 안 될 때 순서다.

보조 확인(2026-11-30): `basicmemory.com` 첫 화면(오픈소스·4K+ 스타·월 25K+ 다운로드, 요금 3단), `docs.basicmemory.com`(1.0 문서: 프로젝트별 위키·라이브 노트·문서 검색·에이전트 베타, `llms.txt` 지원). 캡처 이미지는 없음.

## 기술 핵심 요약

### 정체 — "AI에게 공용 노트장을 하나 쥐여주는 것"
- 대화 중 "저장해줘" 하면 AI가 **내 컴퓨터 폴더에 마크다운 파일**로 적어 두고, 다음에 **어떤 AI를 열든** 그 노트를 찾아 읽고 이어서 일한다.
- 핵심은 **기억이 AI 회사 서버가 아니라 내 폴더에 있다**는 점. 그래서 Claude 한도가 끝나 GPT·Cursor로 넘어가도, 다음 날 다시 켜도 설명을 처음부터 할 필요가 없다. 파일이므로 Obsidian 같은 편집기로 직접 열어 고칠 수 있다.
- 구조: AI 앱 ↔ **MCP**(`bm_search` · `bm_read` · `bm_write`) ↔ 내 노트 폴더(`~/basic-memory`, `.md`).
- 저장소·설치: `basicmemory.com` / `uv tool install basic-memory` 또는 `curl -LsSf https://basicmemory.com/install/latest.sh | sh` / Homebrew(`brew tap basicmachines-co/basic-memory` → `brew install basic-memory`).
- 확인: `basic-memory --version` (버전이 뜨면 성공). 노트 기본 위치는 홈 폴더의 `basic-memory`, 바꾸려면 프로젝트를 만들고 기본으로 지정한 뒤 AI 앱 재시작.
  ```
  basic-memory project add "my-notes" ~/Documents/my-notes
  basic-memory project default "my-notes"
  ```

### 로컬이냐 클라우드냐 (아티팩트 표 그대로)

| | 로컬 | 클라우드 |
|---|---|---|
| 가격 | **무료** | 유료 구독 |
| 붙는 AI | Claude Desktop, Claude Code, Cursor | 왼쪽 전부 + **ChatGPT** |
| 노트 위치 | 내 컴퓨터 | 클라우드(내 폴더로 동기화도 됨) |
| 여러 기기 | 직접 챙겨야 함 | 알아서 맞춰짐 |

- 판단 기준은 한 줄: **ChatGPT까지 붙일 거면 클라우드, 아니면 무료 로컬로 충분.** ChatGPT는 내 컴퓨터에 깔린 프로그램에 붙지 못하고 인터넷 너머 서버에만 붙기 때문.
- 처음엔 로컬로 시작. 나중에 클라우드로 옮겨도 **노트 형식이 같아서 그대로 가져간다.**
- (확인) 클라우드 요금은 2026-11-30 사이트 기준 Cloud $19→$9.50 / Pro $99→$49.50 / Business $249→$124.50 **할인 표시가**. 정가와 할인 종료 시점은 사이트에서 다시 확인해야 한다.

### 노트 포맷 — Obsidian과 100% 호환
```markdown
---
title: 결제-중복-버그
tags: [payment]
---

# 결제 중복 버그

## Observations
- [bug] 웹훅이 두 번 들어와 결제가 중복 기록됨 #payment
- [decision] 멱등키로 중복 차단

## Relations
- relates_to [[웹훅 재시도 정책]]
```
- `[bug]`·`[decision]` 같은 **대괄호 = 분류**, `#` = 태그, `[[ ]]` = 다른 노트로 가는 링크.
- 사람이 직접 쓸 일은 거의 없고, 궁금하면 폴더를 열어 보면 된다.

### AI 앱별 연결 (아티팩트 명령 그대로)

| 앱 | 방법 |
|---|---|
| **Claude Desktop** | 설치 스크립트가 이미 설정했다면 건너뜀. 아니면 `claude_desktop_config.json`(macOS `~/Library/Application Support/Claude/`, Windows `%APPDATA%\Claude\`)에 `{"mcpServers": {"basic-memory": {"command": "uvx", "args": ["basic-memory", "mcp"]}}}` 를 넣고 앱을 **완전히 껐다 켬**. 다른 서버가 있으면 `basic-memory` 덩어리만 추가 |
| **Claude Code** | `claude mcp add basic-memory basic-memory mcp` → Claude Code 안에서 `/mcp` 로 확인 |
| **Claude Code(클라우드)** | `claude mcp add -s user -t http basic-memory-cloud https://cloud.basicmemory.com/mcp` → `/mcp` 에서 `basic-memory-cloud` 선택 후 Authenticate 로그인 |
| **Cursor** | 설정 → MCP → 커스텀 MCP 추가, Claude Desktop과 같은 JSON. 클라우드면 `{"mcpServers": {"basic-memory-cloud": {"url": "https://cloud.basicmemory.com/mcp"}}}` 넣고 브라우저 로그인. 메뉴 이름은 버전마다 다름 |
| **ChatGPT** | **Plus 이상 + Basic Memory 클라우드 계정** 필요. 설정 → 개발자(Developer) → MCP 서버 추가, 이름 `Basic Memory`, 주소 `https://cloud.basicmemory.com/mcp`, 로그인 허용. 대화창 도구 선택에서 켬. **처음엔 검색·읽기만** 열려 있고, 저장까지 하려면 개발자 설정에서 전체 도구 사용을 따로 켜야 함 |

- 연결 후 확인법: 채팅창에 "Basic Memory 도구 뭐 있어?" → 도구 목록이 나오면 성공.

### 이렇게 말 걸면 된다 (아티팩트 표 그대로)

| 이럴 때 | 이렇게 |
|---|---|
| 하루 마무리 | "오늘 정한 거 Basic Memory에 노트로 저장해줘" |
| 다음 날 이어서 | "어제 하던 결제 버그 노트 찾아서 이어서 하자" |
| AI 갈아탔을 때 | "Basic Memory에서 결제-중복-버그 노트 읽고 이어서 해줘" |
| 노트에 덧붙이기 | "그 노트에 오늘 결정 추가해줘" |

> 아티팩트가 강조한 습관 하나: **작업 끝낼 때 "오늘 거 정리해서 저장해줘" 한마디.** 그것만 해도 다음 날 설명할 게 거의 없어진다.

### 안 될 때 (아티팩트 표 그대로)

| 증상 | 조치 |
|---|---|
| 도구 목록에 Basic Memory가 없음 | 앱 **완전 종료 후 재시작**, `basic-memory --version` 으로 설치 확인 |
| Claude Desktop에 `ENOENT` | `which uvx` (Windows `where uvx`) 경로를 `"command"` 자리에 통째로 |
| Claude Code에서 안 잡힘 | `claude mcp remove basic-memory` → 다시 add |
| 클라우드 로그인 오류 | 서버 지우고 다시 추가해 로그인 다시 |
| ChatGPT에 MCP 메뉴가 없음 | 요금제가 Plus 이상인지 확인 |
| 저장했다는데 노트가 안 보임 | `basic-memory status` 로 동기화 확인 |

> 아티팩트의 경험담: "십중팔구는 앱을 완전히 껐다 켜거나, 설정 JSON에서 쉼표 하나 빠진 것."

## 에이전트 적용 방안

### `tech-archive` + `control-room`과 무엇이 같고 무엇이 다른가

| 축 | `tech-archive`(이 저장소) | Basic Memory(로컬) | 판정 |
|---|---|---|---|
| 저장 형태 | 마크다운 + `relations` YAML + `GRAPH.json` | 마크다운 + `Observations`/`Relations` | 같음(둘 다 사람이 읽는 파일) |
| 관계의 정밀도 | **5타입**(`depends_on`·`replaces`·`guards`·`synergy`·`alternative`) + **가중치 0.3~1.0** + note | `relates_to [[노트]]` **단일 타입** | **tech-archive 우위.** "이 문서는 저 문서를 대체함" 같은 지시를 기억에 못 담는다 |
| 쓰는 주체 | 사람이 검토·커밋(브랜치·PR 규칙) | **AI가 대화 중 실시간** 쓰기 | **Basic Memory 우위.** 작업 중 맥락이 커밋 없이 쌓인다 |
| 검색 | grep·에이전트가 파일 훑기 | SQLite 색인 + `bm_search` | Basic Memory 우위(토큰 적게, 빠름) |
| 다른 모델로 넘어가기 | 저장소를 clone/열어 읽힘 | MCP 한 줄로 **같은 노트**를 `agy`·OpenRouter 세션에도 | Basic Memory 우위(설정이 한 줄) |
| PC 밖 접근 | GitHub로 어디서나 | **로컬은 PC 안에서만**(클라우드는 유료) | tech-archive 우위(오라클 서버·웹·모바일) |
| 검증·재현 | `build_graph.py --check`·`unittest`로 **깨진 링크 검증** | 그런 검증 없음 | tech-archive 우위 |
| 지속성 | git 이력·PR | 폴더·파일(백업은 직접) | tech-archive 우위 |

### 장점 (아티팩트·구조에서 실제로 오는 것)
1. **모델 갈아타기에서 가장 싸다.** Claude Code 한도가 끝나 `agy`(Neon)·OpenRouter로 넘어갈 때, 지금까지는 대화를 요약해 다시 붙여야 했다. Basic Memory가 있으면 **노트 한 줄 읽기**로 끝난다. 우리 로드맵의 Phase 2(두뇌 교체)·3(협업 창구)에 정확히 걸리는 자리다.
2. **커밋 없이 쌓인다.** "이번에 왜 이렇게 정했지"를 PR로 남기기엔 작은 결정(버그 원인·시도해 본 것·버린 선택지)이 대화 중에 계속 생긴다. 이건 `tech-archive`에 넣을 글이 아니라 **작업 맥락**이다.
3. **사람이 읽고 고칠 수 있다.** 마크다운·Obsidian 호환이라 잠기지 않는다. 벤더 기억(각 AI 앱의 memory)과 달리 **내가 열어 보고 지울 수 있다.**
4. **ChatGPT까지 붙이면 진짜 공용**이 된다(단, 클라우드 유료).

### 단점·주의
1. **정밀 제어가 없다.** `guards`·`replaces`·가중치가 없어서 "이 문서는 저 방법을 대체했다"를 기억에 못 박는다. 우리 아카이브의 핵심 장치(오래된 방법으로 되돌아가는 것 방지)가 빠진다.
2. **자동 쓰기는 검증이 없다.** AI가 대화 중 쓰는 노트는 **틀린 채로 쌓일 수 있다.** `build_graph.py --check` 같은 검증이 없으므로, "기억에 있으니 사실"이 되는 위험이 있다. → 노트에 `[decision]`·`[bug]` 분류를 붙이고, **중요한 결정은 tech-archive 문서로 승격**하는 규칙이 필요.
3. **로컬은 PC 밖에서 못 쓴다.** 오라클 서버의 Hermes, 웹 대시보드, 폰에서는 접근 불가. 클라우드는 유료이고 **노트가 밖으로 나간다**(우리 기본값은 '내 컴퓨터에서만').
4. **기억이 세 곳으로 갈라질 위험.** `memory/`·`tech-archive`·Basic Memory가 동시에 살아나면 "어디에 뭐가 있나"가 무너진다. 붙이기 전에 **역할을 한 줄로 못 박아야** 한다.
5. **토큰 비용은 사라지지 않는다.** `bm_search`가 파일 훑기보다 싸지만, 기억을 쓰고 읽는 만큼 대화가 길어진다. Caveman([34개 목록](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md)) 같은 절감과 함께 봐야 한다.

### 적용 추천 — "역할을 나누고, 로컬만, 한 번에 하나"
- **역할 분담(권장):**
  - `tech-archive` = **장기 기술 지식 저장소.** 검증된 사실·설계·라이선스·요금, 5타입 관계와 가중치, 리뷰를 거쳐 커밋. "다시 읽을 값이 있는 것"만.
  - **Basic Memory(로컬)** = **PC 안 AI들의 작업 맥락 공유 MCP.** 지금 진행 중인 버그·결정·시도, 모델을 갈아탈 때 넘길 상태. "일주일 뒤엔 지워도 되는 것".
  - 개인 비서(Pickle) 쪽 기억 = 사용자에 대한 사실·관계·규칙 — 사람에 대한 것.
  → 셋의 경계는 **수명**이다: 영구 / 작업 중 / 사람에 대한 것.
- **로컬만 쓴다.** 클라우드는 ChatGPT를 붙일 때만, 그리고 노트에 개인 식별 정보를 안 넣는다는 규칙을 먼저 정한 뒤.
- **한 번에 하나.** 먼저 **Claude Code에만** 붙여 `tech-archive` 작업 세션에서 `bm_search`/`bm_write`가 실제로 값을 주는지 본다. Cursor·Claude Desktop은 그 뒤에.
- **노트 폴더는 저장소 밖에.** `~/basic-memory` 기본 위치를 쓰고, `tech-archive` 안에 두지 않는다(자동 쓰기가 git 이력에 섞이면 PR 검토가 무너진다).
- **승격 규칙(필수):** 작업이 끝나면 ① Basic Memory 노트에서 **재사용할 결론만** ② `tech-archive` 문서로 옮기고 ③ 관계(`relations`)를 사람이 정한다. 자동 쓰기는 **초안**이고, 사실 확정은 이 저장소에서.
- **하지 않을 것:** 오라클 서버·웹·폰에서 같은 기억이 필요해 보여도, 그건 `tech-archive`(GitHub)로 해결한다. 클라우드 구독을 그 목적으로 사지 않는다.

> 설치와 클라우드 가입은 준혁님 PC·계정에서 일어나는 일이라 여기서 대신 실행하지 않았다. 위 명령은 아티팩트 원문 그대로이며, 실행 전 `## 참고 링크`의 공식 문서에서 현재 값을 확인한다.

## 참고 링크

- 원본(아티팩트): https://claude.ai/artifact/3ipT5JwyjJ6yTVB1RJt3ZD#13d11fd6-43be
- 공식 사이트·요금: https://basicmemory.com
- 공식 문서(1.0): https://docs.basicmemory.com
- 문서 색인(sitemap): https://docs.basicmemory.com/sitemap.md
- 우리 저장소: https://github.com/stew0927-kr/tech-archive

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — Claude 한도 소진 후 agy·Neon으로 넘어갈 때 '작업 맥락'을 들고 가는 통로
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 2~3에서 모델을 갈아탈 때 세션 맥락을 넘기는 자리에 이 MCP를 놓을 수 있는지
- 🤝 함께 쓰기 (0.7): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](2026-11-30-knowledge-graph-relations.md) — 같은 '문서를 잇는 지식 그래프'지만 이쪽은 가중치·관계 타입이 없는 [[링크]] 수준 — 대체가 아니라 역할 분담
- 🤝 함께 쓰기 (0.5): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 도구·스킬 패턴에 '기억'을 더하는 층 — MCP 서버 한 개로 붙는 가장 싼 형태
- ↔️ 비교/대안 (0.4): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — 에이전트끼리 상태를 넘기는 두 방식 — 폴더 이동(우리 쪽) vs MCP 읽기·쓰기(Basic Memory)

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Google Workspace MCP·CLI GA와 AI Tools Addendum — 2027-02-01부터 에이전트는 MCP로](../00-threads-inbox/2026-12-02-google-workspace-mcp-addendum.md) — Gmail·Drive 파생 요약을 장기 기억에 무기한 쌓는 설계에 걸리는 30일 보관·연결 해제 규칙
- 🤝 이 문서와 함께 쓰기 (0.7): [1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다](../00-threads-inbox/2026-12-02-solo-business-rule-files.md) — '기억하는 곳은 하나'(SSOT)의 구현 형태
- ↔️ 비교/대안으로 참조함 (0.7): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](../00-threads-inbox/2026-12-02-agent-memory-ssot.md) — '기억은 한 곳(SSOT)' vs '마크다운 폴더를 공용 기억으로' — 메모리 토폴로지 양쪽 안
- ↔️ 비교/대안으로 참조함 (0.7): [지식의 네 층 — '학습'이라는 단어가 감추는 수명 차이](../00-threads-inbox/2026-12-02-knowledge-layers-learning-word.md) — 파일 기반 기억 vs 공용 MCP — 같은 '기억 파일' 층의 두 구현
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](../00-threads-automation-inbox/2026-12-14-hindsight-gbrain-learning-memory.md) — Basic Memory가 이미 "마크다운 폴더 하나를 모든 AI의 공용 기억"으로 제안했다 — GBrain은 그 구조에 신뢰 3단·원격 MCP를 더한 현재판
- 🤝 이 문서와 함께 쓰기 (0.5): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](../00-threads-automation-inbox/2026-12-05-minimal-memory-bridge.md) — 노트 체인은 마크다운 링크 구조와 개념이 겹친다
- 🤝 이 문서와 함께 쓰기 (0.5): [듀오링고식 SRS 퀴즈·리마인드 패턴 — 542강 AI 과외 커리큘럼에서 '내고·채점하고·다시 꺼내는' 부분만 뽑아 매일 1~2문항 봇으로](2026-11-30-srs-quiz-reminder-pattern.md) — SRS 상태를 '작업 기억'이 아니라 장기 상태로 둘 때의 자리 — 마크다운 1파일 원칙은 같다
- 🤝 이 문서와 함께 쓰기 (0.5): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md) — Claude-Mem·Graphify와 Basic Memory가 겹치는 '세션 간 기억' 자리를 어디에 둘지
- ↔️ 비교/대안으로 참조함 (0.5): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](../00-threads-automation-inbox/2026-12-05-agent-memory-funes.md) — 마크다운 기반 공용 기억과 세션 트레이스 기반 기억 — 저장 단위가 다르다
- ↔️ 비교/대안으로 참조함 (0.5): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](../00-threads-inbox/2026-12-02-agent-memory-salience.md) — 저장 위치의 다른 구현 — 이 문서는 위치가 아니라 '선별·유지보수' 규칙

<!-- GRAPH_LINKS_END -->
