# HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-browser-cli.md
    weight: 0.7
    note: 같은 '브라우저 대신 CLI' 계열 — agent-browser는 범용 CLI, HyCLI는 사이트별 생성기
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.3
    note: Code Mode는 툴 표면 축소, HyCLI는 사이트를 리버싱해 툴을 새로 만든다
  - type: guards
    target: ../06-tools-and-ui/2026-11-13-toss-automation-policy.md
    weight: 0.8
    note: 리버싱·자동화가 대상 사이트 약관에서 금지되는 경우 — 도구가 허용을 만들지 않는다
  - type: synergy
    target: 2026-12-03-playwright-login-session-handoff.md
    weight: 0.7
    note: 로그인 세션을 에이전트에 넘기는 두 가지 방식(세션 파일 vs 로컬 vault)
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#HyCLI` `#MCP` `#브라우저자동화` `#CLI` `#토큰효율` `#오픈소스`

**한 줄** 사이트 URL과 의도를 주면 AI 워커 3개가 문서·프런트엔드 번들·네트워크 트래픽을 조사해 **타입 있는 CLI 서브커맨드 + MCP 툴셋**을 만들고, 실행은 명령 1회 = JSON 1개라 AI 브라우저보다 토큰이 적게 든다 — 쓰기는 **기본 차단(`writes: false`)이고 CLI당 1회 승인**이며, "캡차 신경 안 써도 된다"는 **작성자 과장**(README는 anti-bot resilience·stealth 전략)이고 **리버싱은 약관 위반 소지**가 있다 · **읽을 때** 매일 같은 화면을 조회하는 업무를 화면 자동화에서 명령 자동화로 바꾸고 싶을 때

## 원본 질문 & 캡처

- **@siya_dl**, 2026-10-19 · https://www.threads.com/@siya_dl/post/DepCbqNGnX-
- **글 요지(원문 인용)**

> "웹사이트를 리버싱해서 cli로 바꿔줍니다. 거의 모든 웹사이트를 캡챠 신경안쓰고 자동화 가능합니다. 저는 블로그, 카페, 배민, 당근, 홈택스 등등에 쓰고 있어요. **결정론적 cli를 한번 만들어서 쓰는거라 기존 playwright 스타일의 ai브라우저보다 압도적으로 토큰효율이 좋습니다.** 명령어만 쓰면 되니까요. 로그인도 인식하고(ai가 읽지 않습니다.), 스크래핑 방지도 넣었습니다. … 대시보드 내에서 쓰시는것보다 **ai에이전트한테 깃허브를 던져주시는게 더 성능이 좋을겁니다.** https://github.com/Hybirdss/Hycli"

