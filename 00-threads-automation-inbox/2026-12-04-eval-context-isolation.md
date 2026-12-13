# 평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-verification-layer.md
    weight: 0.8
    note: maker≠checker의 전제 — 검증자가 작업자의 context를 물려받으면 같은 착각을 검증한다
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.5
    note: 도커·Dev Container 격리 대신 설정 폴더·플래그만으로 기억 섞임을 끊는 가벼운 경로
  - type: synergy
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.8
    note: 동결 평가셋을 돌릴 때 채점자 쪽 context를 끊는 실행 절차가 이 문서
  - type: guards
    target: ../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md
    weight: 0.6
    note: 상위 디렉터리 CLAUDE.md가 자동 로드되는 성질이 격리를 깨는 경로 — --bare로 차단
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#검증` `#격리` `#ClaudeCode` `#CLAUDE_CONFIG_DIR` `#평가` `#하네스`

**한 줄** CLI로 바꿔도 데스크톱 앱과 **같은 설정 폴더**를 읽으므로 격리는 저절로 생기지 않는다 — `CLAUDE_CONFIG_DIR` 분리 + `--bare`(auto memory·CLAUDE.md 스킵) + `--tools`/`--disallowedTools` + `--restricted`가 게시글의 4겹을 실제 플래그로 옮긴 형태다 · **읽을 때** 검증자·평가 대상이 작업자의 기억·지시문을 물려받지 않게 만들 때

## 원본 질문 & 캡처

- **원문**: @_dev_mon · 2026-12-03경("6시간 전") · https://www.threads.com/@_dev_mon/post/Dge7idsE_x8
- **참여(관찰 시점 값)**: 조회 76 · 답글 1(작성자 후속 스레드) · 좋아요 미확인
- **본문 요지(원문 요약)**

> 문서 몇 개만 보고 답하는지 AI를 시험하려 했는데, 평소 쓰는 AI는 **내 설정과 기억까지 같이 읽는다.** 데스크톱 앱 대신 CLI로 바꾸면 갈릴 줄 알았지만 **둘이 같은 설정 폴더를 읽어서** 그것만으로는 안 갈렸다. 그래서 넷으로 갈랐다: ① 따로 둔 작업 폴더 ② 따로 둔 설정 폴더 ③ 읽기 도구만 주기 ④ 메모리 끄기.

