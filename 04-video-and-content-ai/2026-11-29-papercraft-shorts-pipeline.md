# 종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-higgsfield-pricing.md
    weight: 0.7
    note: 움직임이 부족한 컷만 I2V로 보충할 때의 비용 산정
-->

**날짜** 2026-11-29 · **태그** `#shorts` `#papercraft` `#FFmpeg` `#파이프라인`

**한 줄** papercraft(MIT, 9:16 렌더·효과음 포함) + edge-tts 무료 경로로 1차 완성 후, 움직임이 부족한 컷만 유료 I2V로 보충(1편 $1~3) · **읽을 때** shorts-pipeline 제작 흐름과 비용 설계를 볼 때

## 원본 질문 & 캡처

"릴스나 쇼츠 같은 영상을 반자동화하고 싶어. 주제를 주면 ① 구체화 ② 채널 디자인에 맞춰 뽑기 ③ 영상 만들기/편집을 순차적으로. 깃헙에 레포 하나 파서 하루하루 조금씩 만드는 게 좋겠지?" → 이어 "전래동화를 쇼츠로 만드는 걸 보고 영감을 얻었어. 한국적인 나레이션과 노래, 한지 같은 종이질감의 2D 이미지. 그리스로마신화·크툴루 신화로 만들고 싶고, 디자인 1안은 2.5D 종이인형 느낌"이라고 구체화했다.

## 기술 핵심 요약

- **참고 구현**: `xikhar/papercraft` — MIT. `capture.py --size reel` 옵션으로 9:16 렌더, **종이 효과음·BGM** 포함. HTML/CSS(Three.js)로 2.5D 종이 레이어를 만들어 캡처·합성하는 방식.
- **파이프라인 4단계**:
  1. **대본·기획**: 주제 → 신화 팔레트(등장신·상징·색) → 장면 리스트(JSON)
  2. **이미지**: 장면별 종이 텍스처 이미지(생성형 또는 템플릿 합성)
  3. **음성·음악**: `edge-tts`(무료, 한·영) + BGM
  4. **합성**: FFmpeg로 Ken Burns(천천히 확대·이동) + 자막·전환 → `.mp4`
- **비용 설계**: 무료 경로(papercraft+edge-tts)로 1차 완성 → 움직임이 부족한 컷만 유료 I2V API로 보충(Higgsfield 등 1편 $1~3).
- **다국어**: 같은 대본 JSON에서 `--lang ko`·`--lang en`으로 음성·자막만 교체.

## 에이전트 적용 방안

- **shorts-pipeline**: 1차 뼈대 PR 4건으로 구성 — ①FastAPI 서버+MCP 브릿지 ②신화 팔레트·`rule_planner`·`openai_compatible_planner` ③`control-room` 다크 톤 기반 Studio UI ④`edge-tts`+FFmpeg 파이프라인. 통합 테스트 91건으로 연결 검증.
- **Hermes**: `@쇼츠 <주제>` → 플래너가 장면 JSON 생성 → 승인 → 렌더 → 완성 파일 링크 회수. 밤 시간대 배치로 렌더.
- **오라클 서버**: FFmpeg 렌더는 CPU를 오래 쓰므로 야간 배치·저해상도 프리뷰 후 최종 렌더 2단계가 적합(GPU 생성은 불가).

## 참고 링크

- https://github.com/xikhar/papercraft
- https://github.com/stew0927-kr/shorts-pipeline (비공개)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [Higgsfield 블랙프라이데이 세일과 API 단가](2026-11-29-higgsfield-pricing.md) — 움직임이 부족한 컷만 I2V로 보충할 때의 비용 산정

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.7): [에어테이블 콘텐츠 캘린더 → 인스타그램 자동 게시](../00-threads-automation-inbox/2026-12-03-airtable-instagram-publish.md) — 제작 파이프라인의 산출물이 콘텐츠 큐로 들어오는 상류
- 🤝 이 문서와 함께 쓰기 (0.7): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](../00-threads-automation-inbox/2026-12-03-excel-bulk-edit-3step.md) — CSV/엑셀 입출력이 있는 파이프라인 — 쓰기 전 백업·재조회를 공통 함수로
- 🤝 이 문서와 함께 쓰기 (0.7): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](../00-threads-automation-inbox/2026-12-03-morning-topic-rss-pipeline.md) — 글감 → 쇼츠·카드로 이어지는 콘텐츠 상류
- 🤝 이 문서와 함께 쓰기 (0.7): [Make + Threads 공식 API로 자동 발행 — 권한과 2단계 게시](../00-threads-automation-inbox/2026-12-03-threads-api-make-publish.md) — 쇼츠 산출물(제목·설명·썸네일)을 쓰레드 카드로 발행하는 하류 단계
- 🤝 이 문서와 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 4에서 MCP로 연결할 실무 파이프라인
- 🤝 이 문서와 함께 쓰기 (0.7): [Isom Studio 구조 이식 — 편(Episode) 단위 편집기 설계](2026-11-29-isom-studio.md) — 편(Episode) 단위 편집기 구조를 파이프라인에 이식
- 🤝 이 문서와 함께 쓰기 (0.7): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](2026-11-30-claude-shorts-reels-guide.md) — 브랜드 시트·무음 컷·스토리보드 승인 루프를 shorts-pipeline 단계로 이식
- 🤝 이 문서와 함께 쓰기 (0.7): [이어샷(Earshot) — 클로드에게 '귀'를 달아 효과음을 코드로 고르고 만들기 (learn.bizni.us 원문 수록)](2026-11-30-earshot-sfx-guide.md) — TTS·모션 뒤에 얹을 효과음 레이어 후보 — 우리 파이프라인에 없는 단계
- 🤝 이 문서와 함께 쓰기 (0.7): [판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계](2026-12-01-shorts-customer-persona-review.md) — 검수 단계를 끼워 넣을 파이프라인 구조와 렌더 비용 기준
- 🤝 이 문서와 함께 쓰기 (0.7): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — FFmpeg·Playwright 렌더를 Cloud Run 단발 워커나 GCS 임시 저장소로 빼는 구성
- 🤝 이 문서와 함께 쓰기 (0.7): ["나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기](../06-tools-and-ui/2026-11-29-code-structure-for-review.md) — 이 원칙으로 shorts-pipeline PR을 쪼갠다
- 🤝 이 문서와 함께 쓰기 (0.7): [HTML 갤러리 보드 — 카드뉴스·이미지 세트를 번호 붙은 한 화면으로 검수하기](../06-tools-and-ui/2026-12-10-html-gallery-board-card-review.md) — shorts-pipeline이 쏟아내는 씬·카드 PNG 세트를 '몇 번'으로 지칭하는 검수 창구
- ↔️ 비교/대안으로 참조함 (0.3): [HyperFrames — 영상 제작 MCP 두 갈래](../02-claude-code-and-mcp/2026-11-25-hyperframes-mcp.md) — 영상 제작을 MCP로 붙이는 길 vs 자체 파이프라인
- ↔️ 비교/대안으로 참조함 (0.3): [OpenDesign $7 `Go` — 대본엔 되고 이미지·TTS엔 안 되는 이유](2026-11-29-opendesign-go.md) — 대본 생성 LLM을 외부 플랜으로 살지 vs 무료 경로로 갈지

<!-- GRAPH_LINKS_END -->
