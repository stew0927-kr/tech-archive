# Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시

<!-- relations
relations:
  - type: depends_on
    target: ../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md
    weight: 0.8
    note: 미디어는 공개 URL이어야 한다 — 썸네일을 공개 호스팅에 올리는 선행 작업
  - type: synergy
    target: 2026-12-03-airtable-instagram-publish.md
    weight: 0.8
    note: 같은 Meta 그래프 API 계열 — 컨테이너 생성 → publish 2단계 구조가 동일
  - type: guards
    target: ../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.8
    note: 자동 발행의 병목은 생성이 아니라 사람 검수 — 승인 상태일 때만 발행
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 쇼츠 산출물(제목·설명·썸네일)을 쓰레드 카드로 발행하는 하류 단계
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#ThreadsAPI` `#Meta` `#Make` `#SNS발행` `#콘텐츠`

**한 줄** 쓰레드 자동 발행에서 실제로 막는 것은 Make 사용법이 아니라 **Meta 앱 심사(`threads_content_publish` 고급 액세스)와 토큰 수명**이고, 게시는 **컨테이너 생성 → 30초 대기 → publish** 2단계이며, 텍스트 500자·24시간 250건이라는 한도가 있다 — 개인 테스터 계정이면 심사 없이 시작할 수 있다 · **읽을 때** 만든 콘텐츠를 쓰레드에 정기 발행하려 할 때, 발행이 403/400으로 막힐 때

## 원본 질문 & 캡처

- **@robbie_lin_0202**, 2026-04-08 (연속 4편) · https://www.threads.com/@robbie_lin_0202/post/DW49rtbDx21
- 확인값(2026-12-03 화면): 조회 78 · 답글 3 (좋아요 수는 화면에 표시되지 않음)

**원문 요지(인용)**

> "Make.com에서 Threads API를 붙일 때 중요한 건 타이핑이 아니라 **권한 설정과 JSON 형식**" — Meta for Developers 앱 → Threads API 제품 → 권한 `threads_content_publish`·`threads_basic` → 시나리오 `[RSS/Google Sheets] → [Claude/ChatGPT] → [HTTP 모듈]`.

원문이 제시한 글쓰기 규칙(작성자 경험): 이모지로 시작 금지 · "안녕하세요" 금지 · 해시태그 2개 초과 금지 · 첫 문장은 반직관적 훅 · 한 줄 15자 이내 · 끝에 댓글 유도 질문. **이건 검증된 규칙이 아니라 작성자의 문체 취향**이므로 알고리즘 효과의 근거로 쓰지 않는다.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 2번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 호출 구조 (원문 + Meta 문서 대조)

1. **HTTP "Make a request" 모듈**을 직접 쓴다 — Make의 기본 커넥터가 API 변경을 따라오지 못할 때의 우회.
   - Method `POST`, URL `graph.threads.com/v1.0/{threads-user-id}/threads`
   - Query: `media_type=TEXT`, `text={{AI 산출물}}`, `access_token={{장기 토큰}}`
   - Body Type `Raw`, Content-Type `application/json`
2. **2단계 게시** — ① 컨테이너 생성 `POST /{threads-user-id}/threads` → ② `POST /{threads-user-id}/threads_publish`에 `creation_id` 전달.
3. **약 30초 대기** 후 publish — 컨테이너 처리 시간이 필요하다.
4. 확장: Cloudinary/Canva 모듈로 이미지 합성, Midjourney/DALL·E로 배경 생성.

### 검증 결과 (Meta for Developers·Make 요금 페이지)

| 항목 | 문서 확인값 | 비고 |
|---|---|---|
| 게시 흐름 | **2단계**: `/threads` → `/threads_publish`(`creation_id`) | Threads posts 문서 |
| 텍스트 한도 | **500자**. 이모지는 UTF-8 바이트 수로 계산 | 이모지·멀티바이트 문자를 많이 쓰면 실질 한도가 줄어든다(정확한 환산은 미확인) |
| 게시 전 대기 | 컨테이너 처리에 시간이 필요해 **약 30초 후 게시** 권장 | 문서 |
| 미디어 | `image_url`/`video_url`은 **공개 서버 URL**(Threads가 가져간다) | 사설 URL·로그인 필요 URL 불가 |
| 카루셀 | 이미지·영상 최대 **20개**, 최소 2개. 카루셀 1개는 게시 1건 | 문서 |
| 레이트 리밋 | 프로필당 **24시간 롤링 250개 게시** | 문서 |
| 권한·심사 | `threads_basic`(전체 호출 필수) + `threads_content_publish`(게시). **고급 액세스 승인 전에는 앱 테스터 계정에만 게시 가능** | 문서 |
| AI 생성 라벨 | 게시물에 **AI 생성 콘텐츠 라벨**을 붙이는 API 기능이 있다 | 문서 |
| Make 요금 | 크레딧제. **Free 1,000 크레딧/월**, 모듈 1회 실행 ≈ 1크레딧(에러 핸들러·라우터 미계산) | make.com/pricing |
| 호스트 이름 | 원문은 `graph.threads.net`, **현재 문서는 `graph.threads.com/v1.0`** | 신규 작업은 문서 도메인으로 |

