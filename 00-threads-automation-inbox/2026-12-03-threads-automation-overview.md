# 쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: 16건을 로드맵 Phase 중 어디에 붙이는지 정하는 순서표
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-threads-research-overview.md
    weight: 0.7
    note: 앞선 25문서 리서치 인덱스 — 에이전트 구조 쪽, 여기는 실행·발행 쪽
  - type: synergy
    target: 2026-12-03-threads-api-make-publish.md
    weight: 0.7
    note: 발행 갈래의 정본(쓰레드 공식 API)
  - type: synergy
    target: 2026-12-03-changedetection-selfhost.md
    weight: 0.7
    note: 수집·모니터링 갈래의 정본
  - type: synergy
    target: 2026-12-03-hycli-deterministic-cli-mcp.md
    weight: 0.7
    note: 브라우저 계층 갈래의 정본 — 화면 자동화를 명령으로
  - type: synergy
    target: 2026-12-03-playwright-login-session-handoff.md
    weight: 0.7
    note: 브라우저 자동화가 실제로 멈추는 지점(로그인·세션)
  - type: synergy
    target: 2026-12-03-always-on-pc-remote-control.md
    weight: 0.7
    note: '폰으로 다 된다'의 전제 — 실행 위치 구분
  - type: synergy
    target: 2026-12-03-notion-batch-personal-mail.md
    weight: 0.7
    note: 명단 → 개인화 발송 갈래의 정본
  - type: synergy
    target: 2026-12-03-morning-topic-rss-pipeline.md
    weight: 0.7
    note: API 키 없이 수집하는 최소 구성(실측 포함)
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 16건을 관통하는 마지막 결론 — 실패를 말하게 만드는 계측
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#리서치` `#인덱스` `#n8n` `#Make` `#MCP` `#브라우저자동화` `#검증`

**한 줄** 쓰레드에서 실제로 돌아가는 자동화 **16건**을 4섹션 문서로 정리했고(16번은 2026-12-05의 무인 운영 문서와 통합해 이 폴더 **15문서**), 관통하는 결론은 **"소스는 RSS·공식 API로 통일하고, 발행은 공식 API가 있는 곳만, 병목은 생성이 아니라 검수·권한이며, 실패는 오류가 아니라 0건으로 온다"** — 8건은 콘텐츠·발행·수집, 8건은 AI·MCP·브라우저·업무 자동화다 · **읽을 때** 자동화를 하나 더 붙이기 전에, 같은 일을 해본 사람이 어디서 멈췄는지 확인할 때

## 원본 질문 & 캡처

사용자 요청(2026-12-03): "쓰레드에서 자동화 사례를 조사해 정리해 달라" — 같은 날 두 번의 리서치(콘텐츠·SNS·뉴스레터·수집/모니터링·노코드 8건 / AI·MCP·CLI·브라우저·업무 자동화 8건)를 **한 폴더의 개별 문서 16개 + 이 인덱스**로 편입했다.

| 회차 | 범위 | 원자료(저장소 밖) | 문서 |
|---|---|---|---|
| 1 | 콘텐츠·SNS·뉴스레터·수집/모니터링·노코드 | `downloads/threads_auto_1.md` | 이 폴더 1~8번 |
| 2 | AI·MCP·CLI·브라우저/업무 자동화 | `downloads/threads_auto_2.md` | 이 폴더 9~16번 |

**수집·검증 원칙(두 회차 공통)**

1. 쓰레드는 **로그인 세션으로 읽기 전용** 열람만 했다 — 댓글·좋아요·리포스트·글쓰기·팔로우 **0건**. 조회·좋아요 수는 **2026-12-03 화면 값**이고 계속 변한다.
2. 게시글 = **작성자의 경험·주장**, 기능·요금·API·정책 = **1차 문서로 대체 확인**. 확인 못 한 값은 **"미확인"**.
3. 원문과 문서가 다르면 **문서를 따르고 차이를 기록**했다(예: `graph.threads.net` → `graph.threads.com`, "무료 1,000회" → "1,000 크레딧").
4. **홍보·리드 마그넷 글**은 사례로 쓰지 않거나 메커니즘만 검증해 인용했다(`@red._.code`의 "17개 노드"·"6자리 수익", `@kkul.takoh` 프로그램 판매, `@manmansa_01` 구현 미공개).
5. 2회차는 **엔드포인트를 직접 호출해 실측**했다(Google Trends/News RSS의 HTTP 200·항목 수·UA 없을 때 차단 페이지).

