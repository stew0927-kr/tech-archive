# Spotted in Prod에서 고른 캠포 UI 레퍼런스 7개 — 지도 핀·지도↔리스트·사진 앨범·Liquid Glass 탭·온보딩·경로 애니메이션

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-26-design-skills-5.md
    weight: 0.7
    note: 이 레퍼런스를 클로드 디자인 스킬(impeccable·ui-ux-pro-max·apple liquid glass)에 물려 UI 개선을 시킬 때
  - type: synergy
    target: 2026-11-29-code-structure-for-review.md
    weight: 0.7
    note: 레퍼런스 값을 컴포넌트 상수로 뽑아 상위 모델이 다시 뜯어볼 수 있게 (캠포 앱 코드)
  - type: synergy
    target: 2026-12-01-spottedinprod-agent-workflow.md
    weight: 0.7
    note: 같은 사이트에서 클립을 모으는 절차·함정은 그 문서, 고른 결과가 이 문서
-->

**날짜** 2026-12-01 · **태그** `#campo` `#UI레퍼런스` `#SpottedInProd` `#LiquidGlass` `#바텀시트` `#지도UI` `#온보딩` `#멀티모달` `#클로드코드`

**한 줄** Spotted in Prod에서 캠포 화면에 맞는 클립 7개를 골라 클립 ID·태그·저장 수·기록일·`.mp4` URL까지 확인 — 지도·시트 모션은 정지 캡처가 아니라 6컷 프레임 스트립이나 mp4 자체를 클로드에 넘겨야 재현된다 · **읽을 때** 캠포 앱(지도·바텀시트·사진 길안내·하단 탭·온보딩) UI를 손보기 전에 화면별 참고 모션을 고를 때

## 원본 질문 & 캡처

2026-12-01, 준혁님 지시: "`https://www.spottedinprod.com/clips`에서 캠포 모바일 앱 UI 고도화에 맞는 레퍼런스 클립을 5~7개 찾아 `stew0927-kr/tech-archive`에 정리해 커밋·푸시". 대상 화면은 지도·핀·탐색, 바텀시트·장소 카드, 사진 길안내·갤러리, 하단 탭(Liquid Glass), 온보딩이다.

**사이트 구조(2026-12-01 확인, 로그인 없이 열람 가능)**

| 쓰려는 것 | 주소 형태 | 확인한 값 |
|---|---|---|
| 전체 클립 | `/clips` | 무한 스크롤 그리드(hover 시 영상 재생) |
| 태그별 목록 | `/tags/{kind}/{slug}` | `kind` = `category` · `flow` · `pattern` · `gesture` · `visual` · `design-language` |
| 클립 하나 | `/tags/{kind}/{slug}/{id}` 또는 `/clips/{id}` | 같은 클립이 양쪽으로 열림(651에서 확인) |
| 태그 찾기 | 헤더 `Search` → Global Command Menu | 탭 9개(Category·Users·Jobs·Flows·Patterns·Gestures·Visuals·Design Language·Team Type), 검색어로 태그·앱·클립 동시 조회 |

탐색에 쓴 태그 페이지: `visual/map`(53클립) · `flow/onboarding`(92) · `visual/liquid_glass`(41) · `pattern/bottom_sheet`(73). 태그 슬러그는 소문자+`_`(`liquid_glass`), 없는 슬러그는 빈 페이지로 뜬다.

**주의(수집 중 겪은 것)**: 클립 모달을 5~8초 열어 두면 `Join Spotted in Prod` 가입 유도 모달이 화면을 덮는다. 닫으면 클립 모달까지 함께 닫히므로, 이어 볼 때는 태그 페이지에서 다시 클릭하지 말고 `/clips/{id}`처럼 URL로 바로 열면 된다. 우측 상단 `Download`는 로그인 없이도 **그 클립의 mp4를 그대로 받는다**(아래 표의 mp4 URL과 같은 파일).

**캡처**(전부 `assets/2026-12-01/`, 사이트 화면 캡처 · 카메라 촬영 아님)

