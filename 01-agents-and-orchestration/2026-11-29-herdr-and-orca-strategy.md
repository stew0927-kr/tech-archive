# herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-orca.md
    weight: 0.7
    note: 기능 중복 70%·상호보완 — 함께 비교해야 도입 순서가 정해진다
-->

**날짜** 2026-11-29 · **태그** `#agent` `#herdr` `#Orca` `#오케스트레이션` `#Hermes` `#ClaudeCode` `#MCP` `#OracleCloud` `#control-room` `#tmux`

**한 줄** herdr = tmux의 에이전트 특화판(Rust 단일 바이너리, blocked/done 자동 감지), Orca = Electron 관제 앱 — 기능 중복 70%·상호보완이라 1차는 herdr만 도입 · **읽을 때** 에이전트 병렬 작업대를 무엇부터 도입할지 정할 때

## 원본 질문 & 맥락

한 세션에서 이어서 물었다(텍스트만, 캡처 없음). 질문 순서와 요지:

1. "herdr이 뭐고 내 에이전트에 어떻게 적용가능해?"
2. "herdr에 대해 얘기해보자. orca랑 역할이 중복돼? 아님 상호보완이야?"
3. "orca와 herdr 둘 다 공통집합에 대한 부분을 할 수 있게 열어두는 거지? 서버에서 오케스트레이션(PC를 닫고 폰으로 대시보드나 텔레 통해서 시키기)할 때는 herdr과 oracle이 둘 다 만족돼야 가능한 거야?"
4. "개발 자동화 오케스트레이션 하려면 herdr 써야 한다는 거지? 이때 띄우는 CLI는 내 클로드코드 구독제를 쓸 수 있는 거야? CLI 작업시키는 프롬프트는 Hermes 두뇌 모델로 적는 거야?"
5. "내가 PC에서 사용할 때는 orca를 사용하는 거야? herdr을 그대로 사용하는 건 별로야? 하나로 두는 것보다 두 개로 두는 게 좋은 거야?"
6. "herdr 터미널 작업대를 내 대시보드에서 보게 하면 orca의 UI와 git 브랜치라던가 diff 기능 전부 넣을 수 있어?"
7. "그러면 1차적으로는 herdr만 붙여보자. 추후에 orca가 필요하면 생각해보고. 지금까지 herdr·orca에 대해 했던 얘기를 또 정리해서 넣어놔줘. 빼먹지 않고 정리해."

배경: 바로 앞에서 [`Orca`](2026-11-29-orca.md)의 정체·`control-room` 연계 방식과 [`Gemini 4 Neon 대시보드 오케스트레이터`](2026-11-29-gemini-neon-dashboard-orchestrator.md) 구조를 정리한 직후였다. 즉 **"개발 자동화용 작업대를 무엇으로 통일하고, 24시간 서버·폰 오케스트레이션에 무엇이 꼭 필요한가"**를 확정하는 논의다.

## 1) herdr 핵심 개념 & 기능

