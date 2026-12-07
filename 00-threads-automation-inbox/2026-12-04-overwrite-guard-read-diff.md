# AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md
    weight: 0.7
    note: CLAUDE.md/GEMINI.md에 규칙을 고정하는 위치와 길이 한도 — 200줄 권장이 준수율의 전제
  - type: synergy
    target: ../06-tools-and-ui/2026-11-29-code-structure-for-review.md
    weight: 0.7
    note: 리뷰 가능한 크기로 파일을 쪼개는 원칙 — 덮어쓰기 사고의 구조적 예방
  - type: alternative
    target: 2026-12-03-excel-bulk-edit-3step.md
    weight: 0.4
    note: 같은 '대량 수정 안전' 문제지만 대상이 데이터가 아니라 코드 생성 에이전트의 편집 범위
  - type: guards
    target: 2026-12-04-done-line-rollback.md
    weight: 0.7
    note: 작업 전 커밋이 있어야 diff로 되돌린다 — 되돌리기 지점 없는 규칙은 규칙이 아니다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#코드생성` `#CLAUDE.md` `#GEMINI.md` `#git` `#diff` `#인코딩` `#cp949`

**한 줄** 사고의 원인은 AI가 **파일을 통째로 다시 쓰는 것** — ① 작업 전 커밋으로 되돌릴 지점 ② "먼저 읽고 바뀔 부분만 diff" 규칙 ③ 한 파일 한 기능(200줄 내외) ④ 텍스트 입출력은 `encoding="utf-8"` 명시, 네 가지를 같이 걸어야 잡힌다 · **읽을 때** AI가 잘 돌던 코드를 덮어써 결과가 이상해질 때, Windows에서 한글 대본·표가 조용히 깨질 때

## 원본 질문 & 캡처

