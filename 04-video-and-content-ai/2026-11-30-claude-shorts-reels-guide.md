# learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 브랜드 시트·무음 컷·스토리보드 승인 루프를 shorts-pipeline 단계로 이식
  - type: synergy
    target: 2026-11-29-isom-studio.md
    weight: 0.5
    note: 대화형 편집(글) vs 편 단위 편집기(우리 UI)의 역할 분담
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-11-25-hyperframes-mcp.md
    weight: 0.5
    note: HyperFrames를 클로드 코드에 CLI로 설치하는 길 vs HeyGen MCP 커넥터로 붙이는 길; 라이선스(Apache 2.0) 확인
-->

**날짜** 2026-11-30 (원문 게시 2026-11-28) · **태그** `#shorts` `#릴스` `#claude-code` `#영상편집` `#워크플로우`

**한 줄** 클로드 코드 데스크톱 앱에 폴더 규약(원본 영상/참고자료/내보내기)만 잡아 주면, 도구 5개 설치 → 브랜드 시트 → 스토리보드 승인 → 컷·자막·BGM까지 대화로 끝난다(편집 코드 0줄, 대신 클로드 코드 유료 요금제 전제) · **읽을 때** shorts-pipeline에 촬영본 편집 경로·브랜드 시트·무음 컷·승인 루프를 넣을 때, 또는 PC에서 촬영한 영상 한 편을 빨리 릴스로 뽑을 때

## 원본 질문 & 캡처

`https://learn.bizni.us/learnus-ai-video-editor-guide` — BIZNIUS LEARN:US의 「클로드로 나만의 AI 영상 편집기 만드는 법, 폴더 셋과 프롬프트 셋으로 컷 편집부터 자막까지」(2026-11-28 게시, 카테고리 `클로드 코드 · AI 영상 편집 · 설치 가이드`). 로그인(무료, 카드 등록 없음) 후 전문을 열람했다. 본문은 복사 방지 워터마크 레이어로 덮여 있어서 화면 텍스트 대신 문서 DOM에서 본문과 프롬프트 블록 3개를 그대로 옮겼다. 캡처 이미지는 없음(본문·도구 표·출처 표만).

원문의 문제 설정: "영상을 찍었는데 편집이 남았다" — 프리미어 같은 전문 툴을 배우는 대신, **폴더 이름과 프롬프트 몇 개로 클로드에게 편집을 시키는 작업 환경**을 만드는 것이 목표다.

## 기술 핵심 요약

### 먼저 알아 둘 세 가지 (원문이 직접 단 전제)
1. **클로드 코드는 유료 요금제 전용.** 데스크톱 앱에 클로드 코드가 들어 있어 따로 설치할 필요는 없지만 Pro 이상 구독이 필요하다(문서상 Pro · Max · Ultra · Team · Enterprise).
2. **남의 영상은 허락받은 범위에서만.** 참고 영상은 내 영상이나 사용 허락을 받은 영상, 스타일은 참고만 하고 그대로 베끼지 않는다.
3. **Remotion은 회사 규모에 따라 유료.** 개인·직원 3명 이하 영리 조직·비영리 단체는 무료, 그 밖의 회사는 Company License.

### 7단계 워크플로우

| 단계 | 하는 일 | 끝났다고 보는 기준 |
|---|---|---|
| 00 준비 | 클로드 공식 사이트에서 데스크톱 앱 설치·로그인 → Code 탭 | Code 탭이 열리고 세션을 만들 수 있음 (안 되면 요금제에 클로드 코드 포함 여부 확인) |
| 01 폴더 셋 | `AI Video Editor/` 아래 `원본 영상`·`참고자료`·`내보내기` 3폴더 | 폴더를 열면 세 폴더가 보임 — 클로드는 **이 이름으로** 어디에 무엇을 둘지 구분 |
| 02 폴더 연결 | Code 탭 새 세션 → 입력창 아래 **환경 선택 = Local**, **프로젝트 폴더 = AI Video Editor** | 입력창 아래 줄에 `Local`과 폴더명이 표시됨 |
| 03 도구 5개 설치 | 프롬프트 1 붙여넣기, 클로드가 설치·자체 시험 | 5개 도구 시험 결과를 보고하고 "준비 끝" 응답 |
| 04 브랜드 시트 | 참고 영상 3~5개(또는 내 기존 영상) 링크 → 공통 스타일 분석 → 승인 | 글꼴·색상·자막·컷·모션·음악 항목이 정리된 시트가 나오고 내가 승인 |
| 05 릴스 편집 | 원본 영상 폴더에 파일 넣고 프롬프트 3 | 스토리보드 확인·승인 → `내보내기` 폴더에 mp4 |
| 06 수정 | 실제 편집자에게 말하듯 위치+내용을 함께 지시 | 그 부분만 다시 렌더 / 자주 고치는 건 브랜드 시트에 반영 |

