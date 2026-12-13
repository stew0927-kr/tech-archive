# 시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 무인 실행의 3중 계측·저널·워치독이 "돌았나·끝났나"를 맡았다 — 이 문서는 "무엇이 끝났다는 것을 어떻게 아나"와 "멈춘 것을 어떻게 이어가나"를 더한다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md
    weight: 0.7
    note: MCP Tasks는 2분 초과 도구를 백그라운드로 — SEP-3415는 스펙이 "스스로 시작한 장기 작업은 Events가 아니라 Tasks"라고 역할을 나눈다
  - type: synergy
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.6
    note: 재개는 상태가 트랜잭션에 있어야 성립한다 — "대화 재개 ≠ 세계 상태 복원"의 구현 쪽
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md
    weight: 0.7
    note: 기존 문서는 herdr가 "무엇인가" — herdr-swarm-kit은 같은 도구로 끝까지 돌린 실행 증거와 부품 명세
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md
    weight: 0.6
    note: handoff/subagent/workflow 구분에 "보드 버전 쓰기·@name 깨우기"라는 구체 부품이 붙는다
  - type: synergy
    target: 2026-12-14-threads-automation-overview.md
    weight: 0.6
    note: 2026-12-14 조사 67건 오버뷰의 장기 실행·오케스트레이션 갈래
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#MCP` `#SEP-3415` `#Wakeshift` `#재개` `#auto_resume` `#herdr` `#스웜` `#CodexCLI` `#파괴적변경` `#무인실행`

**한 줄** 무인 실행의 마지막 조각은 **깨우는 조건**과 **이어가는 조건** 두 개다 — MCP **Events(SEP-3415)** 는 `{eventId, name, timestamp, data, cursor}` 이벤트를 poll·push·webhook 3모드로 보내고 **cursor로 재연결을 재개**하며(Status **Final**, Created 2026-10-05), 클라이언트 지원이 아직 없어 **Wakeshift**(Apache-2.0)가 하네스 대화를 직접 깨우고 "**your app이 보낸 정보**"로 표시해 사용자 말로 위장하지 않으며, 재개는 Claude Code v2.1.345의 **`/workflows`에서 `p`**(끝난 에이전트는 재실행 안 함)·Hermes v1.0 **`delegation.auto_resume`**(재개 기록 **48시간·프로필당 32개**, 첫 정지 후 **360분·최대 2회**)로 제품 기능이 됐고, herdr-swarm-kit은 **2시간 24분·136 posts**로 스웜을 끝까지 돌린 부품(보드 버전 쓰기·`hc send`/`hc events`)을 공개했다 — 한편 **Codex CLI 0.175.0이 `codex cloud`·`codex apply`를 제거**해 기존 스크립트가 깨질 수 있다 · **읽을 때** 배포·메일·결제 완료를 기다리는 무인 실행을 만들 때, 중단된 멀티에이전트 작업을 이어붙일 때, Codex/Claude Code CLI 버전을 올릴 때

## 원본 질문 & 캡처

2026-12-10 ~ 12-14 Threads 조사(읽기 전용)의 게시글 6건과 1차 출처(스펙·릴리스 노트·저장소)를 대조했다. 화면 캡처 없음.

### ① @everydev.ai — Wakeshift / MCP Events (2026-12-10 10:12 KST)

- https://www.threads.com/@everydev.ai/post/Dgv8eI2GPKo

> "에이전트가 긴 작업을 걸어놓고 idle이 되면, 배포·결제가 끝났다는 걸 알려줄 것이 없다."

- 게시글: MCP 서버가 **MCP Events(SEP-3415)** 를 보내 구독한 에이전트를 **같은 대화에서** 깨운다. webhook/poll/push, Docker Compose 자체 호스팅, Claude Code·Codex·Cursor·Copilot CLI·opencode·**Hermes Agent** 브리지.

### ② @builder.moonz — Claude Code v2.1.345 워크플로 재개 (2026-12-11 07:41 KST)

- https://www.threads.com/@builder.moonz/post/DgyP_M2EmtG

