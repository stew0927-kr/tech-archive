# 상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건

<!-- relations
relations:
  - type: depends_on
    target: ../05-infra-and-device/2026-11-28-mac-mini.md
    weight: 0.8
    note: 상시 가동할 하드웨어 선택 — 맥미니 vs 오라클 서버
  - type: synergy
    target: 2026-12-03-aside-browser-agent-adoption.md
    weight: 0.8
    note: Aside 루틴도 '켜진 PC'가 전제 — 같은 상시 가동 조건을 공유
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 세션은 프로세스에 묶인다 — 마지막 성공 시각을 감시하지 않으면 조용히 멈춘다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md
    weight: 0.7
    note: 밖에서 폰·디스코드로 조종하는 기존 정리와 실행 위치 관점
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#ClaudeCode` `#RemoteControl` `#클라우드세션` `#상시PC` `#보안`

**한 줄** "폰으로 일 시키기"는 **클라우드 세션**(PC 불필요, 연결 끊겨도 계속)·**Remote Control**(내 PC에서 도는 세션을 폰에서 조종, **PC·프로세스가 살아 있어야 함**)·**예약 작업**·**채널(Telegram 등)** 네 가지가 섞인 말이고, 원문의 **"인증 유효기간 28일"은 공식 문서에서 확인되지 않았다** — 상시 PC는 절전 해제·자동 복구·원격 2단계 인증·마지막 성공 감시까지 갖춰야 운영이 된다 · **읽을 때** 폰에서 에이전트를 돌리고 싶을 때, 어떤 작업을 클라우드에 두고 어떤 작업을 내 PC에 둘지 나눌 때

## 원본 질문 & 캡처

- **@chatgwajang**, 2026-12-01경 · https://www.threads.com/@chatgwajang/post/DgZlEDpkkAy
- **글 요지(원문 인용)**

> "… **24시간 돌아가는 컴터 3대**에 클로드 계정 따로, **클로드 리모트** 켜고 모바일에서 브라우저 3개 각각 로그인… PC는 **클로드 로그인 인증 유효기간 28일**… 각 컴에 **aside** 하나 켜두고 **크롬 원격**브라우저… 회사 밖에서는 전부 모바일로 작업하고, 컴터 앞에 앉는 경우가 거의 없어진지 2달쯤"