- **권한 모드**: `Manual`(파일 수정·명령 실행 전 매번 확인, 처음에 권장) / `Accept edits`(파일 수정·폴더 생성은 묻지 않고, 그 밖의 명령은 확인). 03단계에서 설치 명령이 많으니 Manual이면 하나씩 허락.
- **브랜드 시트 분석 항목**: ① 글꼴·색상·자막 ② 컷·확대·편집 속도 ③ 모션 그래픽·음악·효과음. "그대로 베끼지 말고 나만의 스타일로"를 프롬프트에 명시한다.

### 설치하는 도구 5개

| 도구 | 하는 일 | 라이선스 | 전제 |
|---|---|---|---|
| **Remotion** | React 코드로 영상을 만든다 — 자막·모션 그래픽을 코드로 그림 | 개인·직원 3명 이하 영리·비영리 무료, 그 외 Company License | Node.js(또는 Bun) |
| **HyperFrames** (HeyGen) | HTML·애니메이션을 MP4로 | Apache 2.0 | Node.js 22 이상, FFmpeg |
| **FFmpeg** | 자르기·붙이기·변환 | LGPL (일부 선택 기능 GPL) | — |
| **Whisper (whisper.cpp)** | 음성 → 텍스트, 자막 생성 | MIT | 소스 빌드(CMake) |
| **yt-dlp** | 영상 주소에서 내려받기 | Unlicense | — |

원문이 직접 단 함정: whisper.cpp는 빌드가 필요하고, 설치가 멈추면 "없는 프로그램부터 먼저 설치해 줘"라고 요청하라고 안내한다.

### 프롬프트 3개 (원문 그대로)

**프롬프트 1 · 편집 도구 다섯 개 설치하고 시험하기**

```
내 영상 편집자가 되어 줘.
내 컴퓨터에 아래 도구를 설치해 줘.

1. Remotion (github.com/remotion-dev/remotion)
2. HyperFrames (github.com/heygen-com/hyperframes)
3. FFmpeg (github.com/FFmpeg/FFmpeg)
4. Whisper (github.com/ggml-org/whisper.cpp)
5. yt-dlp (github.com/yt-dlp/yt-dlp)

도구마다 제대로 실행되는지 시험해 보고, 준비가 끝나면 알려 줘.
```

**프롬프트 2 · 참고 영상에서 편집 스타일 배우기**

```
아래 영상들에서 편집 스타일을 배워 줘.
[인스타그램 링크 1 붙여 넣기]
[인스타그램 링크 2 붙여 넣기]
[인스타그램 링크 3 붙여 넣기]

1. 영상을 하나씩 내 참고자료 폴더에 내려받아 줘.
2. 영상들의 공통 스타일을 분석해 줘.
- 글꼴, 색상, 자막
- 컷, 확대, 편집 속도
- 모션 그래픽, 음악, 효과음
3. 내가 검토할 수 있는 브랜드 시트를 만들어 줘. 그대로 베끼지 말고 나만의 스타일로 만들어 줘.

내가 승인하면, 앞으로 내 영상을 편집할 때마다 이 시트를 따라 줘.
```

**프롬프트 3 · 새 영상을 인스타그램 릴스로 편집하기**

```
새 영상을 인스타그램 릴스로 편집해 줘.
원본 영상 폴더의 [파일 이름]

1. 0.1초보다 긴 멈춤은 모두 잘라 줘.
2. 내 브랜드 시트를 따라 줘.
3. 자막, 음악, 모션 그래픽을 넣어 줘.
4. 참고자료 폴더에 있는 자료는 무엇이든 사용해도 돼.

먼저 검토할 스토리보드를 보여 주고, 그다음 내보내기 폴더로 내보내 줘.
```

### 원문이 짚은 주의사항 (그대로 쓸 때 걸리는 곳)
- **인스타그램 이용약관 3.2** — 허락 없는 자동 수집 금지. 그래서 원문은 프롬프트 2의 대안으로 **링크 대신 영상 파일을 `참고자료` 폴더에 직접 넣고, 첫 줄을 "참고자료 폴더의 영상에서 편집 스타일을 배워 줘"로 바꾸는 방법**을 권한다.
- **무음 컷 기준은 조절값** — 0.1초로 잘라 말이 너무 빠르면 "멈춤 기준을 0.3초로 바꿔 다시 편집해 줘".
- **음원 권한** — 배경음악은 사용 권한이 있는 음원만, 가진 음원은 `참고자료` 폴더에 넣어 두면 그걸 쓴다.
- **수정은 위치+내용을 같이** — "첫 3초 자막을 더 크게", "두 번째 컷 앞의 0.5초는 살려 줘". 반복되는 수정은 "이 내용을 브랜드 시트에 더해 줘"로 고정.

