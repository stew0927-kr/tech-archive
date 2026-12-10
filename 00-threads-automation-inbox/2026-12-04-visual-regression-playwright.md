# 시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)

<!-- relations
relations:
  - type: depends_on
    target: ../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md
    weight: 0.7
    note: '브라우저 자동화를 어디에 붙일지'의 다음 질문 — 붙인 뒤 화면이 안 깨졌음을 어떻게 증명하나
  - type: synergy
    target: 2026-12-03-playwright-login-session-handoff.md
    weight: 0.6
    note: 로그인 뒤 화면을 찍으려면 세션을 물려받는 절차가 먼저 — 기준 스크린샷의 전제
  - type: synergy
    target: ../06-tools-and-ui/2026-12-01-spottedinprod-campo-ui-references.md
    weight: 0.5
    note: campo UI 레퍼런스와 실제 화면의 간극을 기계로 비교하는 자리
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#Playwright` `#시각회귀` `#스크린샷` `#SmartUI` `#CI` `#비용`

**한 줄** 비교 엔진은 **Playwright 내장 `toHaveScreenshot()`이 무료**고, 기준 스크린샷은 **테스트 옆에 git으로 커밋**한다 — 단 렌더링이 OS·버전·설정·하드웨어·헤드리스 여부에 따라 달라지므로 **기준을 만든 같은 환경**에서 돌려야 하고, SaaS(SmartUI)의 무료 2,000장은 **평생 총량**이며 PR 체크는 유료 항목으로 보인다 · **읽을 때** UI를 자주 고치는 웹앱(예: campo)에서 "어제랑 뭐가 달라졌나"를 사람 눈으로 매번 볼 수 없을 때

## 원본 질문 & 캡처

- **원문**: @everydev.ai · 2026-11-14 · https://www.threads.com/@everydev.ai/post/Dft8V8Fm05A

> "Visual regression tests that fail on anti-aliasing, shifted banners and dynamic content get ignored fast. **SmartUI by TestMu AI** compares screenshots of web pages, mobile apps, Figma designs and PDFs against approved baselines, and uses Visual AI to filter rendering noise. It has a free plan and works with Playwright, Cypress, Selenium, Appium, GitHub Actions and GitLab CI, plus pull request checks and an Agent Skill for Claude Code and Cursor."

