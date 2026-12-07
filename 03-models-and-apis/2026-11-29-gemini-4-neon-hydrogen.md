# Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나

**날짜** 2026-11-29 · **태그** `#Gemini` `#유료` `#무료티어` `#Hermes`

**한 줄** Gemini 4 Neon은 100만 토큰 컨텍스트·도구 호출이 되지만 무료 API 티어가 없는 유료 전용(입력 $3 / 출력 $15 per 1M) · **읽을 때** Gemini 4 계열을 Hermes 두뇌로 쓸지 단가를 볼 때

## 원본 질문 & 캡처

"구글 ai스튜디오 제미나이 네온도 hermes 두뇌로 굴릴 수 있어?"라고 물었다(사진 없이 텍스트만).

## 기술 핵심 요약

- **Neon(`gemini-4-neon`)**: 기술적으로는 붙일 수 있다. Google AI Studio API 키로 모델 ID를 `gemini-4-neon`으로 잡거나 OpenRouter(`google/gemini-4-neon`)로 연결. **100만 토큰 컨텍스트 + 도구 호출** 지원.
  - 그러나 **무료 API 티어가 없는 유료 전용 모델**. Gemini 앱·AI Studio 웹에서 Pro/Ultra 구독으로 체험은 가능하지만, **외부 에이전트(Hermes)에서 API로 호출하려면 카드 결제 + 종량제**가 필요하다.
  - 단가(2026-11 기준): 입력 100만 토큰당 **$3**, 출력·추론 토큰당 **$15**.
- **Hydrogen(`gemini-4-hydrogen`)**: 11월 출시, **무료 티어 지원** 모델. 돈을 들이지 않고 Hermes 두뇌를 굴리려면 이쪽 또는 **Gemini 3.8 Flash**.
- **판단 기준**: "웹에서 써 보는 것"과 "API로 에이전트에 붙이는 것"은 요금 구조가 완전히 다르다 — 무료 여부는 반드시 **API 티어** 기준으로 확인.
- **2026-11-30 보강 — "API로는 유료"와 "아예 못 쓴다"는 다르다**: **Google AI Pro(유료) 구독 세션**을 `agy`(Antigravity CLI)로 부르면 Neon을 **구독 사용량 안에서, 종량 과금 없이** 쓸 수 있다. 진입 경로(`gemini` CLI는 2026-06-18부로 Pro/Ultra 로그인 지원 중단)·한도·헤드리스 호출법은 [`Neon 대시보드 오케스트레이터`의 2026-11-30 보강 절](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) 참고.
- **2026-12-01 보강 — 약관 개정**: 수정하지 않은 `agy`를 헤드리스(`agy -p`)·ACP·다른 하네스의 도구·하위 에이전트로 부르는 것이 허용됐다. 그래서 Hermes는 **도구로 `agy -p`에 무거운 일을 위임**할 수 있다. 다만 Hermes의 **모델 공급자**를 `agy` 세션으로 바꾸는 것은 여전히 금지('원본 모델 프록시')라서, Hermes 두뇌 자체를 Neon으로 하려면 이 문서의 API 키(종량제) 경로다. → [`Antigravity 약관 6조 개정`](../01-agents-and-orchestration/2026-12-01-antigravity-terms-update.md)

## 에이전트 적용 방안

- **Hermes**: 무료 유지가 목표라면 `gemini-4-hydrogen` 또는 `gemini-3.8-flash`를 기본으로 두고, Neon은 **비용이 들더라도 정확도가 중요한 한 건**(긴 계약서·논문 분석)에만 수동 선택.
- **비용 가드**: Neon을 쓰는 경로는 `.env`에 별도 프로필(`model_expensive`)로 두고, 호출 전 예상 토큰·비용을 계산해 승인 후 실행.
- **control-room**: 대시보드에 "현재 모델 / 이번 달 예상 과금"을 표시해 무심코 유료 모델로 고정되는 것을 방지.

## 참고 링크

- 같은 날 이어진 설계 논의: [`Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)`](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) — 종량제 대신 구독 세션(`agy`/Orca) 활용
- https://aistudio.google.com
- https://openrouter.ai/google

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) — Neon 단가와 '무료 API 티어 없음'이 이 우회 설계의 전제
- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — Neon 입력 $3 / 출력 $15 per 1M 단가와 '무료 API 티어 없음'이 절감 계산의 기준
- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계](../04-video-and-content-ai/2026-12-01-shorts-customer-persona-review.md) — Stage 2 멀티모달 검수의 모델 선택(무료 hydrogen vs 유료 neon)과 단가 전제
- 🤝 이 문서와 함께 쓰기 (0.7): [Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지](../01-agents-and-orchestration/2026-12-01-antigravity-terms-update.md) — 구독(agy) 경로와 API 키 경로 중 어느 쪽을 쓸지 다시 나누는 근거
- ↔️ 비교/대안으로 참조함 (0.3): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](2026-11-29-free-llm-compare.md) — 무료 3종 vs 유료 전용 Neon — 같은 비교 축
- ↔️ 비교/대안으로 참조함 (0.3): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — AI Studio Gemini API는 $300 대상이 아니다 — 모델 비용은 기존 무료 티어·구독(agy) 경로 유지

<!-- GRAPH_LINKS_END -->