**한계(그대로 남긴다)** — ① 한국어 검색은 인기글 위주로 고정되고 결과가 질의당 5~6건에서 끊긴다(영문 2단어 조합이 가장 잘 걸림) ② 일부 답글은 "확인할 수 없습니다"로 숨겨져 있다 ③ 조회·좋아요 수는 시점 값 ④ `@open.source.tools`·`@red._.code`는 본문만 확인(조회·좋아요 미확인).

## 기술 핵심 요약

### 16건 한눈에 보기

> **16번 "조용히 비는 큐"는 2026-12-05의 [unattended-run-recovery](2026-12-05-unattended-run-recovery.md)로 통합**됐다(같은 실패를 12-05의 워치독·저널 재개와 한 장에서 다룬다). 표에 그대로 남기고 링크만 옮겼다.

| # | 사례 | 출처(쓰레드) | 스택 | 난이도 | 실제 비용(확인값) | 검증 상태 | 문서 |
|---|---|---|---|---|---|---|---|
| 1 | 쓰레드 글 → 매일 메일 다이제스트 | `@ai.winey_ny` | RSS.app + n8n 6노드 | ★★☆ | RSS.app Basic $8.32/월 | 요금·한도 확인 | [rss-mail-digest](2026-12-03-threads-rss-mail-digest.md) |
| 2 | Make로 쓰레드 공식 API 자동 발행 | `@robbie_lin_0202` | Meta 앱 + Threads API + Make HTTP | ★★★ | Make Free 1,000크레딧/월 | API 사양 확인 | [threads-api-make-publish](2026-12-03-threads-api-make-publish.md) |
| 3 | 퇴근 일지 자동 작성 | `@leadgenman` | n8n(Cron·Gmail·Calendar·GitHub·Merge·LLM·Sheets) | ★★☆ | 셀프호스트 0원 + 토큰 | 노드 동작 확인 | [worklog](2026-12-03-worklog-mail-calendar-commit.md) |
| 4 | 노션 98명 개별 메일 + 발송 플래그 | `@raymond0917` | n8n(Notion·Loop·Gmail·Wait) | ★★☆ | 0원(개인 Gmail 한도 내) | 발송 한도 확인 | [notion-batch](2026-12-03-notion-batch-personal-mail.md) |
| 5 | 에어테이블 → 인스타 자동 게시 | `@slash.horse` | Airtable + Make + IG Graph API | ★★★ | Make 크레딧 + Airtable 무료 | 게시 요건 확인 | [airtable-instagram](2026-12-03-airtable-instagram-publish.md) |
| 6 | 시트 + Apps Script 가격 추적 | `@iamunawho` | Sheets + Apps Script | ★★☆ | 0원(쿼터 내) | 쿼터 확인 | [apps-script-price](2026-12-03-apps-script-price-watch.md) |
| 7 | 셀프호스트 웹 변경 감지 | `@open.source.tools` | Docker + changedetection.io | ★☆☆ | 0원 / SaaS $8.99/월 | 저장소·요금 확인 | [changedetection](2026-12-03-changedetection-selfhost.md) |
| 8 | n8n 워크플로를 Claude Code로 | `@red._.code` | n8n MCP + Claude Code | ★★★ | Community 0원 + 구독 | MCP 문서 확인 | [n8n-mcp](2026-12-03-n8n-mcp-claude-code.md) |
| 9 | 사이트를 CLI·MCP로 바꾸기 | `@siya_dl` | HyCLI(Rust·Apache-2.0) | 중 | 오픈소스 0원 | 저장소·안전장치 확인 | [hycli](2026-12-03-hycli-deterministic-cli-mcp.md) |
| 10 | 사내 업무를 브라우저 에이전트로 | `@unit.withai` | Aside(macOS/Win) | 하~중 | Pro $20/월 | 제품 문서 확인(일부 수치 미확인) | [aside](2026-12-03-aside-browser-agent-adoption.md) |
| 11 | Playwright 로그인 막힘 | `@threads._.91`·`@hey.kay.ai` | storageState·persistent context | 중 | 0원 | 공식 문서+정책 확인 | [playwright-login](2026-12-03-playwright-login-session-handoff.md) |
| 12 | 아침 글감 파이프라인 | `@aiwork_flow` | Trends/News RSS + 표준 라이브러리 | 하 | 0원 | **엔드포인트 실측** | [morning-topic](2026-12-03-morning-topic-rss-pipeline.md) |
| 13 | 건축물대장·등기부등본 | `@moneykim88` | data.go.kr API + 등기 열람 | 중~상 | 대장 0원·등기 700~1,000원 | API·수수료·약관 확인(필드 일부 미확인) | [building-register](2026-12-03-building-register-api-automation.md) |
| 14 | 상시 가동 PC + 원격 조종 | `@chatgwajang` | Remote Control·클라우드 세션·예약 | 중 | 구독+전력 | 플랫폼 문서 확인("28일" 미확인) | [always-on-pc](2026-12-03-always-on-pc-remote-control.md) |
| 15 | 엑셀 3,000~55,000건 안전 수정 | `@metaovis` | 백업 열·`ROUND`·openpyxl | 중 | 0원 | 함수·라이브러리 확인 | [excel-bulk](2026-12-03-excel-bulk-edit-3step.md) |
| 16 | 조용히 비는 큐 **(→ 12-05 통합)** | `@somilabs.ai` | dead man's switch + 건수 대조 | 하~중 | Healthchecks 무료 티어 | 서비스 문서+답글 6건 | [unattended](2026-12-05-unattended-run-recovery.md) |