- **맥락** — "회사에서 PC 앞에 앉아 작업할 때는 herdr 쓰긴 함" — 여러 도구를 이미 굴려본 사용자의 운영 후기. **판매·제휴 표기는 확인되지 않음.**

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 14번(원자료 `downloads/threads_auto_2.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 네 가지를 먼저 구분한다

| 방식 | Claude가 도는 곳 | PC 필요? | 공식 문서 근거 |
|---|---|---|---|
| **클라우드 세션**(claude.ai/code, 앱 Code 탭) | Anthropic 클라우드 | **불필요** — "continues after you disconnect" | code.claude.com/docs/en/platforms |
| **Remote Control** | **내 컴퓨터**(CLI/Desktop/VS Code) | **필요** — "Drive a running session from claude.ai/code or the mobile app", `claude remote-control` 또는 `/remote-control` | 같은 문서 |
| **예약 작업(Scheduled tasks)** | CLI·Desktop·클라우드 선택 | 선택에 따름 | 같은 문서 |
| **Channels**(텔레그램·디스코드 등) | 내 컴퓨터(CLI) | 필요 | 같은 문서 |

### 검증 결과

| 주장 | 확인한 원본 | 판정 |
|---|---|---|
| 클로드 리모트로 폰에서 조종 | 공식 플랫폼 문서의 **Remote Control** 항목(실행 위치·설정 명령) | **사실** |
| PC 꺼도 계속 | **클라우드 세션**만 해당. Remote Control은 PC·프로세스가 살아 있어야 함 | **조건부 사실** |
| "인증 유효기간 28일" | 공식 문서에서 해당 값 확인 못함. 2차 문서에는 "서버 모드는 네트워크 끊김 ~10분이어도 세션 종료", "터미널 닫으면 오프라인" 같은 **다른 제약들**만 있음 | **미확인(작성자 경험)** — 이 숫자로 만료를 설계하지 말 것 |
| 여러 PC·계정 분리 운영 | Remote Control은 세션당 1개, 서버 모드로 다중 세션 | **타당**(단, 계정·프로필 분리는 사용자 설계) |

### 한계·리스크

1. **PC가 상시 켜져 있어야** Remote Control·Aside 루틴이 산다 → 절전 해제, 재부팅 후 자동 복구, 원격 접속 수단(크롬 원격 데스크톱 등)이 필수.
2. **세션은 프로세스에 묶인다** — 터미널을 닫거나 장시간 네트워크가 끊기면 세션이 죽는다 → [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)와 직결.
3. **계정·프로필 혼용 금지** — 개인/회사 로그인을 같은 브라우저 프로필에 두면 자동화가 엉뚱한 계정으로 작업한다.
4. **보안** — 상시 켜진 PC + 원격 접속 + 저장된 사이트 세션 = **집/사무실의 열린 문**. 디스크 암호화·화면 잠금·원격 접속 2단계 인증이 전제.

## 에이전트 적용 방안

**"무엇을 어디서 돌릴지"를 먼저 나눈다.**

| 업무 성격 | 두는 곳 | 이유 |
|---|---|---|
| 저장소·PR·문서 생성(오래 걸림) | **클라우드 세션** | PC가 꺼져도 계속 |
| 로그인된 사이트 조작(크롤링·CS·정산) | **상시 PC**(Remote Control/Aside) | 세션·브라우저 상태가 PC에 있음 |
| 정기 리포트·백업 | **예약 작업** | 사람이 트리거하지 않아도 됨 |
| 알림·승인 | **Telegram/Slack 채널** | 이동 중 판단 |

**운영 체크리스트(상시 PC 1대 기준)** — ① 절전/최대 절전 해제 ② 자동 로그인 + 화면 잠금 ③ 재부팅 후 에이전트 자동 시작(systemd/user service) ④ 원격 접속 수단 + 2단계 인증 ⑤ **마지막 성공 시각 감시** ⑥ 디스크 암호화.

- **난이도 중** — 첫 주에는 PC 1대·업무 1개·"죽으면 알림"까지만.
- **비용** — 전력 + 하드웨어. 클라우드 세션이면 구독 한도 안에서.
- **하지 말 것** — 3대 동시 도입, 계정 1개로 여러 PC 로그인(동시 세션 충돌), 만료일을 추정값으로 스케줄링.

## 참고 링크

- 원문 — https://www.threads.com/@chatgwajang/post/DgZlEDpkkAy
- Claude Code 플랫폼·원격 작업 공식 문서 — https://code.claude.com/docs/en/platforms
- Remote Control 실무 정리(2차) — https://rashidlab.github.io/lab-handbook/claude-code/remote-control.html · https://www.appmorphy.com/blog/claude-code-on-your-phone
- 크롬 원격 데스크톱 — https://support.google.com/chrome/answer/1649523
- 이 아카이브의 연결 문서 — [맥미니](../05-infra-and-device/2026-11-28-mac-mini.md) · [Aside 브라우저 에이전트](2026-12-03-aside-browser-agent-adoption.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [맥미니는 무엇이고, 지금 필요한가](../05-infra-and-device/2026-11-28-mac-mini.md) — 상시 가동할 하드웨어 선택 — 맥미니 vs 오라클 서버
- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 세션은 프로세스에 묶인다 — 마지막 성공 시각을 감시하지 않으면 조용히 멈춘다
- 🤝 함께 쓰기 (0.8): [Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유](2026-12-03-aside-browser-agent-adoption.md) — Aside 루틴도 '켜진 PC'가 전제 — 같은 상시 가동 조건을 공유
- 🤝 함께 쓰기 (0.7): [Aside(어사이드) + 디스코드 vs Claude 리모트 컨트롤](../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md) — 밖에서 폰·디스코드로 조종하는 기존 정리와 실행 위치 관점

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유](2026-12-03-aside-browser-agent-adoption.md) — 루틴·원격 실행은 'Aside가 켜진 PC'가 살아 있어야 한다 — 상시 PC가 전제
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — '폰으로 다 된다'의 전제 — 실행 위치 구분
- 🤝 이 문서와 함께 쓰기 (0.7): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — '폰에서 실행'의 두 갈래 — 저 문서는 세션 유지, 이 문서는 실행을 서버에 위임하고 대화는 닫는다
- ↔️ 비교/대안으로 참조함 (0.5): [기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정](2026-12-04-webapp-mcp-server-stateless.md) — '폰에서 관제실 조회'의 두 경로 — 상시 PC·유료 vs 공개 HTTPS·무료 커넥터 1개

<!-- GRAPH_LINKS_END -->
