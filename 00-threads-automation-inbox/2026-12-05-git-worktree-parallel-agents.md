# dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md
    weight: 0.6
    note: worktree+PR 패턴이 그 문서의 실행 수단이다
  - type: alternative
    target: 2026-12-04-overwrite-guard-read-diff.md
    weight: 0.6
    note: 규칙으로 덮어쓰기를 막는 것과 작업 트리를 아예 쪼개는 것 — 후자는 구조적 해결
  - type: guards
    target: 2026-12-05-execcritic-test-freeze.md
    weight: 0.4
    note: 병렬 작업이 늘면 '누가 테스트를 고쳤나'를 더 강하게 막아야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#git` `#worktree` `#병렬에이전트` `#tmux` `#격리` `#dmux`

**한 줄** 같은 저장소에서 에이전트 여러 개를 돌릴 때 **작업 복사본을 쪼개** 서로의 편집이 덮이지 않게 한다 — 패널 하나 = worktree 하나 = 브랜치 하나, 끝나면 `m`으로 머지. 다만 **worktree는 샌드박스가 아니다**(파일 체크아웃만 분리, 프로세스·네트워크·비밀키는 공유) · **읽을 때** 한 저장소에서 병렬 작업을 돌릴 때, 편집 충돌·잔여 브랜치가 쌓일 때

## 원본 질문 & 캡처

- **원문**: @unclejobs.ai · 2026-02-27 · https://www.threads.com/@unclejobs.ai/post/DVQCUwZCfDx

> "dmux는 tmux 위에 git worktree를 붙입니다. npm install -g dmux 한 줄이면 됩니다. … n 누르면 새 패인 생성, 프롬프트 입력, 에이전트 선택. dmux가 git worktree를 자동으로 만들고 브랜치를 따고 에이전트를 실행합니다. 각 패인이 완전히 격리된 작업 복사본이라 에이전트 간 충돌이 없습니다. 작업이 끝나면 m으로 머지, x로 닫기. 브랜치 이름과 커밋 메시지는 AI가 자동 생성합니다. A/B 실행이 재밌는 기능입니다. 같은 프롬프트를 두 에이전트에 동시에 던지고 결과를 비교할 수 있습니다. … 지원 에이전트가 Claude Code, Codex, OpenCode, Gemini CLI, Qwen CLI, Amp, Cursor CLI 등 11종입니다."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 4번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

저장소 `standardagents/dmux`(구 `formkit/dmux`, MIT, 2025-08-20 생성, 조회 시점 ★1,824)와 npm 대조:

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| `npm install -g dmux` 한 줄 | ✅ npm 최신 5.11.1, MIT | npm |
| 패널마다 worktree·브랜치 자동 생성 | ✅ "Every pane gets its own git worktree and branch" | README |
| n 새 패널 / m 머지 / x 닫기 | ✅ 키 표 그대로. `m` 메뉴에 Merge·Create GitHub PR, `f` 파일 브라우저 | README |
| 브랜치명·커밋 메시지 AI 자동 생성 | ✅ "AI naming" — 추론 제공자 키 또는 Codex/Grok 로그인 필요 | README |
| 에이전트 11종 | ✅ Claude Code·Codex·OpenCode·Cline CLI·Gemini CLI·Qwen CLI·Amp CLI·pi CLI·Cursor CLI·Copilot CLI·Crush CLI = **11종** | README |
| A/B 실행 | ⚠️ README에 "A/B"라는 기능명은 없다. **멀티 선택 실행**(한 프롬프트에 여러 에이전트)과 패널 2개로 같은 효과 | README |
| (게시글에 없던 것) | worktree create / pre-merge / post-merge **라이프사이클 훅**, 패널 재생성 시 대화 이어받기, 멀티 프로젝트 | README |

### 핵심 원리

git worktree는 같은 `.git`을 공유하면서 **작업 트리만 따로** 갖는다. 저장소를 여러 번 clone하지 않고도 브랜치별 작업 디렉터리를 만들 수 있고, 에이전트가 파일을 동시에 고쳐도 서로의 체크아웃이 달라 덮어쓰기 충돌이 원천적으로 사라진다. dmux는 여기에 tmux(패널·세션 유지)를 붙여 "사람이 보는 창"과 "에이전트가 도는 프로세스"를 1:1로 맞춘다.

### 한계·미확인

