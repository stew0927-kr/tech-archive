# Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판

<!-- relations
relations:
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md
    weight: 0.8
    note: '격리 headless vs 내 로그인 크롬' 구도를 CLI 네이티브 도구로 다시 푼 사례
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-12-01-chrome-devtools-mcp-autoconnect.md
    weight: 0.6
    note: 내 로그인 크롬에 붙는 두 방식(CDP 자동 연결) — 보안 경계가 정반대
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: CLI가 기본·MCP는 옵션 — '셸 호출 한 걸음' 구조가 Code Mode와 같은 결론
  - type: synergy
    target: 2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.6
    note: 손(sandbox) 계층의 브라우저 실행 기반 후보
-->

**날짜** 2026-12-02 · **태그** `#브라우저자동화` `#agent-browser` `#Vercel` `#Rust` `#CLI` `#CDP` `#skill` `#allowed-domains` `#프롬프트인젝션` `#오라클ARM64` `#Threads`

**한 줄** Vercel Labs `agent-browser`는 **Rust CLI + ref 붙은 텍스트 스냅샷**으로 브라우저를 "셸 명령 한 걸음씩" 조작하고, 스킬이 CLI 버전에 맞춰 `skills get core`로 내려와 **지침과 도구가 어긋나지 않는다** — 단 기본값이 "무제한"이고 도메인 allowlist는 `--cdp`/`--auto-connect`와 양립 불가라, 무인 운영에는 경계를 따로 세워야 한다 · **읽을 때** 오라클 ARM64·Hermes에 브라우저 자동화를 새로 붙일 때, 로그인된 크롬에 붙일지 격리 브라우저를 쓸지 정할 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **개발·코딩·MCP** 파트 4번. 화면 캡처 없음.

- `@prosperflowio` — 2026-12-02 (조회 시 "17시간" · 조회 17) — https://www.threads.com/@prosperflowio/post/DgaXF7Ph0c4
  - "🤖 agent-browser from Vercel Labs is a native Rust CLI that gives AI agents a browser they drive one shell command at a time. Snapshot a page as compact text with refs, act on a ref, and check the result while the browser stays open. It works with Chrome, Lightpanda, cloud providers like Browserbase, Mobile Safari in the iOS Simulator, and ships agent skills plus an MCP server. Still on version 0.44, so expect changes."
- 같은 도구를 다룬 다른 스레드도 참고: `@kuncilulus` (2026-11-29, "54k stars, Apache-2.0"), `@psoheil` (2026-11-08), `@nick_saraev` (2026-11-13, *"every button and field its own ID … 90% fewer tokens"*), `@aiking.sahil` (4일 전, *"Some sites block automation; this isn't a key to every lock"*).

## 기술 핵심 요약

### 1) 동작 원리 (README 기준)

- **네이티브 Rust CLI**. 첫 명령에서 **백그라운드 데몬**이 뜨고, 데몬이 **Chrome DevTools Protocol**로 브라우저를 조작. `--session`마다 데몬·브라우저가 따로 뜨고, 기본은 1시간 무명령이면 headless 브라우저를 닫고 종료.
- 루프: `open` → `snapshot -i`(상호작용 요소만, 각 요소에 `@e1` 같은 **ref**) → `click @e1` → `get url`로 결과 확인 → 필요하면 재스냅샷. 브라우저가 명령 사이에 살아 있으므로 **한 걸음 = 짧은 셸 호출 하나**.
- **ref는 스냅샷 시점의 페이지 서술**이다. 내비게이션·DOM 변경 후에는 **새 스냅샷 필수**.
- **거짓 성공 방지**: 대상이 숨겨져 있거나, 비활성·뷰포트 밖·다른 요소(동의 배너 등)에 가려져 있으면 클릭이 **성공으로 보고되지 않고 실패**한다. (에이전트 자동화에서 매우 중요한 성질 — "눌렀다고 했는데 안 눌린" 상태를 만들지 않는다.)
- 셀렉터: CSS·텍스트·XPath·시맨틱(`find role button click --name "Submit"`).

### 2) 백엔드·플랫폼

