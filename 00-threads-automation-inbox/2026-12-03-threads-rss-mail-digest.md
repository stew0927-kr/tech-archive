# 쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-morning-topic-rss-pipeline.md
    weight: 0.8
    note: 같은 RSS 수집 구조 — 쓰레드 대신 트렌드·뉴스 피드로 바꾼 아침 파이프라인
  - type: synergy
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.7
    note: n8n을 개인 비서 실행 엔진으로 쓰는 관점
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 피드가 조용히 끊기는 실패 — Error Trigger·마지막 성공 시각 감시
  - type: alternative
    target: 2026-12-03-changedetection-selfhost.md
    weight: 0.3
    note: RSS가 없는 페이지는 변경 감지 도구가 대안
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#n8n` `#RSS` `#Gmail` `#뉴스레터` `#ThreadsAPI`

**한 줄** 쓰레드에는 RSS가 없어서 **RSS.app(제3자 스크래퍼, Basic $8.32/월)로 피드를 만들고 n8n 6노드(Schedule → RSS → Edit Fields → Limit → Code → Gmail)로 하루 3건을 한 통에 묶는** 구성 — 실패 지점은 노드가 아니라 **60분 갱신 주기와 피드 중단**이다 · **읽을 때** 매일 같은 소스를 훑는 습관을 메일 한 통으로 바꾸고 싶을 때

## 원본 질문 & 캡처

- **@ai.winey_ny**(도로시J), 2025-03-24 · https://www.threads.com/@ai.winey_ny/post/DHlE-0bSlxG
- 확인값(2026-12-03 화면): 조회 926 · 좋아요 25 · 답글 4
- 전문 튜토리얼은 GPTers에 별도 게시: https://www.gpters.org/nocode/post/n8n-threads-post-automatic-z3JInXVSvOmrcM4

**원문 요지(인용)**

> "AI 인플루언서 @choi.openai님의 최신 스레드 글을 매일 메일로 받는다" — 스케줄 트리거 → RSS.app에서 쓰레드 프로필 feed → RSS Read → Edit Fields → Limit(최신 3개) → Code(첫 문장만) → Gmail.

원문의 실패담도 함께 적혀 있다. **"10분 간격으로 테스트하다 메일 폭탄을 맞았다"**, **"처음엔 25개씩 크롤링돼 메일이 25통씩 날아갔다"** — 둘 다 설정 실수이지만, 뒤의 것은 플랜 한도(피드당 25개)와 정확히 맞물린다.

**수집 맥락** — 이 문서는 2026-12-03에 정리한 쓰레드 자동화 리서치 16건 중 1번이다(원자료: `downloads/threads_auto_1.md`). 쓰레드는 로그인 세션으로 **읽기 전용** 열람만 했고(댓글·좋아요·글쓰기 없음), 수치는 확인 시점 값이다.

## 기술 핵심 요약

### 노드 순서 (원문에서 확인된 것)

| # | 노드 | 하는 일 | 실무 메모 |
|---|---|---|---|
| 1 | **Schedule Trigger** | 발송 시각 지정 | 테스트는 수동 실행으로. 주기를 10분으로 두면 메일 폭탄 |
| 2 | **RSS.app** (외부) | 쓰레드 프로필 URL → 피드 URL | **쓰레드 자체 RSS는 없다.** 공개 프로필만 |
| 3 | **RSS Read** | 피드 JSON/XML 읽기 | 항목 필드: 제목·본문·링크·게시시각 |
| 4 | **Edit Fields(Set)** | 필요한 필드만 추출 | 본문 전체를 메일에 넣으면 길어지고 개인정보가 섞인다 |
| 5 | **Limit** | 최신 3개만 | 이 노드가 없으면 피드 한도(25개)만큼 메일이 나간다 |
| 6 | **Code** | 제목에서 첫 문장만 자름 | 원문 정규식 `title.match(/.*?[.?!]/)` |
| 7 | **Gmail** | 3건을 한 통으로 발송 | Gmail OAuth 자격증명 필요 |

### 검증 결과 (1차 문서·요금 페이지 대조)

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 쓰레드 RSS 지원 | RSS.app에 **전용 "Threads RSS Feed" 페이지**가 있다. "Follow any Threads profile via RSS — no Meta account needed", 공개 프로필 대상 | rss.app/rss-feed/create-threads-rss-feed |
| 요금·한도 | Basic **$8.32/월(연 결제)**: 피드 15개 · **피드당 25개 글** · **60분 갱신**. Developer $16.64(피드 100·50개·15분), Pro $83.32. **7일 무료체험**(Basic 수준, 카드 불필요) | rss.app/pricing |
| 원문의 "25개씩" | Basic의 **피드당 25개** 한도와 일치 — 메일 25통은 플랜 한도 때문이었다 | 위 두 값 대조 |
| RSS.app 과거 이력 | 2024-11 무렵 무료 피드가 유료화되며 **기존 피드가 작동을 멈춘** 사용자 후기가 있다 | threads.com/@sinisterpixel/post/DChvgVyoLcW |
| n8n 쪽 | Schedule Trigger·RSS Read·Edit Fields·Limit·Code·Gmail 모두 기본 노드. Community Edition 셀프호스트 무료 | docs.n8n.io · n8n.io/pricing |

