# "Orca가 필요 없어지는" Claude Code Mod 4종 조사

**날짜** 2026-11-27 · **태그** `#ClaudeCode` `#모드` `#플러그인` `#모니터링`

**한 줄** 이 Mod 4종은 웹 계정 스킬이 아니라 PC의 Claude Code CLI에 설치하는 것이라 사용자가 직접 명령을 실행해야 한다 — flightdeck+uhd-kanban이면 Orca 없이 병렬·상태 보기가 상당 부분 가능 · **읽을 때** 클로드 코드 자체 기능으로 관제를 대체할지 볼 때

## 원본 질문 & 캡처

스레드 캡처를 보내며 "이 플러그인 알아봐줘. 그리고 너가 내 클로드에 넣어줄 수 있는지 봐봐"라고 요청했다. 캡처 제목은 "Orca가 필요 없어지는 클로드 코드 사용하면서 애용하는 플러그인 & 모드"였고 `flightdeck`, `Inbox`, `uhd-kanban(hwanyong/skill-kanban)`, `vmq`가 적혀 있었다.

![캡처](../assets/2026-11-27/1000052153-8b89a0318ba0444ea9c65bd1ec0fd132.jpg)

## 기술 핵심 요약

| 이름 | 정체 | 요구 버전 | 비용·주의 |
|---|---|---|---|
| `flightdeck` (`scasella/claude-flightdeck`) | 컨텍스트·비용·권한 체크 `GATE`, 서브에이전트 카드·로그를 띄우는 **실시간 대시보드 모드** | v2.1.289+ | — |
| `Inbox` (`petekp/inbox`) | 에이전트 질문(버튼 답변)·할 일·발견사항(`Finds`)·PR을 `/inbox` 패널에 모음 | v2.1.287+ | **턴마다 Sonnet 1회 호출** → 한도 소량 소모 |
| `uhd-kanban` (`hwanyong/skill-kanban`) | `kanban/*.md` 카드별로 모델·`effort`를 붙여 `claude --bg` 세션 실행 | v2.1.312+, Node 21+ | **macOS 기준 개발**, 윈도우 동작 미검증 |
| `vmq` | 공개 디렉토리(`claude-mods.com`, `statuslin.es`)에 없음 → 작성자 커스텀·비공개 추정 | — | — |

- **중요**: 이들은 `claude.ai` 웹 계정에 올리는 일반 스킬이 아니라 **PC 로컬 Claude Code CLI(또는 Desktop `Code` 탭)에 설치하는 "Claude Code Mod"** → 대신 설치해 줄 수 없고, `claude plugin marketplace add` / `install` 명령을 사용자가 PC에서 실행해야 한다.

## 에이전트 적용 방안

- **Orca 대체 관점**: `flightdeck`(모니터링) + `uhd-kanban`(카드 단위 백그라운드 실행) 조합이면 Orca 없이도 "여러 작업 병렬 + 상태 보기"가 상당 부분 가능. 단 윈도우 환경에서 `uhd-kanban` 검증이 필요.
- **한도 관리**: `Inbox`는 편하지만 턴당 모델 호출이 붙는다 → 무료·저한도 구간에서는 끄고, 마감 주간에만 켠다.
- **control-room**: `flightdeck`의 `GATE`(권한·비용 체크) 개념을 대시보드 상단 배지로 차용.

## 참고 링크

- https://github.com/scasella/claude-flightdeck
- https://github.com/petekp/inbox
- https://github.com/hwanyong/skill-kanban

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Code 실행 모드 정리 — 오토모드·플랜모드·`/model opusplan`](2026-11-11-claude-code-modes.md) — 모드·모델 배분을 실제 플러그인으로 확장한 사례
- ↔️ 비교/대안으로 참조함 (0.4): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](2026-11-30-claude-code-34-plugins.md) — 같은 '클로드 코드에 붙이는 도구'를 Mod/마켓플레이스 쪽에서 고른 목록
- ↔️ 비교/대안으로 참조함 (0.3): [Orca(오르카) — 여러 CLI 에이전트를 한 화면에서 병렬 실행하는 관제 앱](../01-agents-and-orchestration/2026-11-29-orca.md) — 'Orca가 필요 없어지는' 클로드 코드 자체 조합

<!-- GRAPH_LINKS_END -->