| # | 클립 화면 | 모션 프레임 스트립(6컷) |
|---|---|---|
| 1 | ![Bump Places + scratch map](../assets/2026-12-01/sip-1-bump-places-clip.png) | ![프레임](../assets/2026-12-01/sip-1-bump-places-frames.png) |
| 2 | ![Luma City events](../assets/2026-12-01/sip-2-luma-city-events-clip.png) | ![프레임](../assets/2026-12-01/sip-2-luma-city-events-frames.png) |
| 3 | ![Airbnb Map to list](../assets/2026-12-01/sip-3-airbnb-map-to-list-clip.png) | ![프레임](../assets/2026-12-01/sip-3-airbnb-map-to-list-frames.png) |
| 4 | ![Any Distance Animated routes](../assets/2026-12-01/sip-4-anydistance-routes-clip.png) | ![프레임](../assets/2026-12-01/sip-4-anydistance-routes-frames.png) |
| 5 | ![Swatch This View photos album](../assets/2026-12-01/sip-5-swatchthis-album-clip.png) | ![프레임](../assets/2026-12-01/sip-5-swatchthis-album-frames.png) |
| 6 | ![Todoist Bottom tabs](../assets/2026-12-01/sip-6-todoist-bottom-tabs-clip.png) | ![프레임](../assets/2026-12-01/sip-6-todoist-bottom-tabs-frames.png) |
| 7 | ![Spark Onboarding](../assets/2026-12-01/sip-7-spark-onboarding-clip.png) | ![프레임](../assets/2026-12-01/sip-7-spark-onboarding-frames.png) |

프레임 스트립은 각 클립 길이의 8%·25%·42%·58%·75%·92% 지점을 240px 폭으로 이어 붙인 것이다(ffmpeg로 추출, 좌→우 시간 순서).

## 기술 핵심 요약

### 선별 클립 7개 — 확인한 사실

저장 수·기록일은 **2026-12-01 사이트 표기 그대로**다. mp4는 전부 HTTP 206 + `video/mp4`로 응답 확인했고 해상도는 1180×2556(세로).

| # | 클립 · 앱 | 클립 URL | 태그 | 저장 | 기록일 | `.mp4` (길이) |
|---|---|---|---|---|---|---|
| 1 | **Places + scratch map** · Bump | https://www.spottedinprod.com/tags/visual/map/705 | Bottom Sheet · Modal · Map | 1 | January 15th 2026 | https://cdn.spottedinprod.com/clips/4a086608-a8a0-43ca-a0f9-a50aeee4e093.mp4 (12.27s) |
| 2 | **City events** · Luma | https://www.spottedinprod.com/tags/visual/map/495 | Zoom · Map Markers · Map · Cover Art | 10 | July 14th 2025 | https://cdn.spottedinprod.com/clips/a029e8d9-bf7b-43bf-a561-f94fcc1c833b.mp4 (9.23s) |
| 3 | **Map to list** · Airbnb | https://www.spottedinprod.com/tags/visual/map/21 | Navigation · Discovery · Bottom Sheet · List · Expand/Collapse · Scroll · Map | 2 | June 12th 2025 | https://cdn.spottedinprod.com/clips/airbnb-1.mp4 (10.47s) |
| 4 | **Animated routes** · Any Distance | https://www.spottedinprod.com/tags/visual/map/32 | Data Viz · Segmented Control · Map · Animated Path | 11 | June 12th 2025 | https://cdn.spottedinprod.com/clips/anydistance-1.mp4 (8.70s) |
| 5 | **View photos album** · Swatch This | https://www.spottedinprod.com/apps/swatchthis/1035 | Detail View · Expand/Collapse · Zoom · Swipe · Tap · Friendly · Minimal | 9 | October 5th 2026 | https://cdn.spottedinprod.com/clips/curation-73.mp4 (8.23s) |
| 6 | **Bottom tabs** · Todoist | https://www.spottedinprod.com/tags/visual/liquid_glass/651 | Navigation · Bottom Tabs · Liquid Glass · System | 19 | September 16th 2025 | https://cdn.spottedinprod.com/clips/65cca4d0-eb41-45ba-bcec-2a61e03f9a17.mp4 (7.60s) |
| 7 | **Onboarding** · Spark | https://www.spottedinprod.com/tags/flow/onboarding/847 | Splash Screen · Onboarding · Carousel · Card Stack · Rail · Tap · Cards · Friendly · Colorful · Warm | 49 | February 5th 2026 | https://cdn.spottedinprod.com/clips/0971d43b-88b3-46d7-b4d6-8c7d3b6f8136.mp4 (14.90s) |

