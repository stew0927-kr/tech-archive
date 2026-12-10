# HTML 갤러리 보드 — 카드뉴스·이미지 세트를 번호 붙은 한 화면으로 검수하기

<!-- relations
relations:
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-30-claude-shorts-reels-guide.md
    weight: 0.8
    note: 폴더 셋·프롬프트 셋으로 뽑은 결과물을 사람이 승인하는 단계에 그대로 끼워 넣는 검수 뷰
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: shorts-pipeline이 쏟아내는 씬·카드 PNG 세트를 '몇 번'으로 지칭하는 검수 창구
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md
    weight: 0.7
    note: 자동화의 병목은 검수자 책상 — 보드는 검수 왕복(클릭·지칭)을 줄이는 쪽의 도구
  - type: alternative
    target: ../00-threads-automation-inbox/2026-12-04-visual-regression-playwright.md
    weight: 0.3
    note: 픽셀 회귀(기계 비교) vs 사람 눈 보드(의미 판단) — 같은 '화면 검수'의 다른 층
-->

**날짜** 2026-12-10 · **태그** `#HTML보드` `#갤러리보드` `#카드뉴스` `#검수` `#피드백루프` `#ClaudeCode` `#Codex` `#shorts-pipeline` `#프롬프트패턴`

**한 줄** 카드뉴스·슬라이드처럼 이미지가 여러 장 나오는 작업은 결과 폴더를 열어보는 대신 **번호가 붙은 HTML 갤러리 보드 한 장**으로 띄우게 하면, 장수 확인·버전 비교·"3번 카드 고쳐줘" 지칭이 한 화면에서 끝난다 — 원문 팁은 한 줄이지만 실제 이득은 **보드 규격(번호 배지·파일명 라벨·버전 행·고정 썸네일 폭·외부 CDN 없음)을 프롬프트에 박아 넣을 때** 나온다 · **읽을 때** 클로드 코드·코덱스로 카드뉴스·슬라이드·씬 이미지 세트를 만들고 사람이 검수해야 할 때, 수정 지시를 파일명 대신 번호로 주고 싶을 때, 같은 세트의 v1·v2를 나란히 비교해야 할 때

## 원본 질문 & 캡처

