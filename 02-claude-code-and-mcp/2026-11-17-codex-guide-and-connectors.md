# Codex 사용 조원용 가이드와 커넥터·플러그인 현황 정리

<!-- relations
relations:
  - type: synergy
    target: 2026-11-25-mcp-4kinds.md
    weight: 0.7
    note: 조원용 커넥터 현황 정리의 근거 조사
-->

**날짜** 2026-11-17 · **태그** `#Codex` `#커넥터` `#플러그인` `#팀협업`

**한 줄** Codex 사용자용으로 클로드 전용 지시를 걷어낸 별도 가이드(A4 5쪽)를 만들고, 저장소는 Settings → Danger Zone → Make private로 전환한다 · **읽을 때** 조원에게 Codex를 안내하거나 저장소 공개 범위를 바꿀 때

## 원본 질문 & 캡처

"깃헙에 조원들 초대했어. 이거 퍼블릭에서 비공개로 전환 어디서 해?", "지피티 유료 코덱스를 쓰는 조원들을 위한 지침서도 따로 만들어줘. 코덱스에서 해야 할 것만 분리해서", "내가 갖고 있는 커넥터와 플러그인들… 클로드코드와 코덱스 조원들 모두가 참고할 수 있도록 참고서 하나 만들 건데"라고 지시했다.

## 기술 핵심 요약

- **저장소 공개→비공개**: `Settings` → 맨 아래 `Danger Zone` → `Make private`. (조원 초대 후에는 Collaborator 권한이 그대로 유지된다.)
- **Codex 전용 가이드**: 클로드 전용 지시(스킬·MCP·`/model`)를 걷어내고, Codex에서 실제로 해야 할 것(브랜치 규칙, `AGENTS.md` 준수, 테스트 명령, PR 본문 형식)만 분리한 A4 5쪽 PDF·DOCX.
- **계정에 실제로 있던 자산(2026-11-17 확인)**:
  - 커넥터 13종: `alphaXiv`, `Canva`, `Consensus`, `Context7`, `Exa`, `Figma`, `GitHub 통합`, `Google Docs/Drive/Sheets/Slides`, `Lacuna Research`, `Subframe`
  - 플러그인 11종, 커스텀 스킬 6종
- **운영 원칙(사용자 규칙)**: 클로드에 맡긴 문서 작업의 **산출물 본문은 반입하지 않고 완료 사실·링크만** 보고. 작업 중단 지시가 오면 전송 전 취소해 **한도 소모 0%**로 끊는다.

## 에이전트 적용 방안

- **팀 온보딩 문서 세트**: `README`(공통) + `CLAUDE.md`/`AGENTS.md`(도구별) + `docs/team-guide-claude.md`·`docs/team-guide-codex.md`로 나누면 조원이 자기 도구만 읽으면 된다.
- **Hermes**: 위임 프롬프트에 "산출물 본문 반입 금지" 규칙을 시스템 지침으로 넣어 컨텍스트 오염을 막는다.
- **control-room**: 커넥터/플러그인 인벤토리를 문서 한 곳에 두고, 어떤 작업에 어떤 커넥터를 쓰는지 표로 관리.

## 참고 링크

- https://docs.github.com (저장소 공개 범위 변경)
- https://github.com/openai/codex

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame](2026-11-25-mcp-4kinds.md) — 조원용 커넥터 현황 정리의 근거 조사

<!-- GRAPH_LINKS_END -->