### 원문이 밝힌 출처
Claude Code 데스크톱 앱 문서(`code.claude.com/docs/en/desktop`), 데스크톱 빠른 시작(`code.claude.com/docs/en/desktop-quickstart`), Claude 요금제(`claude.com/pricing`), Remotion 라이선스·시작하기 문서, HyperFrames·FFmpeg·whisper.cpp·yt-dlp 저장소, 인스타그램 이용약관. "2026년 11월 28일의 클로드 공식 문서와 각 도구 저장소 안내문 기준"이라고 명시.

## 에이전트 적용 방안

### 우리 `shorts-pipeline`과 비교 — 지금 있는 것 / 글에만 있는 것

| 항목 | 글의 방식 | shorts-pipeline 현재(2026-11-30, `main`) | 판단 |
|---|---|---|---|
| 편집 트리거 | 클로드 코드와 **대화** (폴더를 읽고 파일을 만든다) | `python -m src.cli build` / FastAPI + 6단계 스튜디오 UI / MCP 6종 | 우리는 **재현성·다국어·일괄 렌더**에 강하고, 글은 **한 번 찍은 촬영본**에 강하다. 대체가 아니라 병행 |
| 폴더 규약 | `원본 영상`·`참고자료`·`내보내기` 3폴더를 클로드가 이름으로 해석 | `build/`·`output/`·`profiles/`·`examples/` | **빌려올 것**: `참고자료`(레퍼런스 클립·폰트·로고·음원)를 프로젝트 1급 폴더로 두고 `assets_dir` 기본값으로 |
| 스타일 정의 | 참고 영상 3~5개 → 공통 스타일 분석 → **브랜드 시트** → 승인 후 모든 편집에 적용 | `profiles/*.yaml`(팔레트·자막·TTS·렌더러) + `presets/myth_palettes.yaml` | **빌려올 것**: "브랜드 시트 도출"을 **프로필 생성기**로 — 레퍼런스 영상 → `profiles/<name>.yaml` 초안(폰트·색·자막 위치·평균 컷 길이 분포) |
| 스토리보드 승인 | 렌더 **전에** 스토리보드를 보여 주고 승인 → 내보내기 | 9:16 실시간 프리뷰 + 렌더 잡, 문장별 타임코드 | **빌려올 것**: 렌더 전 `storyboard`(정지 컷 + 자막 타임라인 JSON/PDF) 산출을 MCP 도구로 노출 → Hermes가 승인 카드로 띄우기 |
| 무음 컷 | 0.1초 초과 멈춤 전부 제거(0.3초로 조절 가능) | 없음(나레이션 길이 기준 장면 길이만 계산) | **빌려올 것**: FFmpeg `silencedetect` 기반 `trim_silence` 단계 — `product_promo`처럼 **촬영본을 소재로 쓰는 프로필**에 특히 유효 |
| 수정 루프 | "첫 3초 자막 더 크게" 같은 자연어 → 그 부분만 수정, 반복분은 브랜드 시트에 반영 | 문장별 TTS 재생성, `subtitle_y`·`blur_box` 파라미터, 프로필 YAML | **빌려올 것**: 자연어 수정 → **파라미터 diff**로 바꾸는 `revise` 도구, 프로필 반영은 YAML 패치 PR로 |
| 음성/자막 | whisper.cpp로 받아쓰기, Remotion 코드 자막, HyperFrames 모션 | edge-tts(단어 타임스탬프) + `.ass` burn-in + `clip_kenburns`/`papercraft` | edge-tts 타임스탬프가 없는 소재(촬영본·외부 음성)에는 **whisper.cpp가 자막 정렬 대안** |
| 도구 경계 | `Local` 환경 + `Manual`/`Accept edits` 권한 모드로 폴더 밖 침범 방지 | `src/models.py` 계약, 어댑터·프로필 분리, pytest 경계 테스트 7개 | 우리 쪽이 **코드 수준 안전장치**가 강하다. 글의 권한 모드는 클로드 코드를 쓸 때만 해당 |

