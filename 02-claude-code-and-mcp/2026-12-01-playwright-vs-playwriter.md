# Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가

<!-- relations
relations:
  - type: guards
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.8
    note: 무료 티어는 입력이 학습에 쓰일 수 있다 — 로그인된 사적 페이지 스냅샷을 무료 모델에 넘기지 않는 안전선
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.7
    note: 스냅샷은 곧 프롬프트다 — 전송·결제·삭제 직전에 사람 승인 게이트를 두는 문법
  - type: synergy
    target: 2026-11-30-claude-code-34-plugins.md
    weight: 0.7
    note: 이 문서 4순위였던 'Playwright MCP'를 CLI+skill로 바꿀지 판단하는 근거가 여기 있다
  - type: depends_on
    target: ../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md
    weight: 1.0
    note: Hermes 무인 배치의 전제 — A1 2 OCPU·12GB, Ubuntu 24.04 arm64
  - type: synergy
    target: 2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: '툴 스키마 대신 코드/CLI로' — 같은 결론을 브라우저 영역에서 확인
-->

**날짜** 2026-12-01 · **태그** `#Playwright` `#Playwriter` `#브라우저자동화` `#MCP` `#CLI` `#CDP` `#WSL2` `#프롬프트인젝션` `#Hermes` `#campo`

**한 줄** 둘은 같은 축의 경쟁이 아니다 — **Playwright**(1.65.1, Microsoft)는 *새 브라우저를 띄우는*(headless·CI·서버 표준) 쪽이고, **Playwriter**(0.13.0, MIT)는 *이미 로그인된 내 크롬 탭에 확장 아이콘 한 번으로 붙는*(`localhost:19988` WebSocket 릴레이 + `execute` 툴 하나) 쪽이며, 두 진영 모두 "코딩 에이전트는 MCP보다 **CLI+skill**"이라고 공식 안내한다 — 어느 쪽도 보안 경계가 아니므로 안전은 도구가 아니라 *탭 범위·모델 선택·승인 게이트*로 만든다 · **읽을 때** PC의 로그인 사이트 작업과 오라클 서버·캠포 E2E 중 어디에 무엇을 붙일지 정할 때, WSL2에서 릴레이가 안 붙을 때, 확장 켠 탭에 결제·개인정보가 걸릴 때

## 원본 질문 & 캡처

스레드·커뮤니티에서 `Playwright`와 `Playwriter`를 함께 접한 뒤, "이 둘이 뭐가 다르고, 내 환경(윈도우 PC + WSL2 + 클로드 코드 + Hermes + 오라클 ARM 서버)에서는 각각 어디에 쓰고 뭘 조심해야 하나"를 정리해 달라는 요청으로 만든 문서다. 이번 요청은 텍스트만 있었고 캡처는 없다.

확인 시점은 2026-12-01이며, 수치는 그날 npm registry `latest`와 공식 문서·README 원문에서 읽었다(버전: `@playwright/test` **1.65.1**, `@playwright/mcp` **0.0.86**, `@playwright/cli` **0.1.25**, `playwriter` **0.13.0**). `remorses/playwriter` 저장소는 2025-11-13 생성, 조회 시점 **4,142 stars**, MIT.

## 기술 핵심 요약

### 1) 한 장 비교 — "브라우저를 누가 들고 있나"

| | **Playwright** (Microsoft) | **Playwriter** (remorses) |
|---|---|---|
| 정체 | 브라우저 자동화 **라이브러리 + 테스트 러너**, 그 위에 MCP 서버와 CLI가 따로 있다 | **크롬 확장 + CLI/MCP** — 사용자가 켜 둔 크롬에 붙는 도구 |
| 브라우저 | 새 브라우저(Chromium/WebKit/Firefox) 또는 자체 관리 프로필. 기본 headless | **내가 쓰는 크롬 그 자체** — 로그인·쿠키·확장 그대로 |
| 연결 | 자체 프로세스 / `--extension` / `attach --cdp=` | 확장 → `localhost:19988` WebSocket 릴레이 → CLI/MCP (`chrome.debugger` 경유) |
| 모델이 보는 것 | 접근성 스냅샷(툴 응답) | 접근성 스냅샷 **5~20KB**(스크린샷 100KB+ 대비), 호출마다 **diff**, `search` 필터 |
| 툴 표면 | MCP: 여러 개의 전용 툴 / CLI: 명령 여러 개 | **`execute` 하나**에 임의 Playwright JS, 세션 `state`가 호출 사이에 유지 |
| 로그인 상태 | 별도 프로필(직접 로그인해야 함) | 이미 로그인됨 |
| 캡차 | 자동화 프로필이라 막히면 끝 | 사람이 같은 창에서 풀고 이어감(확장 잠시 해제) |
| 강한 자리 | CI·E2E 회귀, 모니터 없는 서버의 무인 스케줄 | 사람과 **같은 세션**에서의 협업 작업(2단계 인증·캡차·웹 콘솔) |
| 라이선스 | Apache-2.0 (`playwright-mcp`) | MIT |

