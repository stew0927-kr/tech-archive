# Claude Code MCP Tasks — 느린 툴은 백그라운드로, 단 '두 번 돌려도 안전'이 전제

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: MCP 툴 표면을 줄이는 Code Mode와, 느린 툴을 백그라운드로 넘기는 Tasks의 결합
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 발행·결제 같은 비가역 툴은 승인 게이트에서 막고, 태스크로 넘기지 않는다
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md
    weight: 0.7
    note: 원샷 `claude -p`는 태스크를 받지 못한다 — 비대화형 실행 형태와 직접 맞물림
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md
    weight: 0.7
    note: 긴 작업의 상태·중지 의미를 대시보드에 노출하는 관제 설계
-->

**날짜** 2026-12-02 · **태그** `#MCP` `#MCPTasks` `#ClaudeCode` `#백그라운드` `#멱등` `#idempotency` `#느린툴` `#비용` `#Threads` `#shorts-pipeline`

**한 줄** Claude Code MCP Tasks는 2분 넘는 툴 호출을 태스크로 넘겨 계속 작업하게 하지만 **"중지해도 서버는 계속 돌 수 있으니 두 번 돌려도 안전해야"** 한다 → `taskId`를 **멱등 키**로 규약하고(같은 ID는 첫 결과 반환), 변경을 일으키는 툴은 **ID 없는 호출을 거부**하며, 키·비용·상태를 로그로 남긴다 · **읽을 때** 렌더·업로드·리서치 같은 긴 작업을 MCP 서버로 노출할 때, 비대화형 `claude -p`에서 태스크가 안 생길 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **개발·코딩·MCP** 파트 3번. 화면 캡처 없음.

- `@metehanariman` — 2026-10-27 · 좋아요 3 · **댓글 8** — https://www.threads.com/@metehanariman/post/De-W_acDS0b
  - "Claude Code now has MCP Tasks (public beta, v2.1.304). A slow tool hands back a task ID, Claude keeps working, and the result shows up later. Nice. But stopping a backgrounded call may not stop the server. Whatever that tool does had better be safe to run twice."
- **이어지는 스레드(8개, 2026-10-27~11-01)** — 이 게시글의 진짜 값어치는 답글에 있다.
  - `@metehanariman`(작성자, 10-27): "It's in the Claude Code CLI and needs v2.1.304 or later. The docs also say stopping a backgrounded call doesn't guarantee the server stops, which is why the 'safe to run twice' part matters."
  - `@amargupta.tech`(10-27): "Harmless on a second run usually means the caller sends a request ID and the server stores it, so a repeat returns the first result instead of redoing the work. Without that, a task the server kept running after the stop plus a retry from Claude adds up to two refunds, two emails, two writes. A slow tool that changes anything could refuse any call that arrives without an ID."
  - `@metehanariman`(10-28): "Refusing any write that shows up without an ID is a good default. I'd rather get an error on the first call than find two refunds in the logs a week later."
  - `@tokenburnlab`(10-27): "Same goes for the bill: if a slow tool calls a paid API and gets retried in the background, you can pay for it twice without ever seeing it in the session. Idempotency keys save money too."
  - `@metehanariman`(10-31): "A task ID only helps if the server also treats it as an idempotency key, so a retried call with the same ID returns the first result instead of billing again."
  - `@tokenburnlab`(10-31): "a task ID the server ignores is just a label. … you can log every key with its cost, and a duplicate shows up in the log as a free hit instead of a second charge."
  - `@metehanariman`(10-31): "That log is what I'd build first. Even before the server dedupes properly, logging each key with its cost tells you which retries got billed twice."

## 기술 핵심 요약

### 1) 두 가지 다른 장치 — 자동 백그라운딩 vs 서버 태스크

