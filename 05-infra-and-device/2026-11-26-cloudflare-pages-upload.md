# Cloudflare Pages Direct Upload — 관리자 웹 배포 경로

<!-- relations
relations:
  - type: alternative
    target: 2026-11-27-linux-server-docker-trina.md
    weight: 0.3
    note: 정적 호스팅 vs 서버·도커 — 배포 경로 두 갈래
-->

**날짜** 2026-11-26 · **태그** `#Cloudflare` `#배포` `#정적호스팅` `#Pages`

**한 줄** Cloudflare Pages는 빌드된 admin/dist 정적 호스팅(*.pages.dev), Supabase는 DB·스토리지·인증 — 역할을 나눠야 한다 · **읽을 때** 관리자 웹을 Cloudflare Pages로 배포할 때

## 원본 질문 & 캡처

"클라우드플레어는 뭐야? 수퍼베이스야? 계정과 접근권한은?", "내 cloudflare 계정에 올리면 두 url 모두 하나의 서버로 연결돼 있는 거야? 서로 반영되고?", "가입했어 어떻게 올려?", 이어 "1번부터 페이지가 없어"라고 물었다.

## 기술 핵심 요약

- **역할 구분**:
  - **Cloudflare Pages** = 정적 웹 호스팅(빌드된 `admin/dist`를 올려 `*.pages.dev`로 서빙)
  - **Supabase** = 백엔드 DB·스토리지·인증
  - 둘은 별개 서비스지만 **같은 Supabase를 바라보므로** 데이터는 어느 URL에서 고쳐도 동일하게 반영된다.
- **업로드 절차(2026 개편 UI 기준)**:
  1. `Workers & Pages` → `Create` → **`Continue to Pages`** → `Upload assets`(Direct Upload)
  2. `admin/dist` 폴더를 드래그 앤 드롭
  3. 프로젝트 이름 지정 → 배포
  - 직통 링크: `https://dash.cloudflare.com/?to=/:account/workers-and-pages/create/pages`
- **자주 걸리는 것**:
  - 대시보드 개편으로 `Pages` 메뉴가 바로 안 보인다 → 위 직통 링크 또는 `Build → Compute → Workers & Pages`.
  - **이메일 인증 배너**를 누르지 않으면 배포가 막힌다.
  - 빌드 전에 `admin/.env.local`에 `VITE_SUPABASE_URL`·`VITE_SUPABASE_PUBLISHABLE_KEY`를 넣어야 빈 화면이 안 나온다.
- **같은 URL에 반영되는가**: Pages는 **업로드 시점의 정적 스냅샷**이므로 코드 변경은 재업로드가 필요하고, DB 변경은 재업로드 없이 즉시 반영된다.

## 에이전트 적용 방안

- **control-room / shorts-pipeline Studio**: 정적 프론트는 Pages Direct Upload, 데이터는 Supabase/오라클 API로 분리하는 패턴이 배포가 가장 단순하다.
- **자동화**: `wrangler pages deploy dist --project-name <name>`을 CI(GitHub Actions)에 넣으면 수동 드래그를 없앨 수 있다.
- **비밀값 주의**: `VITE_*` 값은 **브라우저에 노출되는 공개 키**만 넣는다. service role 키는 절대 프론트 빌드에 넣지 않는다.

## 참고 링크

- https://developers.cloudflare.com/pages/
- https://dash.cloudflare.com/?to=/:account/workers-and-pages/create/pages

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?](2026-11-27-linux-server-docker-trina.md) — 정적 호스팅 vs 서버·도커 — 배포 경로 두 갈래

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시](../00-threads-automation-inbox/2026-12-03-airtable-instagram-publish.md) — 이미지·영상은 공개 서버 URL이어야 인스타가 가져간다
- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](../00-threads-automation-inbox/2026-12-03-threads-api-make-publish.md) — 미디어는 공개 URL이어야 한다 — 썸네일을 공개 호스팅에 올리는 선행 작업

<!-- GRAPH_LINKS_END -->