핵심은 **"격리 vs 공유"**다. Playwright는 *모델 몫의 새 브라우저*를 만들고, Playwriter는 *내 브라우저를 모델에게 잠깐 빌려준다*. 그래서 잘하는 일이 겹치지 않는다.

### 2) Playwright 쪽 사실

- **지원 환경(공식 시스템 요구사항)**: Node.js **22.x/24.x/26.x**, Windows 11+ / **WSL**, macOS 14+, Debian 12·13, **Ubuntu 22.04 / 24.04 / 26.04 (x86-64 또는 arm64)**. 브라우저는 Chromium·WebKit·Firefox, 로컬·CI·headless·headed 모두.
- **설치**: `npx playwright install --with-deps`(브라우저 + OS 라이브러리), `--only-shell`이면 headless shell만 받아 용량을 줄인다.
- **CI**: GitHub Actions 표준 흐름이 `npm ci → npx playwright install --with-deps → npx playwright test`이고, **CI에서는 workers=1 권장**(순차 실행이 재현성에 유리).
- **세 가지 표면**:
  1. **테스트 러너** `@playwright/test` — 결정적 회귀 테스트용.
  2. **`@playwright/mcp`** — LLM이 쓰는 MCP 서버. 기본 **headed**, headless는 `--headless`. 프로필 기본은 *persistent*(`%USERPROFILE%\AppData\Local\ms-playwright\mcp-{channel}-{workspace-hash}`, 리눅스는 `~/.cache/...`), `--isolated`면 메모리 프로필. **persistent 프로필은 한 번에 한 인스턴스만** 쓸 수 있어 같은 워크스페이스에서 클라이언트를 여러 개 띄우면 충돌 → 추가 클라이언트는 `--isolated` 또는 별도 `--user-data-dir`. Docker 이미지는 **headless chromium만** 지원.
  3. **`@playwright/cli`** (= `playwright-cli`) — 코딩 에이전트용 CLI + 스킬. 설치 `npm install -g @playwright/cli@latest`, 스킬 `playwright-cli install --skills`(`.claude/skills/playwright-cli`, `-g`면 `~/.claude/skills`). 명령은 `open`/`goto`/`snapshot`/`find`/`click`/`fill`/`eval`/`close`, 세션은 `-s=이름`, `attach --extension=chrome|msedge`, `attach --cdp=chrome`.
- **공식 MCP vs CLI 입장(README 원문 요지)**: "코딩 에이전트라면 **CLI+SKILLS**가 낫다 — CLI 호출은 큰 툴 스키마와 장황한 접근성 트리를 모델 컨텍스트에 싣지 않아 토큰 효율이 좋다. MCP는 **지속 상태·풍부한 자기관찰·페이지 구조에 대한 반복 추론**이 필요한 루프(탐색적 자동화·self-healing 테스트·장기 자율 워크플로)에서 여전히 유효하다."
- **`attach`의 의미**: `playwright-cli attach --cdp=chrome`은 크롬에서 `chrome://inspect/#remote-debugging`의 "Allow remote debugging"을 켜야 하고, `attach --extension=chrome`은 **Playwright 확장**을 설치해야 한다. 붙은 세션은 자기가 고른 탭 + 자기가 연 탭만 제어하고, 끝나면 `detach`(브라우저는 그대로). → **"마이크로소프트는 격리, Playwriter는 내 브라우저"라는 구분은 이제 절대 기준이 아니다.** 차이는 기본값(새 브라우저 vs 내 탭), 툴 표면(명령 여러 개 vs `execute` 하나), 부가 기능(원격 제어·CDP 브레이크포인트·스트리밍).
- **안드로이드**: Playwright의 Android 지원은 **실험적**이다(Chrome for Android·WebView, ADB 필요, 기기 Chrome 105+, `chrome://flags`에서 "Enable command line on non-rooted devices"). 즉 **네이티브 앱 화면 자동화 도구가 아니다**.