| 항목 | 내용 |
|---|---|
| 기본 브라우저 | **Chrome for Testing** (`agent-browser install`로 최초 1회 다운로드) |
| 내 크롬에 붙기 | `--cdp`, `--auto-connect` (CDP 모드) |
| 대체 엔진 | Lightpanda, Obscura, Firefox |
| 모바일 | **iOS 시뮬레이터의 Mobile Safari** |
| 클라우드 | Browserbase, Browserless, Browser Use, Kernel, AgentCore |
| 바이너리 | macOS(ARM64/x64), **Linux(ARM64/x64, glibc·musl)**, Windows(x64) |
| 저장소 | `vercel-labs/agent-browser` · Apache-2.0 · ★5.5만(55,056 · 2026-12-02 확인) · 최신 **v0.45.0**(2026-11-25 배포) · 생성 2026-01-11 |

(게시글은 "아직 0.44"라고 적었지만 저장소 최신 태그는 **v0.45.0** — 2026-12-02 확인.)

### 3) 에이전트용 배포 방식 — "스킬이 CLI 버전에 맞춰 나온다"

- `agent-browser skills get core`(핵심 루프·ref·대기·워크플로), `--ref commands`(명령 레퍼런스 한 개), `--full`(전체+템플릿), `skills list`(electron·slack·dogfood 등 특화 스킬).
- `npx skills add vercel-labs/agent-browser`로 하네스에 넣는 스킬은 **얇은 스텁**이고, 실제 지침은 실행 시 `skills get core`로 읽는다 → **CLI와 지침이 절대 어긋나지 않는다**.
- MCP 클라이언트용은 `agent-browser mcp`(stdio). 즉 **CLI가 기본, MCP는 옵션** — [`mcp-code-mode`](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md)·[`playwright-vs-playwriter`](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md)의 결론("코딩 에이전트에는 CLI+skill")이 브라우저 도구에서도 그대로 재현됐다.

### 4) 보안 — 기본값이 "무제한"이라는 점이 핵심

- 문서 첫 줄: *"Navigation, action, and output controls are opt-in. By default, agent-browser imposes no restrictions on navigation, actions, or output."*
- 켤 수 있는 것:
  - **Auth vault**: 자격증명을 로컬에 암호화(AES-256-GCM) 보관, LLM 컨텍스트에 비밀번호 미노출. `auth save … --password-stdin`, `auth login`.
  - **`--allowed-domains`**: 내비게이션·서브리소스·WebSocket·EventSource·`sendBeacon`을 허용 도메인으로 제한, Chromium에서는 WebRTC 피어 연결까지 차단.
  - **`--action-policy` / `--confirm-actions`**: `eval`·다운로드·업로드 등 위험 동작 카테고리 차단/확인. 확인은 **60초 후 자동 거부**, 비TTY에서는 **자동 거부**.
  - **`--content-boundaries`**: 페이지 텍스트와 툴 출력을 구분하는 마커(CSPRNG nonce) — 프롬프트 인젝션 완화(defense-in-depth).
  - **`--max-output`**: 페이지 출력 절단으로 컨텍스트 홍수 방지.
- **한계(문서가 직접 밝힘)**:
  - `--allowed-domains`는 **`--cdp`·`--auto-connect`·`--profile`·`--restore`·`--state`와 함께 쓰면 거부**된다(페이지가 검증 전에 실행될 수 있어서). → **"내 로그인 크롬"과 "도메인 경계"는 양립 불가**. 경계가 필요하면 호스트/컨테이너/네트워크 이그레스로 내려야 한다.
  - WebSocket 차단은 **베스트에포트**(init script로 생성자 오버라이드) → `eval` 허용 시 페이지가 되살릴 수 있다.
  - iOS/Safari/Ladybird·direct-page 프로바이더는 도메인 allowlist 미지원.
  - 도메인 allowlist는 **OS 방화벽이 아니다**.

### 5) 검증하지 못한 주장

- "스크린샷 대비 **토큰 90% 절감**"(`@nick_saraev`): 공식 벤치마크 근거 없음 — **미확인**. 구조상 텍스트 스냅샷이 스크린샷보다 토큰이 적은 것은 맞지만 수치는 사례별.

## 에이전트 적용 방안