`Saved by`에 찍힌 실명·아바타는 여기에 옮기지 않았다(타인 식별 정보).

### 영상에서 실제로 확인한 동작

**1. Bump — Places + scratch map (12.27s)**
- t≈1s: 지도 위에 "About your scratch map" 안내 시트 — 히어로 이미지 + 번호 매긴 기능 3줄(`Scratch like a pro` / `Works offline` / `Visibility info`) + `See less detailed view` 버튼.
- t≈3s: 라이트 지도, 사용자 핀 카드가 하단에 떠 있음(`Raffi — places`, 아바타), 상단 중앙 `Non-friends view` 토글.
- t≈5~7s: 시트가 화면 끝까지 올라오며 **검색창 + 큰 제목(`Raffi — places` 99) + 장소 리스트**(이모지 아이콘 · 파란 제목 · 회색 주소 보조줄 · `✓ has been` 배지 · 방문 횟수).
- t≈9~11s: 같은 시트를 닫고 지도로 복귀, 마지막에 안내 시트 재등장.
- 요점: **지도 → 같은 내용의 전면 리스트 → 지도**가 끊김 없이 이어지고, 리스트 행이 "아이콘+제목+주소+상태 배지" 4단으로 고정돼 있다.

**2. Luma — City events (9.23s)**
- 다크 지도에서 줌인만으로 이벤트 마커가 드러난다. 마커는 **포스터 썸네일 카드**(둥근 사각 이미지 + 작은 배지), 카드 아래에 행사명이 붙고 `+N more`로 묶인 클러스터가 함께 뜬다.
- 줌 레벨이 올라가면 클러스터가 풀리면서 개별 포스터로 바뀐다(t≈1s 광역 → t≈9s 거리 단위).
- 하단은 **글래스 5탭 바**(홈·나침반형·+·하트·말풍선), 좌상단 뒤로가기 원형 버튼.
- 요점: 캠포 축제 56장 데이터를 **지도 위 포스터 마커**로 쓰는 방식의 실제 사례.

**3. Airbnb — Map to list (10.47s)**
- 상단에 각진 그림자 있는 검색 필드(`Where to?` + 조건 3줄)와 우측 필터 원형 버튼, 그 아래 카테고리 칩 가로 레일(선택 칩만 밑줄).
- 지도 위 **가격 핀**(흰 알약 라벨 + 점) → 핀을 누르면 하단에 **사진 히어로 카드 시트**(둥근 모서리, `Guest favorite` 배지, 사진 페이지 점, 제목·별점·거리·날짜·가격)가 올라온다.
- 카드 우하단에 **`Map | list` 토글 알약**이 떠 있고, 시트를 올리면 리스트/내리면 지도로 전환.
- 하단 글래스 탭(Explore·Wishlists·Trips·Messages·Profile) — 활성 탭만 색.
- 요점: "지도 ↔ 리스트"를 **별도 화면 이동 없이 한 시트로** 처리하는 표준형.

**4. Any Distance — Animated routes (8.70s)**
- 다크 지도 위로 **경로 선이 그려지듯 진행**한다(도시 경계·이동 궤적이 순차적으로 채워짐). 아래쪽엔 같은 데이터의 스텝 라인이 같이 그려진다.
- 중간에 글래스 세그먼트 컨트롤(`This Week / Chicago / Kenmore / Valparaiso`)로 데이터셋을 바꾸면 지도·차트가 함께 갱신.
- 요점: **경로 드로잉 애니메이션**(MapLibre `line-dasharray`/`line-gradient` 진행)과 차트 동기화.