### 결론 — 어디에 붙일까
- **우리 파이프라인을 이 방식으로 갈아엎을 필요는 없다.** 글은 "클로드 코드가 폴더를 읽고 즉석에서 편집 코드를 쓰는" 1회성 경로이고, 우리는 "대본 JSON + 프로필 YAML → 결정적 렌더" 경로다. 준혁님은 shorts-pipeline을 클로드 없이 직접 코딩하기로 해 두었으므로, 이 글은 **PC에서 찍은 촬영본을 급히 릴스로 뽑는 보조 경로**로만 쓰는 게 맞다.
- **지금 바로 값이 나오는 3개**: ① `silencedetect` 무음 컷 ② 브랜드 시트 → 프로필 YAML 생성 ③ 렌더 전 스토리보드 승인 도구. 셋 다 우리 구조(프로필·MCP 6종·스튜디오 위자드)에 **새 엔진 없이** 얹힌다.
- **주의**: Remotion을 파이프라인 기본 렌더러로 넣으면 라이선스(직원 3명 초과 회사는 유료)와 Node.js 의존이 따라온다. 우리는 이미 FFmpeg 합성기가 있으니 Remotion은 "모션 그래픽이 꼭 필요한 컷"의 선택 어댑터로만.
- **약관**: yt-dlp로 인스타 링크를 자동 수집하는 흐름은 만들지 않는다(이용약관 3.2). 사용자가 넣은 `참고자료` 파일만 읽는다 — 원문도 같은 이유로 그 대안을 권한다.
- **Hermes 연결**: `@쇼츠 <주제>` 흐름은 그대로 두고, 촬영본이 있을 때만 `@릴스 <파일>` → 스토리보드 승인 → 렌더로 분기.

## 참고 링크

- 원문: https://learn.bizni.us/learnus-ai-video-editor-guide
- Claude Code 데스크톱 앱: https://code.claude.com/docs/en/desktop
- Claude Code 데스크톱 빠른 시작: https://code.claude.com/docs/en/desktop-quickstart
- Claude 요금제: https://claude.com/pricing
- Remotion: https://github.com/remotion-dev/remotion · 라이선스 https://github.com/remotion-dev/remotion/blob/main/LICENSE.md
- HyperFrames: https://github.com/heygen-com/hyperframes
- FFmpeg: https://github.com/FFmpeg/FFmpeg
- whisper.cpp: https://github.com/ggml-org/whisper.cpp
- yt-dlp: https://github.com/yt-dlp/yt-dlp
- 인스타그램 이용약관(3.2 자동 수집 금지): https://help.instagram.com/581066165581870
- 우리 저장소: https://github.com/stew0927-kr/shorts-pipeline (비공개)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](2026-11-29-papercraft-shorts-pipeline.md) — 브랜드 시트·무음 컷·스토리보드 승인 루프를 shorts-pipeline 단계로 이식
- 🤝 함께 쓰기 (0.5): [Isom Studio 구조 이식 — 편(Episode) 단위 편집기 설계](2026-11-29-isom-studio.md) — 대화형 편집(글) vs 편 단위 편집기(우리 UI)의 역할 분담
- ↔️ 비교/대안 (0.5): [HyperFrames — 영상 제작 MCP 두 갈래](../02-claude-code-and-mcp/2026-11-25-hyperframes-mcp.md) — HyperFrames를 클로드 코드에 CLI로 설치하는 길 vs HeyGen MCP 커넥터로 붙이는 길; 라이선스(Apache 2.0) 확인

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [HTML 갤러리 보드 — 카드뉴스·이미지 세트를 번호 붙은 한 화면으로 검수하기](../06-tools-and-ui/2026-12-10-html-gallery-board-card-review.md) — 폴더 셋·프롬프트 셋으로 뽑은 결과물을 사람이 승인하는 단계에 그대로 끼워 넣는 검수 뷰
- 🤝 이 문서와 함께 쓰기 (0.7): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md) — HyperFrames·Remotion·whisper를 같은 클로드 코드 폴더 셋 위에서 쓰는 실제 작업 순서
- 🤝 이 문서와 함께 쓰기 (0.7): [이어샷(Earshot) — 클로드에게 '귀'를 달아 효과음을 코드로 고르고 만들기 (learn.bizni.us 원문 수록)](2026-11-30-earshot-sfx-guide.md) — 원문이 브랜드 시트 항목으로 말한 '효과음'을 실제로 채우는 도구
- 🤝 이 문서와 함께 쓰기 (0.7): [판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계](2026-12-01-shorts-customer-persona-review.md) — 스토리보드 승인처럼 '사람이 마지막에 보는' 자리를 페르소나 검수 뒤에 붙인다
- 🤝 이 문서와 함께 쓰기 (0.7): [Meta Muse 운영 — SNS·숏폼·생활 대행 20종과 듀엣·피클·Claude Code 병행 패턴](../07-claude-duet-and-muse/2026-12-12-meta-muse-ops-and-duet-combo.md) — 숏폼은 대본·컷·자막 규약이 품질을 가른다 — 뮤즈는 생성, 클로드 코드는 편집 규약

<!-- GRAPH_LINKS_END -->
