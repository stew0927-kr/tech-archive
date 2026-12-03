# Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"

**날짜** 2026-11-29 · **태그** `#Hermes` `#훅` `#플러그인` `#에이전트안정화`

**한 줄** 프롬프트·스킬은 확률적 힌트 → 100% 보장이 필요하면 Hermes 플러그인 훅 pre_gateway_dispatch에서 선조회 결과를 주입하거나 경로를 차단한다 · **읽을 때** 프롬프트가 무시되는 동작을 코드로 막을 때

## 원본 질문 & 캡처

"대시보드에서 수정을 하면 에이전트가 도구를 통해서 보고 답해야 되는데, 이전 대화를 보고 답하는 경향이 가끔 발견돼. 규칙 프롬프트에 '매번 도구로 다시 확인한다'고 적어야 하는데, 프롬프트라서 100% 지켜지지 않아. 티스토리 글에서 해결했던 그 방법을 정리해서 클로드한테 보내고 싶어."

(참고 글: `https://bkman.tistory.com/45`)

## 기술 핵심 요약

- **문제의 구조**: 프롬프트·스킬은 모델에게 주는 **권장 힌트**다. 확률적으로 무시될 수 있으므로 "항상 최신 상태를 조회한 뒤 답한다"를 100% 보장할 수 없다.
- **해결의 원리**: **Hermes 플러그인 훅 `pre_gateway_dispatch`** — 모델이 답을 생성하기 전, 메시지가 디스패치되는 지점에서 코드로 가로챈다.
  - 최신 상태 조회 결과를 **컨텍스트에 주입**하거나,
  - 조건에 맞지 않으면 **경로를 차단**한다.
- **핵심 문장**: "결정론적 강제가 필요하면 프롬프트가 아니라 훅(코드)으로 옮긴다."
- **주의**: 플러그인은 `hermes plugins enable`로 **opt-in** 활성화해야 하며, 상태 비교에 `Enum`을 쓸 때 문자열/직렬화 값이 섞이면 분기가 어긋날 수 있다.

## 에이전트 적용 방안

클로드(control-room/Hermes)에 넘길 요청문으로 다음 4가지를 정리했다.

1. **훅으로 최신 상태 선조회 + 컨텍스트 주입**: 대시보드 데이터를 읽어 답변 전에 자동 첨부. 조회 실패 시 "이전 대화로 답하지 말고 실패를 보고"하도록 차단.
2. **dirty 플래그 연동**: 대시보드 수정 시 `dirty=true`를 세우고, 훅이 이 플래그를 보고 재조회를 강제한 뒤 해제.
3. **도구 미호출 응답 가드레일**: 이번 턴에 도구 호출 기록이 없으면 응답을 반려하고 1회 재시도 — `docs/known-issues.md` 5번("산출물 없는 `done`")과 같은 계열.
4. **활성화·검증 절차**: `hermes plugins enable <name>` → 훅 로그로 주입/차단 이벤트 확인 → 회귀 테스트.

## 참고 링크

- https://bkman.tistory.com/45
- Hermes 플러그인 문서: `hermes plugins --help`

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.9): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](../00-threads-inbox/2026-12-02-agentproof-task-contract.md) — 계약을 종이쪽지로 두지 않으려면 훅·CI로 닫아야 한다 — 프롬프트는 확률적, 강제는 코드
- 🤝 이 문서와 함께 쓰기 (0.9): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — 검증을 '프롬프트'가 아니라 훅(Stop/SubagentStop exit 2)으로 강제하는 구현
- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 3 강제 계층(훅)의 원문
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [에이전트 거버넌스 — 대장·중단 조건·비용 한도·섀도 탐지](../00-threads-inbox/2026-12-02-agent-governance-registry.md) — 정책 집행은 문서가 아니라 실행 지점(훅)에서 한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Claude Code MCP Tasks — 느린 툴은 백그라운드로, 단 '두 번 돌려도 안전'이 전제](../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md) — 발행·결제 같은 비가역 툴은 승인 게이트에서 막고, 태스크로 넘기지 않는다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — 훅 1개를 '라이브러리'로 관리하고 실패 시 닫히게 만드는 확장
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](../02-claude-code-and-mcp/2026-12-01-chrome-devtools-mcp-autoconnect.md) — 승인 팝업·탭 범위는 사람 손에 달려 결정적이지 않다 — 무인에서 막아야 하는 것은 프롬프트가 아니라 훅
- 🤝 이 문서와 함께 쓰기 (0.8): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — 파일에 적은 규칙을 훅(exit 2)으로 강제하는 짝
- 🤝 이 문서와 함께 쓰기 (0.8): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 휴먼인더루프를 '프롬프트'가 아니라 코드 훅으로 강제하는 원칙
- ↔️ 비교/대안으로 참조함 (0.8): [하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙](../00-threads-inbox/2026-12-02-harness-adoption-pstack.md) — 직접 깎기 vs 사서 쓰기 — 남길 것은 프롬프트가 아니라 강제 계층이라는 공통 결론
- 🤝 이 문서와 함께 쓰기 (0.7): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](../00-threads-inbox/2026-12-02-harness-anatomy-recommendations.md) — 확장성·안전 하위시스템의 실제 구현(훅) — 권고 11의 실행면
- 🤝 이 문서와 함께 쓰기 (0.7): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — 재개·승인·한도 차단을 코드로 강제하는 계층
- 🤝 이 문서와 함께 쓰기 (0.7): [Hermes에 Claude Code를 OAuth로 붙이기 — 구독 한도로 무거운 작업 위임](2026-11-28-hermes-claude-code-oauth.md) — Hermes에 붙이는 플러그인 계열 — OAuth 위임과 훅 강제를 같이 설계한다
- 🤝 이 문서와 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — inbox 판정 결과를 훅이 읽어 중복 실행을 코드로 차단
- 🤝 이 문서와 함께 쓰기 (0.7): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](2026-11-29-dryforge-bounded-autonomy.md) — Dryforge는 마크다운 스킬이라 확률적 — 실제 강제는 훅이 맡는다
- 🤝 이 문서와 함께 쓰기 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](2026-12-01-n8n-nod.md) — Nod의 서버측 trust check는 훅과 같은 자리 — 다만 모델 판단이라 훅만큼 결정적이지 않다는 대조
- 🤝 이 문서와 함께 쓰기 (0.7): ["나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기](../06-tools-and-ui/2026-11-29-code-structure-for-review.md) — 결정론적 강제는 코드로 — 같은 원칙의 실행 사례
- ↔️ 비교/대안으로 참조함 (0.5): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](../00-threads-automation-inbox/2026-12-04-claude-code-hooks-selective.md) — 같은 발상을 다른 런타임(Hermes 플러그인)에서 구현한 문서
- ↔️ 비교/대안으로 참조함 (0.3): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) — 같은 '훅으로 강제' 발상이지만 호스트가 다르다(Claude Code vs Hermes)

<!-- GRAPH_LINKS_END -->