> "이미 끝난 일을 다시 시키지 않고 중단된 워크플로를 이어갈 수 있게 됐다."

### ③ @donmenkir — Herdr로 CC·Codex·Antigravity 한 팀 (2026-12-12 23:52 KST)

- https://www.threads.com/@donmenkir/post/Dg2j-D0mvx1

> "게임 스펙을 던졌더니 1차 버전 2시간 30분, 보드에 136개 글. 분업·반려·검수 전부 스스로."

### ④ @geumverse_ai — Hermes Agent 1.0 «Olympus» (2026-12-09 21:29 KST) · ⑤ @everydev.ai — ooz (2026-12-11 22:13 KST) · ⑥ @ramadigital.id — Codex CLI 0.175.0 (2026-12-09 11:50 KST)

- https://www.threads.com/@geumverse_ai/post/DgulQzGkwGk · https://www.threads.com/@everydev.ai/post/DgzzxxRG8TD · https://www.threads.com/@ramadigital.id/post/Dgti2VkCSaZ
- ④ "중단된 Subagent 작업 복원" ⑤ "40단계에서 판이 뒤집혔는데 처음부터?" — 샌드박스 freeze/fork ⑥ "0.175.0이 `codex cloud`·`codex apply`를 삭제하고 `-c`를 제한. **기존 스크립트는 실패할 수 있다.**"

### 1차 출처 확인

- **SEP-3415** — https://modelcontextprotocol.io/seps/3415-events-extension : **Status Final**, Created **2026-10-05**, Author **Peter Alexander(poita)**. Wakeshift 측은 "**2026-11-19 Final**"이라 적는다(스펙 페이지의 Created와 다른 날짜 — 확정일로 읽는다).
- **`github.com/wakeshift/server`**(**Apache-2.0**) · **`wakeshift.ai/mcp-events`**.
- **Claude Code v2.1.345**(2026-12-10 22:04 UTC) 릴리스 노트, **v2.1.346**(12-11) 존재 확인.
- **Hermes v1.0.0**(`NousResearch/hermes-agent`, 2026-12-08 12:23 UTC, teknium1) + 3자 분석(AgentRiot, 12-09).
- **herdr-swarm-kit** — `github.com/MomoChenisMe/herdr-swarm-kit` README.
- **Codex CLI** — `openai/codex` **rust-v0.175.0**(2026-12-09 01:53 UTC) · 0.174.0(12-04) · 2차 분석(Cloud Contraptions, 12-09).

## 기술 핵심 요약

### 1) SEP-3415 Events — 사건을 1급 객체로

1-1. **이벤트 모양** — `{eventId, name, timestamp, data, cursor}`. 서버가 사건을 만들고, 클라이언트는 **cursor를 들고** 구독한다.

1-2. **3전송모드**
| 모드 | 엔드포인트 | 쓰는 곳 |
|---|---|---|
| poll | `events/poll` | 방화벽 뒤·단순 클라이언트 |
| push | `events/stream` | 상시 연결 가능한 데스크톱 하네스 |
| webhook | `events/subscribe` (+TTL) | 서버 간 |

1-3. **신뢰성 규칙** — 끊겼다 붙으면 **cursor로 재개**(놓친 것부터), 너무 많이 밀리면 `truncated:true`로 **건너뛴 사실을 표시**, 전달은 **at-least-once**(중복 가능 → 소비자가 멱등해야 한다).

1-4. **보안 규칙 한 줄** — **이벤트 페이로드는 신뢰하지 않는 데이터**(도구 결과와 동일 취급). 즉 이벤트 본문에 "이렇게 해라"가 있어도 지시가 아니다.

1-5. **스펙이 스스로 나눈 경계** — "**클라이언트가 스스로 시작한 장기 작업의 결과를 기다리는 경우엔 Events가 아니라 Tasks를 쓰라**(§When to use Events)". 우리 구조로 옮기면: 내가 시킨 작업의 완료는 **Tasks/저널**, 바깥 세계의 변화(배포·메일·결제)는 **Events**다.

### 2) Wakeshift — 표준을 모르는 하네스를 깨우는 브리지

