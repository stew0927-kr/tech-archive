# 노션 명단 98명에게 개별 메일 — 루프·플래그로 멱등하게

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-threads-rss-mail-digest.md
    weight: 0.7
    note: 같은 Gmail 발송 계열 — 다이제스트는 1통, 여기는 1인 1통
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 실패한 행의 플래그를 되돌리고, 같은 방법 2회 실패 시 정지
  - type: guards
    target: ../00-threads-inbox/2026-12-02-sales-cs-human-touch.md
    weight: 0.7
    note: 고객에게 나가는 문장 — 자동화해도 '누가 보냈는가'와 수신거부가 문제된다
  - type: alternative
    target: 2026-12-03-threads-api-make-publish.md
    weight: 0.3
    note: 같은 '명단 → 개인화 발송'을 SNS 게시로 하는 경우와 비교
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#n8n` `#Notion` `#Gmail` `#대량메일` `#멱등`

**한 줄** 행사 안내처럼 **개인별 고유 코드가 들어간 메일**은 BCC가 아니라 **Notion 필터 조회 → Loop(batch 1) → Gmail → 발송 플래그 Update → Wait** 순서로 보내고, Gmail은 **하루 500통·한 통 500명**이 한도이며 대량 발신자는 SPF/DKIM(5,000통 이상은 DMARC·원클릭 수신거부)이 필요하다 — 98명은 한도 안이지만 뉴스레터 규모가 되면 ESP로 가야 한다 · **읽을 때** 신청자·베타 고객에게 개인화된 링크를 보낼 때, 같은 메일이 두 번 가는 사고를 막고 싶을 때

## 원본 질문 & 캡처

- **@raymond0917**(雷蒙), 2024-12-10 · https://www.threads.com/@raymond0917/post/DDZE6q9oC2F
- 확인값(2026-12-03 화면): 조회 5.6천 · 좋아요 134 · 리포스트 11 (영상 포함)

**원문 요지(인용)**

> "50명 넘는 단체 메일은 BCC를 쓰지 말라 — Gmail 스팸 필터를 건드리고 발신 평판이 망가진다." ConvertKit/MailerLite 같은 ESP는 명단 내보내기·수입, 수신거부 처리 때문에 번거로워서 n8n으로 직접 만들었다.

원문 흐름(2편): Notion에서 `안내메일 발송됨 = false` 98건 조회 → 한 명씩 Gmail → 본문에 개인별 고유 코드 삽입 → Notion `발송됨` true → Wait 10초 → 다음. 작성 중에 이미 38통이 나갔다고 적었다.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 4번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 배선

1. **Notion Database Page Get Many** — 필터 `발송됨 = false`.
2. **Loop Over Items (Split In Batches)** — **batch size 1**로 한 명씩. 문서가 레이트 리밋 회피 용도로 직접 권장한다.
3. **Gmail** — 한 명에게 한 통, 본문에 개인별 고유 코드.
4. **Notion Update** — 해당 행 `발송됨 = true` → 다음 실행에서 자동 제외(멱등).
5. **Wait** — 배치 사이 대기.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| Loop Over Items | "원본 데이터를 저장하고 반복마다 정해진 개수만 내보낸다. 완료 시 처리된 데이터를 합쳐 done 출력으로 반환". **레이트 리밋 회피** 용도로 문서가 권장 | docs.n8n.io Loop Over Items |
| Notion 노드 | `Database Page`의 **Get Many / Update** 지원(필터 조회·속성 갱신) | docs.n8n.io Notion |
| Gmail 개인 계정 한도 | **한 통에 500명 초과** 또는 **하루 500통 초과** 시 한도 오류, 1~24시간 뒤 해제 | support.google.com/mail/answer/22839 |
| 대량 발신 규칙 | Gmail 수신자에게 보내는 **모든 발신자**는 SPF 또는 DKIM 필수. **하루 5,000통 이상**이면 SPF+DKIM+DMARC, **원클릭 수신거부**까지 | support.google.com/a/answer/81126 |
| BCC 주장 | 문서가 "BCC 금지"를 직접 말하지는 않는다. 실제 제약은 **500통/일·인증·수신거부**이고, BCC는 수신거부·개인화·추적이 불가능해 결과적으로 문제가 커진다 | 위 두 문서 대조 |

