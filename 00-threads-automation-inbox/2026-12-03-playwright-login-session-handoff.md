# Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기

<!-- relations
relations:
  - type: depends_on
    target: ../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md
    weight: 0.8
    note: '내 크롬 vs 격리 headless' 어디에 붙일지 정한 뒤의 실패 지점 — 세션 이전·만료
  - type: synergy
    target: 2026-12-03-aside-browser-agent-adoption.md
    weight: 0.7
    note: 브라우저 계층 자동화의 다른 접근 — 세션을 물려받는 원리는 같다
  - type: guards
    target: ../06-tools-and-ui/2026-11-13-toss-automation-policy.md
    weight: 0.8
    note: 로그인 뒤 자동 조회·조작은 플랫폼 약관 경계 — 읽기와 쓰기를 분리해 판단
  - type: synergy
    target: 2026-12-03-hycli-deterministic-cli-mcp.md
    weight: 0.7
    note: 세션을 로컬 vault로 넘기는 방식(HyCLI)과 세션 파일 방식의 비교 지점
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#Playwright` `#로그인` `#storageState` `#세션` `#브라우저자동화`

**한 줄** Playwright의 로그인 실패는 **세션 부재**와 **플랫폼 정책**이 섞인 문제라서 우회로 풀 수 없다 — `storageState`(쿠키·localStorage·IndexedDB·passkey)로 **사람이 만든 세션을 저장해 물려주고**, 로그인 화면이 보이면 **즉시 중단·알림**하며, 구글 계열은 Playwright 대신 OAuth/API를 쓴다 · **읽을 때** "계속 아이디 보호조치에 걸린다"에서 막혔을 때, 스케줄 자동화가 어느 날 로그인 화면에서 멈췄을 때

## 원본 질문 & 캡처

- **출처 A** — `@threads._.91`, 2026-10-26 · https://www.threads.com/@threads._.91/post/De8QdQ8mh23

> "Playwright 로 블로그 자동화 테스트를 해보려고 했더니 **계속 아이디 보호조치에 걸린다.** 어디에서 차단이 되는지를 모르겠는데 혹시 방법 아시는 분,,?"

- **답글에서 나온 진단·해법(읽은 범위)**
  1. 자동화 실행 시 **이미 로그인된 상태**로 시작하게 만들 것(새 브라우저로 열면 봇으로 본다)
  2. **계정 보호조치를 먼저 해제**(사람 인증)하고 자동화를 잠시 멈출 것
  3. 로그인 자체를 자동화하지 말 것 — 로그인은 사람이, 이후 작업만 코드가
- **출처 B** — `@hey.kay.ai`, 2026-10-23 · https://www.threads.com/@hey.kay.ai/post/De1d80oGaB4 (비개발자 15년차 스타트업 실무자, M2 16GB)