### 교차 결론 — 16건을 관통하는 7문장

1. **소스는 RSS·공식 API로 통일하면 절반이 끝난다.** 블로그·유튜브·뉴스·(RSS.app 경유)쓰레드까지 RSS로 들어온다. 크롤러를 직접 쓰는 건 RSS가 없는 곳만([1](2026-12-03-threads-rss-mail-digest.md)·[12](2026-12-03-morning-topic-rss-pipeline.md)).
2. **발행은 공식 API가 있는 곳만 자동화한다.** 쓰레드(24시간 250건)·인스타(24시간 100건)는 공식 경로가 있고, 공개 API가 없는 플랫폼은 서드파티 브릿지 의존이 된다([2](2026-12-03-threads-api-make-publish.md)·[5](2026-12-03-airtable-instagram-publish.md)).
3. **개인 Gmail은 발송기가 아니다.** 하루 500통·한 통 500명이 한도이고, 5,000통 이상은 SPF+DKIM+DMARC·원클릭 수신거부가 필요하다 — 뉴스레터 규모는 ESP로([4](2026-12-03-notion-batch-personal-mail.md)).
4. **노코드의 진짜 비용은 구독이 아니라 '호출 수'다.** Make는 크레딧, n8n은 실행 수, RSS.app은 피드·글 수. 루프·재시도·폴링이 비용을 만든다 → `Limit`·`Wait`·`If`로 먼저 줄인다([1](2026-12-03-threads-rss-mail-digest.md)·[2](2026-12-03-threads-api-make-publish.md)).
5. **모니터링은 전용 도구가 이긴다.** 직접 파싱은 구조 변경에 취약하고, changedetection.io는 diff·알림·프록시·AI 요약이 이미 있다([6](2026-12-03-apps-script-price-watch.md)·[7](2026-12-03-changedetection-selfhost.md)).
6. **브라우저 자동화는 '화면'이 아니라 '세션'에서 멈춘다.** 로그인은 사람이 1회, 자동화는 저장된 세션을 물려받고, 로그인 화면이 보이면 즉시 중단한다([9](2026-12-03-hycli-deterministic-cli-mcp.md)·[11](2026-12-03-playwright-login-session-handoff.md)).
7. **실패는 오류가 아니라 0건으로 온다.** 예외만 잡는 코드는 빈 큐를 성공으로 기록한다 — 마지막 성공 시각·입출구 건수·산출물 1건 확인의 3중 계측이 필요하다([16 — 12-05 문서로 통합](2026-12-05-unattended-run-recovery.md)).

### 원자료가 서로 다른 말을 하는 지점(그대로 남긴다)

| 주제 | 한쪽 | 다른 쪽 | 판정 |
|---|---|---|---|
| 자동화 품질 | "자동화로 6자리 수익"(@red._.code) | "블로그 자동화 믿지 마라, 반자동이 낫다"(@tyche0201) | **둘 다 작성자 경험** — 검증 불가. 사람 검수 1단계를 두는 쪽이 안전 |
| 도구 선택 | "Hermes에서 Aside로 다 갈아탔다"(@unit.withai) | "API 없이 되는 건 UI 변경에 취약" | 조건부 — 브라우저 업무엔 맞고, 안정성이 필요하면 API |
| 가격 추적 | 시트+스크립트로 충분(@iamunawho) | 전용 변경 감지가 유지보수 적음(@open.source.tools) | 요구가 "가격만"이면 6번, "무엇이든"이면 7번 |
| 폰 작업 | "폰으로 다 된다"(@unit.withai·@chatgwajang) | "루틴은 켜진 PC에서만" | **조건부 사실** — 폰은 창이고, 실행은 PC 또는 클라우드 |

