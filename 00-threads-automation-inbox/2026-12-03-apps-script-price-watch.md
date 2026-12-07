# 구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일

<!-- relations
relations:
  - type: alternative
    target: 2026-12-03-changedetection-selfhost.md
    weight: 0.3
    note: 가격만 필요하면 시트+스크립트, 페이지의 무엇이든 바뀌면 변경 감지 도구
  - type: synergy
    target: 2026-12-03-excel-bulk-edit-3step.md
    weight: 0.7
    note: 같은 스프레드시트 자동화 계열 — 쓰기 전 백업·단계별 재조회 원칙을 공유
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 파싱 실패는 예외 없이 '0원'이 된다 — 0건·추출 실패를 따로 알린다
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#GoogleAppsScript` `#GoogleSheets` `#가격추적` `#UrlFetchApp` `#크롤링예절`

**한 줄** 시트에 `상품명 | URL | 목표가 | 최저가 | 마지막 확인 | 알림여부`를 적고 **하루 1회** `UrlFetchApp`으로 가격을 뽑아 목표가 이하면 `MailApp`으로 메일 — 소비자 계정 쿼터는 **URL Fetch 20,000회/일 · 메일 100명/일 · 1회 실행 6분**이고, 진짜 리스크는 쿼터가 아니라 **HTML 구조 변경으로 조용히 0원이 되는 파싱**이다 · **읽을 때** 경쟁사 요금·부품 가격·항공권을 매일 확인하는 일을 없애고 싶을 때

## 원본 질문 & 캡처

- **@iamunawho**, 2025-04-17 · https://www.threads.com/@iamunawho/post/DIjG_MPvg21
- 확인값(2026-12-03 화면): 조회 1천 · 좋아요 6 · 답글 4 (답글은 전부 "링크 주세요" — 공개 배포는 없음)

**원문 요지(인용)**

> Garmin 체지방계 반값을 놓친 뒤 만든 **"가격 내려오면 알려주는"** 도구. Google Sheet에 상품·목표가를 적으면 **하루 한 번** 가격을 확인해 목표가 도달 시 메일. 작성자 표현: "하루에 한 번만 추적해서 **과도한 크롤링을 피한다**".

원문에는 코드가 없고 구조만 있다. 아래 구현은 문서 기반 재구성이다.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 6번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 재구성한 구조

| # | 부품 | 내용 |
|---|---|---|
| 1 | 시트 컬럼 | `상품명 · URL · 목표가 · 최저가 · 마지막 확인 · 알림여부` |
| 2 | 시간 기반 트리거 | 하루 1회(`ScriptApp.newTrigger`) |
| 3 | `UrlFetchApp.fetch(url)` | `muteHttpExceptions: true`로 상태코드 확인 |
| 4 | 가격 추출 | ① **schema.org JSON-LD `offers.price`** ② OpenGraph/메타 ③ 정규식 — 이 순서가 가장 안정적 |
| 5 | 판정 | 목표가 이하 && `알림여부=false` → `MailApp.sendEmail` + 시트 갱신 |

### 검증 결과 (Apps Script 쿼터 문서)

| 항목 | 확인값 | 출처 |
|---|---|---|
| URL Fetch | 소비자 **20,000회/일**, Workspace 100,000회/일. 응답 50MB, URL 길이 2KB | Apps Script quotas |
| 메일 | 소비자 **100명/일**, Workspace 1,500명/일(도메인 내 2,000). 메시지당 50명 | 위 문서 |
| 실행 시간 | **1회 6분**, 트리거 총 실행 90분/일(소비자) | 위 문서 |
| 트리거 수 | 스크립트당 **20개** | 위 문서 |
| 한도 초과 시 | `Service invoked too many times` / `Limit exceeded` 예외로 **실행 중단** | 위 문서 |

### 원문과 문서가 다른 점 / 주의

