# "MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling

<!-- relations
relations:
  - type: alternative
    target: 2026-11-25-mcp-4kinds.md
    weight: 0.3
    note: 도구를 여러 개 붙이는 방식 vs 도구 2~3개만 노출하고 코드로 실행
-->

**날짜** 2026-11-27 · **태그** `#MCP` `#Cloudflare` `#Anthropic` `#토큰절약`

**한 줄** MCP는 '끝'이 아니라 방식 전환 — Cloudflare Code Mode는 도구 2~3개(약 1,000토큰)만 노출하고 코드 샌드박스에서 실행해 스키마 토큰 99.9% 절감을 주장, Anthropic PTC는 아직 API 전용 · **읽을 때** MCP 대신 코드 실행으로 토큰을 줄이는 방식을 검토할 때

## 원본 질문 & 캡처

인스타그램 캡처("MCP 시대가 끝나가고 있다")를 올리며 "알아봐줘"라고 요청했다.

![캡처](../assets/2026-11-27/1000052154-e2d3d268fbea468593f2fc5f03202d13.jpg)

## 기술 핵심 요약

- **핵심은 "끝"이 아니라 방식 전환**: 도구를 수십 개 스키마로 올려놓고 모델이 고르게 하는 방식 → **코드로 찾아 실행**하는 방식.
- **Cloudflare Code Mode**: 공식 MCP(`https://mcp.cloudflare.com/mcp`)가 `search()`, `execute()`, `docs()` **2~3개 도구(약 1,000토큰)** 만 노출하고, 실제 API 호출은 **코드 샌드박스에서 실행**. 도구 정의를 전부 컨텍스트에 넣지 않아 **도구 스키마 토큰 99.9% 절감**을 주장.
- **Anthropic Programmatic Tool Calling**: 모델이 도구를 "함수 호출"로 부르는 대신 코드에서 호출하도록 하는 API 기능. 2026-11 기준 **API 개발자용**이며 **MCP 커넥터(클로드 앱)에는 아직 미지원**.
- **실무 의미**: 도구가 많은 에이전트일수록 컨텍스트 절약 효과가 크고, 중간 결과를 코드로 걸러 LLM에 덜 보여줄 수 있다.

## 에이전트 적용 방안

- **Hermes**: 도구가 늘면 "모든 도구 스키마 상시 노출" 대신 **`search_tools()` + 코드 실행 샌드박스** 패턴으로 전환. 토큰 절약이 곧 한도 절약.
- **control-room**: `/mcp`가 노출하는 도구를 3~4개(조회·실행·문서)로 줄이고, 세부 API는 백엔드 코드에서 처리하는 편이 안전.
- **shorts-pipeline**: MCP 브릿지도 "얇은 게이트웨이 + 코드 실행" 구조로 두면 모델 교체 시 재작업이 적다.

## 참고 링크

- https://blog.cloudflare.com/code-mode-mcp/
- https://docs.anthropic.com (Programmatic Tool Calling)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame](2026-11-25-mcp-4kinds.md) — 도구를 여러 개 붙이는 방식 vs 도구 2~3개만 노출하고 코드로 실행

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.9): [Uber MCP Gateway — '발견은 노출이 아니다', 등록부가 통제면이 되다](../00-threads-inbox/2026-12-02-uber-mcp-gateway.md) — Uber가 'Code Mode를 코딩 에이전트의 MCP 기본값'으로 채택 — Code Mode 결론의 실사례
- 🤝 이 문서와 함께 쓰기 (0.7): [Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판](../00-threads-inbox/2026-12-02-agent-browser-cli.md) — CLI가 기본·MCP는 옵션 — '셸 호출 한 걸음' 구조가 Code Mode와 같은 결론
- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Code MCP Tasks — 느린 툴은 백그라운드로, 단 '두 번 돌려도 안전'이 전제](../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md) — MCP 툴 표면을 줄이는 Code Mode와, 느린 툴을 백그라운드로 넘기는 Tasks의 결합
- 🤝 이 문서와 함께 쓰기 (0.7): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — Code Mode의 승인 층 변화 — MCP 쪽 조사와 에이전트 루프 쪽 조사의 접점
- 🤝 이 문서와 함께 쓰기 (0.7): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](2026-12-01-chrome-devtools-mcp-autoconnect.md) — 이 패키지도 이제 MCP + CLI + skills를 같이 배포한다 — '코딩 에이전트는 CLI/skill' 결론이 구글 공식 도구에도 적용됨
- 🤝 이 문서와 함께 쓰기 (0.7): [CLI-Anything & CLI-Hub — GUI 데스크톱 앱을 에이전트용 CLI로 바꾸는 하네스](2026-12-01-cli-anything.md) — 에이전트에게 무거운 MCP 대신 CLI + SKILL.md를 주는 같은 방향성
- 🤝 이 문서와 함께 쓰기 (0.7): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](2026-12-01-playwright-vs-playwriter.md) — '툴 스키마 대신 코드/CLI로' — 같은 결론을 브라우저 영역에서 확인
- 🤝 이 문서와 함께 쓰기 (0.6): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — 도구 출력을 파일로 떨어뜨려 결정론적 검사(grep·스키마)로 검증하는 결합
- ↔️ 비교/대안으로 참조함 (0.3): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](../00-threads-automation-inbox/2026-12-03-hycli-deterministic-cli-mcp.md) — Code Mode는 툴 표면 축소, HyCLI는 사이트를 리버싱해 툴을 새로 만든다

<!-- GRAPH_LINKS_END -->