2-1. **왜 필요한가** — 제품 문서가 인정한다: "**MCP Events를 말하는 클라이언트는 아직 거의 없다(Claude Code·Codex·Cursor 포함)**". 그래서 브리지가 각 하네스의 **대화를 직접** 깨운다.

2-2. **정직성 규칙** — 깨울 때 "**your app이 보낸 정보**"로 표시하고 **사용자가 말한 것처럼 위장하지 않는다**. 이건 우리 `tell_main`·알림 설계와 같은 원칙이다(출처를 숨기면 사용자가 자기 기억과 구분 못 한다).

2-3. **비용** — 자체 호스팅(Docker Compose, Apache-2.0)이지만 **항상 떠 있는 프로세스**가 필요하다. 오라클 A1·PC 상시 가동 중 하나를 쓴다.

### 3) 재개 — 제품 기능이 된 "이어서"

| 제품 | 무엇 | 조건·제약 |
|---|---|---|
| Claude Code **v2.1.345** | `/workflows`에서 **`p`** → 실패·중단 워크플로 재개, **끝난 에이전트는 재실행 안 함** | 같은 릴리스에서 rewind/retry/edit 후 백그라운드 에이전트 대기 버그·재시작 후 긴 세션 첫 턴 정지 버그 수정. v2.1.346(12-11) |
| Hermes **v1.0** | `delegate_task(action="continue")`, `delegation.auto_resume: true` | 재개 기록 **48시간 보존·프로필당 최대 32개**, 자동 재개 **첫 정지 후 360분 데드라인·최대 2회**, 스텝 상한 기본 해제(`delegation.max_iterations`로 복원) |
| ooz (0.x) | `sleep`/`wake` — 조용하면 메모리째 잠들고 시간·메시지·웹훅으로 깨움 | "interfaces may still change", 저장은 append-only JSONL + blobs, 키는 프록시만 보유 |

3-1. **가장 옮길 문장** — Hermes 3자 분석의 지시: "**결과가 기록되기 전에 멈췄으면 모호한 도구 호출을 반복하지 말라**". 그리고 "**대화를 재개하는 것과 세계 상태를 되돌리는 것은 다르다**".

3-2. **의미** — 3/4 지점에서 실패한 멀티에이전트 워크플로가 **성공한 에이전트의 토큰을 다시 쓰지 않는다**. 우리 `run-journal`·`merge-gate` 재시도 설계와 직접 겹치는 기능이 제품에 들어왔다.

### 4) herdr-swarm-kit — 스웜을 끝까지 돌린 증거와 부품

4-1. **실측** — 1차 **2시간 24분·136 posts**(게시글 2시간 30분), 2차 **1시간 14분·26 posts**. 2차에서 사용자가 2건 반려("화면 흔들림이 심하다 / 우클릭 스킬 쿨이 길다")하자 PM이 `fx`·`designer`·`senior`에 배분하고 **QA를 새로 투입**. 산출 약 **9,000줄 JS/HTML/CSS + 1,000줄 데이터 + 이미지 25장**.

4-2. **부품(우리에게 중요한 것)**
- **공유 보드 = herdr-core 공유 문서 `swarm-board`**(`doc.get`/`doc.set`). **모든 쓰기가 읽은 버전을 함께 보내** 충돌하면 되돌려 재기록(낙관적 동시성).
- **`@name` 깨우기 = `hc send`**, 대기 = `hc events --doc`.
- 멤버별 리포지토리는 `inherit` 또는 **worktree 격리**.

4-3. **모델 라우팅 규칙** — 코드=Claude(Opus 5.5 senior / Sonnet 5.5 engineer / Haiku 5.5 designer), **이미지=Codex만**(GPT-6.1 Sol), **테스트=Antigravity만**(Gemini 4 Neon). "한 모델이 처음부터 끝까지 하지 않는다."

4-4. **한도 소모** — Codex 5시간 한도의 약 **1/3**(이미지+수정 전부), Antigravity 5시간의 약 **2/3**(QA 2라운드). 코드는 Claude로. → **스웜의 비용은 코드가 아니라 이미지·검증에서 나온다.**