| 구분 | 트리거 | 동작 |
|---|---|---|
| **자동 백그라운딩** | 메인 대화의 MCP 툴 호출이 **2분** 넘게 실행 중 | 태스크로 옮겨 Claude에 task ID를 즉시 주고 계속 작업, 결과는 완료 시 알림. `/tasks`에서 보이고 **세션 종료 시 사라짐** |
| **MCP Tasks(서버 태스크)** | 서버가 MCP **tasks 확장**으로 응답 | 서버가 직접 장기 작업 수행. 툴 호출은 작업 접수 시점에 반환. 원격 서버의 태스크는 **세션 종료 후에도 계속**되고, 같은 세션 resume으로 다시 추적 |

- 요구 버전 **v2.1.304+**. 프로토콜 리비전 **2026-07-28** 연결에서 `params._meta["io.modelcontextprotocol/clientCapabilities"].extensions["io.modelcontextprotocol/tasks"]`가 실려 있을 때만 태스크 응답 가능(없으면 `Unsupported result type 'task'` 오류).
- 응답 형식: `resultType: "task"`, `taskId`(128자 이하 printable ASCII, 공백 불가), `status`(`working`/`input_required`/`completed`/`failed`/`cancelled`), `createdAt`/`lastUpdatedAt`/`ttlMs`, 선택 `pollIntervalMs`.
- 폴링: Claude Code가 `tasks/get`을 `pollIntervalMs`마다 반복. 로컬에서는 **250~30,000ms로 클램프**, 미지정 시 2,000ms. `ttlMs`가 지나도 Claude Code는 태스크를 버리지 않는다.
- **중지의 실제 의미**(문서 원문): *"If you stop the task, Claude Code cancels the call and tells Claude that no result is coming. Stopping doesn't guarantee the server stops: it may already have done some of the work, or may still finish it."* `Esc`는 백그라운드 태스크를 멈추지 않고, `/tasks`에서 선택 후 `x`로 멈춘다. **멈춘 태스크는 다시 추적 불가**.
- 안 되는 경우: **서브에이전트의 호출**(클라우드 태스크 예외), IDE 서버 호출, 비대화형 모드는 `CLAUDE_AUTO_BACKGROUND_TASKS=1` 필요, **원샷 `claude -p ""`는 태스크를 받지 못함**.
- 상태: 2026-11-24부로 Claude·Claude Code에서 **GA**(Pro/Max/Ultra, Team/Enterprise 롤아웃). 같은 흐름에서 **Elicitation**(작업 중 폼/링크로 사용자 승인 요청)도 GA.

— https://code.claude.com/docs/en/mcp

### 2) 왜 "멱등"이 이 기능의 전제인가

- 중지가 서버 중지를 보장하지 않으므로, **서버가 계속 끝까지 수행 + Claude가 재시도**하면 같은 부작용이 두 번 생긴다(환불 2회, 메일 2통, 쓰기 2회).
- `taskId`는 **서버가 멱등 키로 취급할 때만** 효력이 있다. 아니면 라벨일 뿐이다.
- 부수 효과: 키별 비용 로그를 남기면 "중복은 무료 적중(free hit)"으로 보이고, 세션에 안 보이는 과금 중복을 잡아낸다.

### 3) 관련 흐름

- Claude Code **2.1.332**(beta): MCP 서버가 **자기 스킬을 함께 배포** — 설치 마찰을 줄이는 같은 방향(관련 스레드 `@zazencodes`, 2026-12-01). 이 항목은 이번 리서치에서 따로 검증하지 않았다.

## 에이전트 적용 방안

- **Hermes**: MCP 서버를 직접 만든다면 **`taskId` = 멱등 키**로 규약을 고정하라. ① 요청 ID를 저장하고 같은 ID는 첫 결과 반환 ② **변경을 일으키는 툴은 ID 없는 호출을 거부** ③ 키·비용·상태를 한 줄씩 로그로. 세 줄이면 "환불 2회" 사고가 구조적으로 막힌다.

   ```text
   [서버 쪽 계약 — tools/call 처리]
   key = req.taskId or req.headers["idempotency-key"]
   if tool.mutates and not key:        -> error: idempotency_key_required
   if key in store:                    -> return store[key]        # 첫 결과 그대로
   result = run(tool)
   store[key] = result                 # ttl은 비즈니스 기준(예: 24h), ttlMs와 다르다
   log.append({key, tool, cost_usd, status, at})
   ```

   로그는 **키·비용·상태** 세 칸만 있어도 "중복이 무료 적중(free hit)이었는지 두 번 과금이었는지"를 나중에 가를 수 있다.