### 원문과 문서가 다른 점 / 주의

1. **"무료 1,000회"는 지금 1,000 크레딧**이다(개념은 같다). 폴링·재시도를 넣으면 하루 33회 예산이 금방 준다.
2. **앱 심사가 진짜 관문** — 개인 프로필에 자동 발행하려면 앱을 게시하고 `threads_content_publish` 고급 액세스를 받아야 한다. 테스터(본인 계정)로만 쓸 거면 심사 없이 가능.
3. **장기(long-lived) 토큰**을 써야 한다(단기 토큰은 1시간). 만료 전 갱신 노드를 따로 두지 않으면 어느 날 조용히 401이 난다.
4. **자동 발행량·AI 문체 노출**은 계정 제재 위험이다. Meta 문서 기준 AI 생성 라벨 옵션을 쓰고, **사람 검수 1단계**(예: Notion/Airtable 상태 `승인`일 때만 발행)를 두는 편이 안전하다.

## 에이전트 적용 방안

**적용 지점** — `shorts-pipeline`이 만든 제목·설명·썸네일을 그대로 넣으면 **쇼츠 → 쓰레드 카드 발행**이 된다. 단, 이미지가 공개 URL이어야 하므로 Cloudflare Pages에 썸네일을 올리고 그 URL을 넘기는 구성이 맞다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | Meta for Developers 앱 생성 → Threads API 제품 추가 → 테스터 계정으로만 시험 | 본인 계정 |
| 1 | 장기 토큰 발급·만료일 기록, 갱신용 별도 워크플로 | 만료 30일 전 알림 |
| 2 | 2단계 호출을 HTTP 모듈 2개로 배선(생성 → 30초 Wait → publish) | 실패 시 재시도 1회 상한 |
| 3 | 발행 전 상태 확인(Notion/Airtable `승인`)만 통과시킨다 | **사람이 마지막 버튼** |
| 4 | 발행 후 링크 1건을 실제로 열어 확인 | 실물 확인 |
| 5 | 2주간 도달·팔로우 변화 기록 → 자동 비중 조정 | 판단 기록 |

- **난이도 ★★★** — Meta 앱 생성·권한·토큰·2단계 호출까지 반나절. Make UI 자체는 쉽지만 **API 권한에서 막히는 경우가 대부분**이다.
- **비용** — Make Free 1,000크레딧/월(하루 33회 수준). 하루 1~2건 발행이면 무료로 충분. 유료 플랜은 발행량이 늘었을 때만.
- **하지 말 것** — 앱 심사 없이 다계정 발행, 단기 토큰으로 운영, 검수 없이 LLM 출력을 그대로 게시.

## 참고 링크

- 원문 — https://www.threads.com/@robbie_lin_0202/post/DW49rtbDx21
- Threads API — 게시 문서 — https://developers.facebook.com/docs/threads/posts
- Make 요금·크레딧 — https://www.make.com/en/pricing
- Cloudflare Pages 업로드(공개 URL 확보) — [cloudflare-pages-upload](../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md)
- 이 아카이브의 연결 문서 — [인스타그램 자동 게시](2026-12-03-airtable-instagram-publish.md) · [쇼츠 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [Cloudflare Pages Direct Upload — 관리자 웹 배포 경로](../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md) — 미디어는 공개 URL이어야 한다 — 썸네일을 공개 호스팅에 올리는 선행 작업
- 🛡️ 안전장치 (0.8): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) — 자동 발행의 병목은 생성이 아니라 사람 검수 — 승인 상태일 때만 발행
- 🤝 함께 쓰기 (0.8): [에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시](2026-12-03-airtable-instagram-publish.md) — 같은 Meta 그래프 API 계열 — 컨테이너 생성 → publish 2단계 구조가 동일
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — 쇼츠 산출물(제목·설명·썸네일)을 쓰레드 카드로 발행하는 하류 단계

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시](2026-12-03-airtable-instagram-publish.md) — 같은 Meta 그래프 API — media 컨테이너 → publish 2단계, 공개 URL 미디어
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 발행 갈래의 정본(쓰레드 공식 API)
- ↔️ 비교/대안으로 참조함 (0.3): [노션 명단 98명에게 개별 메일 — 루프·플래그로 멱등하게](2026-12-03-notion-batch-personal-mail.md) — 같은 '명단 → 개인화 발송'을 SNS 게시로 하는 경우와 비교

<!-- GRAPH_LINKS_END -->