1. **"하루 1회"는 크롤링 예절이자 쿼터 보호** — 20,000회/일 한도는 넉넉하지만 상대 사이트에는 1회/일도 부담이다.
2. **파싱이 가장 큰 리스크** — 쇼핑몰이 HTML 구조를 바꾸면 **조용히 0원 또는 실패**가 된다. `가격 추출 실패`를 별도 알림으로 보내고, 연속 3일 실패면 그 행을 `점검 필요`로 표시한다.
3. **robots.txt·이용약관 확인 필요** — 로그인·캡차가 걸린 페이지는 자동 수집하지 않는 것이 맞다. 가격은 공개 페이지에서만.
4. **메일 한도 100명** — 알림을 여러 명에게 보내는 순간 ESP 영역이다. 개인 알림 전용으로만.

## 에이전트 적용 방안

**적용 지점** — 경쟁 SaaS 요금 페이지, 부품 가격, 항공권. `control-room` 위젯에 "최저가" 한 줄을 띄우면 매일 확인할 필요가 없어진다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | 추적할 URL 3개 이하로 시작(공개·비로그인 페이지) | robots.txt 확인 |
| 1 | 시트 만들고 **1개 URL**로 수동 실행, 추출값을 화면과 대조 | 실물 대조 |
| 2 | JSON-LD 우선 추출 + 실패 시 로그에 원인 기록 | 추출 실패 로그 |
| 3 | 트리거 하루 1회(오전), 첫 2주는 매일 결과 확인 | 2주 관찰 |
| 4 | 연속 실패 알림, 목표가 도달 알림 분리 | 알림 2종 |
| 5 | URL 10개까지 확장, 6분 실행 상한 안에서 분할 | 실행 시간 측정 |

- **난이도 ★★☆** — Apps Script 60~80줄 + 트리거. 2~3시간. 구글 계정만 있으면 추가 비용 0.
- **비용** — 0원(쿼터 내). 단, 유지보수 시간이 실제 비용이다 — 사이트 개편 때마다 셀렉터를 고쳐야 한다.
- **대안 판단** — "가격만" 필요하면 이 방식, "페이지의 무엇이든 바뀌면" 필요하면 [changedetection.io](2026-12-03-changedetection-selfhost.md)가 유지보수가 적다.
- **하지 말 것** — 로그인·캡차 페이지 수집, 초 단위 폴링, 추출 실패를 0원으로 저장.

## 참고 링크

- 원문 — https://www.threads.com/@iamunawho/post/DIjG_MPvg21
- Apps Script 쿼터 — https://developers.google.com/apps-script/guides/services/quotas
- `UrlFetchApp` — https://developers.google.com/apps-script/reference/url-fetch/url-fetch-app
- `MailApp` — https://developers.google.com/apps-script/reference/mail/mail-app
- schema.org Offer(JSON-LD 가격) — https://schema.org/Offer
- 이 아카이브의 연결 문서 — [웹 변경 감지](2026-12-03-changedetection-selfhost.md) · [엑셀 대량 수정](2026-12-03-excel-bulk-edit-3step.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 파싱 실패는 예외 없이 '0원'이 된다 — 0건·추출 실패를 따로 알린다
- 🤝 함께 쓰기 (0.7): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](2026-12-03-excel-bulk-edit-3step.md) — 같은 스프레드시트 자동화 계열 — 쓰기 전 백업·단계별 재조회 원칙을 공유
- ↔️ 비교/대안 (0.3): [셀프호스트 웹 변경 감지 — changedetection.io](2026-12-03-changedetection-selfhost.md) — 가격만 필요하면 시트+스크립트, 페이지의 무엇이든 바뀌면 변경 감지 도구

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](2026-12-03-excel-bulk-edit-3step.md) — 같은 스프레드시트 자동화 — 읽기·쓰기의 안전 규칙을 공유
- ↔️ 비교/대안으로 참조함 (0.3): [셀프호스트 웹 변경 감지 — changedetection.io](2026-12-03-changedetection-selfhost.md) — 직접 파싱 vs 전용 변경 감지 — 유지보수 부담이 다르다

<!-- GRAPH_LINKS_END -->