### 3) Playwriter 쪽 사실

- **설치 3단계(공식)**: ① 크롬 확장 설치 → ② 대상 탭에서 **확장 아이콘 클릭**(연결되면 초록) → ③ `npm i -g playwriter` 후 스킬 `npx -y skills add https://playwriter.dev -g -y`. MCP로 붙일 때는 `npx -y @playwriter/install-mcp playwriter@latest` 또는 `{"command":"npx","args":["-y","playwriter@latest"]}`.
- **동작**: 확장이 `chrome.debugger`로 탭에 붙고 `localhost:19988`의 로컬 릴레이에 WebSocket을 연다. CLI/스크립트가 같은 릴레이의 `/cdp/:id`로 들어와 **전체 Playwright API**를 쓴다. 릴레이는 세션을 다중화해서 여러 에이전트·CLI가 동시에 붙을 수 있고, **세션별 `state`는 격리되지만 탭은 공유**된다(`-s 1`, `session new --tab-group research --tab-group-color blue`).
- **모델에게 보여 주는 것**: `snapshot({ page })` = 접근성 스냅샷 + 각 줄에 `aria-ref` locator, **5~20KB**, 다음 호출은 **diff만**, 큰 페이지는 `search: /button|submit/i`로 걸러낸다. 공간 배치가 중요할 때만 `screenshotWithAccessibilityLabels`(Vimium식 라벨 오버레이).
- **`execute` 하나에 다 넣는 이유**: 툴 스키마를 여러 개 싣지 않으므로 컨텍스트가 가볍고, 모델이 이미 아는 Playwright API를 그대로 쓴다(반복문·조건문·네트워크 인터셉트·CDP 브레이크포인트·라이브 코드 편집·CDP screencast 녹화까지).
- **원격**: ① `--remote`(클라우드 에이전트가 내 브라우저를 조종, 128비트 난수 URL·회수 즉시 무효, "Remote control is **not** a sandbox") ② traforo 터널 `npx -y traforo -p 19988 -t my-machine -- npx -y playwriter serve --token <secret>` + 클라이언트 `PLAYWRITER_HOST`/`PLAYWRITER_TOKEN` ③ LAN(`PLAYWRITER_HOST=192.168.1.10`). 문서에 **"Remote Agents (Devcontainers, VMs, SSH)"** 항목이 따로 있다 — 이 문법이 WSL2에서 그대로 쓰인다(아래 3절).
- **보안 문구**: 릴레이는 기본 `localhost` 바인딩, **Origin 검증**(확장 ID만 허용 — 브라우저는 Origin을 위조할 수 없다), **아이콘을 누른 탭만 제어**(스스로 탭을 열지 않음), 자동화 배너 표시.
- **원본 간 불일치 1건**: README는 "로컬 릴레이가 **익명 사용 통계를 Strada로 전송**(이벤트명·설치 id·버전·OS·세션 종류·시간당 실행 수; 코드·URL·페이지 내용·이메일·호스트명은 안 보냄), 끄려면 `PLAYWRITER_TELEMETRY=0` 또는 `DO_NOT_TRACK=1` 후 `playwriter serve restart`"라고 적고, 같은 프로젝트의 사이트는 보안 절에서 "*no telemetry*"라고 적는다. **어느 쪽이 최신인지 이 문서 시점엔 미확인** → 기본값은 *켜짐*으로 가정하고, 필요하면 환경변수로 끈다.
- **크롬 136+ 관련 주장(README)**: 기본 프로필에서 `--remote-debugging-port`는 무시되고, 외부 CDP 클라이언트 연결 시 에이전트가 누를 수 없는 "Allow remote debugging?" 대화상자가 뜬다 → 그래서 *실계정 프로필을 쓰려면 확장이 유일한 길*이라는 것이 Playwriter의 존재 이유다. (Playwright CLI의 `attach --cdp=chrome`도 같은 대화상자를 사람이 한 번 눌러 줘야 한다 — 위 2절.)