### 원문과 문서가 다른 점 / 주의

1. **"실시간"이 아니다** — Basic 갱신 주기는 60분이다. 15분이 필요하면 Developer 플랜.
2. **RSS.app은 제3자 스크래퍼다** — Meta 공식 경로가 아니므로 쓰레드가 구조를 바꾸거나 피드 생성을 막으면 **조용히 끊긴다**. n8n의 Error Trigger → 메일/Slack 알림을 반드시 붙인다.
3. **비로그인 크롤링 오류와 혼동 금지** — 원문 답글에 "비로그인 상태에서 크롤링 오류" 경험담이 있고 작성자는 "자동 로그인 상태라 문제 없었다"고 답했다. RSS.app 경로는 로그인과 무관하지만, 로그인이 필요한 다른 스크래퍼와 같은 문제로 묶어 읽으면 안 된다.
4. **본문 재배포 금지** — 메일 본문은 쓰레드 원문 텍스트다. 뉴스레터 전재는 저작권 문제가 되므로 **개인 수집·요약용**으로만.

## 에이전트 적용 방안

**왜 유용한가** — "매일 아침 같은 계정 몇 개를 눈으로 확인하는" 일은 자동화 비용이 가장 낮고 효과가 즉시 보인다. 소스만 바꾸면 같은 배선이 유튜브 RSS·블로그 RSS·공지 RSS에 그대로 쓰인다.

| 단계 | 할 일 | 산출물 |
|---|---|---|
| 0 | 감시할 소스 1~3개를 정한다(공개 프로필·공개 피드만) | 소스 목록 |
| 1 | RSS.app에서 피드 생성 → 7일 무료체험으로 갱신 주기·항목 수 확인 | 피드 URL |
| 2 | n8n에 6노드 배선, **Limit을 먼저 넣고** 테스트는 수동 실행 | 워크플로 1개 |
| 3 | Gmail 대신 Slack/웹훅 노드로 바꾸면 `control-room` 대시보드에 바로 뜬다 | 알림 경로 |
| 4 | Error Trigger + "0건 수집" 알림 추가 | 실패 감지 |
| 5 | 2주 뒤 "메일을 실제로 여는가"로 유지/폐기 판단 | 판단 기록 |

- **난이도 ★★☆** — 계정 2개(RSS.app·Gmail OAuth) + 노드 6개. 처음이면 1~2시간.
- **비용** — RSS.app Basic $8.32/월(연 $99.84) + n8n 셀프호스트 0원. **읽지 않는 메일이면 월 8달러를 버리는 것**이므로 2주 판정 규칙을 먼저 정한다.
- **응용** — `Limit` 대신 `If`로 키워드 필터를 넣으면 "경쟁 계정의 신제품 글만" 받는 모니터링이 된다.
- **하지 말 것** — 비공개 계정 수집, 피드 본문 재배포, 테스트 주기를 운영 주기로 남겨 두기.

## 참고 링크

- 원문 — https://www.threads.com/@ai.winey_ny/post/DHlE-0bSlxG
- 전문 튜토리얼(GPTers) — https://www.gpters.org/nocode/post/n8n-threads-post-automatic-z3JInXVSvOmrcM4
- RSS.app Threads 피드 — https://rss.app/rss-feed/create-threads-rss-feed
- RSS.app 요금 — https://rss.app/pricing
- n8n 기본 노드 문서 — https://docs.n8n.io/
- n8n 요금(Community 무료) — https://n8n.io/pricing/
- RSS.app 무료 피드 중단 후기 — https://www.threads.com/@sinisterpixel/post/DChvgVyoLcW
- 이 아카이브의 연결 문서 — [아침 글감 파이프라인](2026-12-03-morning-topic-rss-pipeline.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 피드가 조용히 끊기는 실패 — Error Trigger·마지막 성공 시각 감시
- 🤝 함께 쓰기 (0.8): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 같은 RSS 수집 구조 — 쓰레드 대신 트렌드·뉴스 피드로 바꾼 아침 파이프라인
- 🤝 함께 쓰기 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — n8n을 개인 비서 실행 엔진으로 쓰는 관점
- ↔️ 비교/대안 (0.3): [셀프호스트 웹 변경 감지 — changedetection.io](2026-12-03-changedetection-selfhost.md) — RSS가 없는 페이지는 변경 감지 도구가 대안

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 같은 'RSS를 긁어 한 통/한 장으로' 패턴 — 소스와 출력만 다르다
- 🤝 이 문서와 함께 쓰기 (0.7): [노션 명단 98명에게 개별 메일 — 루프·플래그로 멱등하게](2026-12-03-notion-batch-personal-mail.md) — 같은 Gmail 발송 계열 — 다이제스트는 1통, 여기는 1인 1통
- 🤝 이 문서와 함께 쓰기 (0.7): [퇴근 일지 자동 작성 — 메일·일정·커밋을 하루 한 장으로](2026-12-03-worklog-mail-calendar-commit.md) — 같은 n8n 6~8노드 패턴 — 소스만 메일·일정·커밋으로 바뀐다

<!-- GRAPH_LINKS_END -->