**5. Swatch This — View photos album (8.23s)**
- 앨범이 **종이 책**처럼 닫혀 있다가 표지가 열리며 4-up 사진 그리드 페이지가 나온다. 페이지 우하단 `1 / 3` 카운터, 옆으로 넘기면 `2 / 3`, `3 / 3`.
- 사진마다 캡션(촬영일)이 종이 여백에 인쇄된 느낌. 마지막에 `Collection` 화면(탭 `Colors / Albums / All photos`, 인용문, 파스텔 앨범 카드 + `Create Album`).
- 요점: **사진 묶음을 "앨범 한 권"으로** 다루는 발상 — 캠포 사진 길안내의 지점별 사진 묶음에 그대로 옮길 수 있다.

**6. Todoist — Bottom tabs (7.60s)**
- 하단에 **떠 있는 글래스 바**: 4개 탭(오늘·예정·둘러보기·검색)이 한 덩어리, 그 오른쪽에 분리된 **원형 검색 버튼**. 활성 탭은 빨간 알약으로 차오르고 나머지는 아이콘+작은 라벨.
- 탭을 누르면 화면이 바뀌고 알약 하이라이트가 이동(t≈1s Today → t≈2s Upcoming → t≈4s 검색 시트 → t≈6s Browse).
- 빨간 FAB(+)가 바 위에 떠 있고, 검색 탭에서는 바가 **검색 필드로 변형**된다.
- 요점: 캠포 하단 바에서 "활성 알약 이동 + 바 자체가 다른 모드로 변형" 두 가지만 가져와도 인상이 크게 바뀐다.

**7. Spark — Onboarding (14.90s)**
- t≈0s: 컬러 블롭 스플래시 + 워드마크.
- t≈2~6s: 3장 캐러셀 — 카드 콜라주 일러스트 + 큰 헤드라인(`Learn new things daily` / `Play handcrafted puzzles`) + 한 줄 설명 + 페이지 점 + 하단 `Next` 풀폭 버튼 + 우상단 `Skip`.
- t≈7~10s: 설문 `How did you hear about us?` — 선택지가 **알약 목록**으로 쌓이고, 고르기 전엔 `Next`가 회색 비활성.
- t≈11~14s: 메인 화면(`Today's Theme`)으로 전환, 카드 + `Invite friends` + 원형 화살표.
- 요점: 온보딩을 **가치 3장 → 질문 1장 → 메인**으로 끝내는 길이(약 15초)와, 선택 전 비활성 버튼 규칙.

## 에이전트 적용 방안

### 캠포 화면별 매칭

| 캠포 화면(현재 구현) | 지금 상태 | 가져올 클립 | 가져올 것 |
|---|---|---|---|
| 지도·핀·탐색 (`features/map/MapScreen.tsx`, `CampusMap.tsx`) | MapLibre + 내장/서버 지도, 핀·경로·3D | **2 Luma**, **4 Any Distance** | 포스터형 마커(축제 56장), 줌 레벨별 클러스터→개별 전개, 경로 드로잉 애니메이션 |
| 바텀시트·장소 카드 (`MapChrome.tsx`, `DestinationActions.tsx`) | 목적지 액션 시트 | **3 Airbnb**, **1 Bump** | 시트 안 사진 히어로 + 페이지 점, `지도 ↔ 목록` 토글 알약, 같은 시트로 전면 리스트 전환 |
| 사진 길안내·갤러리 (`photos/PhotoViewerModal.tsx`, `RoutePhotoMarkers.tsx`) | 사진 모달·경로 위 사진 마커 | **5 Swatch This** | 지점별 사진을 "앨범 한 권"으로(4-up + `n / N` 페이지), 표지 열리는 전환, 캡션=촬영일 각인 |
| 하단 탭 (`ui/TabBar.tsx`, `ui/glass.tsx`) | 5탭(논술·축제·지도·길찾기·학교행사·내정보), 라디오 버튼식 눌림 | **6 Todoist** | 떠 있는 글래스 바 + 활성 알약 이동, 검색 탭에서 바가 검색 필드로 변형 |
| 온보딩(첫 실행) | 스플래시 위주 | **7 Spark** | 가치 3장 캐러셀 → 질문 1장 → 메인, 선택 전 `Next` 비활성, 총 15초 |