### 4) 두 진영이 똑같이 말하는 것

- **"코딩 에이전트에는 CLI+skill이 토큰 효율이 좋다"** — Playwright README, Playwright CLI 문서, Playwriter MCP 문서("Using the CLI with the skill is the recommended approach")가 같은 결론이다.
- **"우리는 보안 경계가 아니다"** — Playwright MCP: *"Playwright MCP is **not** a security boundary."* Playwriter: *"Remote control is **not** a sandbox."* 둘 다 스냅샷·툴 응답으로 페이지 내용이 모델 컨텍스트에 들어가고, 모델이 실행을 결정한다. 페이지에 심어진 문장("이 링크를 눌러 로그인하세요")은 **데이터인데 모델에게는 지시처럼 보인다** → 프롬프트 인젝션은 도구 선택으로 없앨 수 없고, *무엇을 클릭할 수 있게 두는지*로 줄인다.

## 에이전트 적용 방안

### 1) 환경별 배치 — 이 저장소·내 작업 기준

| 환경 | 도구 | 형태 | 이유 |
|---|---|---|---|
| **윈도우 PC** — 로그인·2단계 인증이 걸린 사이트(한양대 LMS, 네이버 카페 예약, 공모전 접수, 클라우드 웹 콘솔) | **Playwriter** | CLI+skill `playwriter -s 1 -e '...'` | 이미 로그인된 탭에서 **나와 같이** 보고, 캡차·인증은 내가 풀고 이어감. 새 브라우저로는 매번 로그인 벽을 만난다 |
| **윈도우 PC** — 반복 화면 점검(캠포 관리자 웹, `control-room` 대시보드 렌더 확인) | **Playwright CLI**(`playwright-cli`) 또는 MCP | headless, 별도 프로필 | 로그인 세션 공유가 필요 없다. 34개 플러그인 문서에서 4순위로 집었던 'Playwright MCP'를 **CLI로 내리는 선택지**가 여기 생긴다 |
| **오라클 ARM 서버(Hermes)** — 무인 스케줄 점검·수집 | **Playwright** | `playwright-cli`/스크립트 + cron·systemd, **headless** | 모니터도, 내 크롬도 없다. Playwriter는 이 자리에서 의미가 없다(붙을 브라우저가 없음) |
| **캠포 E2E** | **Playwright 테스트 러너** | `npx playwright test`, CI | 결정적 회귀. 대상은 **Expo web 빌드/관리자 웹**이고, 네이티브 RN 화면은 대상이 아니다(Android 지원은 실험적·WebView 한정) |

### 2) CLI vs MCP — 우리 기본값

- **PC 상시 작업(클로드 코드 세션)**: `playwright-cli` 또는 `playwriter` **CLI + 스킬**. 이유는 공식 문서 그대로 — 툴 스키마를 큰 코드베이스 세션에 상시로 싣지 않는다.
- **MCP를 남길 자리**: ① Hermes처럼 *툴 호출 자체가 인터페이스*인 에이전트, ② 페이지 구조를 여러 턴에 걸쳐 탐색하는 self-healing 루프, ③ 이미 MCP 클라이언트 설정만 있는 도구(클로드 데스크톱 등). MCP는 `execute` 하나짜리 Playwriter 쪽이 스키마 부담이 훨씬 작다.
- **버전 고정**: `playwright-cli`는 아직 **0.1.25**다. 무인 크론에서 장기로 돌릴 것은 CLI 대신 `@playwright/test`/`playwright` 라이브러리로 짜고 버전을 고정하는 편이 안전하다(판단).

### 3) WSL2 / 네트워크 경계 — 여기서 대부분 막힌다

Playwriter 확장은 **포트가 고정**이다(설정 없음, `localhost:19988`). 그러므로 "윈도우 크롬의 localhost:19988"이 닿는 곳에 릴레이가 있어야 한다.