- **무엇**: AI 코딩 에이전트 전용 **터미널 멀티플렉서** — 쉽게 말해 **tmux의 에이전트 특화판**. 에이전트는 진짜 터미널 pane 안에서 셸·로그·프롬프트·실행 중 프로세스를 그대로 유지한 채 돌아간다.
- **형태**: **Rust 기반 단일 바이너리**, CLI `herdr`(+ 서버·클라이언트 서브커맨드)와 **데스크톱 앱 `herdr-app`**. Windows·Linux·macOS 지원. Orca(Electron 모노레포)보다 훨씬 가볍다.
- **에이전트 상태 자동 감지**: 화면에 그려지는 내용을 분류해 `working` / `blocked` / `done` / `idle`을 판별하고, pane → tab → workspace로 상태를 롤업해 **"지금 내 답을 기다리는 창"**으로 바로 점프시킨다. 그래서 터미널을 하나하나 폴링할 필요가 없다.
- **끊겨도 유지·자동 복구**: 창을 닫거나 SSH가 끊겨도 에이전트는 백그라운드 서버에서 계속 돈다. 데스크톱 앱이 아니라 **서버(herdr-core)가 실행 주체**이기 때문. 통합(integration)을 설치한 에이전트는 **세션 ID를 보고**해 두었다가 서버 재시작 뒤 `hermes --resume <id>`처럼 **같은 세션으로 다시 붙여** 준다(에이전트 이름도 유지되어 중복 생성이 없다).
- **주요 연동 생태계**:
  - `herdr integration install hermes` — Hermes 홈에 **`herdr-agent-state` 플러그인**을 깔고 `config.yaml`의 `plugins.enabled`에 등록. Hermes가 Herdr pane 안에서 돌 때 **재개 가능한 세션 ID를 Herdr에 보고**한다(설치 후 Hermes 재시작 필요). Hermes는 Herdr이 인식하는 정식 지원 에이전트 중 하나다.
  - `hermes-on-herdr` — Herdr 플러그인. **신뢰하는 Hermes Profile 하나를 현재 Herdr 세션에 바인딩**해, 그 Gateway를 관리 pane에서 띄운다. 즉 **Hermes가 Herdr 세션의 지휘자(M2: "Hermes manages Herdr, Herdr manages your engineering agents")**가 된다. Hermes에 이미 붙어 있는 디스코드·텔레그램·슬랙 채널로 밖에서 일을 배정하고 진행을 확인할 수 있어, **SSH 로그인·원격 데스크톱·VPN·제어 포트 노출 없이** 원격 관리가 된다. Herdr 제어 연결 자체는 로컬에 남는다.
  - `herdr-mcp` / `herdr-mesh` — Herdr CLI를 **MCP 도구로 감싼 stdio 브리지**. 에이전트가 **다른 창(pane)을 읽고, 프롬프트를 보내고, 상태·출력을 기다리는** 것이 본체다. `herdr-mcp` 기준 도구: `list_workspaces` · `list_tabs` · `list_panes` · `list_agents` · `get_agent` · `read_pane` · `prompt_agent` · **`wait_agent`(idle/working/blocked/done까지 대기)** · `send_text` · `send_keys` · `run_command` · `wait_for_output` · `split_pane` · `close_pane`. `herdr-mesh`는 `herdr_relay`(메시지 전달·제출) · `herdr_handoff`(작업 보내고 기다렸다 결과 회수) · `herdr_agent_send` · `herdr_agent_wait` · `herdr_agent_start` · `herdr_pane_*`/`herdr_tab_*`/`herdr_workspace_*`/`herdr_session_*` 계열을 노출하고, `herdr-mesh install`로 Claude Code·Codex·opencode에 자동 등록한다.
  - **보안 경계**: `herdr-mcp`는 인증·샌드박스가 없는 **로컬 stdio 전용**이다. 이 서버를 띄울 수 있는 클라이언트는 내 터미널 pane에서 임의 명령을 실행하고 화면 내용을 읽을 수 있으므로, **내 PC에서 신뢰하는 클라이언트에만** 물려야 한다.

## 2) Orca vs herdr — 중복인가 상호보완인가

**결론: 겉으로는 70% 겹치고, 파고들면 "사람용 작업실(Orca)" vs "에이전트·서버용 엔진실(herdr)"로 성격이 갈린다.**

- **공통집합(중복 70%)**: 둘 다 Claude Code·Codex·`agy`·Hermes 같은 CLI 에이전트를 **여러 창에 동시에 띄우고**, 지금 일하는 중인지 멈췄는지 **상태를 보며**, **원격 SSH 머신까지 한곳에서** 관리한다. 그래서 **내 Windows PC에서 코딩 창 여러 개 띄우는 용도로 둘을 같이 켜두면 100% 중복**이다.