- **작성자 맥락** — 본인을 "web2 보안작업을 실제로 하는 입장"이라고 소개(버그바운티·보안 연구). **상업 계정 여부는 확인하지 못함.**
- **캡처 범위** — 본문만. 답글 다수는 읽지 않았다.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 9번(원자료 `downloads/threads_auto_2.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 무엇인가

사이트 URL과 "하고 싶은 일"을 주면, AI 워커 3개가 ① 공식 문서 ② 프런트엔드 번들 ③ 실제 브라우저 네트워크 트래픽을 조사해 **타입 있는 CLI 서브커맨드 + MCP 툴셋**을 만든다. 실행은 로컬 대시보드(`http://127.0.0.1:4318`) 또는 CLI, MCP 클라이언트(Claude Code·Cursor·Codex·Windsurf)에서.

```bash
hycli prepare <url> --intent "…"   # 조사 → CLI 스펙 생성
hycli describe                     # 만든 명령 확인
hycli <site> search-posts          # 실행(읽기)
hycli mcp                          # MCP 서버로 노출
```

### 검증 결과

| 작성자 주장 | 확인한 원본 | 판정 |
|---|---|---|
| "웹사이트를 CLI로 바꾼다" | README의 `prepare → describe → 실행` 흐름 | **사실** |
| "MCP로 쓸 수 있다" | README: `"command": "hycli", "args": ["mcp"]` 한 번으로 연결 | **사실** |
| "토큰 효율이 좋다" | 구조상 명령 1회 = 결과 JSON 1개(스키마 고정). AI 브라우저처럼 매 단계 스크린샷·DOM을 넣지 않음 | **구조상 타당**(정량 비교는 작성자 주장) |
| "로그인을 인식하고 AI가 읽지 않는다" | README: **Find my sign-in** 으로 브라우저 세션을 **로컬 vault**로 가져옴, "zero cookie leaks to LLMs" | **사실(제품 설명)** |
| "캡챠 신경 안 써도 된다" | README 표현은 **anti-bot resilience / stealth Chromium / 전송 전략 전환(HTTP → in-page fetch → stealth)**. 캡챠를 "푼다"는 문구는 없음 | **과장 소지** — 캡차 회피는 약관·법적 리스크이며 도구가 책임지지 않음 |
| 안전장치 | 쓰기 동작은 **준비 단계에서 절대 실행 안 함**, 새 CLI는 `writes: false` 기본, CLI당 **1회 승인**(`hycli writes allow`), **쓰기 자동 재시도 없음**, 모호한 효과는 검토 대기 | **사실 — 이 설계가 이 도구의 핵심** |
| 배포·라이선스 | v0.1.1, Apache-2.0, Windows/macOS/Linux 네이티브 바이너리, Rust+TypeScript, **★484·fork 105 (2026-12-03)** | **사실** |

### 한계·리스크

1. **v0.1.1 = 아직 초기** — 사이트 개편 시 CLI 스펙이 깨지고 재생성 비용이 든다.
2. **리버싱 기반** — 대상 사이트 약관이 자동화·역설계를 금지하는 경우가 많다(예: 경매·부동산 서비스 약관은 "AI 에이전트·브라우저 자동화 도구로 반복 조회"까지 명시 금지). **도구가 허용을 만들어주지 않는다.**
3. **공공 서비스**(홈택스 등)는 별도 이용약관·본인인증 정책이 있다. "된다"와 "해도 된다"는 다르다.
4. **스텔스는 군비경쟁** — 우회가 목적이 되면 계정 정지·IP 차단으로 돌아온다.

## 에이전트 적용 방안

**왜 우리에게 맞나** — 에이전트가 "브라우저를 눈으로 보고 클릭"하면 **같은 화면을 두 번 보면 두 번 토큰을 쓴다.** HyCLI는 그 화면을 **1회 조사해 명령어로 고정**하므로 매일 반복하는 조회(배송·재고·공지·정산 내역)에 적합하다.

| 단계 | 할 일 | 산출물 |
|---|---|---|
| 0 | 대상 선정: **하루 1회 이상, 같은 화면, 읽기 위주** 업무 1개 | 후보 목록 |
| 1 | `hycli prepare` → `describe` 로 **읽기 액션만** 확인(쓰기 기본 차단 유지) | CLI 스펙 |
| 2 | 읽기 액션을 스케줄 작업에 연결, 결과 JSON을 마크다운/표로 저장 | 일일 리포트 |
| 3 | 2주 뒤 "화면 자동화 대비 토큰·실패율" 비교 | 비교표 |
| 4 | 쓰기가 필요하면 **사이트별 1회 승인 + 사람이 마지막 버튼** | 승인 로그 |

- **난이도 중** — 설치·세션 import 30분, 실무 적용은 사이트별 검증 1~2일.
- **필요 권한** — 로컬 실행(오라클 서버 또는 Mac mini), 사이트 계정 세션, MCP 클라이언트 설정 1줄.
- **첫 주에 하지 말 것** — `writes allow` 먼저 켜기, 결제·발송이 걸린 사이트, 약관 확인 없이 대량 조회.
- **판단 기준** — "이 사이트가 자동화를 허용하는가"가 "이 도구가 되게 하는가"보다 먼저다. 회색이면 읽기만, 쓰기는 사람.

## 참고 링크

- HyCLI 저장소(README 전체) — https://github.com/Hybirdss/Hycli
- 원문 — https://www.threads.com/@siya_dl/post/DepCbqNGnX-
- Model Context Protocol — https://modelcontextprotocol.io/
- 이 아카이브의 연결 문서 — [agent-browser CLI](../00-threads-inbox/2026-12-02-agent-browser-cli.md) · [MCP Code Mode](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) · [자동화 정책](../06-tools-and-ui/2026-11-13-toss-automation-policy.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [토스 "0원 뽑기" 자동화는 왜 안 되나 — 구조적 불가 + 정책 리스크](../06-tools-and-ui/2026-11-13-toss-automation-policy.md) — 리버싱·자동화가 대상 사이트 약관에서 금지되는 경우 — 도구가 허용을 만들지 않는다
- 🤝 함께 쓰기 (0.7): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](2026-12-03-playwright-login-session-handoff.md) — 로그인 세션을 에이전트에 넘기는 두 가지 방식(세션 파일 vs 로컬 vault)
- 🤝 함께 쓰기 (0.7): [Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판](../00-threads-inbox/2026-12-02-agent-browser-cli.md) — 같은 '브라우저 대신 CLI' 계열 — agent-browser는 범용 CLI, HyCLI는 사이트별 생성기
- ↔️ 비교/대안 (0.3): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — Code Mode는 툴 표면 축소, HyCLI는 사이트를 리버싱해 툴을 새로 만든다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [n8n 워크플로를 Claude Code로 만들고 고치기 — n8n MCP](2026-12-03-n8n-mcp-claude-code.md) — 둘 다 '에이전트가 도구를 만드는' MCP 표면 — 만든 뒤 사람이 읽는 절차가 필요
- 🤝 이 문서와 함께 쓰기 (0.7): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](2026-12-03-playwright-login-session-handoff.md) — 세션을 로컬 vault로 넘기는 방식(HyCLI)과 세션 파일 방식의 비교 지점
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 브라우저 계층 갈래의 정본 — 화면 자동화를 명령으로

<!-- GRAPH_LINKS_END -->