## 에이전트 적용 방안

### 4주 적용 순서 (비용 최소·되돌리기 쉬운 순)

| 주 | 무엇 | 근거 사례 | 산출물 | 비용 |
|---|---|---|---|---|
| 1주 | **수집 → 메일/마크다운 한 장** | 1·12 | n8n 워크플로 1개 또는 스크립트 1개 | RSS.app $8.32/월 또는 0원 |
| 2주 | **모니터링 + 실패 감시** | 7·16 | 오라클 도커 + Watch 3개 + ping/0건 알림 | 0원 |
| 3주 | **명단 → 개별 메일 + 상태 갱신** | 4 | Notion/Sheets DB + n8n 루프 | 0원 |
| 4주 | **발행(쓰레드 → 인스타)** | 2·5 | Meta 앱 + Make(또는 n8n HTTP) 시나리오 | Make 무료 크레딧 |

**하지 말 것(지금 단계에서)** — ① 개인 Gmail로 500통 넘기기 ② 앱 심사 없이 다계정 자동 발행 ③ LLM이 만든 워크플로를 검토 없이 활성화 ④ 크롤링으로 로그인·캡차 페이지 뚫기 ⑤ "매일 무조건 1건" 같은 산출 강제.

### 프로젝트에 붙이는 지점

- **shorts-pipeline** — 산출물을 Airtable/Notion "콘텐츠 큐"에 넣고, 승인 상태일 때만 [2](2026-12-03-threads-api-make-publish.md)·[5](2026-12-03-airtable-instagram-publish.md)로 발행. 썸네일은 Cloudflare Pages 공개 URL.
- **control-room** — [7](2026-12-03-changedetection-selfhost.md)의 변경 알림과 [3](2026-12-03-worklog-mail-calendar-commit.md)의 일일 로그를 웹훅 한 줄로 받는다. 대시보드는 "무슨 일이 있었나"만 보여주면 된다.
- **Hermes** — 새 자동화는 [8](2026-12-03-n8n-mcp-claude-code.md)로 워크플로를 코드처럼 생성하고 실행은 n8n에 맡긴다(두뇌=에이전트, 손=n8n).
- **campo** — [4](2026-12-03-notion-batch-personal-mail.md)의 개별 메일 구조를 베타 초대·결과 링크 발송에 재사용.
- **개인 기록** — [13](2026-12-03-building-register-api-automation.md)·[15](2026-12-03-excel-bulk-edit-3step.md)는 "공공 API 먼저, 사람 발급 문서 파싱 다음, 스크래핑은 마지막"과 "백업 열 + 3단 실행"이라는 공통 규칙을 남긴다.

### 이 폴더의 상태

`00-threads-automation-inbox/`는 **검수 대기**다(2026-12-03 기준 **16문서** = 인덱스 1 + 사례 15). `01-`~`06-`와 같은 형식(4섹션 + `relations` + 2줄 메타데이터)을 따르고 `build_graph.py` 검증도 통과하지만, 아직 카테고리로 옮기지 않았다 — 읽어 보고 남길 문서를 정한 뒤 옮긴다. 옮길 때는 ① 상단 `relations`의 `target` 경로 ② 본문 상대 링크를 새 위치 기준으로 고치고 ③ `python3 scripts/build_graph.py`를 다시 실행한다.

**남은 미확인 3개** — ① 건축물대장 API의 소유자·위반건축물 필드(오퍼레이션 목록에 없음) ② Claude Code "인증 28일"(공식 문서 미확인) ③ Aside 무료/Pro 루틴 개수(2차 블로그 기준 활성 3개). 실행 전 본인 계정으로 소량 테스트가 필요하다.

## 참고 링크

**원자료 (저장소 밖 작업 폴더)**
- `downloads/threads_auto_1.md` — 콘텐츠·SNS·뉴스레터·수집/모니터링·노코드 8건
- `downloads/threads_auto_2.md` — AI·MCP·CLI·브라우저/업무 자동화 8건(실측 로그 포함)

