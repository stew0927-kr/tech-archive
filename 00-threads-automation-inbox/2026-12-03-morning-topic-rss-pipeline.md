# 아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-threads-rss-mail-digest.md
    weight: 0.7
    note: 같은 'RSS를 긁어 한 통/한 장으로' 패턴 — 소스와 출력만 다르다
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 0건 수집·조용한 차단(UA 없음)은 실패로 처리해야 한다
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 글감 → 쇼츠·카드로 이어지는 콘텐츠 상류
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#RSS` `#GoogleTrends` `#GoogleNews` `#파이썬` `#글감` `#실측`

**한 줄** 구글 트렌드 한국 급상승 RSS(10건)·구글 뉴스 검색 RSS(감시어별 `when:1d`)를 **파이썬 표준 라이브러리만으로** 받아 마크다운 한 장으로 저장하는 30~60분짜리 파이프라인 — 실측 결과 **User-Agent 헤더가 없으면 1,103바이트 "Sorry" 페이지**가 오고, 구글 뉴스 RSS는 **개인·비상업 피드 리더** 용도로만 허용된다 · **읽을 때** 아침에 뉴스 앱을 여러 개 여는 습관을 한 장으로 바꾸고 싶을 때, API 키 없이 수집을 시작할 때

## 원본 질문 & 캡처

- **@aiwork_flow**, 2026-12-02 (5부작 스레드) · https://www.threads.com/@aiwork_flow/post/Dgc0SePmkUI
- 확인값(2026-12-03 화면): 조회 37

**본문(원문 요약)**

> "아침마다 글감 찾으러 뉴스 앱부터 여는 분은 열어보지 마세요. … 스크립트가 먼저 **뉴스 판 한 장**을 만듭니다. 보는 곳은 3군데뿐입니다. 1. 구글 트렌드 한국 급상승 검색어 2. 구글 뉴스 주요 뉴스 15개 3. 미리 적어 둔 단어별 최근 하루 기사 2건씩. 읽는 건 그 한 장뿐이라 **뭘 쓸지 고르는 데만 머리를 쓰게** 되는 것 같습니다."

- **부품 3개(2/5)** — ① 공개 RSS 주소(로그인·API 키 불필요) ② **감시어 10개 안팎** ③ **파이썬 기본 기능만** 쓰는 스크립트 하나 → 마크다운 1장, 파일명에 날짜·시각.
- **고르는 규칙 4개(3/5)** — 여러 매체가 같이 다루는가 / 내 분야로 할 말이 있는가 / **쓰기 전 기사 2곳 이상 교차 확인** / **맞는 게 없으면 그날은 억지로 쓰지 않기**.
- **URL 2개(5/5)** — `trends.google.com/trend…`, `news.google.com/rss/s…?q=클로드+when:1d&hl=ko&gl=KR&ceid=KR:ko` ("`q=` 뒤 단어만 바꾸면 되고 `when:1d`가 최근 하루").

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 12번(원자료 `downloads/threads_auto_2.md`). 이 사례만 **엔드포인트를 직접 호출해 실측**했다. 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 실측 결과 (2026-12-03)

| 엔드포인트 | 결과 | 관측값 |
|---|---|---|
| `https://trends.google.com/trending/rss?geo=KR` | **HTTP 200**, `text/xml`, 19,154 bytes | `<item>` **10건**, `ht:approx_traffic`(예: `100+`), `pubDate` — "Daily Search Trends" |
| `https://news.google.com/rss/search?q=에이전트+when:1d&hl=ko&gl=KR&ceid=KR:ko` | **HTTP 200**, `application/xml`, 110,433 bytes | `<item>` **100건**(상한으로 보임), 각 항목에 `title`·`pubDate`·`source` |
| 같은 URL, **UA를 `Mozilla/5.0`만**으로 | **실패** — 1,103 bytes짜리 **"Sorry…" HTML**(구글 차단 페이지) | **User-Agent 헤더가 사실상 필수** |

### 추가로 확인한 제약

- **저작권 문구** — Google News RSS 응답에 *"made available solely for the purpose of rendering Google News results within a **personal feed reader for personal, non-commercial use**"*. → **사내 배포·재배포·상업적 큐레이션에는 쓰지 말 것.** 개인 아침 루틴은 해당 범위.
- **뉴스 링크는 리다이렉트 형태** — `news.google.com/rss/articles/...`라 **원문 URL·유료 여부가 바로 보이지 않는다.** "기사 2곳 교차 확인" 규칙이 기술적으로도 필요하다.
- **트렌드 RSS는 10건 규모의 일일 목록** — "주요 뉴스 15개"와 역할이 다르다(검색어 급상승 vs 헤드라인).