| 항목 | `Orca` | `herdr` |
|---|---|---|
| 성격 | 사람이 보기 편한 **종합 사무실 GUI** | 서버·에이전트 협업용 **가벼운 터미널 작업대** |
| UI | 채팅 UI, 코드 diff 화면, 모바일 앱, Orca Bots | TUI/터미널 + 소켓·JSON API, (데스크톱 앱 `herdr-app`) |
| Git | **worktree 자동 분리** | 직접 다룸(`git branch`/`diff`/`worktree`는 별도) |
| 무게 | Electron 모노레포, 다소 무거움 | Rust 단일 바이너리, 가벼움 |
| 최적 환경 | 내 PC에서 눈으로 보며 병렬 코딩 | 오라클 **Ubuntu 서버**에서 24시간 무인 운전 |
| 에이전트 협업 API | MCP 지원(외부 `/mcp` 연결) | **MCP·소켓 API가 본체**(`wait_agent`, `read_pane`) |
| 라이선스·비용 | MIT, 무료 | 오픈소스(Apache 2.0), 무료 |

- **하나로 통일 vs 분리**: **처음부터 둘 다 쓸 필요 없이 하나로 통일하는 게 유리**하다. **PC에서도 `herdr` 하나로 통일해도 전혀 문제없다.** 기준은 하나다.
  - **`herdr` 하나로 통일(추천)**: PC와 오라클 서버를 같은 툴·같은 방식으로 다루고, Hermes가 다른 CLI 에이전트를 부려먹는 자동화(`herdr-mcp`)까지 바로 연결하고 싶을 때.
  - **PC만 `Orca`로 따로**: "서버 자동화는 나중에 `herdr`로 하더라도, PC에서는 터미널보다 채팅 UI·worktree 자동 분리·diff 화면을 보며 직접 작업하는 게 중요하다"일 때.
  - 이미 직접 만든 `control-room` 대시보드가 있으므로 **PC에 `herdr` 하나만 써보다가**, "GUI 채팅·worktree 관리가 아쉽다" 싶을 때만 `Orca`를 추가하는 편이 덜 복잡하다.

## 3) 서버·개발 자동화 오케스트레이션 구조 (Oracle + herdr + Hermes + Claude Code)

**Oracle(24시간 서버) vs herdr 필수 여부**

- **Oracle = 필수**: PC를 닫으면 Windows가 잠들기 때문에, 폰(텔레그램·대시보드)으로 24시간 오케스트레이션하려면 **깨어 있어 줄 24시간 서버가 반드시 필요**하다.
- **herdr = 선택**: 서버에서 **무엇을 굴리느냐**로 갈린다.
  - **herdr 없이 충분**: `Hermes` + `control-room` 백엔드만 `systemd`/Docker로 24시간 켜두고, Hermes가 무료 API(`Gemini 4 Hydrogen`·`Groq`·`Nemotron`)나 파이썬 스크립트(`shorts-pipeline`)를 직접 실행하는 구조. 이것만으로도 폰에서 오케스트레이션은 완결된다.
  - **herdr이 정석**: 서버 안에서 **여러 CLI 코딩 에이전트를 창으로 띄워** 서로 일을 주고 `wait_agent`로 완료를 기다리는 **개발 자동화 오케스트레이션**을 하려면 `herdr`이 맞다.

**구독제 CLI 활용**

