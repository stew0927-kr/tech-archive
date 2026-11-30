# HyperFrames — 영상 제작 MCP 두 갈래

<!-- relations
relations:
  - type: alternative
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.3
    note: 영상 제작을 MCP로 붙이는 길 vs 자체 파이프라인
  - type: alternative
    target: ../04-video-and-content-ai/2026-11-29-isom-studio.md
    weight: 0.3
    note: 템플릿 모션그래픽 MCP vs 편 단위 편집기 구조
-->

**날짜** 2026-11-25 · **태그** `#MCP` `#영상` `#HeyGen` `#커넥터`

**한 줄** hypoframe·hapoprame은 실체가 없고 HyperFrames가 유력 — HeyGen판은 클로드 공식 커넥터로 템플릿 기반 모션 그래픽 MP4를 만든다 · **읽을 때** 영상 제작을 MCP로 붙이는 경로를 볼 때

## 원본 질문 & 캡처

"일단 보류. 다음에 내가 좋은 스킬 물어보면 추천해주도록 해. 그리고 hypoframe 찾아봐" → "영상 만드는 게 맞아"라고 확인했다.

## 기술 핵심 요약

- `hypoframe` 철자로 된 MCP는 없었다. 앞서 물었던 `hapoprame`과 합쳐 보면 **HyperFrames**일 가능성이 높다.
- 두 서비스가 존재하며 결이 다르다:
  - **HyperFrames by HeyGen** — 클로드 공식 커넥터 디렉토리 등록. `https://mcp.heygen.com/mcp/hyperframes/`. 소개·설명·**모션 그래픽 MP4 구성**용(템플릿 기반).
  - **hyperframes.net** — `https://hyperframes.net/api/mcp`. **프롬프트·사진 기반 AI 클립 생성**, API 키·크레딧 과금.
- **정리**: "브랜드 영상·설명 영상"은 HeyGen, "AI 생성 클립"은 hyperframes.net. 쇼츠 파이프라인에서 외부 영상 API 어댑터 후보가 된다.

## 에이전트 적용 방안

- **shorts-pipeline**: `video_api_provider` 어댑터의 구현체 후보로 HeyGen(모션 그래픽)과 hyperframes.net(클립 생성)을 함께 두고 `profiles/*.yaml`에서 장르별로 선택.
- **비용 통제**: 크레딧 기반 API는 "1편당 예상 컷 수"를 먼저 계산해 승인 후 호출(재생성 포함 1.3~1.5배 여유).
- **Hermes**: MCP 등록은 서버 `.env`에 키를 두고, 발행 전 승인 단계에서만 호출.

## 참고 링크

- https://mcp.heygen.com/mcp/hyperframes/
- https://hyperframes.net/api/mcp

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [Isom Studio 구조 이식 — 편(Episode) 단위 편집기 설계](../04-video-and-content-ai/2026-11-29-isom-studio.md) — 템플릿 모션그래픽 MCP vs 편 단위 편집기 구조
- ↔️ 비교/대안 (0.3): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — 영상 제작을 MCP로 붙이는 길 vs 자체 파이프라인

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.5): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](../04-video-and-content-ai/2026-11-30-claude-shorts-reels-guide.md) — HyperFrames를 클로드 코드에 CLI로 설치하는 길 vs HeyGen MCP 커넥터로 붙이는 길; 라이선스(Apache 2.0) 확인
- ↔️ 비교/대안으로 참조함 (0.4): [이어샷(Earshot) — 클로드에게 '귀'를 달아 효과음을 코드로 고르고 만들기 (learn.bizni.us 원문 수록)](../04-video-and-content-ai/2026-11-30-earshot-sfx-guide.md) — 같은 클로드 코드 영상 경로 — HyperFrames는 화면 합성, Earshot은 소리 판단

<!-- GRAPH_LINKS_END -->