- **control-room**: `/tasks` 같은 화면을 대시보드에 옮길 때 **status·statusMessage·pollInterval**을 그대로 노출하고, "중지 = 결과가 오지 않는다는 통보일 뿐 서버 중지가 아님"을 UI 문구에 명시. 관제 화면이 거짓 안심을 주면 안 된다.
- **shorts-pipeline**: 렌더·업로드·발행은 전형적인 "느린 + 부작용 있음" 조합이다. **업로드/발행 툴은 태스크 응답을 주지 말고**(동기 처리 + 멱등 키), 렌더처럼 재실행이 안전한 것만 태스크로. 이게 이 글의 결론을 파이프라인에 적용하는 가장 직접적인 방법이다.
- **비대화형 실행**: Hermes가 `claude -p`로 돌린다면 태스크가 아예 안 생긴다(원샷) → stream-json 입력을 열어두고 `CLAUDE_AUTO_BACKGROUND_TASKS=1`을 주거나, 처음부터 동기 타임아웃을 길게 잡는 쪽이 낫다. [`claude-cli-noninteractive`](../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md)·[`claude-code-local-limit-switch`](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md)의 실행 형태와 직접 맞물린다.

**주의점**

- ① 로컬(비클라우드) 태스크는 **세션을 나가면 소실** ② 서브에이전트 호출은 기본 태스크 불가 → 병렬 서브에이전트에 긴 툴을 맡기는 설계는 그대로 블로킹 ③ `ttlMs`를 신뢰해 태스크를 정리하지 말 것(클라이언트가 버리지 않음).
- **태스크 ID를 멱등 키로 쓰지 않는 서버에 태스크 기능을 붙이면**, 재시도가 곧 중복 결제·중복 발송이다. 서버 쪽 저장소가 먼저다.

## 참고 링크

**Threads 원문**
- `@metehanariman` Claude Code MCP Tasks (2026-10-27) — https://www.threads.com/@metehanariman/post/De-W_acDS0b

**공식 문서**
- Claude Code MCP 문서(자동 백그라운딩·MCP tasks·서버 저자용) — https://code.claude.com/docs/en/mcp
- Anthropic, *MCP servers can now ship skills, run tasks, and more with Claude* (2026-11-24) — https://claude.com/resources/articles/skills-over-mcp-tasks-and-more
- MCP Tasks 확장 SEP-1686 — https://modelcontextprotocol.github.io/ext-tasks/seps/1686-tasks.html
- 해설: Upstash (2026-10-23) — https://upstash.com/blog/claude-code-mcp-tasks

**이 아카이브의 연결 문서**
- Code Mode: [`mcp-code-mode`](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md)
- 비대화형 CLI: [`claude-cli-noninteractive`](../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md)
- 훅 승인 게이트: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 발행·결제 같은 비가역 툴은 승인 게이트에서 막고, 태스크로 넘기지 않는다
- 🤝 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) — 긴 작업의 상태·중지 의미를 대시보드에 노출하는 관제 설계
- 🤝 함께 쓰기 (0.7): [클로드 CLI를 서버에 설치하기 — 비대화형(`claude -p`) 모드](../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md) — 원샷 `claude -p`는 태스크를 받지 못한다 — 비대화형 실행 형태와 직접 맞물림
- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](../02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) — MCP 툴 표면을 줄이는 Code Mode와, 느린 툴을 백그라운드로 넘기는 Tasks의 결합

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](../00-threads-automation-inbox/2026-12-14-long-run-wake-mcp-events-swarm.md) — MCP Tasks는 2분 초과 도구를 백그라운드로 — SEP-3415는 스펙이 "스스로 시작한 장기 작업은 Events가 아니라 Tasks"라고 역할을 나눈다

<!-- GRAPH_LINKS_END -->