- `herdr`은 OAuth 토큰을 빼돌리는 방식이 아니라 **공식 `claude` CLI 창을 열어 주는 것**이다. 그 창 안에서 `/login`으로 준혁님 계정을 한 번 연결해 두면 **Claude Pro/Max 구독 한도를 그대로, 안전하게** 쓴다(오라클 리눅스에서는 최초 1회 로그인 인증이 필요).
- 반면 **`agy`(Gemini 4 Neon)**는 구글 로그인 특성상 **로그인된 내 PC 쪽에서 굴리는 것이 수월**하다(오라클 리눅스에서 새로 인증하는 것보다). *2026-12-01 약관 개정으로 **수정하지 않은 `agy`를 herdr pane에 띄우고 다른 에이전트(`herdr-mcp`·Neon·Hermes 도구)가 일을 넣고 결과를 받는 것은 허용**된다(하위 에이전트·헤드리스). 서버에서도 SSH 로그인(URL+코드)으로 공식 로그인하면 된다. 여전히 금지는 **Hermes의 모델 공급자를 `agy` 세션으로 바꾸는 것**(원본 모델 프록시)과 자격 증명 복사다 — [`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md).*

**역할 분담 (가성비 구조)**

```
[폰: 텔레그램 / 대시보드]  ← 큰 지시("이 기능 구현하고 테스트까지")
        │
        ▼
[Hermes 두뇌: 무료 Gemini 4 Hydrogen / Groq / Nemotron]
        │  맥락 파악 → claude CLI에 넣을 구체적 작업 프롬프트 작성
        ▼
[herdr]  ── pane 안의 공식 `claude` CLI(준혁님 Pro/Max 구독) / `agy` / Codex
        │  작업 실행 → 상태 감지(done)
        ▼
[Hermes]  완료 신호 수신 → 결과만 요약해 폰으로 보고
```

- **지휘자(Hermes)는 무료 API 모델, 일꾼(Claude Code·`agy`)은 구독제 고성능 모델**이라 코딩 품질은 그대로 유지하면서 비용은 무료 쪽에 둔다.
- 이 구조가 성립하려면 **host·Herdr·Gateway가 계속 온라인**이어야 하고, 메시징·모델 서비스 접근과 채널 자격증명·허가된 메신저 ID 설정이 필요하다.

## 4) control-room 대시보드 통합 & 1차 로드맵 결정

- **가능 여부: 가능하다.** `herdr`가 각 에이전트 상태(`working`·`blocked`·`done`)와 pane 출력을 **소켓/JSON API**(`status`, `read_pane`)로 내보내므로, `control-room` 백엔드(FastAPI)가 그것과 `git branch`·`git diff`·`git worktree` 결과를 읽어 **React 화면에 그리면** Orca의 **에이전트 상태 보드·브랜치 관리·diff 뷰**를 `control-room` 안에 전부 구현할 수 있다.
- **차이는 "지금 당장 vs 내 입맛대로"**:
  - `Orca`: 남이 다 만들어 둔 완성품이라 깔자마자 쓰지만, 내 대시보드와 따로 논다.
  - `herdr` + `control-room`: diff 뷰어·브랜치 UI를 직접(또는 에이전트를 시켜) 붙이는 **공수는 들지만**, 한 번 붙이면 오라클 서버·PC·한양대 LMS·에이전트 관제까지 **진짜 '내 전용 종합 관제실' 하나로 통합**된다.
- **최종 결정(2026-11-29)**: **1차적으로는 `herdr`만 붙여서 진행**하고, **`Orca`는 추후 필요할 때 재검토**한다. (PR 정리·오라클 서버 확보 후 `control-room`의 `두뇌` 탭에 `herdr` 상태와 `git diff`를 붙이는 것이 다음 후보 작업.)

## 기술 핵심 정확성 보강 (사이트 원문 대조, 2026-11-29)

논의 중 확인한 내용에 덧붙여, `herdr.dev` 원문에서 확인한 사실:

- 사이트에는 **두 갈래**가 있다. 이 문서에서 말한 터미널 멀티플렉서는 **`Herdr TUI`**(원조, `herdr.dev/tui`, 자체 서버)이고, `herdr.dev` 첫 화면의 **`Herdr` 앱은 `herdr-core` 위에 새로 만든 별도 프로그램**(앱·core·TUI 모두 Apache 2.0). **둘은 에이전트를 공유하지 않는다**(TUI에서 띄운 에이전트는 앱에 보이지 않음). 따라서 "터미널 작업대"로 쓸 대상은 **TUI(`herdr` CLI)**이고, `herdr-app`은 그 위의 GUI 프런트로 이해해야 한다.
- 에이전트 상태는 **OSC 7501** 오픈 상태 프로토콜로도 보고된다(스크립트 한 줄로 자기 프로세스를 에이전트처럼 보이게 할 수 있음). 사이트 기준 **에이전트 22종 CLI 감지**.
- 앱 쪽은 SSH·Tailscale로 여러 머신을 한 사이드바에 모으고 **iPhone/iPad/Android 앱**도 제공한다. 다만 **기계가 재부팅되거나 `herdr-core`가 멈추면 프로그램도 멈추고, Herdr이 에이전트를 자동 재시작·작업 재개하지는 않는다**(pane은 같은 폴더의 셸로 돌아옴). "끊겨도 유지"는 **앱 종료·업데이트·SSH 단절**까지이고, **OS 재부팅은 예외**라는 점을 설계에 반영해야 한다.

## 참고 링크

- https://herdr.dev — Herdr 앱(`herdr-core` 기반)
- https://herdr.dev/tui/ — Herdr TUI(터미널 멀티플렉서 본체), 문서: `/tui/docs/agents/`, `/tui/docs/integrations/`, `/tui/docs/session-state/`
- https://github.com/herdrdev/herdr — TUI/CLI 저장소
- https://github.com/herdrdev/herdr-app — 데스크톱 앱 저장소
- https://github.com/aelaguiz/herdr-mcp — Herdr CLI → MCP(stdin 브리지, `wait_agent`·`read_pane`)
- https://github.com/nocoo/hermes-on-herdr — Hermes를 Herdr 세션의 지휘자(M2)로
- https://github.com/runchr-works/herdr-mesh — `herdr-mesh`(handoff·relay·agent_* MCP 도구 모음)
- 비교 대상: [`Orca`](2026-11-29-orca.md)
- 대시보드 오케스트레이션 설계: [`Gemini 4 Neon 대시보드 오케스트레이터`](2026-11-29-gemini-neon-dashboard-orchestrator.md)
- 구독 세션 위임 선례: [`Hermes에 Claude Code를 OAuth로 붙이기`](2026-11-28-hermes-claude-code-oauth.md)
- 무료 두뇌 모델 한도: [`무료 LLM 3종 비교`](../03-models-and-apis/2026-11-29-free-llm-compare.md)
- 오라클 서버 준비: [`오라클 무료 티어의 함정`](../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md), [`오라클 오사카 A1 자동 재시도 스크립트`](../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [Orca(오르카) — 여러 CLI 에이전트를 한 화면에서 병렬 실행하는 관제 앱](2026-11-29-orca.md) — 기능 중복 70%·상호보완 — 함께 비교해야 도입 순서가 정해진다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 1 작업대(herdr) 선택의 근거
- 🤝 이 문서와 함께 쓰기 (0.8): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — 팬아웃 실행면(pane·worktree)의 선택 근거
- 🤝 이 문서와 함께 쓰기 (0.7): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](../00-threads-automation-inbox/2026-12-14-long-run-wake-mcp-events-swarm.md) — 기존 문서는 herdr가 "무엇인가" — herdr-swarm-kit은 같은 도구로 끝까지 돌린 실행 증거와 부품 명세
- 🤝 이 문서와 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — 선점(claim) 창구를 herdr 작업대 위에서 돌리는 조합
- 🤝 이 문서와 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 병렬 패턴을 실제로 굴리는 작업대(herdr pane) 선택 근거
- 🤝 이 문서와 함께 쓰기 (0.7): [Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지](2026-12-01-antigravity-terms-update.md) — herdr-mcp로 agy pane에 일을 넣는 구성이 '하위 에이전트로 호출'로 허용됨
- 🤝 이 문서와 함께 쓰기 (0.5): [클로드 CLI를 서버에 설치하기 — 비대화형(`claude -p`) 모드](../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md) — CLI 세션을 pane에 띄워 병렬로 돌리는 전제
- ↔️ 비교/대안으로 참조함 (0.3): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](2026-12-23-three-ai-universal-harness.md) — Herdr·Orca는 사람이 여러 CLI 세션을 관제, 이 글은 본부장이 CLI로 회사를 굴리고 교대하는 쪽

<!-- GRAPH_LINKS_END -->
