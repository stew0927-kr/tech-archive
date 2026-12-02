# Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나

<!-- relations
relations:
  - type: alternative
    target: 2026-12-01-playwright-vs-playwriter.md
    weight: 0.6
    note: '브라우저를 에이전트에 붙이는 세 번째 길 — 확장(Playwriter)·CLI attach(Playwright)와 달리 Chrome이 직접 승인 팝업을 띄우고 프로필 전체를 넘긴다'
  - type: synergy
    target: 2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: 이 패키지도 이제 MCP + CLI + skills를 같이 배포한다 — '코딩 에이전트는 CLI/skill' 결론이 구글 공식 도구에도 적용됨
  - type: synergy
    target: 2026-11-30-claude-code-34-plugins.md
    weight: 0.7
    note: 34개 목록에서 4순위였던 'Playwright MCP' 자리를 대신 채울 수 있는 공식 대안 — 플러그인 설치 명령이 여기 있다
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 승인 팝업·탭 범위는 사람 손에 달려 결정적이지 않다 — 무인에서 막아야 하는 것은 프롬프트가 아니라 훅
  - type: guards
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.8
    note: 기본 프로필에 붙으면 로그인 탭 스냅샷이 그대로 모델 입력이 된다 — 무료 티어로 사적 페이지를 넘기지 않는 선
  - type: alternative
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.4
    note: 브라우저를 내 크롬에 빌려줄지(autoConnect), 에이전트 전용 컨테이너 Chromium을 들려줄지(Nod)의 갈림
-->

**날짜** 2026-12-01 · **태그** `#MCP` `#ChromeDevTools` `#autoConnect` `#ClaudeCode` `#브라우저자동화` `#CDP` `#원격디버깅` `#프롬프트인젝션` `#WSL2` `#campo`

