# Spotted in Prod — 에이전트 기반 프로덕션 UI·모션 레퍼런스 수집

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md
    weight: 0.8
    note: Playwright/Playwriter로 로그인 없이 클립 목록·태그·mp4 URL을 수집하는 구조
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md
    weight: 0.6
    note: 수집한 레퍼런스를 Impeccable·UI 디자인 스킬과 함께 시안 개선에 활용
-->

**날짜** 2026-12-01 · **태그** `#SpottedInProd` `#UI레퍼런스` `#모션` `#Playwright` `#Playwriter` `#멀티모달` `#디자인` `#campo`

**한 줄** `spottedinprod.com/clips`는 실제 출시된 iOS 앱의 UI·인터랙션 클립 1,216건 이상을 **로그인·봇 차단 없이** 열람하고 원본 `.mp4`까지 접근할 수 있어 에이전트가 자동 탐색·레퍼런스 수집을 하기 좋다 — 다만 텍스트 스냅샷과 정지 캡처만으로는 모션의 탄성·타이밍을 읽지 못하므로 **핵심 프레임 캡처 또는 멀티모달 영상 분석(`.mp4`)과 함께** 써야 실효성이 난다 · **읽을 때** 에이전트로 앱 UI/모션 레퍼런스를 긁어와 정리할 때, 캠포 등 모바일 앱 인터랙션 시안을 Claude Code에 넘기기 전 참고 자료를 모을 때

## 원본 질문 & 캡처

`https://www.spottedinprod.com/clips` 사이트를 직접 들어가 보고, "에이전트가 여기 둘러보면서 레퍼런스 준비할 수 있을까?"라는 질문에 대한 확인 결과와 활용 설계를 별도 기술 문서로 정리했다.

확인 시점은 2026-12-01이며, 실제 브라우저로 `https://www.spottedinprod.com/clips` 및 상세 모달(`/clips/273`)에 접속해 DOM 구조와 `<video>` 소스를 직접 검증했다.

## 기술 핵심 요약

### 1) 사이트 구조 및 에이전트 접근성 (2026-12-01 실측)

- **규모**: 1,216개 클립 (`1/1216` 기준), 지속 추가
- **인증/차단 여부**: 비로그인 상태에서도 전체 목록, `Search` 검색, 태그 필터, 상세 모달, `Download` 버튼까지 제한 없이 접근 가능
- **클립 상세 페이지(`/clips/{id}`)에서 추출 가능한 메타데이터**:
  - 클립 제목 & 앱 이름 (`by Bump`, `by Ivy` 등)
  - UI 패턴 태그 (`Bottom Sheet`, `Onboarding`, `Profile`, `Streaming`, `Cover Art`, `Skeuomorphism` 등)
  - 업로드 날짜, 제작 팀원 목록, 저장 수 (`saves` — 품질·인기 선별 기준으로 활용 가능)
  - 원본 모션 영상 URL (`<video>` 태그 `src`: `https://cdn.spottedinprod.com/clips/{uuid}.mp4`)

### 2) 에이전트 수집 시 한계

- **텍스트 스냅샷 한계**: `Playwright`/`Playwriter`의 접근성 스냅샷은 텍스트와 버튼 ref만 읽을 뿐, 영상 속 바텀시트가 올라오는 속도·스프링 탄성·블러 전환 같은 **모션 디테일은 전혀 알 수 없다**.
- **정지 스크린샷 한계**: 1장짜리 스크린샷은 시작/중간/끝 중 한 프레임만 잡으므로, 인터랙션 흐름을 이해하려면 최소 2~3개 프레임이나 `.mp4` 자체를 멀티모달 모델에 넘겨야 한다.

## 에이전트 적용 방안

### 1) 2단계 레퍼런스 수집 파이프라인

1. **1단계 — 탐색·선별 (`Playwright` 또는 `Playwriter`)**:
   - 원하는 기능 키워드(`Map`, `Bottom Sheet`, `Onboarding`, `Photo`, `Search` 등)로 검색하고 `Load More`로 후보를 모은다.
   - 각 클립 상세에서 `saves` 수와 태그를 읽어 상위 5~7개만 추리고, 클립 URL + 앱명 + `.mp4` URL을 기록한다.
2. **2단계 — 시각/모션 추출 (멀티모달 + 캡처)**:
   - 정적 레이아웃 참고용은 `browser_screenshot`으로 대표 프레임을 저장한다.
   - 모션/제스처까지 구현에 옮겨야 할 클립은 `.mp4`를 멀티모달 모델(예: Gemini 영상 입력)에 넣어 **"진입 제스처 · 지속시간(ms) · 감속 커브 · 블러/레이어 변화"**를 텍스트 스펙으로 뽑아낸다.
3. **3단계 — 구현 연결 (Claude Code)**:
   - 뽑아낸 인터랙션 스펙과 캡처를 `Impeccable`·`Apple liquid glass` 스킬이 설치된 Claude Code 세션에 레퍼런스로 전달한다.

### 2) 주의할 점

- 사이트가 비로그인·공개 웹페이지이므로 `Playwright` headless로도 충분히 수집 가능하며, 굳이 개인 로그인 세션을 물릴 필요가 없다.
- 레퍼런스 클립의 디자인·에셋을 그대로 복제하지 않고 **레이아웃·모션 패턴 구조**만 참고해 자체 앱(예: 캠포) UX에 맞게 재구성한다.

## 참고 링크

- Spotted in Prod 클립 목록: https://www.spottedinprod.com/clips
- 실측 확인 샘플 클립: https://www.spottedinprod.com/clips/273

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — Playwright/Playwriter로 로그인 없이 클립 목록·태그·mp4 URL을 수집하는 구조
- 🤝 함께 쓰기 (0.6): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md) — 수집한 레퍼런스를 Impeccable·UI 디자인 스킬과 함께 시안 개선에 활용

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [Spotted in Prod에서 고른 캠포 UI 레퍼런스 7개 — 지도 핀·지도↔리스트·사진 앨범·Liquid Glass 탭·온보딩·경로 애니메이션](2026-12-01-spottedinprod-campo-ui-references.md) — 같은 사이트에서 클립을 모으는 절차·함정은 그 문서, 고른 결과가 이 문서

<!-- GRAPH_LINKS_END -->