### 구현 메모

```
06:30  cron/스케줄
  ├─ ① Trends KR RSS        → 급상승 10개
  ├─ ② News KR RSS(헤드라인) → 15개
  ├─ ③ 감시어 10개 × when:1d → 각 2건
  └─→ markdown 저장: brief/2026-12-03-0630.md
        (제목 / 출처 / 시각 / 링크 / "교차 확인 필요" 표시)
```

- `urllib.request`에 **브라우저형 UA**를 넣는다(없으면 "Sorry" 페이지).
- `xml.etree.ElementTree`로 `item/title`·`item/pubDate`·`item/source`만 뽑는다. **외부 패키지 불필요.**
- 감시어별 2건 상한을 코드에서 자른다(안 자르면 100건 × 10단어).
- **0건이면 성공으로 끝내지 말고 알림** — 비로그인 상태에서 조용히 차단되는 경우가 실제로 있다(위 UA 실험).

## 에이전트 적용 방안

**왜 한 장인가** — 정보를 모으는 비용이 아니라 **고르는 비용**이 아침을 잡아먹는다. 목록을 고정하고 상한을 두면 "읽을 것"이 아니라 "쓸 것"을 고르는 상태가 된다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | 감시어 5개로 시작(분야·경쟁사·기술명) | 목록 확정 |
| 1 | 스크립트 1개, 출력은 마크다운 1장(날짜·시각 파일명) | 파일 1개 |
| 2 | UA·파싱·상한·0건 알림 4가지를 먼저 넣는다 | 실패 처리 |
| 3 | 2주간 매일 열어 보고 "쓴 것/버린 것" 표시 | 판단 기록 |
| 4 | 감시어 10개로 확장, 문서 길이 2쪽 넘으면 상한 조정 | 길이 상한 |
| 5 | 잘 쓴 소재는 `shorts-pipeline`·블로그로 넘긴다 | 연결 |

- **난이도 하** — 30~60분. 파이썬 표준 라이브러리만.
- **비용** — 0원.
- **하지 말 것** — RSS 전문 재배포, 유료 기사 우회, "매일 무조건 1건 발행" 규칙(원문 4번 규칙이 그걸 막는다).
- **주의** — 구글 뉴스 RSS는 **개인 피드 리더 범위**다. 팀 공유·뉴스레터 재료로 쓰려면 원문 매체를 직접 구독하거나 각 매체의 RSS·API를 쓴다.

## 참고 링크

- 원문(5부작) — https://www.threads.com/@aiwork_flow/post/Dgc0SePmkUI
- Google Trends 일일 트렌드 RSS — https://trends.google.com/trending/rss?geo=KR
- Google News 검색 RSS(최근 1일 예) — https://news.google.com/rss/search?q=%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8+when:1d&hl=ko&gl=KR&ceid=KR:ko
- 이 아카이브의 연결 문서 — [RSS 메일 다이제스트](2026-12-03-threads-rss-mail-digest.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) · [쇼츠 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 0건 수집·조용한 차단(UA 없음)은 실패로 처리해야 한다
- 🤝 함께 쓰기 (0.7): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — 같은 'RSS를 긁어 한 통/한 장으로' 패턴 — 소스와 출력만 다르다
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — 글감 → 쇼츠·카드로 이어지는 콘텐츠 상류

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — 같은 RSS 수집 구조 — 쓰레드 대신 트렌드·뉴스 피드로 바꾼 아침 파이프라인
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — API 키 없이 수집하는 최소 구성(실측 포함)
- 🤝 이 문서와 함께 쓰기 (0.7): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 0건 수집을 성공으로 끝내지 않는 실제 사례(UA 차단)
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [`r.jina.ai/` 한 줄 — 웹을 LLM용 마크다운으로, 요율과 robots를 설계에 넣는다](2026-12-05-jina-reader-webfetch.md) — 1차 수집(RSS)이 있고 그 다음 'RSS에 없는 원문 페이지'를 맡기는 2차 경로다
- 🤝 이 문서와 함께 쓰기 (0.6): [PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling](2026-12-04-pdf-parsing-opendataloader-docling.md) — 수집 파이프라인에 'PDF → 표 구조 보존 마크다운' 단계를 붙이는 자리

<!-- GRAPH_LINKS_END -->