- **작성자 후속**: 단체 채팅방에 AI를 들일 때의 4가지 결정(https://docs.eureka.codes/blog/decide-before-ai-joins-group-4-things/) — 격리와는 다른 주제라 이 문서에서는 다루지 않는다.
- **캡처 없음**(본문 텍스트만). 이 문서의 표·수치는 게시글 주장과 1차 문서를 **층별로 대조**한 결과다.

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 1번(원자료 `downloads/threads_auto_20261204_1.md`, 로그인 세션 읽기 전용 열람).

## 기술 핵심 요약

### 게시글의 4겹 → 문서상 구현

| 게시글의 층 | 문서상 구현 | 확인 출처 |
|---|---|---|
| 따로 둔 작업 폴더 | 빈 디렉터리 + `--bare`(상위 `CLAUDE.md` 자동 탐색 차단) | Claude Code Headless/bare |
| 따로 둔 설정 폴더 | `CLAUDE_CONFIG_DIR=~/.claude-eval` (설정·세션 기록·플러그인 위치) | Claude Code Settings |
| 읽기 도구만 주기 | `--tools "Read,Grep,Glob"` + `--disallowedTools "mcp__*"` | CLI reference |
| 메모리 끄기 | `--bare` — hooks·skills·서브에이전트·MCP·**auto memory**·CLAUDE.md 자동 탐색 스킵 | Headless/bare |
| (게시글엔 없음) 도커 대신 | `--restricted` — WebFetch·명령/코드 실행 도구 제거, 파일 도구를 작업 디렉터리에 가둠(v2.1.248+) | CLI reference |

```bash
# 평가용 세션: 새 설정 폴더 + 빈 작업 폴더 + 읽기 도구 3개 + MCP 전면 차단
export CLAUDE_CONFIG_DIR=~/.claude-eval
mkdir -p /tmp/eval-work && cd /tmp/eval-work
claude --bare --strict-mcp-config \
       --tools "Read,Grep,Glob" \
       --disallowedTools "mcp__*" \
       -p "주어진 문서만 근거로 다음 질문에 답하라: …"
```

### 검증 결과

| 게시글 주장 | 확인된 사실 | 판정 |
|---|---|---|
| 데스크톱 앱과 CLI가 같은 설정 폴더를 읽는다 | 터미널·VS Code/JetBrains 확장·데스크톱 앱이 **같은 설정 파일**을 읽는다 | ✅ 확인 |
| 설정 폴더를 따로 둘 수 있다 | `CLAUDE_CONFIG_DIR` 지정 시 설정·세션 기록·플러그인이 그 폴더로 간다(Windows는 `%USERPROFILE%\.claude`) | ✅ 확인 |
| 작업 폴더만 바꿔도 사용자 지시문이 따라온다 | `~/.claude/CLAUDE.md`(사용자) + 현재 디렉터리와 **상위 디렉터리의 CLAUDE.md**가 시작 시 로드된다 | ✅ 확인 |
| 읽기 도구만 줄 수 있다 | `--tools`로 내장 도구 제한, `--disallowedTools "mcp__*"`로 MCP 도구 차단 | ✅ 확인 |
| 메모리를 끌 수 있다 | `--bare`가 auto memory·CLAUDE.md 탐색을 건너뛴다(대신 Bash·읽기·편집 도구는 남음) | ✅ 확인(단서 있음) |
| 실수로 연결된 MCP가 섞인다 | `--strict-mcp-config` + `--mcp-config`로 그 파일의 서버만 로드 | ✅ 확인 |
| "분리 점검 5항목" 통과, 질문 3개 17초, 읽기 도구 3개 | 외부에서 재현·확인 불가 | ⚠️ **게시글 주장** |
| 도커로 아예 떼어내지는 않았다 | 작성자 선택. 문서상 `--restricted`가 더 강한 경계를 제공 | ✅ 확인(선택 근거는 작성자) |

### 한계·미확인

1. **`--bare`는 "아무것도 모르는" 상태가 아니다.** Bash·편집 도구가 남으므로, 읽기 전용 시험이면 `--tools`를 **함께** 써야 한다(문서 명시).
2. "분리 점검 5항목"의 항목 내용과 17초는 **게시글 주장**이다. 우리 환경에서 같은 점검표를 만들려면 "설정 폴더·작업 폴더·도구 목록·메모리·MCP" 5개를 **실행 전에 출력해 확인**하는 스크립트로 대체하는 편이 낫다.
3. 도커/Dev Container는 여전히 가장 강한 경계다. **OS 수준 격리가 필요한지는 위협 모델에 따라 다르다** — 남의 코드를 실행하는 평가라면 `--restricted`로도 부족할 수 있다.
4. 설정 폴더를 새로 만들면 **인증 정보가 없다.** 구독 로그인을 매번 새로 하거나 API 키를 환경변수로 줘야 하는데, 그 키가 평가 대상 코드에 노출되지 않는지 별도 확인이 필요하다(미확인).

## 에이전트 적용 방안

**control-room — 심판을 만든 자의 context에서 떼어낸다.**

- `verifying` 단계 검증 세션을 `CLAUDE_CONFIG_DIR=~/.claude-grader` + `claude --bare --tools "Read,Grep,Glob" --disallowedTools "mcp__*" --strict-mcp-config`로 띄운다. 프로젝트 루트 `CLAUDE.md`도 자동 로드되지 않게 `--bare`를 쓴다.
- 이유: `docs/known-issues.md` #5 — `done`의 근거를 서버가 "비었는지"만 본다. 검증자가 작업자의 기억·지시문을 물려받으면 **같은 착각을 검증**하게 된다.
- acceptance 9종 중 "부정 검사(tier2)"는 **작업 폴더 밖 읽기 금지**가 전제이므로 `--restricted`가 어울린다.
- 비용: config 폴더 1개 + 실행 플래그. 반나절.

**tech-archive — 문서 품질 실험을 할 때만.**

- "CLAUDE.md를 바꾸면 결과가 달라지는가" 같은 A/B는 `--bare` + 고정 문서 폴더로 해야 공정하다(사용자 메모리가 실험군에 새면 안 됨). 이 리서치 루프 자체를 평가하려면 `downloads/` 원자료와 이 폴더를 **읽기 전용 fixture**로 얼린다.

**shorts-pipeline / morning-radar — 지금은 해당 없음.** 다만 "생성과 검수를 다른 세션으로" 원칙은 같으므로, 검수 단계에 LLM을 붙이게 되면 같은 4겹을 쓴다.

## 참고 링크

- 원문 — https://www.threads.com/@_dev_mon/post/Dge7idsE_x8
- Claude Code Settings — https://code.claude.com/docs/en/settings
- Claude Code Memory — https://code.claude.com/docs/en/memory
- Claude Code CLI reference — https://code.claude.com/docs/en/cli-reference
- Claude Code Headless / bare mode — https://code.claude.com/docs/en/headless
- 이 아카이브의 연결 문서 — [검증 계층](../00-threads-inbox/2026-12-02-agent-verification-layer.md) · [실행 하네스·샌드박스](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) · [merge-ready 평가셋](2026-12-04-merge-ready-eval-set.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 동결 평가셋을 돌릴 때 채점자 쪽 context를 끊는 실행 절차가 이 문서
- 🤝 함께 쓰기 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — maker≠checker의 전제 — 검증자가 작업자의 context를 물려받으면 같은 착각을 검증한다
- 🛡️ 안전장치 (0.6): [에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) — 상위 디렉터리 CLAUDE.md가 자동 로드되는 성질이 격리를 깨는 경로 — --bare로 차단
- ↔️ 비교/대안 (0.5): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) — 도커·Dev Container 격리 대신 설정 폴더·플래그만으로 기억 섞임을 끊는 가벼운 경로

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 평가셋을 돌리는 채점자가 작업자의 기억·지시문을 물려받으면 점수가 오염된다 — 격리가 선행 조건
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 검증 계층 갈래의 정본 — 심판의 context를 끊는 실행 플래그
- 🤝 이 문서와 함께 쓰기 (0.6): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — 같은 실패를 재생하려면 검증자 컨텍스트가 격리돼야 한다 — 격리 없으면 페어 비교가 오염된다

<!-- GRAPH_LINKS_END -->
