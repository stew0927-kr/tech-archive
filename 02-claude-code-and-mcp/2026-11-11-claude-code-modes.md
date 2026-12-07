# Claude Code 실행 모드 정리 — 오토모드·플랜모드·`/model opusplan`

<!-- relations
relations:
  - type: synergy
    target: 2026-11-27-claude-code-mods-4.md
    weight: 0.7
    note: 모드·모델 배분을 실제 플러그인으로 확장한 사례
  - type: synergy
    target: 2026-11-30-claude-code-local-limit-switch.md
    weight: 0.7
    note: 모델·사용량 운용의 연장 — 한도가 바닥날 때
-->

**날짜** 2026-11-11 · **태그** `#ClaudeCode` `#CLI` `#모드` `#사용량`

**한 줄** 클로드 코드 v2.1.198+에서 /agents 마법사는 폐지되고 .claude/agents/ 자동 감지로 바뀜 — 오토모드는 승인 없이 진행하되 되돌리기 어려운 명령은 여전히 승인 대상 · **읽을 때** 클로드 코드 작업 모드와 모델 배분을 정할 때

## 원본 질문 & 캡처

CLI 첫 실행 화면을 보며 "오토모드는 뭐야?", 이어 "(removed)라고 뜨는 건 명령어가 바뀐 거야?", "터미널 클로드코드의 모델을 올리는 법이 있을까?", "오푸스플랜 모드 입력했어 어떻게 하는 거야 이제?"라고 연달아 물었다.

## 기술 핵심 요약

- **오토모드(Auto Mode)**: 파일 수정·테스트 실행 때마다 `y/n` 승인을 묻지 않고, 백그라운드 안전 검사를 거쳐 작업을 자동 진행하는 핸즈프리 모드. 손이 덜 가지만 되돌리기 어려운 명령은 여전히 승인 대상.
- **`/agents` removed**: 클로드 코드 v2.1.198 이후 대화형 마법사가 폐지되고, **`.claude/agents/` 폴더의 파일을 자동 감지**하는 구조로 바뀌었다. 인식 확인은 "등록된 서브에이전트 목록 보여줘" 또는 `@` 자동완성.
- **모드 계열**:
  - `Shift + Tab` — Plan 모드(계획만 세우고 실행은 승인 후)
  - `/model opus` — 최상위 모델로 즉시 전환
  - `/model opusplan` — **계획 단계는 Opus, 구현은 Sonnet**으로 쓰는 하이브리드(한도 절약에 가장 실용적)
  - `/clear` — 컨텍스트 비우기(단계 전환 시 필수)
- **실행 위치**: `.claude/agents/`와 소스 기준 경로 때문에 **저장소 루트에서 실행**해야 안전. 데스크톱 앱 `Code` 탭도 가능하지만 서브에이전트 오케스트레이션·세부 제어는 터미널 CLI가 안정적.

## 에이전트 적용 방안

- **작업 위임 표준**: "1번 조사 → SPEC 합의 → 커밋 → `/clear` → 2번 구현" 순서를 프롬프트 세트로 고정. 계획은 상위 모델, 구현은 하위 모델로 나눠 한도 소모를 줄인다.
- **Hermes/오라클 서버**: `claude -p` 위임 시에도 `--model`·plan 모드를 지정해, 야간 배치(테스트 추가·리팩터링)는 저비용 모델로 돌린다.
- **control-room**: `두뇌` 탭에 현재 모드(`auto`/`plan`/`opusplan`)와 사용량을 표시해 두면 한도 관리가 쉬워진다.

## 참고 링크

- Claude Code 문서: https://docs.anthropic.com/en/docs/claude-code
- 슬래시 커맨드·모델 설정: `/help`, `/model`

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): ["Orca가 필요 없어지는" Claude Code Mod 4종 조사](2026-11-27-claude-code-mods-4.md) — 모드·모델 배분을 실제 플러그인으로 확장한 사례
- 🤝 함께 쓰기 (0.7): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](2026-11-30-claude-code-local-limit-switch.md) — 모델·사용량 운용의 연장 — 한도가 바닥날 때

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.9): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) — 모드·모델 배분의 전제 — 이 문서는 그 배분에 '비용(캐시)' 근거를 붙인다

<!-- GRAPH_LINKS_END -->