- **오라클 ARM64 서버**: Linux ARM64(glibc·musl) 네이티브 바이너리가 있어 그대로 돈다. `npm i -g agent-browser && agent-browser install --with-deps`(Linux는 시스템 라이브러리까지). 헤드리스 기본이라 SSH 환경에서 바로 쓸 수 있다.
- **Hermes**: 브라우저 도구를 "MCP 서버 하나"로 붙이기보다 **CLI + `skills get core`**로 붙이는 편이 (a) 컨텍스트가 작고 (b) 버전 불일치가 없고 (c) 셸에서 결과를 파일로 떨어뜨려 `headroom`·grep과 조합하기 좋다. `AGENTS.md`에 두 줄(`agent-browser` 사용, 첫 사용 전 `skills get core`)만 넣으면 된다.
- **"내 로그인"이 필요한 일**(캠포 관리자 웹, 카페·예약 사이트 확인 등): `--auto-connect`로 이미 로그인된 크롬에 붙는다. 대신 **도메인 allowlist를 포기**하게 되므로, 그 세션은 **전용 컨테이너/프록시 뒤**에서 돌리고 네트워크 이그레스로 경계를 만든다.
- **무인 자동화**: 전용 프로필(Chrome for Testing) + `--allowed-domains` + `--action-policy`로 `eval`·업로드·다운로드 제한. `--confirm-actions`는 **비TTY에서 자동 거부**되므로, 승인이 필요한 동작은 애초에 별도 경로로 빼야 한다(무인에서 "확인 대기"는 곧 실패).
- **shorts-pipeline**: 업로드·발행 화면 점검("업로드가 실제로 됐는지")에 쓰기 좋다. 클릭이 **거짓 성공을 보고하지 않는다**는 성질이 검수 자동화의 신뢰도를 올린다.

**주의점**

- ① ref 재사용 금지(스냅샷 후 DOM 변경 시) ② 60초 확인 타임아웃·비TTY 자동 거부 ③ 플러그인은 로컬 실행파일(신뢰하는 것만) ④ 기본값이 무제한이므로 **아무것도 켜지 않은 상태를 운영에 쓰지 말 것**.
- `@aiking.sahil`의 관찰대로 **모든 사이트에서 통하는 열쇠가 아니다** — 봇 차단·로그인 벽이 있는 사이트는 실패한다. 실패를 "성공"으로 착각하지 않는 것이 이 도구의 장점이자, 파이프라인이 실패를 **처리해야 한다**는 뜻이다.
- 게시글 시점(0.44)과 현재(0.45.0) 사이에 명령·플래그가 바뀌었을 수 있다. 자동화에 박기 전에 `skills get core`로 실제 명령을 확인한다.

## 참고 링크

**Threads 원문**
- `@prosperflowio` Vercel `agent-browser` (2026-12-02) — https://www.threads.com/@prosperflowio/post/DgaXF7Ph0c4

**저장소·문서**
- 저장소 — https://github.com/vercel-labs/agent-browser
- 문서 — https://agent-browser.dev
- 보안 문서 — https://agent-browser.dev/security
- 세션 — https://agent-browser.dev/sessions
- CDP 모드 — https://agent-browser.dev/cdp-mode

**이 아카이브의 연결 문서**
- 브라우저 자동화 비교: [`playwright-vs-playwriter`](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md)
- 내 크롬 자동 연결: [`chrome-devtools-mcp-autoconnect`](../02-claude-code-and-mcp/2026-12-01-chrome-devtools-mcp-autoconnect.md)
- Code Mode: [`mcp-code-mode`](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.8): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — '격리 headless vs 내 로그인 크롬' 구도를 CLI 네이티브 도구로 다시 푼 사례
- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — CLI가 기본·MCP는 옵션 — '셸 호출 한 걸음' 구조가 Code Mode와 같은 결론
- 🤝 함께 쓰기 (0.6): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — 손(sandbox) 계층의 브라우저 실행 기반 후보
- ↔️ 비교/대안 (0.6): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](../02-claude-code-and-mcp/2026-12-01-chrome-devtools-mcp-autoconnect.md) — 내 로그인 크롬에 붙는 두 방식(CDP 자동 연결) — 보안 경계가 정반대

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](../00-threads-automation-inbox/2026-12-03-hycli-deterministic-cli-mcp.md) — 같은 '브라우저 대신 CLI' 계열 — agent-browser는 범용 CLI, HyCLI는 사이트별 생성기

<!-- GRAPH_LINKS_END -->