> "플레이라이트 … 내가 원래 쓰던 브라우저 위에서 논다. **내 키보드 입력과 마우스 입력을 뺏아갔다.** **구글 소셜로그인을 할 때 봇으로 인식되어 로그인 무한 도돌이표.** (일반 계정 로그인으로 ID, PW 텍스트 입력 후 로그인 버튼 누르는 방식으로 처리하면 작동했지만, 그간 소셜 로그인 잔뜩 해놨는데 언제 다 바꿔 그걸…)"

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 11번(원자료 `downloads/threads_auto_2.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 증상의 정체는 두 가지가 섞여 있다

1. **세션 부재** — Playwright는 기본적으로 **격리된 새 브라우저 컨텍스트**에서 시작한다. 쿠키가 없으니 로그인 화면이 뜨고, 로그인을 코드로 흉내 내면 봇 판정·보호조치를 부른다.
2. **플랫폼 정책** — 구글은 **자동화 소프트웨어로 제어되는 브라우저**와 **임베디드 웹뷰**의 로그인을 정책적으로 막는다("This browser or app may not be secure"). 공식 권고는 **로그인 페이지를 스크립트로 자동화하지 말고 OAuth/서비스 계정을 쓰라**는 것이다.

### 검증 결과

| 주장 | 확인한 원본 | 판정 |
|---|---|---|
| 로그인 상태를 저장·재사용할 수 있다 | Playwright 공식 `Authentication`: `storageState`로 **cookies·localStorage·(옵션)IndexedDB·WebAuthn(passkey, v1.62+)** 저장, 테스트는 `storageState`로 **이미 로그인된 채 시작** | **사실** |
| "로그인이 브라우저에 묶인 사이트는 재사용 불가" | 같은 문서: "Your authentication is **browser-specific**"이면 이 방식이 안 통함 / 만료된 state는 삭제 | **사실(공식 경고)** |
| sessionStorage는? | 문서: **Playwright는 sessionStorage 영속화 API를 제공하지 않음**(직접 스니펫 필요) | **사실** |
| 구글이 자동화 로그인을 막는다 | 다수 사례 + 정책 해설: 자동화 프레임워크·임베디드 브라우저·비표준 확장 차단. 우회는 일시적이며 정책 변경 시 재발 | **사실(2차 자료 기반)** — 구글 공식 도움말 원문은 직접 열지 못함 |
| 네이버 "아이디 보호조치"는 자동화로 못 푼다 | 네이버 고객센터: 보호조치 해제는 **본인 명의 휴대폰 인증** 등 사람 절차 필요 | **사실** |

### 한계·리스크

- `storageState` 파일은 **계정을 사칭할 수 있는 비밀**(쿠키·헤더)이다. 저장소에 커밋 금지(`playwright/.auth` → `.gitignore`).
- **재시도 폭주 금지** — 로그인 실패를 반복하면 계정 잠금·보호조치로 번진다. 실패 2회 → 정지.
- 블로그·카페 **게시 자동화는 플랫폼 약관**과 정면으로 부딪힐 수 있다. 읽기(모니터링)와 쓰기(발행)를 분리해 판단한다.

## 에이전트 적용 방안

**설계 원칙: "로그인은 사람이 1회, 자동화는 그 세션을 물려받는다."**

| 단계 | 구현 | 비고 |
|---|---|---|
| 1 | 사람이 **실사용 크롬 프로필**로 1회 로그인(2단계 인증 포함) | 사람이 인증 |
| 2 | `launchPersistentContext`(프로필 디렉터리 재사용) 또는 로그인 후 `context.storageState({path})` 저장 | 어느 쪽이든 **세션 파일 = 비밀** |
| 3 | 스케줄 실행은 저장된 state로 시작, **로그인 화면이 보이면 즉시 중단·알림** | "로그인 시도"를 코드에 넣지 않는다 |
| 4 | 구글 계열은 **OAuth/API**로 대체 | Playwright로 accounts.google.com 조작 금지 |
| 5 | 만료 감지 → 사람에게 "재로그인 필요" 카드 | 자동 재로그인 금지 |

- **난이도 중** — 첫 주에는 읽기 전용 모니터링 1개를 세션 재사용으로 안정화한다.
- **세션 수명 관리** — 만료일을 추정하지 말고, "로그인 화면 감지 = 만료"로 판정한다. 사이트별로 실제 수명이 다르다.
- **하지 말 것** — 소셜 로그인 화면 자동 입력, 보호조치 뚫기, 같은 계정으로 병렬 다중 로그인.

## 참고 링크

- Playwright, Authentication — https://playwright.dev/docs/auth
- BrowserContext.storageState — https://playwright.dev/docs/api/class-browsercontext
- 원문 A — https://www.threads.com/@threads._.91/post/De8QdQ8mh23
- 원문 B — https://www.threads.com/@hey.kay.ai/post/De1d80oGaB4
- 구글 로그인 차단 사례·정책 해설 — https://stackoverflow.com/questions/60117232/selenium-google-login-block · https://www.alphonsolabs.com/browser-or-app-may-not-secure-google-fix/
- 네이버 보호조치 사유·해제 — https://help.naver.com/service/5640/contents/1117
- 이 아카이브의 연결 문서 — [Playwright vs Playwriter](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) · [자동화 정책](../06-tools-and-ui/2026-11-13-toss-automation-policy.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — '내 크롬 vs 격리 headless' 어디에 붙일지 정한 뒤의 실패 지점 — 세션 이전·만료
- 🛡️ 안전장치 (0.8): [토스 "0원 뽑기" 자동화는 왜 안 되나 — 구조적 불가 + 정책 리스크](../06-tools-and-ui/2026-11-13-toss-automation-policy.md) — 로그인 뒤 자동 조회·조작은 플랫폼 약관 경계 — 읽기와 쓰기를 분리해 판단
- 🤝 함께 쓰기 (0.7): [Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유](2026-12-03-aside-browser-agent-adoption.md) — 브라우저 계층 자동화의 다른 접근 — 세션을 물려받는 원리는 같다
- 🤝 함께 쓰기 (0.7): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](2026-12-03-hycli-deterministic-cli-mcp.md) — 세션을 로컬 vault로 넘기는 방식(HyCLI)과 세션 파일 방식의 비교 지점

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](2026-12-03-hycli-deterministic-cli-mcp.md) — 로그인 세션을 에이전트에 넘기는 두 가지 방식(세션 파일 vs 로컬 vault)
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 브라우저 자동화가 실제로 멈추는 지점(로그인·세션)
- 🤝 이 문서와 함께 쓰기 (0.6): [시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)](2026-12-04-visual-regression-playwright.md) — 로그인 뒤 화면을 찍으려면 세션을 물려받는 절차가 먼저 — 기준 스크린샷의 전제

<!-- GRAPH_LINKS_END -->