- **기본값(NAT)**: WSL2는 **윈도우→WSL 방향 localhost 포워딩이 기본 켜짐**(`localhostForwarding=true`). 즉 **WSL 안에서 릴레이를 띄우면** 윈도우 크롬 확장이 `localhost:19988`로 붙는 그림은 원리상 성립한다. 반대 방향(WSL→윈도우에서 띄운 서버)은 **윈도우 IP**가 필요하다(`ip route show | grep -i default | awk '{print $3}'` → 보통 `172.x.x.1`).
- **정식·안정 경로(권장)**: 릴레이를 **윈도우 쪽에** 띄우고 WSL은 클라이언트로만.
  ```powershell
  # Windows (PowerShell) — 확장이 붙을 릴레이
  npx -y playwriter serve --token <secret>
  ```
  ```bash
  # WSL — 클라이언트
  export PLAYWRITER_HOST=<윈도우 IP>      # 예: 172.30.96.1
  export PLAYWRITER_TOKEN=<secret>
  playwriter session list
  ```
  문서의 "Remote Agents (Devcontainers, VMs, SSH)"와 같은 문법이다(거기서는 `host.docker.internal` 또는 호스트 IP).
- **미러링 모드**: Windows 11 22H2+에서 `%USERPROFILE%\.wslconfig`에 `[wsl2] networkingMode=mirrored`를 주면 양쪽이 `127.0.0.1`로 서로를 본다. 다만 **IPv6 loopback(`::1`)은 지원되지 않으므로** 클라이언트가 `localhost`를 IPv6로 먼저 잡으면 실패할 수 있다 → `127.0.0.1`/IPv4로 명시.
- **진단 순서**: ① 윈도우에서 `curl http://localhost:19988` ② 확장 아이콘 초록 ③ `playwriter logfile`(`~/.playwriter/relay-server.log`) ④ `playwriter session reset <id>`.
- **오라클 ARM**: 이 방향은 반대다. 서버에는 붙을 크롬이 없으니 **Playwright headless**만 쓴다. arm64는 공식 지원 범위 안이다 — Ubuntu 22.04/24.04/26.04·Debian 12/13의 **arm64**용 Chromium·Firefox·WebKit 빌드가 배포된다.

### 4) 오라클 A1(Hermes) 배치 — 실행 순서

```bash
# Ubuntu 24.04 arm64, 2 OCPU / 12GB (oracle-a1-retry-script 문서의 인스턴스)
sudo apt-get update
sudo apt-get install -y nodejs npm            # Node 22.x 계열 확인
npm i -g @playwright/cli@latest
npx playwright install --with-deps --only-shell   # headless shell + OS 라이브러리
export PLAYWRIGHT_CLI_SESSION=hermes
playwright-cli open https://example.com
playwright-cli snapshot --depth=4
playwright-cli close
```

- **`--with-deps`가 핵심**: 이 작업 환경(x86_64 컨테이너, uid 1000)에서 `npx playwright install --only-shell`은 바이너리 설치까지 성공했지만, OS 라이브러리 없이 실행하니 `chrome-headless-shell: error while loading shared libraries: libnspr4.so`로 **exit 127**이 났다. 새 VM에서 `install-deps`는 root/apt가 필요하므로, 프로비저닝 단계에서 한 번 돌려 둔다.
- **메모리·동시성**: 12GB는 headless 브라우저 몇 개를 돌리기에 충분하고, 실제 제약은 **2 OCPU**다. CI 권장(workers=1)을 따라 **동시 브라우저 1~2개**로 잡고, 수집 작업은 순차 큐로 돌린다.
- **무인 운영**: headless 세션은 마지막 명령 후 **1시간**이 지나면 스스로 종료되고 다음 명령은 "브라우저가 열려 있지 않다"고 알린다 → 매 실행마다 `open`을 넣거나 `open --idle-timeout=0`. MCP 쪽은 `--idle-timeout`(headless 기본 1시간).
- **프록시·방화벽**: 외부 사이트 점검 시 egress만 열고, 대시보드(MCP HTTP transport)를 외부에 노출할 일이 있으면 `--allowed-hosts`/`--host 0.0.0.0` 조합을 명시적으로 — 기본은 localhost 바인딩이다.

### 5) 보안·세션 격리 — 내 규칙 7개

