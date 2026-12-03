# 무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq

<!-- relations
relations:
  - type: alternative
    target: 2026-11-29-gemini-4-neon-hydrogen.md
    weight: 0.3
    note: 무료 3종 vs 유료 전용 Neon — 같은 비교 축
-->

**날짜** 2026-11-29 · **태그** `#LLM` `#무료API` `#OpenRouter` `#Groq` `#Gemini` `#Hermes`

**한 줄** 무료 조합 권장: 두뇌 Gemini(컨텍스트·한국어) + 요약·분류 Groq + 고난도 추론 Nemotron. Gemini 무료 티어는 입력이 학습에 쓰일 수 있다 · **읽을 때** Hermes·자동화에 쓸 무료 모델을 고를 때

## 원본 질문 & 캡처

"`nvidia/nemotron-3-ultra-550b-a55b:free` 이 무료 모델 쓰고 있거든? 저 제미나이 드록 두 무료 모델이랑 해서 이 세 모델을 비교 분석 해줘. 특화점, 컨텍스트 제한, 사용량, 속도, 지능 등등"이라고 요청했다.

## 기술 핵심 요약

| 모델 | 스펙 | 한도(무료) | 강점 |
|---|---|---|---|
| **Nemotron 3 Ultra** (`nvidia/nemotron-3-ultra-550b-a55b:free`) | 560B MoE 추론 특화, 입력 262K·출력 16K, MMLU-Pro 86.8%, SWE-bench 69.5% | OpenRouter `:free` **분당 20회·하루 50회** | 고난도 추론·코드 |
| **Gemini 3.8 Flash** | 입력 **1M**·출력 64K, 멀티모달 입력 | 구글 AI Studio 무료 티어(**입력이 모델 학습에 활용**) | 한국어 창작·도구 호출, 긴 문서 |
| **Groq** (`gpt-oss-120b`, `qwen3.8-27b`) | 초고속 추론(LPU) | 분당 8,000 TPM, **모델당 하루 1,000회·20만 토큰** | 속도, 대량 단순 작업 |

- **권장 조합**: 메인 두뇌 = Gemini(컨텍스트·한국어), 보조 요약·분류 = Groq(속도·호출량), 고난도 추론 = Nemotron.
- **주의**: Gemini 무료 티어는 입력 데이터가 학습에 쓰일 수 있다 → 개인정보·비공개 문서는 유료 티어 또는 로컬로.
- **참고**: GitHub Models 무료 체험은 2026-07 종료.

## 에이전트 적용 방안 (Hermes 다중 모델 + 기억 공유)

- **질문**: "헤르메스에 여러 모델을 넣고 한도가 다했을 때 다른 모델로 넘어가는 방식인데, 기억은 공유 못 해?"
- **답**: Hermes는 **기억을 로컬 디스크에** 두므로, `429`/한도 초과에서 **자동 Fallback**만 걸면 기억은 그대로 이어진다. 모델만 갈아끼워진다.
- **구현**:
  - `hermes config get model`, `hermes model`로 현재 모델 확인·전환
  - OpenRouter `:free` 모델 목록 조회로 대체 후보 확보
  - Fallback 순서: Gemini → Groq → Nemotron → (실패 시) 작업 보류 알림
- **토큰 다이어트**: "핵심 요약 + 최근 N턴"만 컨텍스트로 유지 — 262K·1M 컨텍스트를 다 채우면 무료 한도가 순식간에 소진된다.
- **역할 분리**: 브레인스토밍·문서 = Gemini, 반복 요약·번역 = Groq, 코드 리뷰 = Nemotron.

## 참고 링크

- https://openrouter.ai/google (Nemotron 무료 모델 페이지)
- https://aistudio.google.com
- https://console.groq.com

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](2026-11-29-gemini-4-neon-hydrogen.md) — 무료 3종 vs 유료 전용 Neon — 같은 비교 축

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) — 폴백에 쓸 무료 모델의 한도·품질 비교가 전제
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](../02-claude-code-and-mcp/2026-12-01-chrome-devtools-mcp-autoconnect.md) — 기본 프로필에 붙으면 로그인 탭 스냅샷이 그대로 모델 입력이 된다 — 무료 티어로 사적 페이지를 넘기지 않는 선
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — 무료 티어는 입력이 학습에 쓰일 수 있다 — 로그인된 사적 페이지 스냅샷을 무료 모델에 넘기지 않는 안전선
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계](../04-video-and-content-ai/2026-12-01-shorts-customer-persona-review.md) — 무료 티어는 입력이 학습에 쓰일 수 있다 — 남의 상품 영상을 무료 모델에 올리지 않는 안전선
- 🤝 이 문서와 함께 쓰기 (0.7): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) — Groq 라우터 모델의 무료 한도·품질 근거
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [CLI-Anything & CLI-Hub — GUI 데스크톱 앱을 에이전트용 CLI로 바꾸는 하네스](../02-claude-code-and-mcp/2026-12-01-cli-anything.md) — /cli-anything 7단계 자동 생성은 토큰 소모가 커서 Claude Pro 한도 관리 필요
- ↔️ 비교/대안으로 참조함 (0.5): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](../00-threads-automation-inbox/2026-12-04-small-model-harness-first.md) — 어떤 모델이 싼가의 비교표 vs '모델보다 하네스를 먼저 손대라'는 우선순위 판단

<!-- GRAPH_LINKS_END -->
