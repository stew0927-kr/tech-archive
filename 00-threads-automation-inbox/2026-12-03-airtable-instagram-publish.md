# 에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-threads-api-make-publish.md
    weight: 0.8
    note: 같은 Meta 그래프 API — media 컨테이너 → publish 2단계, 공개 URL 미디어
  - type: depends_on
    target: ../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md
    weight: 0.8
    note: 이미지·영상은 공개 서버 URL이어야 인스타가 가져간다
  - type: depends_on
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 제작 파이프라인의 산출물이 콘텐츠 큐로 들어오는 상류
  - type: guards
    target: ../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.8
    note: 게시 승인 상태를 사람이 바꾸는 1단계 — 자동 게시의 안전장치
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#Instagram` `#InstagramGraphAPI` `#Airtable` `#Make` `#콘텐츠캘린더`

**한 줄** Airtable을 **콘텐츠 SSOT(유형·미디어 출처·작성 주체·게시 시각·상태)** 로 두고 Make가 유형별로 분기해 인스타에 게시하는 구조 — 선행 조건은 **Instagram professional 계정 + 연결된 페이지 + Meta 앱**이고, 한도는 **24시간 100건 게시**, 이미지는 **JPEG만**이다 · **읽을 때** 1년치 콘텐츠를 미리 계획해 두고 발행만 자동화하고 싶을 때, "왜 Make에서 인스타 연결이 안 되지"에서 막혔을 때

## 원본 질문 & 캡처

- **@slash.horse**(馬可, 1인 기업), 2025-02-06 (2편) · https://www.threads.com/@slash.horse/post/DFwJyGJhHH6
- 확인값(2026-12-03 화면): 조회 2.6천 · 좋아요 26 · 리포스트 3

**원문 요지(인용)**

> "1년치 게시물을 미리 계획하는 기업용 인스타 자동화" — Airtable을 콘텐츠 관리 DB로 쓰고(게시물 유형: 단일 이미지 / 카루셀 / 다중 이미지 / 릴스, 미디어 출처: 직접 제작 / DALL·E / Canva, 본문: 직접 작성 / AI 생성), Make.com이 유형별로 분기해 예약 시각에 게시.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 5번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 구조

- **Airtable = 콘텐츠 SSOT** — 유형 · 미디어 출처 · 작성 주체 · 게시 시각 · 상태 컬럼.
- **필터/분기** — 이미지 / 카루셀 / 릴스, AI 생성 여부로 나눠 서로 다른 경로.
- **미디어 처리** — 직접 제작물은 Airtable 첨부, 디자인은 Canva 템플릿 → 카루셀·릴스 포맷 변환.
- **Make → Instagram** — 예약 시각에 `POST /<IG_ID>/media` → `POST /<IG_ID>/media_publish`.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 계정 요건 | **Instagram professional(비즈니스/크리에이터) 계정** + 연결된 페이지 필요. 접근 권한(Advanced/Standard)에 따라 토큰 종류가 다르다 | Meta, Content Publishing |
| 게시 흐름 | `POST /<IG_ID>/media`로 컨테이너 생성 → `POST /<IG_ID>/media_publish`. 미디어는 **공개 서버 URL** | 위 문서 |
| 이미지 포맷 | **JPEG만 지원**(MPO·JPS 등 확장 JPEG 불가). 쇼핑 태그·필터 불가 | 위 문서 |
| 카루셀 | 최대 **20개**, 첫 이미지 기준으로 크롭(기본 1:1) | 위 문서 |
| 레이트 리밋 | **24시간 내 API 게시 100건**, 카루셀 1건으로 계산. `GET /<IG_ID>/content_publishing_limit`으로 잔량 확인 | 위 문서 |
| 추가 제약 | 페이지 게시 승인(PPA)이 필요한 페이지에 연결된 계정은 승인 전 게시 불가 | 위 문서 |

### 원문과 문서가 다른 점 / 주의

