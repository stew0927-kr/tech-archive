# "이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치

<!-- relations
relations:
  - type: depends_on
    target: ../00-threads-inbox/2026-12-02-agentproof-task-contract.md
    weight: 0.7
    note: '증거 없으면 done 없다'는 계약이 있어야 done_line이 검사 가능한 문장이 된다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md
    weight: 0.7
    note: 완료 조건을 기계적으로 강제하는 Stop hook·권한 deny가 이 문서의 실행 층
  - type: guards
    target: 2026-12-04-claude-code-hooks-selective.md
    weight: 0.7
    note: 훅은 실패해도 조용하고 매 호출에 지연을 더한다 — 완료 강제에 쓸 훅을 고르는 기준
  - type: synergy
    target: 2026-12-04-overwrite-guard-read-diff.md
    weight: 0.7
    note: '작업 전 커밋'이 롤백 지점을 만들고, diff 규칙이 그 지점을 읽게 만든다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#완료조건` `#롤백` `#git` `#StopHook` `#체크포인트` `#에이전트위임`

**한 줄** 에이전트를 못 믿어 들여다보는 건 성격이 아니라 **기준과 롤백의 문제** — "테스트 다 통과하면 끝", "이 폴더만 수정" 같은 **한 줄**과 **작업 전 커밋**이 감시 노동을 줄인다. 단 체크포인트는 Bash 변경·서브에이전트 편집을 복구하지 못하므로 **git이 1차 롤백** · **읽을 때** 자율 위임을 시작할 때, 에이전트의 "끝났습니다"를 어디까지 믿을지 정할 때

## 원본 질문 & 캡처

- **원문**: @byte.toast · 2026-11-29경("5일 전") · https://www.threads.com/@byte.toast/post/DgRWi7ikwTb
- **참여(관찰 시점 값)**: 조회 32 · 좋아요 1 · 답글 5(확인 2, 숨김 2)
- **본문 요지**

> "에이전트한테 일 맡겨 놓고 자꾸 들여다보게 돼요. 터미널을 열었다 닫았다 하면서 로그를 보고 '어, 저거 맞나?'" — 시작할 때 **"이러면 끝났다"는 기준을 한 줄**로 적어 주면 중간에 안 봐도 된다. 에이전트도 덜 헤매고, 끝났는지 서로 말다툼할 일도 줄어든다. 예: "테스트 다 통과하면 끝", "파일은 이 폴더만 수정". "믿고 맡기는 건 성격이 아니라 **기준 문제**."

