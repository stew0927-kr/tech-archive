# Isom Studio 구조 이식 — 편(Episode) 단위 편집기 설계

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 편(Episode) 단위 편집기 구조를 파이프라인에 이식
-->

**날짜** 2026-11-29 · **태그** `#shorts-pipeline` `#UI` `#TTS` `#설계`

**한 줄** profiles/*.yaml로 장르별 엔진·템플릿을 분리하고, '끊임없는 움직임'은 I2V·papercraft·clip_kenburns 3종 어댑터로 처리하는 구조 · **읽을 때** 쇼츠 편집기를 편 단위·장르 프로필로 설계할 때

## 원본 질문 & 캡처

`Isom Studio v3.0` UI와 `by.isom` 스레드 개발 일지 7장을 보내며 "이 사람의 자동화 방식 꼼꼼하게 분석해서 구조를 보고 나한테 통째로 삽입하고 싶어", 이어 "내 지금 편집기는 신화 관련 영상이고, 저 편집기는 상품판촉 영상인데 디자인도 다를 테고 이런 거 구분해서 편집할 때 설정할 수 있게 가능할까?"라고 물었다.

![캡처1](../assets/2026-11-29/1000052302-cfe03bee1a7f4303bcff2cc027f763f5.jpg)
![캡처2](../assets/2026-11-29/1000052303-b2febaf0bfa345e58395a67f8b99d2a4.jpg)
![캡처3](../assets/2026-11-29/1000052304-c6ae2ec0aac24b48940a6ca242f4d12a.jpg)

## 기술 핵심 요약

이식 대상 기능(우선순위 3단계):
1. **편(Episode) 관리** — 회차 단위로 대본·음성·컷·렌더 결과를 한 묶음으로.
2. **`막힘` 배너** — 파이프라인이 멈춘 지점(대본 없음, TTS 실패, 렌더 실패)을 한 줄로 표시.
3. **6단계 위자드** — 대본 → 목소리 → 컷 → 미리보기 → 렌더 → 내보내기.
4. **문장별 타임코드 + 부분 재생성** — 대본 문장 하나를 고치면 **그 문장만 TTS 재합성**하고 타임코드를 재정렬.
5. **9:16 프리뷰 / 중복 숨김** — 모바일 비율 미리보기, 동일 파일 중복 제거.

구조적 교훈:
- **장르별 프로필 분리**: `profiles/*.yaml`(`myth_papercraft`, `product_promo`)로 엔진·템플릿·디자인 규칙을 나눈다 → 코드 수정 없이 새 장르 추가.
- **"끊임없는 움직임"은 외부 영상 API**: 기존 샘플은 FFmpeg 연결 확인용 임시 테스트였다. 계속 움직이는 영상은 `video_api_provider`(I2V)·`papercraft`(2.5D)·`clip_kenburns` **3종 어댑터**로 지원.

## 에이전트 적용 방안

- **shorts-pipeline PR #5~#7 로드맵**:
  - PR #5 — Episode 상태 모델, `product_promo` 프로필, 문장별 TTS 부분 재생성·타임코드 동기화, 후킹 칩 API
  - PR #6 — `video_api_provider` 어댑터(유료 영상 API)
  - PR #7 — Studio UI에 편 목록·`막힘` 배너·6단계 위자드
  - 기존 91개 테스트 호환 유지, **클로드 미사용 원칙**(직접 코딩)
- **Hermes**: "편 하나 = 작업 하나"로 매핑해, 텔레그램에서 `@쇼츠 새편 주제`를 주면 Episode를 생성하고 `막힘` 상태를 알림.
- **상위 모델 검토 대비**: 입출력 스키마(`models.py`), 어댑터 인터페이스, `profiles/*.yaml`, `ARCHITECTURE.md` + `pytest` — 나중에 더 똑똑한 모델이 구조를 뜯어고치기 쉬운 형태로 유지.

## 참고 링크

- https://github.com/stew0927-kr/shorts-pipeline (비공개)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](2026-11-29-papercraft-shorts-pipeline.md) — 편(Episode) 단위 편집기 구조를 파이프라인에 이식

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [Higgsfield 블랙프라이데이 세일과 API 단가](2026-11-29-higgsfield-pricing.md) — I2V 어댑터를 쓸 때 드는 단가 근거
- 🤝 이 문서와 함께 쓰기 (0.5): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](2026-11-30-claude-shorts-reels-guide.md) — 대화형 편집(글) vs 편 단위 편집기(우리 UI)의 역할 분담
- ↔️ 비교/대안으로 참조함 (0.3): [HyperFrames — 영상 제작 MCP 두 갈래](../02-claude-code-and-mcp/2026-11-25-hyperframes-mcp.md) — 템플릿 모션그래픽 MCP vs 편 단위 편집기 구조

<!-- GRAPH_LINKS_END -->
