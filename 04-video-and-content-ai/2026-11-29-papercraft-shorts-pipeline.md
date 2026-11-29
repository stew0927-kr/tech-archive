# 종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인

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