- **출처**: Threads [`@ai_tusol`](https://www.threads.com/@ai_tusol) 게시물 + 댓글 [`@calmtiger_`](https://www.threads.com/@calmtiger_) (2026-12-10 11:41 KST 캡처, 게시물·댓글 모두 '7시간 전' 표기 → 게시 시각은 04시대 추정)
- **개별 게시물 URL은 캡처에 없어 미확인**이다. 프로필 두 곳은 2026-12-10 접속 확인. 아래 인용은 캡처에서 옮긴 원문이다.
- 캡처 파일은 폰 상단바·개인 화면이 함께 찍혀 있어 저장소에 넣지 않는다. 보드 그림에 해당하는 정보는 아래처럼 텍스트로만 옮긴다.

원문:

> 클로드 코드나 코덱스로 카드뉴스 만드시는 분들
> 그냥 만들고 폴더 들어가서 확인하지 말고
> 무조건 "갤러리 보드로 html 띄워줘" 라고 해보세요
> 삶이 편해지실겁니다
> — @ai_tusol

> 카드마다 번호까지 붙여서 띄워달라고 하면 수정 시킬 때 "3번 카드 고쳐줘" 하고 바로 말할 수 있어요
> — @calmtiger_

캡처에 실제로 찍힌 보드의 모양(이 문서에서 '보드'라고 할 때의 기준):

| 관찰한 것 | 값 |
|---|---|
| 행 구성 | 가로 1행에 8장, 세로 3행 = **24칸** |
| 행 라벨 | `deck-25-mistake-v1` · `-v2` · `-v3` — **행이 곧 버전** |
| 카드 번호 | 각 카드 좌상단에 `01`~`08` 배지 |
| 카드 라벨 | 카드 아래 `01-cover` `02-painpoint` `03-promise` `04-insight` `05-proof` `06-comparison` `07-twist` `08-cta` |
| 배경 | 어두운 배경 + 카드 테두리, 카드 그림자는 없음 |

즉 원문의 "갤러리 보드"는 **번호 배지 + 파일명 라벨 + 버전 행** 세 가지가 한 화면에 있는 HTML 한 장이고, 폴더 안의 PNG를 그대로 `<img>`로 물린 것이다.

## 기술 핵심 요약

### 1) 폴더 검수가 비싼 이유 — 비용은 네 가지다

카드뉴스 한 세트는 보통 8~10장, 버전이 2~3개면 20~30개 파일이 된다. 폴더(탐색기·Finder·`ls`)로 확인할 때 드는 비용은 이미지 품질이 아니라 **왕복**이다.

1. **열기 비용** — 8장 확인에 8번 연다(미리보기 앱이 다음 파일로 넘겨주더라도 창 전환은 3~4번).
2. **순서 비용** — 파일명 정렬이 곧 이야기 순서라는 보장이 없다. `card_final_v2 (1).png`가 섞이면 순서를 사람이 다시 세운다.
3. **비교 비용** — v1과 v2의 3번 카드를 비교하려면 창을 오가며 기억으로 대조한다.
4. **지칭 비용** — 에이전트에게 수정을 시킬 때 부를 이름이 없다. "빨간 배경에 '오해는 판사의 일' 들어간 카드"처럼 설명하게 되고, 그 설명이 틀리면 엉뚱한 카드가 고쳐진다.

보드는 4번을 **번호 하나**로, 1~3번을 **스크롤 한 번**으로 바꾼다. 원문이 "삶이 편해진다"고 말한 실체가 이것이다.

### 2) 보드가 갖춰야 하는 다섯 요소

| 요소 | 규격(권장) | 없으면 생기는 일 |
|---|---|---|
| **번호 배지** | 카드 좌상단, `01`부터 0패딩 2자리 | 지칭이 설명문이 된다 |
| **파일명 라벨** | 카드 아래 작게, 원본 파일명 그대로 | 번호↔파일 대응을 사람이 다시 찾는다 |
| **버전 행** | `v1`·`v2`·`v3`를 세로로, 각 행은 왼쪽에 버전 라벨 | 버전 비교가 창 오가기가 된다 |
| **고정 썸네일 폭** | 220px 안팎, 1280px 화면에서 8장이 한 줄 | 장마다 크기가 달라 비교가 안 된다 |
| **단일 파일·상대 경로** | `board.html` 하나, 외부 CDN·웹폰트 없음 | 오프라인·`file://`에서 깨진다 |

추가로 넣으면 좋은 것: 카드 클릭 시 원본 크기로 열기(썸네일로는 작은 글씨가 안 보인다), 행 머리에 장수 표시(`8장` — 카드가 빠졌는지 바로 보인다), 수정한 카드에 `수정` 배지.

### 3) 왜 파일명 번호가 아니라 '표시 번호'인가

파일명은 재생성 과정에서 바뀌기 쉽다(슬러그 변경, 버전 접두, `(1)` 중복). 대화에서 사람이 부르는 것은 "3번"이므로, 보드에는 **카드 순서에 고정된 `data-card` 값**을 두고 파일명은 옆에 라벨로 붙인다. 수정 후 재생성해도 3번은 3번이다. 댓글의 "3번 카드 고쳐줘"가 성립하는 조건이 이것이다.

### 4) 한계

- **썸네일 해상도** — 220px 폭에서는 12px 이하 본문·오탈자·자간이 안 보인다. 클릭 확대나 원본 확인이 한 번은 필요하다.
- **판정은 대신하지 않는다** — 보드는 "무엇이 어디에 있는지"를 보여줄 뿐 "무엇이 좋은지"는 사람 몫이다. 검수 시간이 줄어드는 것이지 미적 판단이 자동화되는 것이 아니다.
- **보드 자체가 틀릴 수 있다** — 카드가 빠지거나 다른 버전 파일이 물리면 보드가 거짓말을 한다. 행 머리의 장수 표시와 라벨로 대조한다.
- **모바일에서는 가로 스크롤** — 폰으로 보드만 열면 8장이 한 화면에 안 들어온다. 보드는 PC(또는 넓은 창) 기준 도구다.
- **원문에 수치가 없다** — 검수 시간이 몇 분 줄었다는 측정은 원문·댓글에 없다. 이득은 구조에서 오는 것이고, 얼마인지는 내 작업에서 재야 한다.

## 에이전트 적용 방안

### 1) 최소 프롬프트 (원문 그대로 쓰는 버전)

```
카드 다 만들었으면 폴더 말고 갤러리 보드로 html 띄워줘. 카드마다 번호도 붙여서.
```

이 한 줄로도 보드는 나온다. 다만 규격을 안 주면 실행마다 배치·번호 형식이 달라져서, 다음부터는 아래처럼 박아 쓰는 편이 낫다.

### 2) 규격을 박은 프롬프트 (권장)

```
카드 세트 다 만들었으면 results/board.html 하나로 갤러리 보드를 만들어줘.
- 카드마다 좌상단에 01부터 두 자리 번호 배지
- 카드 아래에 원본 파일명 라벨
- 버전별로 한 행 (v1, v2 …), 행 머리에 버전명과 장수
- 썸네일 폭 220px 고정, 한 행 8장, 넘치면 다음 줄
- 카드 클릭하면 원본 크기로 새 탭
- 외부 CDN·웹폰트 금지, 이미지는 board.html 기준 상대 경로, 파일 하나로 완결
- 끝나면 board.html 경로와 '총 몇 장 / 몇 버전'만 보고 (브라우저는 내가 연다)
```

마지막 줄이 중요하다. 에이전트가 브라우저를 직접 열어 확인하려 들면 토큰과 시간이 더 나가고, 정작 사람이 볼 화면은 안 생긴다. **보드는 사람이 여는 파일**로 끝내게 한다.

### 3) 수정 루프 — 번호로 지시하고, 버전으로 남긴다

```
보드 3번 카드만 고쳐줘. 헤드라인이 두 줄로 넘쳐서 하단이 잘렸어. 한 줄로 줄이고
말줄임은 쓰지 마. 다른 카드는 건드리지 말고, 고친 결과는 v2 행으로 새로 추가해서
3번에 '수정' 배지 붙여줘. board.html도 다시 만들어줘.
```

- **이전 버전 행은 지우지 않는다.** v1·v2가 같이 있어야 "무엇이 바뀌었나"를 나란히 본다.
- 번호는 세트 안에서 고정, 버전이 바뀌어도 같은 카드는 같은 번호.
- 카드 파일명은 재생성 때도 **바꾸지 않는다**(지칭과 git 이력이 끊긴다).

### 4) 보드 골격 (복붙용, 카드 정의 배열만 고친다)

```html
<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>deck — gallery board</title>
<style>
 body{margin:0;padding:24px;background:#0f0f12;color:#e8e8ee;font:14px/1.5 -apple-system,"Malgun Gothic",sans-serif}
 .row{margin-bottom:26px}.row-head b{font-size:13px}.row-head span{color:#8b8b98;font-size:12px;margin-left:8px}
 .grid{display:grid;grid-template-columns:repeat(auto-fill,220px);gap:12px}
 .card{position:relative;background:#17171c;border:1px solid #2a2a32;border-radius:8px;overflow:hidden;color:inherit;text-decoration:none}
 .card img{display:block;width:100%;height:275px;object-fit:cover}
 .num{position:absolute;top:6px;left:6px;min-width:26px;height:22px;padding:0 6px;border-radius:4px;background:#ff4d4d;color:#fff;font:700 12px/22px sans-serif;text-align:center}
 .flag{position:absolute;top:6px;right:6px;padding:0 6px;height:20px;border-radius:4px;background:#2f6f4f;color:#dff5e7;font:700 10px/20px sans-serif}
 .label{padding:6px 8px;font-size:11px;color:#8b8b98;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style></head><body>
<div id="rows"></div>
<script>
// file은 board.html 기준 상대 경로. 카드가 늘면 이 배열만 고친다.
const CARDS = [
  { v: 1, n: 1, file: 'cards/01-cover.png',     label: '01-cover.png' },
  { v: 1, n: 2, file: 'cards/02-painpoint.png', label: '02-painpoint.png' },
  { v: 1, n: 3, file: 'cards/03-promise.png',   label: '03-promise.png' },
  { v: 2, n: 3, file: 'cards/03-promise.png',   label: '03-promise.png', flag: '수정' }
];
const root = document.getElementById('rows');
for (const v of [...new Set(CARDS.map(c => c.v))].sort((a, b) => a - b)) {
  const list = CARDS.filter(c => c.v === v).sort((a, b) => a.n - b.n);
  const sec = document.createElement('section'); sec.className = 'row';
  sec.innerHTML = `<div class="row-head"><b>deck-v${v}</b><span>${list.length}장</span></div>`;
  const grid = document.createElement('div'); grid.className = 'grid';
  for (const c of list) {
    const a = document.createElement('a');
    a.className = 'card'; a.href = c.file; a.target = '_blank'; a.dataset.card = c.n;
    a.innerHTML = `<img src="${c.file}" alt="${c.label}">` +
      `<span class="num">${String(c.n).padStart(2, '0')}</span>` +
      (c.flag ? `<span class="flag">${c.flag}</span>` : '') +
      `<div class="label">${c.label}</div>`;
    grid.appendChild(a);
  }
  sec.appendChild(grid); root.appendChild(sec);
}
</script></body></html>
```

2026-12-10 로컬에서 카드 3장·버전 2행으로 돌려 **행 2개, v1 3장(`01`~`03`), v2 1장(`03`+`수정`), 이미지 상대 경로 전부 존재, 외부 URL 0건**까지 확인했다(브라우저 렌더가 아니라 DOM 스텁으로 스크립트만 실행한 검증 — 레이아웃은 화면에서 확인해야 한다).

### 5) 내 작업에 붙이는 곳

| 작업 | 보드에 올리는 것 | 얻는 것 |
|---|---|---|
| **shorts-pipeline** | 씬·카드 PNG 세트(버전별 행) | "3번 씬 자막 위치" 처럼 번호로 지시, 렌더 전 검수 |
| **campo UI 검수** | 기기 스크린샷 묶음 + 항목별 수정 목록 | 스크린샷을 한 장씩 열던 왕복 제거, 수정 목록의 항목 번호와 화면 번호를 맞춤 |
| **카드뉴스·발표자료** | 카드/슬라이드 PNG | 표지~CTA 흐름을 한눈에, 버전 비교 |
| **확통 문제집·개념서 PDF** | 페이지를 PNG로 뽑았을 때만 | 페이지 연속성이 중요하면 PDF 뷰어가 낫다 — 보드는 '고를 때' 쓰는 도구 |

에이전트 쪽 규칙으로는 `CLAUDE.md`에 한 줄이면 된다.

```
이미지 산출물이 3장 이상이면 results/board.html 갤러리 보드를 함께 만든다 (번호·파일명 라벨·버전 행, 외부 CDN 금지).
```

### 6) 지키는 선

- `board.html`은 **산출물이 아니라 검수 도구**다. 배포·커밋 대상에 넣지 않고, 필요하면 `.gitignore`에 둔다.
- 보드는 로컬 파일을 상대 경로로 물린다. 외부에 올리거나 링크로 공유하지 않는다(카드 원본이 함께 나간다).
- 보드가 보여주는 것은 '무엇이 있는가'다. 게시·배포 판단은 사람이 한다 — 검수 병목 문서와 같은 이유다.

## 참고 링크

- Threads @ai_tusol 프로필: https://www.threads.com/@ai_tusol (개별 게시물 URL 미확인)
- Threads @calmtiger_ 프로필: https://www.threads.com/@calmtiger_
- 같은 문제의 다른 해법(공개 사례, 2026-12-10 검색으로 확인): 카드뉴스 파이프라인들이 출력 폴더에 `contact-sheet.png`·`thumbnail-sheet.png` 같은 **한 장짜리 접합 이미지**를 두는 경우가 있다 — 예: https://github.com/AIjunja/Auto-card-news (정적 이미지, 비교만 가능) vs 이 문서의 HTML 보드(번호·클릭 확대·버전 행)
- 카드뉴스 생성 스킬 사례: https://github.com/greeun/card-news-harness (PNG를 멀티모달로 평가한 뒤 사람 미적 승인 게이트를 두는 구조)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](../04-video-and-content-ai/2026-11-30-claude-shorts-reels-guide.md) — 폴더 셋·프롬프트 셋으로 뽑은 결과물을 사람이 승인하는 단계에 그대로 끼워 넣는 검수 뷰
- 🤝 함께 쓰기 (0.7): [자동화 병목 — AI를 앞단에 붙이면 병목은 검수자 책상으로 옮겨간다](../00-threads-inbox/2026-12-02-automation-bottleneck-review-queue.md) — 자동화의 병목은 검수자 책상 — 보드는 검수 왕복(클릭·지칭)을 줄이는 쪽의 도구
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — shorts-pipeline이 쏟아내는 씬·카드 PNG 세트를 '몇 번'으로 지칭하는 검수 창구
- ↔️ 비교/대안 (0.3): [시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)](../00-threads-automation-inbox/2026-12-04-visual-regression-playwright.md) — 픽셀 회귀(기계 비교) vs 사람 눈 보드(의미 판단) — 같은 '화면 검수'의 다른 층

<!-- GRAPH_LINKS_END -->
