# Hermes에 Claude Code를 OAuth로 붙이기 — 구독 한도로 무거운 작업 위임

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-hermes-hook-harness.md
    weight: 0.7
    note: Hermes에 붙이는 플러그인 계열 — OAuth 위임과 훅 강제를 같이 설계한다
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md
    weight: 0.7
    note: 구독 한도로 위임하는 구성의 반대편 — 한도가 바닥날 때의 폴백
-->

**날짜** 2026-11-28 · **태그** `#Hermes` `#ClaudeCode` `#OAuth` `#플러그인`

**한 줄** Hermes에 Claude Code OAuth 토큰을 붙여 무거운 작업만 Pro 구독 한도로 돌리는 구성 — API 키와 OAuth는 다르고, API 키가 남아 있으면 종량 과금이 난다 · **읽을 때** Hermes에서 클로드 구독 한도로 작업을 위임하는 구성을 짤 때

## 원본 질문 & 캡처

티스토리 글과 클로드 최근 세션을 근거로 "에이전트 통합환경 대시보드를 만들고 있는데 hermes랑 텔레그램을 사용해. 이거 읽어보고 하는 법 알려줘"라고 요청했다.

## 기술 핵심 요약

- **목표**: LMS 조회 같은 가벼운 작업은 기존 모델로, 밖에서 텔레그램으로 시키는 **무거운 코딩·문서 작업**은 **Claude Pro 구독 한도**로 처리.
- **핵심 구분**: `ANTHROPIC_API_KEY`(종량 과금)와 **Claude Code OAuth 토큰**(구독 사용)은 다르다. API 키가 환경에 남아 있으면 의도치 않게 종량 과금이 발생한다.
- **절차(윈도우 PC 기준)**:
  1. `$env:ANTHROPIC_API_KEY`가 비어 있는지 확인(비운다).
  2. `claude setup-token` 실행 → 브라우저 로그인 → OAuth 토큰 발급.
  3. `.env`에 `CLAUDE_CODE_OAUTH_TOKEN=...` 저장.
  4. `claude -p "테스트"`로 토큰 상속 확인.
  5. 스킬 대신 **`pre_gateway_dispatch` 훅 기반 `cc-delegate` 플러그인** 등록 → `hermes plugins enable cc-delegate`.
- **왜 스킬이 아니라 플러그인인가**: "이런 작업은 클로드로 보낸다"는 **라우팅 결정**은 확률적 판단이 아니라 코드 분기여야 하기 때문(→ `2026-11-29-hermes-hook-harness.md`와 같은 원리).

## 에이전트 적용 방안

- **Hermes**: `cc-delegate`가 텔레그램 메시지를 받아 `claude -p`(OAuth)로 위임하고 결과만 회수. 긴 작업은 `claude.ai/code` 웹 세션에 넘기고 링크만 보고.
- **control-room**: 백엔드에서 `agent_mcp.py`로 위임 요청을 넣고, 완료 이벤트를 대시보드 `작업` 탭에 표시.
- **비용 안전장치**: 토큰 만료 시 `claude setup-token` 재발급 안내를 텔레그램으로 보내고, 위임 실패는 조용히 다른 모델로 폴백.

## 참고 링크

- https://docs.anthropic.com (Claude Code 인증·`setup-token`)
- https://bkman.tistory.com/45 (Hermes 훅·텔레그램 연동 글)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](2026-11-29-hermes-hook-harness.md) — Hermes에 붙이는 플러그인 계열 — OAuth 위임과 훅 강제를 같이 설계한다
- 🤝 함께 쓰기 (0.7): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) — 구독 한도로 위임하는 구성의 반대편 — 한도가 바닥날 때의 폴백

<!-- GRAPH_LINKS_END -->