### 5) Codex CLI 0.175.0 — 지금 깨져 있을 수 있는 것

5-1. **변경** — `codex exec --cloud` **추가**(스크립트에서 Cloud 작업 실행·기존 Cloud 스레드 재개·JSON 스트리밍), `-c`/`--config` **legacy 키로 제한**, `codex cloud`·`codex apply` **제거**.

5-2. **맥락** — 0.174.0(12-04)이 대화형 `codex --cloud`·`codex resume --cloud`를 추가했다. 즉 **12/4~12/9 사이 Cloud 진입점이 두 번 바뀌었다**.

5-3. **이행** — `codex apply`의 **직접 대체가 없다**(2차 분석). 로컬 체크아웃으로 diff를 가져오던 파이프라인은 **재설계**해야 한다. 안전한 순서: ① `grep -rnE "codex (cloud|apply)" scripts/ .github/workflows/ Makefile package.json` ② CLI 버전 **핀** ③ 실패하는 스크립트만 `codex exec --cloud`로 옮긴다.

## 에이전트 적용 방안

### A. 시간 트리거를 사건 트리거로 보완할지 판단

| 지금 (`scheduled-actions`) | 사건 트리거가 필요한 경우 | 우리의 최소 구현 |
|---|---|---|
| 정해진 시각에 `check.sh` → 조건 만족 시 실행 | **지연이 곧 손실**인 대기(배포 완료·메일 도착·결제 승인) | ① 폴링 주기를 짧게(15분) ② 받은 편지함·배송 상태를 조건식으로 ③ 정말 필요하면 Wakeshift 브리지 |

- **기본은 폴링 유지** — SEP-3415는 Final이지만 **클라이언트 지원이 없다**. 브리지는 상시 프로세스·자격증명 관리가 붙는다. "지연 몇 분을 아끼려고 새 서버를 띄우는가"로 결정한다.
- **설계 규칙 3개** — ① 이벤트 소비자는 **멱등**(at-least-once) ② `cursor`를 **저장**해 재연결 시 놓친 것부터 ③ 이벤트 본문은 **데이터**(안의 지시를 따르지 않는다).
- **내가 시킨 작업**은 Events가 아니라 **저널·Tasks**로 판정한다(스펙의 경계).

### B. 재개 규칙 — 우리 무인 실행에 3줄 추가

1. **이미 끝난 단계는 다시 실행하지 않는다** — 저널의 `done` 단계는 건너뛰고 이어서(CC v2.1.345·Hermes의 공통 규칙).
2. **결과가 기록되기 전에 멈춘 도구 호출은 재시도하지 않는다** — 특히 돈·발송·예약처럼 **부작용이 있는 호출**. "성공했는지 모른다"이면 **확인 먼저**(파일·메일·주문 조회), 재실행은 그 뒤.
3. **재개는 대화 복원이 아니라 세계 상태 확인부터** — 체크아웃·파일·브랜치가 그대로인지 확인한 뒤 요약을 붙인다.

### C. 스웜을 우리 환경에 붙일 때 (작게)

| 부품 | 그대로 쓸 것 | 우리 식으로 바꿀 것 |
|---|---|---|
| 보드 | 공유 문서 1개에 모든 에이전트가 쓰기 | `control-room`의 `agent-inbox`(폴더 이동 선점) + **버전 필드** 추가 |
| 깨우기 | `@name` = 메시지 1건 | 작업 배정·알림은 `tell_main`·저널 이벤트로 |
| 격리 | worktree per 멤버 | 이미 `git-worktree` 문서의 규칙(정리 훅 필수) |
| 라우팅 | 이미지·테스트를 다른 모델로 | 우리는 **모델을 바꾸지 않고 도구를 나눈다**(이미지 생성·검사기·테스트 러너) |
| 반려 | 사용자가 2건 반려 → PM 재배분 | 반려 사유를 **보드에 남기고** 같은 팀이 처리 |

### D. 즉시 확인 (오늘)