- **원문**: @offtheticker.kr · 2026-12-03경("15시간 전") · https://www.threads.com/@offtheticker.kr/post/Dgd5m5pE5Bu
- **참여(관찰 시점 값)**: 좋아요 6 · 답글 12 · 리포스트 3 · 조회 미확인
- **본문 요지** — 비개발자가 Gemini Pro로 "출근길 3분 주식 시황" 유튜브 제작을 3주 자동화하는 중(Day 03/21). VS Code·Python을 이제 막 익혔고 아침마다 버그가 난다. 질문: **"AI가 기존 코드 확인도 안 하고 멋대로 덮어써서 버그 만드는 건 어떻게 막나?"**
- **작성자 후속(같은 날 버그 3줄)** — ① 폰트 깨짐 → 맑은 고딕 ② 표지 배지 겹침 → 상단 헤더 ③ **대본 필터 인코딩 깨짐** → 다음 날 수정.
- **캡처 없음**(본문·답글 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 2번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### 답글에서 나온 처방 3+1

| 출처 | 처방 | 막는 층 |
|---|---|---|
| @obsidianstudio_kr ① | **작업 전 `git commit`** — 깨진 날 diff로 어느 줄인지 보고 한 줄로 되돌린다 | **되돌릴 수 있게** |
| @obsidianstudio_kr ② | 프롬프트 맨 앞 규칙 고정 — "전체 파일 다시 쓰지 말고 바뀔 부분만 diff로. 먼저 파일부터 읽고 시작해." (Gemini CLI는 `GEMINI.md`, Claude Code는 `CLAUDE.md`) | **쓰기 전에 읽게** |
| @obsidianstudio_kr ③ | **파일 하나에 기능 하나** — "300줄 넘어가면 AI가 앞부분을 놓치고 덮어쓴다" | **한 번에 다루는 양을 줄이게** |
| @obsidianstudio_kr + | 산출물(영상·대본)은 `.gitignore`로 빼고 **코드만 커밋** — "어제 되던 버전"을 남긴다 | 되돌리기 지점의 순도 |
| @ezi.ax | "대본 인코딩은 **윈도우 기본이 cp949**라 그런 경우가 많다. 파일 읽고 쓸 때 **utf-8 지정**을 규칙에 넣어두면 거의 잡힌다" | **조용한 실패** |

작성자 반응: "전날 잘 돌던 부분이 추가 코딩 후 다른 내용으로 덮어써졌는지 결과값이 이상할 때가 있다. 세 가지 체크해보겠다."

### 검증 결과

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| GEMINI.md / CLAUDE.md에 규칙을 고정할 수 있다 | Gemini CLI는 `~/.gemini/GEMINI.md`(전역) → 프로젝트·상위 디렉터리 → JIT 순으로 로드, `context.fileName`으로 파일명 변경 가능 | [Gemini CLI: GEMINI.md](https://geminicli.com/docs/cli/gemini-md/) |
| (Claude) 같은 규칙 고정 | `~/.claude/CLAUDE.md`, `./CLAUDE.md`, 상위 디렉터리, 하위 디렉터리(필요 시) 순. **200줄 이하 권장**(길수록 준수율 하락) | [Claude Code Memory](https://code.claude.com/docs/en/memory) |
| Windows 기본 인코딩이 cp949라 깨진다 | UTF-8 모드가 꺼져 있으면 **ANSI 코드페이지**(한국어 Windows는 cp949)가 기본 텍스트 인코딩. Python 3.15부터 UTF-8 모드 기본(PEP 686) | [Python on Windows](https://docs.python.org/dev/using/windows.html) · [PEP 686](https://peps.python.org/pep-0686/) |
| "300줄 넘으면 앞부분을 놓친다" | 공식 수치는 아니나 "200줄 이하 권장, 길면 준수율 저하"와 같은 방향 | Claude Code Memory |
| 규칙만 걸면 100% 막힌다 | 문서는 **강제가 아니라 context**라고 못 박고, 실제 차단은 PreToolUse hook·permission deny로 하라고 안내 | Claude Code 문서 |

### 한계·미확인

1. 버그 3건의 실제 원인·수정 결과는 **게시글 주장**(영상·스크립트 비공개).
2. "300줄"은 경험칙이고 공식 권장은 "200줄 이하"다. 절대 기준이 아니다.
3. `CLAUDE.md`/`GEMINI.md`는 **지시문이지 차단 장치가 아니다.** 규칙을 어기는 편집을 기계적으로 막으려면 hook(또는 권한 deny)이 필요하다 — 이 문서의 규칙은 "확률을 낮추는" 층이다.
4. 인코딩은 **읽기·쓰기 양쪽**이 문제다. 읽을 때 `encoding="utf-8"`을 빠뜨려도 조용히 깨지므로, 테스트에 cp949로 저장된 입력 fixture가 필요하다(우리 환경 검증 항목).

## 에이전트 적용 방안

**shorts-pipeline — 이미 하는 diff 리뷰에 "읽기·인코딩"을 더한다.**

루트 `CLAUDE.md`(또는 `AGENTS.md`)에 5줄을 추가한다.

1. "편집 전에 대상 파일을 먼저 읽는다. 전체 파일을 다시 쓰지 않고 바뀔 부분만 diff로 보여준다."
2. "한 파일에 한 기능. 200줄을 넘기면 쪼갠다."
3. "모든 텍스트 파일 입출력은 `encoding='utf-8'`을 명시한다."
4. "작업 전 `git commit`(또는 브랜치)으로 되돌릴 지점을 남긴다."
5. "테스트를 못 돌리면 추측하지 말고 먼저 보고한다."

- P2 때의 규칙(브랜치 → 검증 명령 → `git diff` 직접 리뷰 → 스쿼시 머지)은 이미 이 방향이다. 여기에 **"산출물은 `.gitignore`, 코드만 커밋"**을 명시한다.
- Windows PC에서 개발하므로 대본 JSON·YAML·SRT 입출력에 `encoding="utf-8"`이 빠진 곳을 grep으로 점검하고, 회귀 테스트에 **한글 대본 fixture**를 넣는다.

**morning-radar — 같은 조용한 실패.**

- `fetcher.py`/`renderer.py`/`cli.py`의 파일 쓰기·읽기에 `encoding="utf-8"`이 명시됐는지 확인. 한국어 RSS 제목이 섞이므로 Windows에서 특히 위험하다.
- 이미 오프라인 fixture(`tests/fixtures/offline`)가 있으니, **cp949로 저장된 한글 입력**을 일부러 넣는 테스트 1개를 추가한다.

**control-room — 지시문이 아니라 게이트로.**

- `scope`(수정 가능 경로)와 PreToolUse hook을 함께 건다 — 규칙 문장은 context일 뿐이라는 것이 문서의 결론이다. `2026-12-04-claude-code-hooks-selective.md`의 우선순위 1번과 같은 장치.

**tech-archive — 적용 대상 아님(문서만 씀).** 다만 문서 생성·검증 스크립트를 만들면 같은 인코딩 규칙을 둔다(현재 `build_graph.py`는 `encoding="utf-8"` 명시).

## 참고 링크

- 원문 — https://www.threads.com/@offtheticker.kr/post/Dgd5m5pE5Bu
- Gemini CLI: GEMINI.md — https://geminicli.com/docs/cli/gemini-md/
- Claude Code Memory — https://code.claude.com/docs/en/memory
- Python on Windows(UTF-8 mode) — https://docs.python.org/dev/using/windows.html
- PEP 686 (Python 3.15 UTF-8 기본) — https://peps.python.org/pep-0686/
- 이 아카이브의 연결 문서 — [지시문 파일 한도](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) · [리뷰 가능한 코드 구조](../06-tools-and-ui/2026-11-29-code-structure-for-review.md) · ['이러면 끝' 한 줄 + 되돌리기](2026-12-04-done-line-rollback.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — 작업 전 커밋이 있어야 diff로 되돌린다 — 되돌리기 지점 없는 규칙은 규칙이 아니다
- 🤝 함께 쓰기 (0.7): [에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) — CLAUDE.md/GEMINI.md에 규칙을 고정하는 위치와 길이 한도 — 200줄 권장이 준수율의 전제
- 🤝 함께 쓰기 (0.7): ["나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기](../06-tools-and-ui/2026-11-29-code-structure-for-review.md) — 리뷰 가능한 크기로 파일을 쪼개는 원칙 — 덮어쓰기 사고의 구조적 예방
- ↔️ 비교/대안 (0.4): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](2026-12-03-excel-bulk-edit-3step.md) — 같은 '대량 수정 안전' 문제지만 대상이 데이터가 아니라 코드 생성 에이전트의 편집 범위

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — '작업 전 커밋'이 롤백 지점을 만들고, diff 규칙이 그 지점을 읽게 만든다
- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 코드 생성 안전 갈래 — 읽기·diff·파일 분할·UTF-8
- ↔️ 비교/대안으로 참조함 (0.6): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](2026-12-05-git-worktree-parallel-agents.md) — 규칙으로 덮어쓰기를 막는 것과 작업 트리를 아예 쪼개는 것 — 후자는 구조적 해결

<!-- GRAPH_LINKS_END -->