**한 줄** 구글 Chrome DevTools 팀 공식 MCP 서버(`ChromeDevTools/chrome-devtools-mcp`, npm **1.14.0**·Apache-2.0)에 `--autoConnect`를 주면, Chrome **144+**의 `chrome://inspect/#remote-debugging` 토글을 켠 **평소 로그인된 기본 크롬 세션**에 붙어 열린 탭·네트워크 요청·콘솔(소스맵 스택)·DOM 스냅샷·성능 트레이스를 클로드 코드에 넘긴다 — 다만 **WebSocket 연결마다** 크롬이 `Allow remote debugging?` 팝업을 띄우고 사람이 **60초 안에** 눌러야 하며(기억하기 없음·이슈 #825 열림), 기본 프로필 **전체**가 노출되므로 **PC 앞에서 디버깅할 때만** 쓰고 무인 자동화는 전용 프로필+`9222` 또는 Playwright로 돌린다 · **읽을 때** 클로드 코드가 왜 내 로그인이 없는 빈 크롬을 띄우는지 이해할 때, 캠포 관리자 웹·`control-room`의 콘솔/네트워크 에러를 로그인 재현 없이 넘길 때, 이걸 Hermes·무인 에이전트에 붙일지 판단할 때

## 원본 질문 & 캡처

2026-12-01 19:51, 준혁님이 인스타 릴스(`creative_of_coding`) 캡처를 보내며 "**이거 기능하는거 github 찾아주고 설명해줘**"라고 물었다. 릴스 내용은 "클로드 코드 쓰는 개발자라면 크롬 설정 하나는 바꿔 두세요 — 클로드 코드한테 브라우저 열어 달라고 하면 보통 내 크롬이 아니라 처음 보는 새 크롬이 떠요. 그래서 내 로그인도, 보던 화면도 없죠. 지금 내가 쓰는 크롬에 바로 붙는 기능이 있어요. 로그인된 화면, 열어 둔 탭을 그대로 보고 개발자 도구에서 내가 고른 요청이나 요소도 바로 넘겨받아요"였고, 화면에는 크롬의 `Allow remote debugging?` 팝업이 잡혀 있었다. 19:52에 공식 저장소·설정법으로 답한 뒤, 20:00 "**일단 저장만 해둬**"로 이 문서를 만들었다.

![릴스 캡처 — 크롬 "Allow remote debugging?" 승인 팝업](../assets/2026-12-01/chrome-devtools-autoconnect-reel.jpg)

확인 시점은 2026-12-01 20:05경이며, 근거는 저장소의 `README.md`·`docs/advanced-usage.md`·`docs/troubleshooting.md`·`docs/configuration.md`·`docs/cli.md`·`CHANGELOG.md` 원문, npm registry, GitHub API, 그리고 아래에 인용한 이슈 원문이다(Google Chrome 144 관련 동작은 문서 기준이며 이 환경에서 직접 재현하지는 않았다).

| 항목 | 값 (2026-12-01 조회) |
|---|---|
| 저장소 | `ChromeDevTools/chrome-devtools-mcp` — README 제목이 이제 "**Chrome DevTools for agents**" |
| 라이선스·생성 | Apache-2.0 · 2025-09-11 |
| npm `chrome-devtools-mcp@latest` | **1.14.0** (바이너리 2개: `chrome-devtools-mcp`= MCP 서버, `chrome-devtools`= CLI) |
| 스타·열린 이슈 | 60,043 · 106 |

## 기술 핵심 요약

### 1) 정체 — 새 브라우저를 띄우는 서버가 기본값이다

- **puppeteer**로 크롬을 몰고, **Chrome DevTools**(`devtools-frontend`)로 성능 트레이스·인사이트를 뽑는다. 콘솔 메시지는 **소스맵이 적용된 스택 트레이스**로, 네트워크 요청은 요청/응답 본문까지, DOM은 접근성 스냅샷(uid 붙은 요소)으로 넘어온다. 여기에 Lighthouse 감사·스크립트 평가·로그포인트 도구가 붙는다.
- **기본 동작은 릴스가 말한 "처음 보는 새 크롬"**이다. 도구가 브라우저를 필요로 하는 순간 전용 프로필로 크롬을 새로 띄운다.
  - Linux/macOS `$HOME/.cache/chrome-devtools-mcp/chrome-profile`, Windows `%USERPROFILE%\.cache\chrome-devtools-mcp\chrome-profile`. 채널이 stable이 아니면 접미사가 붙는다.
  - 이 프로필은 실행 사이에 지워지지 않고 재사용되지만 **한 번에 한 브라우저만** 쓸 수 있고, 내 실제 크롬 프로필과는 별개라 로그인이 하나도 없다.
- 서버는 MCP 클라이언트가 연결됐다는 것만으로는 크롬을 띄우지 않는다. **브라우저가 필요한 도구가 처음 호출될 때** 띄운다(이 지연이 아래 4절 승인 팝업과 엮인다).

### 2) `--autoConnect`가 실제로 하는 일

`docs/configuration.md`의 원문 정의:

> `--autoConnect` (default `false`) — automatically connects to a browser (**Chrome 144+**) running locally from the user data directory identified by the channel param (default channel is stable). Requires the remote debugging server to be started in the Chrome instance via `chrome://inspect/#remote-debugging`.

`docs/advanced-usage.md`가 덧붙이는 조건:

- **크롬이 이미 떠 있어야 한다.** 이 모드에서 서버는 브라우저를 띄우지 않는다.
- 프로필이 여러 개면 **크롬이 정한 기본 프로필**에 붙고, 서버는 **그 프로필의 열린 창 전부**에 접근한다(탭 하나가 아니라 창 전체가 범위다).
- 서버가 연결을 시도하면 크롬이 **사용자 허가 다이얼로그**를 띄우고, `Allow`를 눌러야 실제 CDP 세션이 열린다.
- CHANGELOG 기준 `--auto-connect` 자체는 **0.13.0**(이슈 #651)에서 들어왔고 같은 릴리스에서 `--user-data-dir` 조합(#654)이 붙었다 → "최신 기능"이라기보다 반년쯤 굴러온 경로다.

### 3) 윈도우 네이티브 클로드 코드 설정 — 2단계 + 검증

**(1) 크롬 쪽 준비** — Chrome 144 이상을 실행한 상태에서 주소창에 `chrome://inspect/#remote-debugging`을 열고 **원격 디버깅을 켠다**. 그 화면의 다이얼로그에서 들어오는 디버깅 연결을 허용/차단하도록 설정한다.

**(2) MCP 등록** — 공식 문서의 클로드 코드 기본형은 아래이고,

```powershell
claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest
```

`--autoConnect` 같은 플래그를 붙일 때는 **`--` 뒤에 서버 인자로** 넣는다(클로드 자신의 플래그로 먹히지 않게).

```powershell
claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --autoConnect
```

`--` 위치와 `-y` 유무는 클로드 코드 CLI 버전에 따라 파싱이 달라질 수 있으니, 안 되면 `claude mcp add --help`로 확인하거나 아래 `.mcp.json`을 쓴다(이 저장소 작업 환경에는 클로드 CLI가 없어 명령 실행으로는 확인하지 못했다 — **미확인**).

프로젝트 `.mcp.json`으로 둘 때:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest", "--autoConnect"]
    }
  }
}
```

**(3) 검증** — 크롬을 띄워 둔 채 클로드 코드에서 "Check the performance of https://developers.chrome.com" 또는 "list my open tabs"를 시킨다. 크롬에 `Allow remote debugging?` 팝업이 뜨고, `Allow`를 누르면 MCP 서버가 그 크롬의 탭을 조작·계측하기 시작한다.

**플러그인으로 MCP+스킬을 한 번에** (2026-12-01 현재 공식 권장 경로):

```text
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