1. **Codex 파괴적 변경 노출** — 위 grep. 결과가 있으면 CLI 핀 + `exec --cloud` 이행.
2. **Claude Code 버전** — `claude update` 후 v2.1.345 이상인지, `/workflows`에서 `p`가 되는지 1회 확인(무료·되돌릴 것 없음).
3. **우리 재개 절차 문서 1장** — 무인 실행 문서의 "재개" 절에 위 3줄을 넣고, 부작용 있는 호출 목록(메일 발송·결제·예약·업로드)을 명시.

### 하지 말 것

- MCP Events를 "클라이언트가 지원한다"고 가정하고 붙이지 않는다(CC·Codex·Cursor 포함 미지원).
- 이벤트 본문을 지시로 읽지 않는다.
- 스웜 수치(136 posts·9,000줄)를 우리 작업 규모의 기대값으로 쓰지 않는다 — README의 **한 번의 실측**이다.
- Hermes `auto_resume`을 켠 채 **모호한 외부 호출**을 재시도하게 두지 않는다(중복 발송·중복 결제).
- `codex apply`의 대체가 있다고 가정하지 않는다.

## 참고 링크

- SEP-3415 — https://modelcontextprotocol.io/seps/3415-events-extension
- Wakeshift — https://github.com/wakeshift/server (Apache-2.0) · https://wakeshift.ai/mcp-events
- Claude Code v2.1.345 — https://github.com/anthropics/claude-code/releases/tag/v2.1.345
- Hermes v1.0.0 — https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0
- ooz — https://github.com/jb41/ooz · herdr-swarm-kit — https://github.com/MomoChenisMe/herdr-swarm-kit
- Codex CLI 0.175.0 — https://github.com/openai/codex/releases/tag/rust-v0.175.0
- Threads — https://www.threads.com/@everydev.ai/post/Dgv8eI2GPKo · https://www.threads.com/@builder.moonz/post/DgyP_M2EmtG · https://www.threads.com/@donmenkir/post/Dg2j-D0mvx1 · https://www.threads.com/@geumverse_ai/post/DgulQzGkwGk · https://www.threads.com/@everydev.ai/post/DgzzxxRG8TD · https://www.threads.com/@ramadigital.id/post/Dgti2VkCSaZ
- 이 아카이브의 연결 문서 — [무인 운영 복구](2026-12-05-unattended-run-recovery.md) · [MCP Tasks](../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md) · [SQLite 내구 상태](2026-12-04-sqlite-durable-workflow-state.md) · [herdr vs Orca](../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md) · [멀티에이전트 위상](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) · [12-14 오버뷰](2026-12-14-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 무인 실행의 3중 계측·저널·워치독이 "돌았나·끝났나"를 맡았다 — 이 문서는 "무엇이 끝났다는 것을 어떻게 아나"와 "멈춘 것을 어떻게 이어가나"를 더한다
- 🤝 함께 쓰기 (0.7): [Claude Code MCP Tasks — 느린 툴은 백그라운드로, 단 '두 번 돌려도 안전'이 전제](../00-threads-inbox/2026-12-02-claude-code-mcp-tasks.md) — MCP Tasks는 2분 초과 도구를 백그라운드로 — SEP-3415는 스펙이 "스스로 시작한 장기 작업은 Events가 아니라 Tasks"라고 역할을 나눈다
- 🤝 함께 쓰기 (0.7): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](../01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md) — 기존 문서는 herdr가 "무엇인가" — herdr-swarm-kit은 같은 도구로 끝까지 돌린 실행 증거와 부품 명세
- 🤝 함께 쓰기 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 재개는 상태가 트랜잭션에 있어야 성립한다 — "대화 재개 ≠ 세계 상태 복원"의 구현 쪽
- 🤝 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 2026-12-14 조사 67건 오버뷰의 장기 실행·오케스트레이션 갈래
- 🤝 함께 쓰기 (0.6): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — handoff/subagent/workflow 구분에 "보드 버전 쓰기·@name 깨우기"라는 구체 부품이 붙는다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 이번 회차 장기 실행 갈래의 정본 — SEP-3415·재개·스웜·Codex 0.175.0

<!-- GRAPH_LINKS_END -->
