# OpenDesign $7 `Go` — 대본엔 되고 이미지·TTS엔 안 되는 이유

<!-- relations
relations:
  - type: alternative
    target: 2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.3
    note: 대본 생성 LLM을 외부 플랜으로 살지 vs 무료 경로로 갈지
-->

**날짜** 2026-11-29 · **태그** `#OpenDesign` `#LLM` `#요금제` `#TTS`

**한 줄** OpenDesign Go $7는 텍스트·코딩 LLM(DeepSeek·MiniMax·Kimi·GLM) 대량 사용 플랜 — 대본 생성은 되고 이미지·TTS는 안 된다 · **읽을 때** OpenDesign 요금제로 어디까지 되는지 볼 때

## 원본 질문 & 캡처

`aimaster3658`의 스레드 캡처를 보내며 "이거 7달러짜리 어떤 거라고? 내가 지금 영상편집, 이미지생성, 스크립트생성, 나레이션, 배경음악까지 해야 하는데 그중 쓸 수 있는 작업이 있을까?"라고 물었다.

![캡처](../assets/2026-11-29/Screenshot_20261117_224139_Threads-2f376ecfbe7343db8c302f86427f3cee.jpg)

## 기술 핵심 요약

- `OpenDesign Go`(연간 결제 시 월 **$7** = $84 일시불 / 월간 첫 달 $8, 이후 $10)의 정체는 **`DeepSeek`, `MiniMax`, `Kimi`, `GLM` 등 텍스트·코딩 LLM을 싸게 대량으로 쓰는 플랜**이다.
- 요청한 5가지 작업 기준:
  - ✅ **대본 생성** — `DeepSeek V4.1`·`Pro` 등으로 가능, Hermes 두뇌로 붙이기 좋음
  - ✅ **영상 편집 자동화(간접)** — 직접 컷을 자르진 않지만 FFmpeg·파이프라인 코드 작성용으로 우수
  - ❌ **이미지 생성** — `Go` 미포함(공식 FAQ: 이미지 생성은 **`Go Plus`부터**)
  - ❌ **나레이션(TTS)·배경음악(BGM)** — `ElevenLabs V3`·`Music V2` 등 오디오 API도 **`Plus` 이상**
  - ⚠️ **AI 영상 생성** — 별도 충전 과금. `Go` **연간** 결제 시 `MAGI-2` 영상 7일 무료만 제공
- **가격 비교**: `Go Plus`는 연간 월 **$14** / 월간 **$20**(크레딧 $20 포함).
- **결론**: 대본·코딩만 필요하면 $7 `Go`가 가성비 최고, 이미지·영상·나레이션·BGM을 한 번에 쓰려면 `Go Plus` 이상.

## 에이전트 적용 방안

- **shorts-pipeline**: `script_planner` 두뇌를 OpenDesign `Go`의 텍스트 모델로 돌리는 옵션 추가(단가가 낮아 대량 생성에 유리). 오디오는 `edge-tts`(무료) + 필요 시 유료 TTS.
- **Hermes**: "텍스트는 싼 모델, 미디어는 별도 어댑터" 원칙 — 한 구독으로 다 해결하려다 비용이 새는 것을 방지.
- **비용 계산 습관**: 작업별로 "이 작업이 텍스트인가 미디어인가"를 먼저 나누고 그에 맞는 플랜만 결제.

## 참고 링크

- https://open-design.ai/pricing/
- https://open-design.ai/help/billing/
- https://open-design.ai/help/cloud-api/

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](2026-11-29-papercraft-shorts-pipeline.md) — 대본 생성 LLM을 외부 플랜으로 살지 vs 무료 경로로 갈지

<!-- GRAPH_LINKS_END -->