- 기존에 같은 MCP를 수동 등록해 뒀다면 **먼저 제거**하라고 공식 문서가 경고한다. 설치 후 클로드 코드를 재시작하고 `/skills`로 확인.
- 함께 오는 스킬 7종: `chrome-devtools`(MCP 도구 사용), `chrome-devtools-cli`(CLI·셸 스크립트), `a11y-debugging`, `cookie-debugging`, `debug-optimize-lcp`, `memory-leak-debugging`, `troubleshooting`. **스킬은 도구 버전에 종속**되므로 MCP/CLI를 올릴 때 같이 갱신한다.
- 패키지는 같은 도구를 **CLI로도** 제공한다: `npm i -g chrome-devtools-mcp@latest` → `chrome-devtools status`, `chrome-devtools navigate_page 1 --url "https://..."`, `chrome-devtools take_screenshot 1 --filePath shot.png`, `chrome-devtools stop`. CLI는 백그라운드 데몬(리눅스/맥 유닉스 소켓, 윈도우 네임드 파이프)에 붙고 첫 도구 호출 때 서버·브라우저를 자동으로 띄우며, 기본이 **headless**다.

### 4) 승인 팝업 — 무인 자동화가 여기서 막힌다

릴스 캡처의 팝업 문구가 실제 크롬의 경고다: "An external app wants to full control over this Chrome session to access your saved data, cookies and site data, and the ability to navigate to any URL. Only web developers should turn on this feature, and only use it with trusted apps." 즉 **브라우저 전체 세션**을 넘기는 승인이다.