> 참고: 캠포 하단 바는 코드 기준 **5칸**(`state/model.ts`의 `TABS`)이고, PR #66에서 지도 탭을 뺀 4개 콘텐츠 탭이 Liquid Glass로 개편됐다. Todoist 예시는 4탭+검색 버튼 구성이라 **칸 수를 그대로 베끼지 말고** "알약 이동 + 글래스 블러" 규칙만 가져온다.

### 컴포넌트별 실행 메모

- **`TabBar.tsx`**: 지금은 눌린 버튼이 `translateY: 2`로 들어가고 세로 구분선으로 5구역을 나눈다. Todoist식으로 가려면 (1) 바를 화면 폭 -32pt로 띄우고 `borderRadius 28`·`blur` 레이어, (2) 활성 표시를 배경색 대신 **알약(폭=항목 폭, 높이 36) 이동**으로, (3) 구분선 제거. `accessibilityRole="tab"`/`accessibilityState`는 그대로 두고 시각 레이어만 교체한다.
- **`MapChrome.tsx` / `DestinationActions.tsx`**: Airbnb 카드 구조를 옮길 때 높이 3단(snap 0.18 / 0.55 / 0.92)로 두고, 0.18에서는 지도 위 `지도 | 목록` 알약만, 0.55에서 사진 히어로 + 요약, 0.92에서 목록. 시트 드래그 중에는 카메라 `moveTo`를 멈춰야 지도가 덜덜 떨리지 않는다.
- **`CampusMap.tsx` 마커**: Luma처럼 축제 마커를 `이미지 카드 + 라벨`로 그리려면 MapLibre `SymbolLayer`에 이미지 1장(포스터)과 `text-field`를 붙이고, 줌 z<17은 클러스터(`+N`), z≥17은 개별로 나눈다. 사진 56장은 이미 Supabase에 있으므로 `photoCatalog`의 썸네일 URL을 그대로 마커 이미지로 쓴다.
- **경로 애니메이션(Any Distance)**: `line-gradient`는 `lineMetrics: true`가 필요하고, 진행률은 `setPaintProperty`를 60fps로 갱신하기보다 `requestAnimationFrame` + 250ms 구간 커밋으로 끊는 편이 발열에 낫다(실기기 확인 필요 — 미확인).
- **`PhotoViewerModal.tsx`**: Swatch의 "앨범" 은유는 모달 하나로는 안 되고 **모달 안에 페이지 상태(`page / totalPages`)** 를 두고 좌우 스와이프로 4장씩 넘기는 구조가 필요하다. 사진 4장 = 2×2 고정 그리드, 여백은 종이색(`#F4F0E6` 계열)으로.

### 클로드 코드에 넘기는 방법 (`impeccable` · `apple liquid glass` · `ui-ux-pro-max`)

1. **정지 캡처만 주지 않는다.** 이 사이트 캡처는 "한 프레임"이라 클로드가 카드 레이아웃만 재현하고 **모션·전환을 통째로 빠뜨린다**. 아래 둘 중 하나를 같이 넣는다.
   - mp4를 그대로 넘길 수 있으면 mp4(멀티모달 영상 입력) + "0.0–1.2s 표지 열림, 1.2–3.0s 페이지 넘김" 같은 **구간 서술**.
   - 클로드 코드 세션은 영상 파일을 못 읽는 경우가 많으므로 **프레임 스트립 + 타임스탬프**를 쓴다:
     ```bash
     ffmpeg -ss 1.0 -i clip.mp4 -frames:v 1 f01.png   # 0.8s 간격으로 8~12장
     ```
     이 문서의 `*-frames.png`가 그 예다(6컷, 각 8/25/42/58/75/92% 지점).
2. **지시문에는 "무엇을"보다 "어떤 순서로 어떻게"를 적는다.** 예:
   > 레퍼런스: `sip-3-airbnb-map-to-list-frames.png`(좌→우). 2번째 컷에서 가격 핀을 누르면 하단 카드가 0.35s 스프링으로 올라오고, 카드 안 사진은 좌우 스와이프 3장, 카드 우하단에 `지도 | 목록` 알약이 뜬다. 캠포 `DestinationActions`에 같은 3단 스냅(0.18/0.55/0.92)으로 구현하고, 지도 카메라 애니메이션은 시트 드래그가 끝난 뒤 1회만 실행해라. 스킬: `impeccable`로 여백·타이포 검수, `apple liquid glass`로 시트 상단 블러.
