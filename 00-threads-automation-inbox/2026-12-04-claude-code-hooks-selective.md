# Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md
    weight: 0.8
    note: '결정론적 게이트'를 훅 이벤트·JSON 응답으로 구현하는 실제 레퍼런스
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.5
    note: 같은 발상을 다른 런타임(Hermes 플러그인)에서 구현한 문서
  - type: guards
    target: 2026-12-04-done-line-rollback.md
    weight: 0.7
    note: Stop hook으로 완료를 강제하는 처방의 실행 층 — 단 실패 시 통과 기본값을 검증해야 한다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#ClaudeCodeHooks` `#PreToolUse` `#가드레일` `#async` `#보안` `#하네스`

**한 줄** 훅 이벤트는 작성 시점 **27개 → 2026-12-04 문서 기준 34개**로 늘었지만 결론은 "**도구가 자동화를 허락한다고 자동화하지 마라**" — 값어치 있는 건 **`PreToolUse` 차단(rm·force push·DROP·WHERE 없는 DELETE)**, **`PostToolUse` async 감사 로그**, **`Stop` async 알림** 정도이고, 훅은 ① 유지보수 대상 ② 실패해도 조용함 ③ 매 호출에 지연을 더한다 · **읽을 때** 에이전트가 위험한 명령을 치기 전에 막고 싶을 때, 무엇을 건드렸는지 기록을 남기고 싶을 때

## 원본 질문 & 캡처

- **원문**: @codeaholicguy · 2026-06-17 · https://www.threads.com/@codeaholicguy/post/DZr555tjai0

> "Most Claude Code hooks are not worth setting up. I read through all **27** Claude Code hook events, and my main takeaway is simple: **do not automate something just because the tool allows you to automate it.**"

