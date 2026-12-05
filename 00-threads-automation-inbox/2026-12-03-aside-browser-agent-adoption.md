# Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-03-always-on-pc-remote-control.md
    weight: 0.8
    note: 루틴·원격 실행은 'Aside가 켜진 PC'가 살아 있어야 한다 — 상시 PC가 전제
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-20-claude-desktop-computer-use.md
    weight: 0.7
    note: 브라우저 계층 vs OS(컴퓨터 유즈) 계층 — Aside는 브라우저만 다룬다
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md
    weight: 0.3
    note: 개발자 도구로 같은 일을 하는 경로와 비교
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md
    weight: 0.7
    note: Aside를 원격·채널로 조종하는 기존 정리
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#Aside` `#브라우저에이전트` `#업무자동화` `#비개발자` `#권한설계`

**한 줄** 크롬을 대체하는 **에이전트용 브라우저**(로그인된 사이트를 사람처럼 조작, Vault autofill, 결제·게시·메시지는 확인 대기)로 사내 업무를 옮긴 사례 — 갈아탄 이유는 성능이 아니라 **비개발자가 30분 교육으로 자기 업무를 자동화**하게 된 진입장벽이고, 대가는 **PC가 켜져 있어야 한다**는 것과 **화면 자동화라 UI 변경에 취약**하다는 것이다 · **읽을 때** 팀·가족에게 자동화를 넘기려 할 때, 브라우저 에이전트 도입의 권한·프로필 설계를 정할 때

## 원본 질문 & 캡처

- **@unit.withai**, 2026-11-11 · https://www.threads.com/@unit.withai/post/DfntYgYkjQW
- 반응(2026-12-03 확인): 조회 **1.9만** · 좋아요 79 · 답글 32 · 리포스트 16

**본문(원문)**

> "회사 자동화, Hermes에서 Aside로 거의 다 갈아탔다. Hermes 에이전트로 돌리던 거랑 기존에 만들어둔 자동화 업무까지 하나씩 다 옮겼다. 옮기고 나서 제일 놀란 건 Codex, Claude 하나도 모르던 직원이 혼자 자동화를 만들기 시작했다는 거다. 갈아탄 이유 5가지 댓글에 정리했다."

**댓글의 5가지(원문 요약)**

1. **하네스·메모리가 이미 짜여 있다** — 따로 세팅 없이 누구나 시작
2. **직원 교육이 편하다** — 기본 세팅만 해두면 AI 처음 쓰는 직원이 **혼자 크론(정기 작업)** 을 만들고 업무를 병렬로 돌림
3. **못 하는 게 없다** — 업무 대부분이 브라우저, 남은 건 **컴퓨터 유즈**로 앱까지
4. **API 없이 되는 게 많다** — 사이트에 로그인만 해두면 사람처럼 처리
5. **폰으로도 다 된다** — 직원이 **출근길 지하철에서 폰으로 CS 처리**

작성자 답글: "어사이드는 **30분 정도 교육**해주니 바로 적용", "**codex나 claude 구독은 필요**합니다". 다른 사용자(@broken_ogu)는 개인 서버 Hermes + 회사 PC Aside를 **텔레그램으로 양방향** 연결.