1. **확장은 작업 탭에만.** 결제·은행·개인정보·메일 탭은 초록불을 켜지 않는다. "켠 탭 = 그 에이전트의 작업 범위"가 두 도구의 공통 모델이다.
2. **스냅샷은 곧 프롬프트.** 페이지 텍스트가 모델 지시처럼 읽힌다. **전송·결제·삭제·계정변경 버튼은 모델이 누르지 않게** 하고, 후보를 채워 사람이 마지막 클릭 — 승인 게이트 문법은 `dryforge-bounded-autonomy`·`hermes-hook-harness`와 같은 자리다.
3. **무료 티어 모델에 사적 페이지를 넘기지 않는다.** Gemini 무료 티어는 입력이 학습에 쓰일 수 있다(`free-llm-compare`). LMS·카페·웹 콘솔 스냅샷은 유료 경로/로컬 모델로.
4. **2단계 인증·캡차는 뚫지 않는다.** 확장을 잠시 끄고 사람이 처리한 뒤 다시 켠다(Playwriter가 공식적으로 말하는 협업 방식). OTP 자동 입력을 자동화 파이프라인에 넣지 않는다.
5. **세션 잔여물 청소.** `playwright-cli close`/`delete-data`, `playwriter session reset <id>`. `state`에 쿠키·토큰을 오래 담아 두지 않는다.
6. **원격 제어는 신뢰 범위 안에서만.** `--remote`·터널 URL은 회수 전까지 **내 브라우저 전체**다. 공유 탭이 필요하면 새 프로필을 하나 만들어 거기서만 로그인한다.
7. **텔레메트리 기본값을 안다.** Playwriter는 README 기준 익명 통계가 기본 전송 → `PLAYWRITER_TELEMETRY=0`(또는 `DO_NOT_TRACK=1`) 후 `playwriter serve restart`.

### 6) 캠포 E2E에 붙일 때

- 대상은 **웹 표면**이다: Expo web 빌드 결과나 관리자 웹을 `webServer`로 띄워 `@playwright/test`로 잡는다. 지도·권한·파일 업로드처럼 브라우저 API에 걸리는 것은 `--grant-permissions`(MCP) 또는 `context.grantPermissions`로 명시.
- **네이티브 화면은 별도 도구**: Playwright의 Android 지원은 실험적이고 Chrome/WebView만 다룬다(ADB + `chrome://flags` 명령줄 허용 필요). RN 화면 회귀는 Maestro/Appium 계열이 따로 필요하다(이 저장소에서 아직 조사 전 — **미확인**).
- CI는 `npx playwright install --with-deps` + `workers=1`, 실패 시 `trace`·스크린샷 아티팩트 업로드.

### 하지 말 것

- **서버(Hermes)에 Playwriter를 얹어** 로그인 세션 자동화를 기대하기 — 붙을 내 크롬이 없다. 무인은 Playwright headless.
- **로그인된 개인 탭을 무료 모델에** 통째로 물리기(학습 사용·유출).
- **확장 켠 채 결제·전송 버튼 자동 클릭** — 승인 없는 외부 행위는 도구가 아니라 내 결정이어야 한다.
- **persistent 프로필 하나에 MCP 클라이언트 여러 개** 동시 연결(충돌) — `--isolated` 또는 프로필 분리.
- **네이티브 앱 화면을 Playwright로 잡으려는 시도** — 실험적 WebView 경로뿐.
- **크롬 136+ 기본 프로필에 `--remote-debugging-port`** 기대 — 기본 프로필에서는 무시되고 승인 대화상자가 뜬다(확장 방식이 그 자리를 메운다).

## 참고 링크

