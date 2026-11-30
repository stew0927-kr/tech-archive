# GitHub `Authorize your device` — 8자리 코드는 어디서 보나

**날짜** 2026-11-26 · **태그** `#GitHub` `#인증` `#디바이스코드` `#CLI`

**한 줄** Authorize your device의 8자리 코드는 메일·인증 앱이 아니라 로그인을 요청한 원래 터미널 창에 One-time code로 떠 있고 곧 만료된다 · **읽을 때** 기기 인증 코드가 화면에서 안 보일 때

## 원본 질문 & 캡처

GitHub `Authorize your device`(계정 `stew0927-kr`) 8자리 코드 입력 화면을 보내며 "이거 어디서 로그인해?"라고 물었다.

## 기술 핵심 요약

- 메일이나 인증 앱으로 오는 코드가 **아니다**.
- 방금 GitHub 로그인을 **요청한 원래 프로그램·터미널 창**에 `One-time code: XXXX-XXXX` 형태로 떠 있는 8자리를 그대로 입력한다.
- 코드는 짧게 만료되므로, 입력 화면이 뜬 상태에서 **원래 창으로 돌아가 코드를 복사**해야 한다.
- 같은 방식(디바이스 코드 OAuth)이 `gh auth login`, Codex CLI, AI:GO 2.0의 ChatGPT 연동 등에서도 쓰인다.

## 에이전트 적용 방안

- **오라클 서버**: 헤드리스 서버에서는 브라우저 로그인이 불가능하므로 `gh auth login --with-token` 또는 디바이스 코드 흐름을 쓴다. 코드를 텔레그램으로 전달 → 사용자가 화면에서 승인하는 절차가 자연스럽다.
- **Hermes**: 인증이 필요한 순간에만 사용자에게 "코드 + 입력 URL" 한 쌍을 카드로 보내고, 완료 이벤트를 받아 후속 작업 진행.
- **보안**: 일회용 코드는 로그·문서에 남기지 않는다.

## 참고 링크

- https://github.com/login/device
- https://cli.github.com/manual/gh_auth_login

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

아직 다른 문서와 연결되지 않았습니다. 다른 문서와 관계가 생기면 문서 상단 `relations`에 `- type: synergy` / `target: ../카테고리/문서.md`를 추가하고 `python3 scripts/build_graph.py`를 실행하세요.

<!-- GRAPH_LINKS_END -->