**원문 (Threads)**
- https://www.threads.com/@ai.winey_ny/post/DHlE-0bSlxG · https://www.threads.com/@robbie_lin_0202/post/DW49rtbDx21 · https://www.threads.com/@leadgenman/post/DQfBBmRDHrY · https://www.threads.com/@raymond0917/post/DDZE6q9oC2F · https://www.threads.com/@slash.horse/post/DFwJyGJhHH6 · https://www.threads.com/@iamunawho/post/DIjG_MPvg21 · https://www.threads.com/@open.source.tools/post/DflSPjnjqiH · https://www.threads.com/@red._.code/post/DaFUgTAjMp0 · https://www.threads.com/@siya_dl/post/DepCbqNGnX- · https://www.threads.com/@unit.withai/post/DfntYgYkjQW · https://www.threads.com/@threads._.91/post/De8QdQ8mh23 · https://www.threads.com/@aiwork_flow/post/Dgc0SePmkUI · https://www.threads.com/@moneykim88/post/DbKbt4_CbwE · https://www.threads.com/@chatgwajang/post/DgZlEDpkkAy · https://www.threads.com/@metaovis/post/DgceA9Agbfa · https://www.threads.com/@somilabs.ai/post/DgMLgUwkqD2

**1차 문서(공통)**
- Threads API — https://developers.facebook.com/docs/threads/posts
- Instagram Content Publishing — https://developers.facebook.com/docs/instagram-platform/content-publishing/
- Gmail 발송 한도 — https://support.google.com/mail/answer/22839 · 발신자 가이드라인 — https://support.google.com/a/answer/81126
- Apps Script 쿼터 — https://developers.google.com/apps-script/guides/services/quotas
- n8n 문서 — https://docs.n8n.io/ · 요금 — https://n8n.io/pricing/
- Make 요금 — https://www.make.com/en/pricing
- changedetection.io — https://github.com/dgtlmoon/changedetection.io
- Playwright Authentication — https://playwright.dev/docs/auth
- 건축물대장정보 서비스 — https://www.data.go.kr/data/15134735/openapi.do
- Claude Code 플랫폼 문서 — https://code.claude.com/docs/en/platforms
- Healthchecks.io — https://healthchecks.io/docs/

**이 아카이브의 연결 문서**
- 적용 순서: [agent-architecture-roadmap](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)
- 앞선 리서치 인덱스: [threads-research-overview](../00-threads-inbox/2026-12-02-threads-research-overview.md)
- 실행 계층(두뇌/손 분리): [agent-runtime-harness-sandbox](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 16건을 관통하는 마지막 결론 — 실패를 말하게 만드는 계측
- 🤝 함께 쓰기 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 16건을 로드맵 Phase 중 어디에 붙이는지 정하는 순서표
- 🤝 함께 쓰기 (0.7): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — '폰으로 다 된다'의 전제 — 실행 위치 구분
- 🤝 함께 쓰기 (0.7): [셀프호스트 웹 변경 감지 — changedetection.io](2026-12-03-changedetection-selfhost.md) — 수집·모니터링 갈래의 정본
- 🤝 함께 쓰기 (0.7): [HyCLI — 웹사이트를 결정론적 CLI·MCP로 바꿔 에이전트에 쥐여주기](2026-12-03-hycli-deterministic-cli-mcp.md) — 브라우저 계층 갈래의 정본 — 화면 자동화를 명령으로
- 🤝 함께 쓰기 (0.7): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — API 키 없이 수집하는 최소 구성(실측 포함)
- 🤝 함께 쓰기 (0.7): [노션 명단 98명에게 개별 메일 — 루프·플래그로 멱등하게](2026-12-03-notion-batch-personal-mail.md) — 명단 → 개인화 발송 갈래의 정본
- 🤝 함께 쓰기 (0.7): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](2026-12-03-playwright-login-session-handoff.md) — 브라우저 자동화가 실제로 멈추는 지점(로그인·세션)
- 🤝 함께 쓰기 (0.7): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](2026-12-03-threads-api-make-publish.md) — 발행 갈래의 정본(쓰레드 공식 API)
- 🤝 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](../00-threads-inbox/2026-12-02-threads-research-overview.md) — 앞선 25문서 리서치 인덱스 — 에이전트 구조 쪽, 여기는 실행·발행 쪽

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 전 회차 16건 인덱스 — 소스·발행·수집 쪽은 그대로 유효하고, 이번 회차는 검증·운영 층을 더한다

<!-- GRAPH_LINKS_END -->
