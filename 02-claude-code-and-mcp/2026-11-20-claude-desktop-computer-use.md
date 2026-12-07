# Claude Desktop Computer use로 PC 앱 자동 조작·예약 실행

<!-- relations
relations:
  - type: alternative
    target: ../05-infra-and-device/2026-11-29-shizuku-autojs6.md
    weight: 0.3
    note: PC 앱 조작 vs 폰 화면 자동화 — 기기 쪽 대안
-->

**날짜** 2026-11-20 · **태그** `#ClaudeDesktop` `#ComputerUse` `#예약` `#한계`

**한 줄** Claude Desktop Computer use — Enable computer use + Keep computer awake를 켜면 PC 앱 조작·예약 실행이 되지만 화면 점유와 중단 위험이 있다 · **읽을 때** PC 앱 조작 자동화·예약 실행의 범위를 볼 때

## 원본 질문 & 캡처

"얻은 사진을 클로드컴퓨터로 내 컴퓨터를 조작하게 해서 카카오톡에 특정 시간에 보내도록 하고 싶어 사용법을 알려줘", "이 방식으로 카카오톡 피시앱에 전송도 가능해?"라고 물었다.

## 기술 핵심 요약

- **준비(Windows Claude Desktop)**:
  - `Enable computer use` 켜기
  - `Keep computer awake` 켜기(절전으로 중단되지 않게)
  - 처음 대상 앱(카카오톡 등)을 조작할 때 **접근 승인 팝업**이 뜨므로 테스트로 미리 허용
- **예약 실행**: `Scheduled`에 작업을 등록. PC가 켜져 있어야 하고, **정시 대비 최대 10분가량 오차**가 날 수 있다.
- **메신저 전송 팁**: PowerShell로 이미지를 클립보드에 넣고 `Ctrl+V` → `Enter`로 보내게 지시하면 좌표 클릭보다 안정적.
- **한계·주의**: 화면 좌표·해상도·테마 변화에 취약하고, 시스템 시계를 실제와 다르게 보이도록 조작하는 방식은 신뢰할 수 없어 **요청을 거절**했다(시각 조작은 로그·메시지 타임스탬프 위조로 이어짐).

## 에이전트 적용 방안

- **control-room**: API가 없는 PC 앱 작업(사내 관리 프로그램, 카카오톡 전송)만 computer use로 넘기고, 가능한 것은 전부 API/스크립트로 처리해 결정성을 확보.
- **Hermes**: "예약 시각 ±10분" 한계를 전제로, 정시가 중요한 알림은 텔레그램 봇(즉시 전송)으로 보낸다.
- **보안**: 자동 전송은 받는 사람·내용을 승인 목록에 고정해 오발송을 막는다.

## 참고 링크

- https://support.anthropic.com (Claude Desktop computer use·Scheduled tasks)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [Shizuku + AutoJs6 — 루팅 없이 폰 화면을 코드로 자동 조종하기](../05-infra-and-device/2026-11-29-shizuku-autojs6.md) — PC 앱 조작 vs 폰 화면 자동화 — 기기 쪽 대안

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [Aside — 사내 업무를 브라우저 에이전트로 옮긴 5가지 이유](../00-threads-automation-inbox/2026-12-03-aside-browser-agent-adoption.md) — 브라우저 계층 vs OS(컴퓨터 유즈) 계층 — Aside는 브라우저만 다룬다
- ↔️ 비교/대안으로 참조함 (0.3): [Aside(어사이드) + 디스코드 vs Claude 리모트 컨트롤](../01-agents-and-orchestration/2026-11-29-aside-discord-remote.md) — 밖에서 PC를 움직이는 다른 경로 — 디스코드 봇 vs Computer use

<!-- GRAPH_LINKS_END -->