- **보조 원문**: @aromanarguello · 2026-10-17 · https://www.threads.com/@aromanarguello/post/Del7k1eFquW — "Guardrail 2: enforce it in the harness, not the prompt. Claude Code: deny rules in `.claude/settings.json` + a **PreToolUse hook that blocks DROP, TRUNCATE and DELETE with no WHERE**."
- **보조 원문**: @boris_cherny · 2026-01-25 · https://www.threads.com/@boris_cherny/post/DT8obEVkiRI — "Hooks can now run in the background … add `async: true`"
- **캡처 없음**(본문·공식 문서 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 6번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 훅이 도는 지점

| 층 | 이벤트 |
|---|---|
| 세션 단위 | `SessionStart`, `SessionEnd` |
| 턴 단위 | `UserPromptSubmit`, `Stop`, `StopFailure` |
| 도구 호출마다 | `PreToolUse`, `PostToolUse` |
| (추가) | `Setup`, `PermissionRequest/Denied`, `PostToolBatch`, `SubagentStart/Stop`, `TaskCreated/Completed`, `PreCompact/PostCompact`, `FileChanged`, `WorktreeCreate/Remove`, `Elicitation(Result)`, `PreModelSwitch` 등 |

- **`PreToolUse`는 차단할 수 있다.** 표준입력으로 JSON을 받아 `permissionDecision: "deny"`를 돌려주면 그 호출이 막힌다.
- `async: true`로 **백그라운드 실행**(로그·알림 같은 부수효과), HTTP 훅, MCP 툴 훅, 프롬프트/에이전트 훅, Windows PowerShell 훅도 있다.

```json
{ "hooks": { "PreToolUse": [ { "matcher": "Bash",
  "hooks": [ { "type": "command", "if": "Bash(rm *)",
               "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/block-rm.sh" } ] } ] } }
```

스크립트는 stdin의 `tool_input.command`를 읽어 `rm -rf`면 다음을 출력하고, 아니면 `exit 0`한다.

```json
{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"rm -rf is blocked"}}
```

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 이벤트 수 | 원문 작성 시점 **27개** → 2026-12-04 문서 표에는 **34개** | code.claude.com/docs/en/hooks |
| 차단 방식 | `PreToolUse`에서 `permissionDecision: deny` + 이유. `matcher`로 도구를, `if: "Bash(rm *)"`로 인자까지 좁힌다 | 같은 문서 |
| 백그라운드 | `async: true` — 로깅·알림처럼 지연을 만들면 안 되는 작업용 | 같은 문서·@boris_cherny |
| 실행 형태 | command / HTTP / MCP tool / prompt / agent **5종**. 플러그인은 JS 함수 훅(mod)으로도 등록 | 같은 문서 |
| 플랫폼 | macOS·Linux 셸, Windows PowerShell. `jq` 필요 예시 다수 | 같은 문서 |
| 실패 처리 | 훅 실패 시 차단/통과 동작을 문서가 "Block the action when a hook fails"로 따로 설명 → **실패 시 통과가 기본이면 가드레일이 조용히 꺼진다** | 같은 문서 |

### 원문과 문서가 다른 점 / 주의

1. **"27개"는 이미 틀린 숫자다.** 문서는 계속 늘어난다(현재 34). 목록을 외우지 말고 **"차단이 필요한 지점"** 만 고른다.
2. 원문의 핵심은 "대부분은 설정하지 말라"이다. 훅은 ① 유지보수 대상 ② 실패해도 조용함 ③ 매 호출마다 지연을 더한다 — **세 가지를 견딜 만한 곳**에만 건다.
3. `PreToolUse` 훅이 **모든 Bash 호출**에 붙으면 체감 속도가 떨어진다. `matcher`/`if`로 좁히고 로깅은 `async`로.
4. `exit 0`(결정 없음)과 `deny`를 헷갈리면 **"막으려던 것이 통과"** 한다. 스크립트의 종료 코드·JSON 형식을 테스트로 고정한다.

### 미확인

- 34개 전체 목록에서 각 이벤트의 도입 버전은 문서에서 개별 확인하지 않았다.
- 플러그인 JS 함수 훅의 안정성·배포 방식은 **미확인**.

## 에이전트 적용 방안

**난이도 ★★☆** — 훅 1개는 10분, **오탐 없이 좁히는 데** 반나절. **비용** — 0원(구독 사용량만).

우선순위 4개:

1. **`PreToolUse`(Bash)** 🛡️ — `rm -rf`, `git push --force`, `DROP/TRUNCATE`, `DELETE` without `WHERE` 차단. [결정론적 게이팅](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md)의 개념을 실제 코드로 옮기는 자리.
2. **`PostToolUse`(Edit|Write) → async** — 변경 파일 목록을 `~/.claude/audit.jsonl`에 append. 나중에 "에이전트가 무엇을 건드렸나"를 셀 수 있다.
3. **`UserPromptSubmit`** — 대시보드 `dirty` 플래그가 켜져 있으면 "먼저 조회하라"는 컨텍스트를 주입([Hermes 훅 하네스](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)와 같은 발상, 다른 런타임).
4. **`Stop`/`StopFailure` → async** — 텔레그램/ntfy 한 줄. 긴 작업이 끝났는지 폰에서 안다.

**하지 말 것** — 모든 이벤트에 훅 걸기, 훅 안에서 LLM 호출(지연·비용 2배), 실패 시 통과 기본값을 검증 없이 신뢰.

**shorts-pipeline·morning-radar**: 위 1·2번을 그대로 쓴다. 특히 `git push --force` 차단은 P2 브랜치 규칙과 충돌하지 않으면서 사고를 막는다.

## 참고 링크

- 원문 — https://www.threads.com/@codeaholicguy/post/DZr555tjai0 · https://www.threads.com/@aromanarguello/post/Del7k1eFquW · https://www.threads.com/@boris_cherny/post/DT8obEVkiRI
- Claude Code hooks 문서 — https://code.claude.com/docs/en/hooks
- 이 아카이브의 연결 문서 — [결정론적 게이팅](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) · [Hermes 훅 하네스](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) · ['이러면 끝' 한 줄](2026-12-04-done-line-rollback.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — '결정론적 게이트'를 훅 이벤트·JSON 응답으로 구현하는 실제 레퍼런스
- 🛡️ 안전장치 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — Stop hook으로 완료를 강제하는 처방의 실행 층 — 단 실패 시 통과 기본값을 검증해야 한다
- ↔️ 비교/대안 (0.5): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 같은 발상을 다른 런타임(Hermes 플러그인)에서 구현한 문서

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md) — ECC는 훅 프로필·환경변수로 훅을 켜고 끄게 해 준다 — '34개 중 값어치 있는 4개만'이라는 기준을 ECC 훅에 그대로 적용
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — 훅은 실패해도 조용하고 매 호출에 지연을 더한다 — 완료 강제에 쓸 훅을 고르는 기준
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 가드레일 갈래 — 훅 34개 중 값어치 있는 것

<!-- GRAPH_LINKS_END -->