1. **worktree는 샌드박스가 아니다.** 파일시스템 체크아웃만 분리된다. 프로세스·네트워크·환경변수·비밀키는 그대로 공유한다. "격리"를 보안 격리로 읽으면 안 된다.
2. **tmux가 필요하다** — macOS/Linux 전용, Windows에서는 WSL 안에서.
3. **worktree마다 의존성·빌드 캐시가 따로** — `node_modules`를 공유하지 않아 3~5개만 띄워도 디스크·설치 시간이 늘어난다. `.env`는 worktree마다 복사.
4. **머지 충돌은 사라지지 않는다** — 편집 충돌이 없을 뿐, 같은 파일을 다르게 고쳤다면 머지에서 만난다.
5. ★1,824는 중간 규모. 기능이 빨리 바뀌므로 README 기준으로 확인.

## 에이전트 적용 방안

**control-room — `lane_sessions`를 worktree에 1:1로 묶는다.** attempt 시작 시 작업 트리를 만들고 그 안에서만 에이전트를 돌린다.

```bash
git worktree add .worktrees/att-1042 -b attempt/1042 origin/main
git worktree list --porcelain      # 이미 있는 worktree 위에 또 만드는 것을 막는다
git worktree remove --force .worktrees/att-1042
git worktree prune                  # 잔여물 정리
```

- **훅 지점**: worktree 생성 직후 의존성 설치·`.env` 복사(`on_worktree_created`), 머지 전 테스트(`before_merge`), 머지 후 정리.
- **정리 규칙이 필수다.** worktree는 조용히 쌓인다 — attempt가 `done`/`failed`로 끝나면 지우고 **남길 것은 diff뿐**이라는 규칙을 `advance()`에 넣는다. CAMPO가 브랜치 73개(58개가 닫힌 PR)를 남긴 것과 같은 문제가 디스크에서 반복된다.

**CAMPO** — 팀 규칙이 "맡은 폴더 밖 수정 금지"인데도 동시 작업이 잦다면 PR 단위 worktree로 리베이스 충돌을 줄일 수 있다. 다만 이건 사람 도구라기보다 **팀 에이전트 운영**에 가깝다. 기존 브랜치 정리는 worktree와 별개이고 **삭제는 사용자 승인**이 필요하다.

**shorts-pipeline** — P2가 이미 diff 리뷰·스쿼시 머지를 하므로 **병렬 P2 항목을 돌릴 때만** worktree를 쓴다. 한 번에 하나면 불필요한 복잡도다.

**stdlib 재현(500~800줄)** — `subprocess`로 git만 부르면 되고 tmux 의존을 걷어내면 Windows에서도 돈다(화면 없이 로그 파일로). 가치는 tmux UI가 아니라 **세 명령의 안전한 자동화**에 있다.

**하지 말 것** — worktree를 보안 격리로 착각해 비밀키·네트워크 권한을 그대로 두기, 정리 훅 없이 병렬 수를 늘리기.

## 참고 링크

- 원문 — https://www.threads.com/@unclejobs.ai/post/DVQCUwZCfDx
- 저장소 — https://github.com/standardagents/dmux (MIT)
- npm — https://www.npmjs.com/package/dmux
- git worktree 공식 문서 — https://git-scm.com/docs/git-worktree
- 이 아카이브의 연결 문서 — [multi-agent-orchestration-topology](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) · [overwrite-guard-read-diff](2026-12-04-overwrite-guard-read-diff.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.6): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — worktree+PR 패턴이 그 문서의 실행 수단이다
- ↔️ 비교/대안 (0.6): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](2026-12-04-overwrite-guard-read-diff.md) — 규칙으로 덮어쓰기를 막는 것과 작업 트리를 아예 쪼개는 것 — 후자는 구조적 해결
- 🛡️ 안전장치 (0.4): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 병렬 작업이 늘면 '누가 테스트를 고쳤나'를 더 강하게 막아야 한다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 워커를 별도 worktree에서만 수정하게 해 같은 파일 덮어쓰기 충돌을 막는 근거
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [LLM Wiki를 DynamoDB에 올리는 이유와 테이블 설계 — 여러 에이전트가 같은 지식을 동시에 쓸 때](2026-12-05-llm-wiki-on-dynamodb.md) — 에이전트를 병렬로 늘리는 순간 '같은 파일 동시 수정'이 문제가 된다 — 그 대안이 DB
- ↔️ 비교/대안으로 참조함 (0.4): [코드 그래프 색인 — grep 대신 미리 만든 지식그래프, 토큰 10배·탐색 호출 88% 절감](2026-12-05-code-graph-index.md) — 탐색 비용을 줄이는 것과 편집 충돌을 줄이는 것은 다른 축이다

<!-- GRAPH_LINKS_END -->