### 원문과 문서가 다른 점 / 주의

1. **98명은 한도 안, 뉴스레터는 밖** — 하루 500통을 넘거나 구독 해지 링크가 필요한 순간 ESP(또는 별도 도메인+SPF/DKIM/DMARC)로 가야 한다.
2. **플래그 갱신 순서** — Gmail 노드에 `On Error → Continue`를 걸고 **성공한 항목만 Update** 해야 중복 발송이 없다. 반대로 Update를 먼저 하면 실패한 사람이 영영 누락된다.
3. **Wait 10초는 과하다** — Gmail API 쿼터(분당 6,000유닛) 기준 100통 이하는 1~2초로 충분하고, n8n Cloud 5분 실행 상한을 넘기지 않게 조정한다.
4. **개인정보** — 이름·메일을 Notion에 두는 순간 접근 권한이 곧 유출 위험이다. DB 공유 범위를 최소로 하고, 발송 후 보관 기간을 정한다.

## 에이전트 적용 방안

**적용 지점** — 베타 신청자 초대, 대기 명단에 결과 링크 발송, 행사 안내. 고유 코드 자리에 `결과물 URL + utm`을 넣으면 추적까지 된다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | DB 스키마: 이름 · 메일 · 발송됨 · 고유코드 · 발송시각 · 오류 | 스키마 |
| 1 | **본인 메일 1개**로 먼저 1통 발송(템플릿·링크 확인) | 실물 확인 |
| 2 | 같은 방법으로 3명 발송 → 플래그·중복 여부 확인 | 10건 미만 |
| 3 | 98명 배치 실행, 실행 중 5분마다 로그 확인 | 하루 500통 이하 |
| 4 | 실패 목록만 따로 뽑아 재발송(같은 실행에서 재시도 금지) | 실패 2회 → 정지 |
| 5 | 수신거부 요청은 즉시 DB에 반영하고 이후 실행에서 제외 | 사람이 처리 |

- **난이도 ★★☆** — Notion DB 스키마 + 노드 5개. 2시간.
- **비용** — 0원(개인 Gmail·Notion 무료 플랜). 단 발신 평판은 비용보다 비싸다 — 테스트를 소량으로.
- **하지 말 것** — BCC로 개인화 대체, 실패한 행을 자동 재시도 루프에 넣기, 수신거부 링크 없는 상업 메일.

## 참고 링크

- 원문 — https://www.threads.com/@raymond0917/post/DDZE6q9oC2F
- Gmail 발송 한도 — https://support.google.com/mail/answer/22839
- Gmail 발신자 가이드라인(SPF/DKIM/DMARC·원클릭 수신거부) — https://support.google.com/a/answer/81126
- n8n Loop Over Items — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.splitinbatches/
- n8n Notion 노드 — https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.notion/
- 이 아카이브의 연결 문서 — [고객에게 나가는 문장](../00-threads-inbox/2026-12-02-sales-cs-human-touch.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 실패한 행의 플래그를 되돌리고, 같은 방법 2회 실패 시 정지
- 🛡️ 안전장치 (0.7): [세일즈·CS 자동화 — '사람 냄새'와 AI 표시 의무가 긋는 경계](../00-threads-inbox/2026-12-02-sales-cs-human-touch.md) — 고객에게 나가는 문장 — 자동화해도 '누가 보냈는가'와 수신거부가 문제된다
- 🤝 함께 쓰기 (0.7): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — 같은 Gmail 발송 계열 — 다이제스트는 1통, 여기는 1인 1통
- ↔️ 비교/대안 (0.3): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](2026-12-03-threads-api-make-publish.md) — 같은 '명단 → 개인화 발송'을 SNS 게시로 하는 경우와 비교

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 명단 → 개인화 발송 갈래의 정본

<!-- GRAPH_LINKS_END -->