**한계** — "일부 추가 답글은 확인할 수 없습니다" → 32답글 중 일부 미확인. 작성자는 "AI·자동화 정보 사이트 운영(MAU 20만)"을 표기 → **정보 사이트 운영자이지 제품 판매자가 아님**(제품 언급은 후기 성격).

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 10번(원자료 `downloads/threads_auto_2.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 무엇인가

크롬을 대체하는 **에이전트용 브라우저**(macOS 15.0+ / Windows 10 22H2+·11, x64/ARM64). "연동(API)을 붙이는" 방식이 아니라 **이미 로그인된 화면을 사람처럼 조작**한다. Y Combinator 지원.

### 검증 결과

| 주장 | 확인한 원본 | 판정 |
|---|---|---|
| 브라우저 에이전트가 로그인된 사이트에서 일한다 | aside.com: "works across your logged-in websites… signs in and works across your email, dashboards, and internal tools" | **사실** |
| 비밀번호를 AI가 못 본다 | aside.com: Vault **autofill**, "Credentials are autofilled into websites, not exposed to the agent", **결제·게시·메시지는 확인 대기** | **사실(제품 설명)** |
| 크론(정기 작업) | aside.com 요금: **Max** 플랜에 "Start browser agent runs from your app, **cron jobs**, or internal tools". 2차 가이드: 루틴 = Cron(새 작업) / Heartbeat(기존 대화 깨우기) | **사실** — 단 무료·Pro의 루틴 개수는 **2차 블로그 기준 활성 3개**, 요금 페이지에서 개수 문구는 확인 못함 → **부분 미확인** |
| "폰으로 다 된다" | 2차 가이드: "루틴은 **Aside가 켜진 컴퓨터에서** 도니 PC와 Aside가 켜져 있어야 합니다". aside.com: 원격 실행은 **Max(팀)** 의 cron/내부도구 트리거, 그 외는 PC에서 실행 | **조건부 사실** — 폰은 "PC에서 도는 작업의 창"이다. PC가 꺼지면 끝 |
| "API 없이 된다" | 화면 자동화이므로 **사이트 UI 변경 = 자동화 파손**. API보다 빠르지만 **덜 안정적** | **사실이나 대가가 있음** |
| 요금 | Free / **Pro $20/월** / Max(팀·좌석·공유 프로필·vault·cron 트리거) | **사실**(2026-12-03 확인) |

### 한계·리스크

1. **회사 보안정책** — 외부 서비스에 업무 계정 로그인을 금지하는 조직이 많다. 도입 전 확인이 먼저다(2차 가이드도 같은 경고).
2. **상시 가동 전제** — 루틴·원격은 PC가 켜져 있어야 한다 → [상시 가동 PC](2026-12-03-always-on-pc-remote-control.md)와 세트로 봐야 한다.
3. **컴퓨터 유즈 영역**은 OS 조작 문서와 겹친다 → 여기서는 **브라우저 계층만** 다룬다.
4. **"Hermes에서 갈아탔다"는 1인 경험** — 갈아타기의 실제 비용(기존 자산 이전, 권한 설계)은 글에 없다.

## 에이전트 적용 방안

**핵심 교훈은 도구가 아니라 진입장벽이다** — 성능이 조금 낮아도 **비개발자가 30분 만에 자기 업무를 자동화**하면 조직 전체 산출이 커진다. 반대로 강력한 하네스도 직원이 못 쓰면 0이다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 1 | **프로필 분리**(회사/개인) + 크롬에서 로그인·북마크만 이관 | 개인 계정이 회사 업무에 섞이지 않게 |
| 2 | 권한 모드 **Guard**(허용 폴더만) 기본, Vault 접근은 "잠금 해제 중에만" | Full access 금지 |
| 3 | 모든 요청문 끝에 **"보내기 전에 멈춰 줘"** | 결제·발송·결재·게시는 사람이 마지막 버튼 |
| 4 | 루틴 1개(주간 보고 초안)로 시작, **"지금 실행"** 으로 먼저 시험 | 첫 달은 초안까지만 |
| 5 | 결과 숫자를 **원본 화면과 1건 대조** | 자동 생성 숫자를 그대로 보고서에 쓰지 않기 |

- **난이도** — 도입 하 / 운영 중(권한·프로필·게이트 설계가 실제 난이도).
- **첫 주 실행** — "매주 월 08:00 → 사내 대시보드 3개에서 지난주 대비 수치 + 캡처 + 예외 목록", 사람은 예외만 판단.
- **비용** — Pro $20/월부터. 팀은 Max. Claude/Codex 구독이 별도로 필요하다(작성자 답글).
- **하지 말 것** — 회사 계정으로 Full access, 결제·고객 연락을 AI가 직접 실행, 보안정책 확인 없는 설치.

## 참고 링크

- 원문 — https://www.threads.com/@unit.withai/post/DfntYgYkjQW
- Aside 공식 — https://aside.com/ · 브라우저 에이전트 — https://aside.com/features/browser-agent · 요금 — https://aside.com/pricing
- Y Combinator 프로필 — https://www.ycombinator.com/companies/aside
- 2차 실전 가이드(2026-11-02, 설정·게이트·루틴) — https://do4money.com/article/2026-11-02-vtughm4xqi
- 이 아카이브의 연결 문서 — [상시 PC·원격](2026-12-03-always-on-pc-remote-control.md) · [Aside 원격 조종](../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md) · [computer use](../02-claude-code-and-mcp/2026-11-20-claude-desktop-computer-use.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — 루틴·원격 실행은 'Aside가 켜진 PC'가 살아 있어야 한다 — 상시 PC가 전제
- 🤝 함께 쓰기 (0.7): [Aside(어사이드) + 디스코드 vs Claude 리모트 컨트롤](../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md) — Aside를 원격·채널로 조종하는 기존 정리
- 🤝 함께 쓰기 (0.7): [Claude Desktop Computer use로 PC 앱 자동 조작·예약 실행](../02-claude-code-and-mcp/2026-11-20-claude-desktop-computer-use.md) — 브라우저 계층 vs OS(컴퓨터 유즈) 계층 — Aside는 브라우저만 다룬다
- ↔️ 비교/대안 (0.3): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — 개발자 도구로 같은 일을 하는 경로와 비교

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — Aside 루틴도 '켜진 PC'가 전제 — 같은 상시 가동 조건을 공유
- 🤝 이 문서와 함께 쓰기 (0.7): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](2026-12-03-playwright-login-session-handoff.md) — 브라우저 계층 자동화의 다른 접근 — 세션을 물려받는 원리는 같다
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [AI가 "사용자"가 되어 UX를 재는 방식 — 페르소나 에이전트 시뮬레이션](2026-12-05-ai-ux-simulation-agents.md) — 브라우저를 에이전트가 조작하는 전제(격리 세션·headless)가 같다

<!-- GRAPH_LINKS_END -->
