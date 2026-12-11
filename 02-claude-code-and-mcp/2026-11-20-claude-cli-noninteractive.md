# 클로드 CLI를 서버에 설치하기 — 비대화형(`claude -p`) 모드

<!-- relations
relations:
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md
    weight: 0.5
    note: CLI 세션을 pane에 띄워 병렬로 돌리는 전제
-->

**날짜** 2026-11-20 · **태그** `#ClaudeCode` `#CLI` `#자동화` `#서버`

**한 줄** claude CLI는 Node.js 없이 공식 인스톨러로 리눅스에 설치되고, 서버·스크립트 호출은 비대화형 claude -p로 한다 · **읽을 때** 서버·스크립트에서 클로드를 비대화형으로 돌릴 때

## 원본 질문 & 캡처

"너 클로드 cli 깔 수 있어?", "비대화형 모드는 뭐야"라고 물었다.

## 기술 핵심 요약

- **설치**: `https://claude.ai/install.sh` 공식 네이티브 바이너리 인스톨러 — **Node.js 없이** 리눅스(x86_64)에 바로 설치된다.
- **대화형 vs 비대화형**:
  - 대화형: `claude` 실행 후 채팅창처럼 계속 켜 두고 중간에 묻고 답한다.
  - 비대화형: `claude -p "할 일"` — 쪽지로 한 번에 넘기면 작업·검증까지 혼자 끝내고 결과만 내놓고 종료. 필요하면 `--resume`으로 이어서 지시.
- **한도·환경 판단**: 셸 1회 실행에 최대 5분 제한이 있는 환경이라면 **작은 수정·빠른 점검엔 CLI**, 10~20분 걸리는 큰 구현은 `claude.ai/code` 웹 세션이 안정적.
- **인증**: Pro 계정 사용은 최초 1회 브라우저 로그인(또는 `claude setup-token`으로 OAuth 토큰 발급)이 필요.

## 에이전트 적용 방안

- **오라클 서버**: `install.sh` + `CLAUDE_CODE_OAUTH_TOKEN`으로 24/7 위임 워커 구성. cron/`systemd timer`로 정기 작업(테스트, 린트, 문서 갱신) 실행.
- **Hermes**: `cc-delegate`가 `claude -p`를 호출하는 구조의 기반. 실패·타임아웃은 재시도 1회 후 다른 모델로 폴백.
- **shorts-pipeline**: 자동 생성 코드 리뷰(`claude -p "리뷰만"`)를 PR 직전 단계로 넣기 좋다.

## 참고 링크

- https://claude.ai/install.sh
- https://docs.anthropic.com/en/docs/claude-code

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.5): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md) — CLI 세션을 pane에 띄워 병렬로 돌리는 전제

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Code MCP Tasks — 느린 툴은 백그라운드로, 단 '두 번 돌려도 안전'이 전제](../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md) — 원샷 `claude -p`는 태스크를 받지 못한다 — 비대화형 실행 형태와 직접 맞물림
- 🤝 이 문서와 함께 쓰기 (0.7): [듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안](../07-claude-duet-and-muse/2026-12-12-control-room-duet-muse-judgment.md) — headless(`claude -p`)가 우리가 실제로 부를 수 있는 유일한 실행 표면이다

<!-- GRAPH_LINKS_END -->