- 계정 성격: 도구 소개·비교를 올리는 **디렉터리형 계정**. **PR 체크와 Agent Skill은 유료 플랜 기능이 섞여 있다**(아래 검증 참조).
- **캡처 없음**(본문 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 5번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 두 층으로 나눠 보면 판단이 쉽다

1. **비교 엔진(무료·내장)** — Playwright Test의 `await expect(page).toHaveScreenshot()`. 첫 실행에 기준 스크린샷(golden)을 만들고, 이후 실행은 픽셀 비교. 파일은 테스트 옆 `*.spec.ts-snapshots/`에 쌓이고 git에 커밋한다.
2. **검토 UI(유료 또는 SaaS)** — 기준 승인/거절, diff 리뷰, PR 상태 체크, 빌드 이력. SmartUI가 이 층을 판다.

```ts
test('campo home', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveScreenshot('home.png', {
    maxDiffPixels: 120,        // 동적 영역 흡수
    animations: 'disabled',    // 애니메이션 중간 프레임 방지
    fullPage: true,
  });
});
```

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| Playwright 내장 | `toHaveScreenshot()` — 첫 실행 시 기준 생성, `--update-snapshots`로 갱신. 파일명에 **브라우저·OS**(`chromium-darwin`)가 들어가 플랫폼별로 따로 저장 | playwright.dev/docs/test-snapshots |
| 결정적 제약 | "렌더링은 **호스트 OS·버전·설정·하드웨어·전원 상태·헤드리스 여부**에 따라 달라진다 → 기준을 만든 **같은 환경**에서 실행하라" | 같은 문서 warning |
| SmartUI 무료 | **2,000장, 평생 1회**(월 갱신 아님), 빌드 이력 1개월, 크로스 브라우저 뷰포트, 안티앨리어싱 보정, Git 연동, NPM/CLI | testmuai.com/pricing |
| SmartUI 유료 | 15,000장 **$199/월(연 결제)**, 월 결제 $269. PDF 비교·Smart RCA·Visual AI·**GitHub App PR 체크**·1년 이력 | 같은 요금표 |
| 무료에 PR 체크? | 요금표에서 **GitHub App PR 체크는 유료 Visual Regression 항목**에 있다. 무료는 "Git integrations"까지 | 같은 문서 대조 — **실제 무료 계정 화면 확인 필요(미확인)** |
| 대안 | 오픈소스 셀프호스트(Argos 등)·SaaS 다수. 비용은 스크린샷 장수 기준 | 시장 조사(개별 가격 **미확인**) |

### 원문과 문서가 다른 점 / 주의

1. 원문의 "free plan … plus pull request checks and an Agent Skill"은 **한 문장에 무료와 유료가 섞여** 있다. PR 체크는 유료 티어 기능으로 보는 것이 안전하다.
2. 무료 2,000장은 **평생 총량**이다. 브라우저 3종 × 페이지 10개 = 30장/회면 66회 실행이면 끝난다. "매 PR 전체 뷰포트"는 금방 소진된다.
3. 픽셀 비교는 **동적 콘텐츠**(날짜, 광고, 애니메이션)에서 쉽게 깨진다. anti-aliasing 보정은 SaaS 기능이고, Playwright 내장은 `maxDiffPixels`·`animations: 'disabled'` 같은 옵션으로 직접 다뤄야 한다.

## 에이전트 적용 방안

**난이도 ★★☆** — Playwright 설치는 10분, **기준을 안정화하는 데** 시간이 든다(폰트·뷰포트·동적 영역 고정). **비용** — 내장만 쓰면 0원. SmartUI는 무료 2,000장으로 시작.

- **campo 웹 UI**: 로그인 후 홈·검색·상세 3화면 × 390/768/1440 3뷰포트 = 9장. PR마다 돌리면 주 5회 → 월 180장. **내장 + git 기준**으로 충분하고, 리뷰 UI가 필요해지면 그때 SmartUI 무료 풀을 쓴다.
- **mini-app**: 페이지가 자주 바뀌므로 "기준 갱신 커밋"을 **사람이 승인하는 절차**로 만든다(자동 `--update-snapshots` 금지).
- **환경 고정**: Windows PC에서 기준을 만들고 GitHub Actions(ubuntu)에서 비교하면 **폰트 때문에 전부 빨간불**이 된다. 기준·실행을 **한 환경(Docker 이미지 또는 ubuntu 러너)** 으로 통일한다.
- **어디에 둘지**: 스크린샷은 `downloads/`(임시)가 아니라 저장소 `tests/__screenshots__/`에 두고, 실패 시 diff 이미지를 아티팩트로 올린다.

## 참고 링크

- 원문 — https://www.threads.com/@everydev.ai/post/Dft8V8Fm05A
- Playwright 스냅샷 — https://playwright.dev/docs/test-snapshots
- SmartUI — https://www.testmuai.com/visual-testing-tool/ · 요금 https://www.testmuai.com/pricing/
- 이 아카이브의 연결 문서 — [Playwright vs Playwriter](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) · [Playwright 로그인 세션](2026-12-03-playwright-login-session-handoff.md) · [campo UI 레퍼런스](../06-tools-and-ui/2026-12-01-spottedinprod-campo-ui-references.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.7): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — '브라우저 자동화를 어디에 붙일지'의 다음 질문 — 붙인 뒤 화면이 안 깨졌음을 어떻게 증명하나
- 🤝 함께 쓰기 (0.6): [Playwright가 로그인에서 막힐 때 — 우회가 아니라 세션을 물려받기](2026-12-03-playwright-login-session-handoff.md) — 로그인 뒤 화면을 찍으려면 세션을 물려받는 절차가 먼저 — 기준 스크린샷의 전제
- 🤝 함께 쓰기 (0.5): [Spotted in Prod에서 고른 캠포 UI 레퍼런스 7개 — 지도 핀·지도↔리스트·사진 앨범·Liquid Glass 탭·온보딩·경로 애니메이션](../06-tools-and-ui/2026-12-01-spottedinprod-campo-ui-references.md) — campo UI 레퍼런스와 실제 화면의 간극을 기계로 비교하는 자리

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 출력 검증 갈래 — 화면 회귀
- ↔️ 비교/대안으로 참조함 (0.3): [HTML 갤러리 보드 — 카드뉴스·이미지 세트를 번호 붙은 한 화면으로 검수하기](../06-tools-and-ui/2026-12-10-html-gallery-board-card-review.md) — 픽셀 회귀(기계 비교) vs 사람 눈 보드(의미 판단) — 같은 '화면 검수'의 다른 층

<!-- GRAPH_LINKS_END -->