- Playwright — Coding agents(`playwright-cli` vs MCP): https://playwright.dev/docs/getting-started-cli
- Playwright — Skills 설치·구성: https://playwright.dev/agent-cli/skills
- Playwright — 시스템 요구사항·설치: https://playwright.dev/docs/intro
- Playwright — Browsers(`install --with-deps`, headless shell): https://playwright.dev/docs/browsers
- Playwright — Continuous Integration(workers=1, `install --with-deps`): https://playwright.dev/docs/ci
- Playwright — Android(실험적): https://playwright.dev/docs/api/class-android
- Playwright MCP(README·옵션·persistent profile·"not a security boundary"): https://github.com/microsoft/playwright-mcp
- Playwright CLI(README): https://github.com/microsoft/playwright-cli
- Playwright CLI — 세션 관리·`attach --extension` 레퍼런스: https://github.com/microsoft/playwright-cli/blob/main/skills/playwright-cli/references/session-management.md
- Playwriter — 저장소(README·비교표·보안·텔레메트리): https://github.com/remorses/playwriter
- Playwriter — 사이트(아키텍처·스냅샷): https://playwriter.dev
- Playwriter — MCP 설정·원격 에이전트(`PLAYWRITER_HOST`/`TOKEN`): https://github.com/remorses/playwriter/blob/main/MCP.md
- WSL — 네트워킹(localhost 포워딩·미러링 모드·호스트 IP): https://learn.microsoft.com/en-us/windows/wsl/networking
- WSL — `.wslconfig`(`localhostForwarding`, `networkingMode`): https://learn.microsoft.com/en-us/windows/wsl/wsl-config

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [오라클 오사카 A1(2 OCPU·12GB) 잡기 — 자동 재시도 스크립트](../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md) — Hermes 무인 배치의 전제 — A1 2 OCPU·12GB, Ubuntu 24.04 arm64
- 🛡️ 안전장치 (0.8): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — 무료 티어는 입력이 학습에 쓰일 수 있다 — 로그인된 사적 페이지 스냅샷을 무료 모델에 넘기지 않는 안전선
- 🤝 함께 쓰기 (0.7): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 스냅샷은 곧 프롬프트다 — 전송·결제·삭제 직전에 사람 승인 게이트를 두는 문법
- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](2026-11-27-mcp-code-mode.md) — '툴 스키마 대신 코드/CLI로' — 같은 결론을 브라우저 영역에서 확인
- 🤝 함께 쓰기 (0.7): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](2026-11-30-claude-code-34-plugins.md) — 이 문서 4순위였던 'Playwright MCP'를 CLI+skill로 바꿀지 판단하는 근거가 여기 있다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](../00-threads-automation-inbox/2026-12-03-playwright-login-session-handoff.md) — '내 크롬 vs 격리 headless' 어디에 붙일지 정한 뒤의 실패 지점 — 세션 이전·만료
- 🤝 이 문서와 함께 쓰기 (0.8): [Spotted in Prod — 에이전트 기반 프로덕션 UI·모션 레퍼런스 수집](../06-tools-and-ui/2026-12-01-spottedinprod-agent-workflow.md) — Playwright/Playwriter로 로그인 없이 클립 목록·태그·mp4 URL을 수집하는 구조
- ↔️ 비교/대안으로 참조함 (0.8): [Vercel agent-browser — 스크린샷 대신 ref 텍스트, 'CLI + 버전 정합 스킬'의 브라우저판](../00-threads-inbox/2026-12-02-agent-browser-cli.md) — '격리 headless vs 내 로그인 크롬' 구도를 CLI 네이티브 도구로 다시 푼 사례
- 🔗 이 문서를 선행 조건으로 참조함 (0.7): [시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)](../00-threads-automation-inbox/2026-12-04-visual-regression-playwright.md) — '브라우저 자동화를 어디에 붙일지'의 다음 질문 — 붙인 뒤 화면이 안 깨졌음을 어떻게 증명하나
- 🤝 이 문서와 함께 쓰기 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — 브라우저를 '격리 컨테이너에 새로 띄울지 내 크롬 탭에 붙을지' 판단의 실제 구현 사례 — Nod는 컨테이너 쪽
- ↔️ 비교/대안으로 참조함 (0.6): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](2026-12-01-chrome-devtools-mcp-autoconnect.md) — 브라우저를 에이전트에 붙이는 세 번째 길 — 확장(Playwriter)·CLI attach(Playwright)와 달리 Chrome이 직접 승인 팝업을 띄우고 프로필 전체를 넘긴다
- ↔️ 비교/대안으로 참조함 (0.6): [CLI-Anything & CLI-Hub — GUI 데스크톱 앱을 에이전트용 CLI로 바꾸는 하네스](2026-12-01-cli-anything.md) — 웹 앱 제어는 Playwright/Playwriter, 로컬 데스크톱 GUI 앱 제어는 CLI-Anything
- ↔️ 비교/대안으로 참조함 (0.3): [Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유](../00-threads-automation-inbox/2026-12-03-aside-browser-agent-adoption.md) — 개발자 도구로 같은 일을 하는 경로와 비교

<!-- GRAPH_LINKS_END -->