1. **원문은 "Make가 Airtable과 Instagram을 연결한다"까지만 말한다** — 실제로는 Meta 앱 + IG 비즈니스 계정 + 페이지 연결이 선행돼야 하고, 이 부분이 가장 자주 막힌다.
2. **릴스는 실패율이 더 높다** — 영상 업로드(rupload) + 처리 대기 단계가 있어 이미지보다 오래 걸리고, 처리 실패가 조용히 발생한다. **자동 업로드 후 사람이 게시 버튼**이 안전한 구간이 있다.
3. **반복 문구·해시태그**는 도달이 급락한다. 같은 템플릿을 그대로 돌리면 "자동화했다"는 사실이 독자에게 먼저 보인다.
4. **AI 생성 사실 표시**와 사람 검수를 발행 조건에 넣는 편이 계정 수명에 낫다.

## 에이전트 적용 방안

**3단 분리가 핵심이다** — "제작 파이프라인(shorts) → 콘텐츠 큐(Airtable) → 발행(Make)". 제작과 발행을 붙여 놓으면 하나가 고장 났을 때 둘 다 멈춘다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | Meta 앱 + IG professional 계정 + 페이지 연결 확인 | 계정 요건 |
| 1 | Airtable 스키마: 유형 · 미디어URL · 본문 · 게시시각 · 상태(초안/승인/게시/실패) | 스키마 |
| 2 | 이미지 1건만 수동 게시로 전체 흐름 확인 | 실물 확인 |
| 3 | 카루셀 2~3건 추가, 크롭·순서 확인 | 10건 미만 |
| 4 | 예약 실행 + `content_publishing_limit` 확인 노드 | 24시간 100건 이하 |
| 5 | 실패 목록을 Airtable `실패` 상태로 되돌리고 사람이 판단 | 자동 재시도 1회 상한 |

- **난이도 ★★★** — Airtable 스키마 + Make 시나리오 + Meta 앱·계정 연결. 반나절~1일.
- **비용** — Make 크레딧 + Airtable 무료 티어(레코드 한도 있음).
- **응용** — `control-room`에서 Airtable 상태만 `승인`으로 바꾸면 Make가 게시하는 구조. 대시보드는 "무엇이 대기 중인가"만 보여주면 된다.
- **하지 말 것** — 검수 없이 AI 본문 게시, 릴스까지 완전 무인, 같은 해시태그 세트 반복.

## 참고 링크

- 원문 — https://www.threads.com/@slash.horse/post/DFwJyGJhHH6
- Instagram Platform — Content Publishing — https://developers.facebook.com/docs/instagram-platform/content-publishing/
- Make 요금·크레딧 — https://www.make.com/en/pricing
- 이 아카이브의 연결 문서 — [Threads 자동 발행](2026-12-03-threads-api-make-publish.md) · [쇼츠 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) · [Cloudflare Pages](../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [Cloudflare Pages Direct Upload — 관리자 웹 배포 경로](../05-infra-and-device/2026-11-26-cloudflare-pages-upload.md) — 이미지·영상은 공개 서버 URL이어야 인스타가 가져간다
- 🛡️ 안전장치 (0.8): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) — 게시 승인 상태를 사람이 바꾸는 1단계 — 자동 게시의 안전장치
- 🤝 함께 쓰기 (0.8): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](2026-12-03-threads-api-make-publish.md) — 같은 Meta 그래프 API — media 컨테이너 → publish 2단계, 공개 URL 미디어
- 🔗 필수 선행 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — 제작 파이프라인의 산출물이 콘텐츠 큐로 들어오는 상류

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Meta Muse 운영 — SNS·숏폼·생활 대행 20종과 듀엣·피클·Claude Code 병행 패턴](../07-claude-duet-and-muse/2026-12-12-meta-muse-ops-and-duet-combo.md) — 발행은 공식 API·한도·계정 조건을 확인해야 한다 — 뮤즈의 '연결된 계정 발행'도 같은 제약을 받는다
- 🤝 이 문서와 함께 쓰기 (0.8): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](2026-12-03-threads-api-make-publish.md) — 같은 Meta 그래프 API 계열 — 컨테이너 생성 → publish 2단계 구조가 동일

<!-- GRAPH_LINKS_END -->