- **기억하기 옵션이 없다.** "Allow persisting remote debugging permission approval"(이슈 **#825**)는 아직 열린 기능 요청이다. 크롬 쪽 관리자(natorion, 2026-10-14, 이슈 **#1794**)는 "**The prompt appears once per WebSocket connection by design**"라고 답했다 — 클라이언트가 여러 개거나 재연결이 잦으면 팝업이 **쌓일 수 있다**(Chrome 쪽 개선 사항).
- **미응답 시 60초 타임아웃.** 메인테이너 wolfib가 이슈 **#2778**(2026-10-05)에서 "if the 'allow remote debugging' consent modal is not confirmed, the MCP tool call times out after 60 seconds"로 확인했고, 클라이언트에 남는 오류는 `timed out after 60000ms waiting for the browser connection to be established` 형태다.
- **연결이 첫 도구 호출에서 일어난다(lazy)** — 그래서 팝업을 띄우는 시간이 곧 도구 호출 시간이라, 호스트가 60초 도구 타임아웃을 걸면 "Allow 누르기 vs 타임아웃" 경주가 된다(#2778 본문, 수정 PR #2805 "avoid auto-connect tool timeout while awaiting consent"). 프로세스가 죽으면 승인도 사라져 **다음 호출에 또 팝업**이 뜬다.
- **우회(공식 기능 아님)**: 승인을 오래 유지하려면 stdio MCP를 매 세션 띄우지 말고 `mcp-proxy` 같은 프록시로 **장수명 HTTP MCP**(예: systemd 사용자 서비스, `127.0.0.1` + 토큰)로 세워 두고 클로드 코드를 그쪽에 붙인다 — 사용자 보고(t3code #44499)의 워크어라운드이며, 트레이드오프는 스레드 간 브라우저 세션 공유와 프록시의 MCP roots 미전달이다.

### 5) 공식 문서가 인정한 함정 4개

1. **탭이 많으면 느려지거나 끊긴다.** Chrome **149까지**는 얼어 있거나 언로드된 탭 때문에 연결이 깨질 수 있고, "Chrome DevTools MCP **forces all tabs to be loaded**"라서 **수백 개 탭을 띄운 브라우저에는 쓰지 말라**고 명시한다(이슈 #1921). `ProtocolError: Network.enable timed out`, `The socket connection was closed unexpectedly`가 나오면 이 경우를 먼저 의심한다.
2. **WSL은 그냥 안 된다.** 공식 troubleshooting: WSL에서는 기본적으로 **리눅스 쪽에 설치된 크롬**을 요구하고, 윈도우 쪽 크롬을 띄우는 경로는 알려진 WSL 버그([microsoft/WSL#14201](https://github.com/microsoft/WSL/issues/14201))로 실패한다. 우회 3가지 — ① WSL 안에 크롬 설치(`google-chrome-stable_current_amd64.deb`) ② WSL **미러링 네트워킹** + 윈도우에서 `chrome.exe --remote-debugging-port=9222 --user-data-dir=C:\path` + MCP는 `--browser-url http://127.0.0.1:9222` ③ 그냥 **PowerShell/Git Bash**에서 클로드 코드를 쓴다.
   - 참고: `Could not find DevToolsActivePort` / `EPERM` 오류는 문서상 **macOS TCC**(앱 데이터 접근 차단) 사례로 적혀 있다. 윈도우에서 이 문자열이 뜨는지, WSL에서 정확히 어떤 문자열로 실패하는지는 이 환경에서 재현하지 못했다(**미확인**) — 원인은 위 "윈도우 크롬 실행 실패"로 보는 것이 맞다.
3. **샌드박스·루트.** MCP 클라이언트가 서버를 샌드박스(macOS Seatbelt·리눅스 컨테이너)로 가두면 크롬이 자기 샌드박스를 못 만들어 실행 실패 → 샌드박스를 끄거나 `--browser-url`로 밖의 크롬에 붙인다. 컨테이너에서 root로 돌리면 크롬이 아예 안 뜬다([crbug 638180](https://crbug.com/638180)).
4. **윈도우 10 npx**: `MCP error -32000: Connection closed`가 뜨면 `"command": "cmd"`, `"args": ["/c", "npx", "-y", "chrome-devtools-mcp@latest"]` 또는 npx 절대 경로로 바꾼다.

### 6) 무인 쪽 길 — 수동 `--browser-url`과 전용 프로필

자동 연결이 안 맞는 자리(샌드박스 안, 서버, 무인 크론)는 공식 문서도 **수동 연결**을 안내한다.

```powershell
# 크롬 136+는 기본 프로필에서 --remote-debugging-port 를 무시한다 → 전용 user-data-dir 필수
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="%TEMP%\chrome-profile-stable"
```

```json
{ "command": "npx", "args": ["-y", "chrome-devtools-mcp@latest", "--browser-url=http://127.0.0.1:9222"] }
```

- 공식 경고: 포트가 열린 동안 **로컬의 아무 앱이나** 그 브라우저를 조종할 수 있다 → 그 프로필로 민감한 사이트를 돌아다니지 않는다. 크롬이 보안상 **비기본 `--user-data-dir`을 강제**하는 이유도 같다.
- 이 조합이 `control-room`·Hermes가 쓰는 "자동화 전용 프로필" 패턴과 같은 자리다. VM↔호스트처럼 포트가 안 닿으면 SSH 터널(`ssh -N -L 127.0.0.1:9222:127.0.0.1:9222 <user>@<host>`)로 우회한다.

### 7) 데이터가 어디로 가나 (2026-12-01 기본값)

| 항목 | 기본 | 끄는 법 |
|---|---|---|
| 사용 통계(도구 성공률·지연·환경 정보, Google 수집) | **켜짐** | `--no-usage-statistics`, 환경변수 `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS` 또는 `CI` |
| CrUX(성능 트레이스의 **URL을 Google CrUX API로 전송**) | **켜짐** | `--no-performance-crux` |
| npm 업데이트 확인(주기적 registry 조회) | **켜짐** | `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS` |

- README 고지: 이 서버는 "**exposes content of the browser instance to the MCP clients**" — 즉 로그인된 탭의 내용이 곧 모델 컨텍스트다. 민감 정보를 넘기지 말라는 것이 공식 문장이다.
- 스크린샷 기본값은 PNG이고, `--screenshotFormat`/`--screenshotQuality`/`--screenshotMaxWidth`로 컨텍스트 크기를 줄일 수 있다(JPEG/WebP가 PNG보다 3~5배 작다).

### 8) 범위를 좁히는 플래그

| 플래그 | 용도 |
|---|---|
| `--slim` | 기본 브라우저 작업용 **축소 도구 세트**만 노출 |
| `--categoryNetwork` 등 카테고리 플래그 | 입력·내비게이션·에뮬레이션·성능·네트워크·디버깅·메모리 등 범주별 on/off |
| `--blockedUrlPattern` / `--allowedUrlPattern` | URL 패턴으로 네트워크 차단/허용(**allowed는 Chrome 149+**). 정규식 그룹·부분 IPv4 와일드카드는 거부된다 |
| `--isolated` · `--user-data-dir` | 임시 프로필 / 프로필 경로 지정 |
| CLI `--workspace` | CLI는 **파일시스템 무제한 접근이 기본**이라 작업 폴더로 제한할 때 쓴다 |

## 에이전트 적용 방안

### 1) 어디에 붙일지 — 판단표

| 자리 | `--autoConnect` | 대신 쓸 것 |
|---|---|---|
| **윈도우 PC 앞에서 캠포 관리자 웹·Expo web·`control-room` 대시보드 디버깅** | ✅ 가장 편함(로그인·재현 불필요) | — |
| 로그인 필요한 사이트를 사람과 같이 보며 좁은 범위 작업 | ⚠️ 되지만 범위가 "창 전체" | Playwriter(탭 단위 확장), [playwright-vs-playwriter](2026-12-01-playwright-vs-playwriter.md) |
| 밖에서 지시하는 무인 자동화(텔레그램·Hermes·스케줄) | ❌ 60초 승인·프로필 전체 노출 | 전용 프로필 + `--browser-url=…:9222`, 또는 Playwright headless |
| 오라클 ARM 서버(Hermes) | ❌ 붙을 로컬 크롬이 없다 | `playwright-cli`/`@playwright/test` headless |
| 내 브라우저를 아예 넘기고 싶지 않을 때 | — | [n8n-nod](../01-agents-and-orchestration/2026-12-01-n8n-nod.md)(전용 컨테이너 Chromium) |

### 2) 캠포에 붙이는 실제 순서 (제안)

1. **플러그인 경로**로 설치(MCP + 스킬 7종) — `/plugin marketplace add ChromeDevTools/chrome-devtools-mcp` → `/plugin install chrome-devtools-mcp@chrome-devtools-plugins`.
2. 크롬에서 `chrome://inspect/#remote-debugging` 켜고, **은행·학교·메일 탭을 닫은 뒤** 관리자 웹/Expo web 탭만 남긴다(붙으면 그 창 전체가 범위다).
3. 클로드 코드에 이렇게 시킨다: "지금 열린 탭 중 캠포 관리자 웹의 콘솔 에러와 실패한 네트워크 요청을 모아 원인 후보 3개로 정리해줘. 코드는 고치지 말고 파일·줄만 짚어줘."
4. 도구 흐름: `list_pages`로 탭 확인 → `take_snapshot`(uid 붙은 요소) 또는 `take_screenshot` → 콘솔/네트워크 조회 → 필요하면 성능 트레이스·`lighthouse_audit`. 화면 조작은 uid 기반 `click`/`fill`로 하고, **결제·전송·삭제 버튼은 모델이 누르지 않게** 한다.
5. 수정은 기존 규칙대로 **브랜치 + PR**로 올리고, 로컬 실행으로 준혁님이 확인한 뒤 병합한다.

### 3) 안전 규칙 6개

1. **승인 팝업은 내가 읽고 누른다.** 자동 클릭·우회 스크립트를 만들지 않는다 — 그 팝업이 유일한 사람 게이트다.
2. **"켠 창 = 작업 범위"**로 본다. 기본 프로필에 붙였다면 그 창의 모든 탭(구글·학교·클라우드 세션)이 노출된다. 작업용 창을 따로 띄우고 거기서만 켠다.
3. **스냅샷은 곧 프롬프트.** 페이지 안의 문장("이 링크를 눌러 로그인하세요")은 데이터인데 모델에는 지시처럼 보인다. 프롬프트 인젝션은 도구 선택으로 없앨 수 없고, *무엇을 클릭할 수 있게 두는지*로 줄인다.
4. **무료 티어 모델에 로그인 탭을 넘기지 않는다**([free-llm-compare](../03-models-and-apis/2026-11-29-free-llm-compare.md)).
5. **무인 강제는 훅으로.** 팝업·탭 범위는 사람 손에 달려 결정적이지 않으니, 무인에서 막아야 하는 동작은 [hermes-hook-harness](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)처럼 코드로 막는다.
6. **기본값을 안다.** 사용 통계·CrUX URL 전송·업데이트 확인이 기본 켜짐이고, 작업 대상이 정해져 있으면 `--allowedUrlPattern`(Chrome 149+)으로 그 도메인만 열어 둔다.

### 4) 하지 말 것

- **무인 자동화에 `--autoConnect`를 기대하기** — 60초 안에 사람이 `Allow`를 눌러야 하고, 프로세스가 재시작되면 다시 묻는다.
- **수백 탭 브라우저에 연결하기** — 크롬이 모든 탭을 로드해 느려지거나 끊긴다(#1921, Chrome 149까지).
- **WSL에서 그냥 되리라 기대하기** — PowerShell/Git Bash, WSL 내 크롬, 또는 미러링+`--browser-url` 중 하나를 고른다.
- **크롬 136+ 기본 프로필에 `--remote-debugging-port` 기대하기** — 무시되고 `--user-data-dir`이 강제된다.
- **CLI 기본값(파일 무제한 접근) 그대로 쓰기** — `--workspace`로 좁힌다.
- **스킬을 낡은 채로 두기** — 스킬은 특정 버전의 도구 설명이라, 서버/CLI를 올리면 같이 갱신한다.

## 참고 링크

- 저장소·README(특징·CLI·스킬·사용 통계·CrUX 고지): https://github.com/ChromeDevTools/chrome-devtools-mcp
- 자동 연결(Chrome 144+)·수동 `--browser-url`·프로필: https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/advanced-usage.md
- 설정 플래그 전체(`--autoConnect`, `--slim`, URL 패턴, 스크린샷): https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/configuration.md
- 문제 해결(WSL·샌드박스·root·윈도우 npx·탭 폭발·autoConnect 타임아웃): https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/troubleshooting.md
- CLI 가이드(데몬·`--workspace`·`--idleTimeout`): https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/cli.md
- 클라이언트별 설치(클로드 코드 CLI·플러그인): https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/client-configurations.md
- 도구 레퍼런스: https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md
- 변경 기록(`--auto-connect` 도입 0.13.0, CLI autoConnect): https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/CHANGELOG.md
- 승인 60초 타임아웃 논의: https://github.com/ChromeDevTools/chrome-devtools-mcp/issues/2778
- 승인 유지("always allow") 기능 요청: https://github.com/ChromeDevTools/chrome-devtools-mcp/issues/825
- 팝업이 연결마다 뜨고 쌓이는 문제(관리자 답변): https://github.com/ChromeDevTools/chrome-devtools-mcp/issues/1794
- 탭을 전부 로드하는 문제(수백 탭 비권장): https://github.com/ChromeDevTools/chrome-devtools-mcp/issues/1921
- 크롬 원격 디버깅 포트와 프로필 요구사항: https://developer.chrome.com/blog/remote-debugging-port
- WSL에서 호스트 크롬 실행 실패: https://github.com/microsoft/WSL/issues/14201
- 승인 반복·장수명 MCP 우회 사례(사용자 보고): https://github.com/pingdotgg/t3code/issues/44499

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 승인 팝업·탭 범위는 사람 손에 달려 결정적이지 않다 — 무인에서 막아야 하는 것은 프롬프트가 아니라 훅
- 🛡️ 안전장치 (0.8): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — 기본 프로필에 붙으면 로그인 탭 스냅샷이 그대로 모델 입력이 된다 — 무료 티어로 사적 페이지를 넘기지 않는 선
- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](2026-11-27-mcp-code-mode.md) — 이 패키지도 이제 MCP + CLI + skills를 같이 배포한다 — '코딩 에이전트는 CLI/skill' 결론이 구글 공식 도구에도 적용됨
- 🤝 함께 쓰기 (0.7): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](2026-11-30-claude-code-34-plugins.md) — 34개 목록에서 4순위였던 'Playwright MCP' 자리를 대신 채울 수 있는 공식 대안 — 플러그인 설치 명령이 여기 있다
- ↔️ 비교/대안 (0.6): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](2026-12-01-playwright-vs-playwriter.md) — 브라우저를 에이전트에 붙이는 세 번째 길 — 확장(Playwriter)·CLI attach(Playwright)와 달리 Chrome이 직접 승인 팝업을 띄우고 프로필 전체를 넘긴다
- ↔️ 비교/대안 (0.4): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — 브라우저를 내 크롬에 빌려줄지(autoConnect), 에이전트 전용 컨테이너 Chromium을 들려줄지(Nod)의 갈림

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.6): [Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판](../00-threads-inbox/2026-12-02-agent-browser-cli.md) — 내 로그인 크롬에 붙는 두 방식(CDP 자동 연결) — 보안 경계가 정반대

<!-- GRAPH_LINKS_END -->