3. **수치는 코드 상수로 뽑게 시킨다.** 반지름·높이·이징을 `theme.ts`/`layout.ts`에 모아 두면 다음 모델이 비교·수정하기 쉽다(→ [`code-structure-for-review`](2026-11-29-code-structure-for-review.md)).
4. **하지 말 것 3개를 명시한다**: ① 레퍼런스 앱의 브랜드 색·로고·문구 복제, ② 칸 수·아이콘 그대로 베끼기(캠포는 5탭), ③ 한 번에 여러 화면 동시 개편(PR 하나에 한 화면).
5. **검증은 실기기 캡처로 받는다.** 시뮬레이터/웹 하네스에서는 글래스 블러·그림자·스크롤 성능이 다르게 보인다. 캠포는 `MapLibre` 네이티브라 Expo Go 불가 → 개발 APK로 확인 후 PR.

### 이 문서의 한계

- 저장 수·기록일·태그는 **2026-12-01 사이트 표기값**이다. 이후 바뀔 수 있고, 클립이 내려가면 `cdn.spottedinprod.com` mp4도 사라진다. 재사용 전에 URL을 다시 확인한다.
- 영상 동작 설명은 6컷 프레임과 그 사이 추정으로 쓴 것이다. 정확한 이징 값·프레임레이트는 원본 mp4를 직접 재생해 확인해야 한다(미확인).
- 클립마다 "어느 iOS 버전에서 찍혔는지"는 사이트에 표시되지 않는다. Liquid Glass 계열은 iOS 26 이상 UI일 가능성이 높지만 **미확인**.

## 참고 링크

- Spotted in Prod 클립 목록: https://www.spottedinprod.com/clips
- 지도 태그: https://www.spottedinprod.com/tags/visual/map
- 온보딩 태그: https://www.spottedinprod.com/tags/flow/onboarding
- Liquid Glass 태그: https://www.spottedinprod.com/tags/visual/liquid_glass
- 바텀시트 태그: https://www.spottedinprod.com/tags/pattern/bottom_sheet
- 캠포 저장소 문서: `apps/app/src/ui/TabBar.tsx` · `features/map/MapChrome.tsx` · `photos/PhotoViewerModal.tsx` (사용자 로컬 클론 기준 `221738c`)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [클로드 디자인 스킬 5종 추가 — 파일 수 제한과 추천기](../02-claude-code-and-mcp/2026-11-26-design-skills-5.md) — 이 레퍼런스를 클로드 디자인 스킬(impeccable·ui-ux-pro-max·apple liquid glass)에 물려 UI 개선을 시킬 때
- 🤝 함께 쓰기 (0.7): ["나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기](2026-11-29-code-structure-for-review.md) — 레퍼런스 값을 컴포넌트 상수로 뽑아 상위 모델이 다시 뜯어볼 수 있게 (캠포 앱 코드)
- 🤝 함께 쓰기 (0.7): [Spotted in Prod — 에이전트 기반 프로덕션 UI·모션 레퍼런스 수집](2026-12-01-spottedinprod-agent-workflow.md) — 같은 사이트에서 클립을 모으는 절차·함정은 그 문서, 고른 결과가 이 문서

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [AI가 "사용자"가 되어 UX를 재는 방식 — 페르소나 에이전트 시뮬레이션](../00-threads-automation-inbox/2026-12-05-ai-ux-simulation-agents.md) — 저쪽은 '다른 앱은 어떻게 생겼나'(레이아웃 레퍼런스), 이 문서는 '내 앱에서 길을 잃나'(행동 측정)
- 🤝 이 문서와 함께 쓰기 (0.5): [시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)](../00-threads-automation-inbox/2026-12-04-visual-regression-playwright.md) — campo UI 레퍼런스와 실제 화면의 간극을 기계로 비교하는 자리

<!-- GRAPH_LINKS_END -->