- **캡처 없음**(본문·답글 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 8번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### 답글에서 나온 보완 2건

| 출처 | 말 | 무엇을 더하나 |
|---|---|---|
| @branden_hj | "들여다보는 건 기준이 없어서보다 **실패했을 때 되돌리기 어려워서**인 것 같아. 작업 전에 **커밋이나 백업**부터 걸어두면 훨씬 편하게 맡겨" | **롤백 지점**이 기준의 짝이다 |
| @this_norm | "저라면 **'테스트를 못 돌리면 바로 알려 주세요'**도 적어둘 것 같아요. 기다릴 때랑 끼어들 때가 더 분명해지니까" | **에스컬레이션 조건**도 한 줄에 |

### 검증 결과

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| "끝" 기준을 주면 스스로 닫는다 | 공식 베스트 프랙티스: "Claude stops when the work looks done. Give it something that comes back **pass or fail**." 테스트·빌드 exit code·린터·fixture diff·스크린샷 비교 모두 가능 | [Claude Code best practices](https://code.claude.com/docs/en/best-practices) |
| 강제하려면 hook | `Stop` hook이 **exit 2**로 끝내기를 막고 stderr를 이유로 돌려준다. `/goal`, `/code-review`(새 서브에이전트), `/verify`도 같은 목적 | 위 문서 |
| 작업 전 커밋/백업 | 체크포인트: 프롬프트마다 생성, 최근 **100개**, `/rewind`. **Bash만으로 바꾼 파일·서브에이전트 편집은 추적 안 됨**, "version control의 대체가 아니다" | [Claude Code checkpointing](https://code.claude.com/docs/en/checkpointing) |
| "테스트를 못 돌리면 알려라" | 에이전트가 스스로 만든 "done"보다 **실행한 명령과 출력**을 증거로 요구해야 한다 | Claude Code best practices |
| 테스트를 고쳐 초록불을 만드는 문제 | "에이전트는 테스트를 바꿔 초록불을 만들 수 있다. done을 **사용자 흐름**으로 정의하고 테스트 파일은 권한·hook으로 막아라" | [Definition of done for AI coding agents](https://vibecodershq.com/guides/definition-of-done-for-ai-coding-agents) |

### "한 줄"이 실제로 세 요소여야 하는 이유

"테스트 다 통과하면 끝"은 **테스트가 충분할 때만** 유효하다. 400개 중 172개만 머지 가능했던 실험([merge-ready 평가셋](2026-12-04-merge-ready-eval-set.md))이 그 반례다. 그래서 완료 문장은 다음 3개를 담아야 한다.

1. **통과 조건** — 실행 가능한 명령(테스트·빌드·타입체크)
2. **범위** — 수정 가능한 경로
3. **증거** — 남길 것(명령·출력·diff·산출물 해시)

### 한계·미확인

1. 작성자의 환경(에이전트 종류·프로젝트)은 **미확인**. 조언은 도구 독립적이지만 "한 줄"의 구체 형식은 사례별로 다르다.
2. 체크포인트는 **세션 수준 복구**다. Git 커밋을 대신하지 못한다(문서 명시).
3. `/rewind`가 서브에이전트 편집을 복구하지 못한다는 점은 **숨은 함정**이다 — 자율 위임에서 가장 많이 쓰는 경로가 서브에이전트다.
4. 답글 5개 중 2개는 "답글 보기"로 접혀 확인하지 못했다.

## 에이전트 적용 방안

**control-room — `inbox_task`에 4개 필드를 추가한다.**

| 필드 | 내용 |
|---|---|
| `done_line` | "이 조건이면 끝" 한 줄(acceptance 9종 중 대표 1개 + 증거 형식) |
| `scope` | 수정 가능 경로(예: `backend/app/**`만) |
| `rollback` | 시작 커밋 sha 또는 체크포인트. 작업 전 `git commit` |
| `escalation` | "검증을 실행할 수 없으면 추측하지 말고 `blocked`로 보고" — known issue #5(증거 없는 done)의 직접 처방 |

- 서버는 `done` 전환 시 `evidence`가 **명령·출력·산출물 해시**를 갖는지 확인한다. "비었는지"만 보던 현재 규칙을 강화한다.
- Claude Code 쪽은 `Stop` hook으로 테스트·타입체크를 강제하고, 리뷰는 대화를 보지 않은 **새 서브에이전트**에 맡긴다.

**shorts-pipeline — 자율 개발 위임의 표준 절차로.**

- P2 때 이미 "브랜치 → 검증 → diff 리뷰 → 머지"를 했다. 여기에 ① 작업 전 커밋 ② `done_line`을 ROADMAP 항목의 완료 기준으로 명시 ③ "검증 못 돌리면 보고"를 추가한다.
- `/rewind`는 편하지만 **Bash 변경·서브에이전트 편집은 복구 못 하므로** git을 1차 롤백으로 둔다.

**morning-radar — `check.sh`가 곧 `done_line`이다.**

- 예약 작업의 `check.sh`는 "돌았는가"를 판정하는 종료 조건이다. 여기에 "산출물 1건 열람"을 넣어 **증거 없는 성공**을 막는다(이미 3중 하네스에 있음).

## 참고 링크

- 원문 — https://www.threads.com/@byte.toast/post/DgRWi7ikwTb
- Claude Code best practices — https://code.claude.com/docs/en/best-practices
- Claude Code checkpointing — https://code.claude.com/docs/en/checkpointing
- Definition of done for AI coding agents — https://vibecodershq.com/guides/definition-of-done-for-ai-coding-agents
- 이 아카이브의 연결 문서 — [agentproof 작업 계약](../00-threads-inbox/2026-12-02-agentproof-task-contract.md) · [결정론적 게이팅](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) · [merge-ready 평가셋](2026-12-04-merge-ready-eval-set.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.7): [agentproof — "증거 없으면 done 없다", 작업 계약서를 쓰는 에이전트 프로토콜](../00-threads-inbox/2026-12-02-agentproof-task-contract.md) — '증거 없으면 done 없다'는 계약이 있어야 done_line이 검사 가능한 문장이 된다
- 🛡️ 안전장치 (0.7): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](2026-12-04-claude-code-hooks-selective.md) — 훅은 실패해도 조용하고 매 호출에 지연을 더한다 — 완료 강제에 쓸 훅을 고르는 기준
- 🤝 함께 쓰기 (0.7): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](2026-12-04-overwrite-guard-read-diff.md) — '작업 전 커밋'이 롤백 지점을 만들고, diff 규칙이 그 지점을 읽게 만든다
- 🤝 함께 쓰기 (0.7): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — 완료 조건을 기계적으로 강제하는 Stop hook·권한 deny가 이 문서의 실행 층

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Claude Duet 실행·검증·비용 — 22종과 안티패턴 10종](../07-claude-duet-and-muse/2026-12-12-claude-duet-execution-and-cost.md) — 듀엣의 '끝났다'는 자기 보고다 — 완료 한 줄과 롤백 지점을 사람이 정해 둔다
- 🔗 이 문서를 선행 조건으로 참조함 (0.7): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — '끝'의 기준이 있어야 그 기준을 동결할 수 있다
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](2026-12-04-claude-code-hooks-selective.md) — Stop hook으로 완료를 강제하는 처방의 실행 층 — 단 실패 시 통과 기본값을 검증해야 한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](2026-12-04-overwrite-guard-read-diff.md) — 작업 전 커밋이 있어야 diff로 되돌린다 — 되돌리기 지점 없는 규칙은 규칙이 아니다
- 🤝 이 문서와 함께 쓰기 (0.7): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — '끝'의 기준을 테스트에서 머지 가능·trustworthy로 올리는 근거
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 위임 계약 갈래의 정본 — 완료 한 줄 + 롤백 지점
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — evidence 계약(명령·출력 해시)도 스키마 통과만으로 done이 되지 않게 하는 같은 자리
- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 규칙을 덮어쓰기 전에 한 줄 원복 스크립트·13개 파일 왕복 시험으로 되돌릴 수 있게 한 절차
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [SpecCompact — 요약 슬롯을 병렬로 초안하고 타깃 모델이 줄 단위로 검증하는 세션 압축](2026-12-05-spec-compaction-slots.md) — NEXT 슬롯은 검증 가능한 한 수여야 한다 — 완료 기준과 같은 문법

<!-- GRAPH_LINKS_END -->
