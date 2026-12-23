# 기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-agent-memory-funes.md
    weight: 0.7
    note: funes는 결정론 인제스트로 "원문을 지킨다" — Hindsight는 "세션에서 배운 것을 정리해 다음에 쓴다"로 같은 문제의 다른 반쪽
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.6
    note: Basic Memory가 이미 "마크다운 폴더 하나를 모든 AI의 공용 기억"으로 제안했다 — GBrain은 그 구조에 신뢰 3단·원격 MCP를 더한 현재판
  - type: synergy
    target: 2026-12-14-memory-lifecycle-tombstone-half-life.md
    weight: 0.7
    note: 이 문서는 "무엇을 어떻게 배우나", 저 문서는 "무엇을 언제 버리나" — 저장 규칙과 학습 루프가 짝을 이룬다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-memory-salience.md
    weight: 0.6
    note: 413개 노트 1배지 vs 9개 4배지 — 학습 루프가 늘리기만 하면 선별이 무너진다는 기존 결론의 보강
  - type: synergy
    target: 2026-12-14-threads-automation-overview.md
    weight: 0.6
    note: 2026-12-14 조사 67건 오버뷰의 메모리 갈래
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#에이전트메모리` `#Hindsight` `#GBrain` `#gstack` `#학습루프` `#per-repo` `#신뢰3단` `#마크다운` `#MCP`

**한 줄** 메모리를 "저장소"로 두면 사람이 저장 명령을 잊는 순간 멈추고, "학습 루프"로 두면 세션 시작에 커밋·코드베이스로 시드하고 첫 프롬프트에 `reflect`를 주입하고 종료 시 대화를 자동 보관한다 — Hindsight(`hindsightai/hindsight`, **72,497 stars**, MIT, 레포별 메모리 뱅크, **Claude Max 구독이면 API 키 불필요**)는 **`npx @vectorize-io/hindsight-coding-agents install all`**(게시글은 `@` 스코프를 빼서 그대로는 동작하지 않을 수 있다)이고, GBrain은 **평문 마크다운**을 Claude Code·Codex·Cursor·ChatGPT가 MCP로 함께 읽게 하며 **레포별 신뢰 3단(read-write / read-only / deny)**을 git remote 단위로 고정한다 · **읽을 때** 에이전트가 대화는 기억하는데 다음 작업에 배운 것을 못 쓸 때, 프로젝트마다 기억을 따로 두고 싶을 때, 에이전트가 도구별로 다른 저장소를 쓰게 하고 싶지 않을 때

## 원본 질문 & 캡처

2026-12-10 ~ 12-14 Threads 조사(읽기 전용, 좋아요·댓글·리포스트·글쓰기 0건)의 게시글 4건과 1차 저장소 3개를 대조했다. 화면 캡처 없음.

### ① @secret_501_ — Hindsight 3연작 (2026-12-11 08:38 KST)

- https://www.threads.com/@secret_501_ (프로필 타임라인 3건 — 소개 → 설치 → 무료 시작)

> "기억은 하는데 배우진 못하는 에이전트한테 배우는 기억을 달아주는 도구. 대화만 저장하지 않고 배운 걸 정리해 다음 작업에 써먹어. 설치 한 줄: `npx vectorize-io/hindsight-coding-agents install all`. 깃 기록과 지난 세션으로 프로젝트 기억 자동 생성, MCP 서버 내장. **Claude Max 구독이면 API 키 없이도 됨**. 스타 7만 개 가까이, MIT."

- 같은 제품이 이번 주 영어권에서 가장 많이 리포스트된 메모리 제품이다 — @githubprojects(12-11)·@charlieakan_(12-12)이 다른 각도에서 소개했다.

### ② @miki__7018 — Garry Tan 루프 + gstack/GBrain (2026-12-14 02시경, 조회 시점 1시간 전)

- https://www.threads.com/@miki__7018 (검색 결과 3건 연속: 루프 정리 → 설치 링크 → 무료 시작)

> "① 병목 찾기 ② 에이전트에게 그 병목을 없애는 파일을 쓰게 함 ③ 될 때까지 반복" → "병목 → 스킬 파일 → 에이전트 → 크론잡 → ARR". Anthropic 공식 글 3편(효과적인 에이전트·컨텍스트 엔지니어링·에이전트용 도구 작성)을 함께 소개.

- 이 게시자는 같은 날 **판매용 세팅팩**(CLAUDE.md 템플릿·프롬프트 8선·스킬 25선)도 올렸다. **루프의 형식만** 참고하고, 스타 수·설치 링크는 근거로 쓰지 않는다.

### 1차 출처 확인

- **`github.com/hindsightai/hindsight`** — 구 `vectorize-io`에서 이전, 회사명도 **Vectorize → Hindsight AI**. **72,497 stars**, MIT. LongMemEval SOTA **주장**(Virginia Tech·Washington Post 협력 재현이라는 서술 — **미확인**).
- **`hindsight.ai/oss/sdks/integrations/coding-agents`** — `claude-code` 프로바이더가 **구독으로 동작**함을 확인(구독이면 API 키 불필요). 설치 명령 정본은 **`npx @vectorize-io/hindsight-coding-agents install all`**.
- **`github.com/garrytan/gstack`**(MIT, Garry Tan = YC President/CEO) · **`github.com/garrytan/gbrain`**(README 열람).

## 기술 핵심 요약

### 1) Hindsight — "저장 명령이 없는 메모리"

1-1. **설계의 중심은 명령이 아니라 시점** — ① **세션 시작**: per-repo 메모리 뱅크를 열고 커밋 이력·코드베이스 서베이로 시드한다 ② **첫 프롬프트**: 그 레포의 `reflect`(정리된 학습)를 주입한다 ③ **세션 종료**: 대화를 자동으로 retain한다. 그래서 **"저장해"라는 명령이 필요 없다** — 사람이 잊어도 루프가 닫힌다.

1-2. **레포별 뱅크** — 기억의 단위가 대화가 아니라 **레포**다. `git worktree`로 갈라 작업해도 본 레포의 뱅크를 공유한다(같은 프로젝트의 병렬 작업이 서로 다른 기억을 쌓지 않게).

1-3. **설치·과금** — `claude-code` 프로바이더는 **Claude Max 구독**으로 돌아 API 키가 필요 없다. 설치 명령은 `@` 스코프가 정본이며, 게시글 명령 그대로는 실패할 가능성이 높다. MCP 서버 내장.

1-4. **확인되지 않은 것** — "LongMemEval SOTA"는 저장소 주장이고 독립 재현을 확인하지 못했다. 스타 72,497은 실측이지만 **이번 주 게시글에서 스타 수가 반복적으로 혼동**됐으므로(§오버뷰) 스타 수를 품질 근거로 쓰지 않는다.

### 2) GBrain — 도구 사이를 잇는 **평문** 기억

2-1. **무엇** — Claude Code에서 내린 결정을 **평문 마크다운**으로 저장하고, 같은 기억을 Codex·Cursor·ChatGPT에서 MCP로 회수한다. 사람이 읽고 diff할 수 있는 형식이라는 점이 요점이다(요약 임베딩이 아니라 문서).

2-2. **저장 백엔드 3단** — 기본 **PGLite**(키 불필요, 로컬 파일) / **Postgres + pgvector**(팀·대량) / **원격 MCP**(Tailscale 등 사설망). 시작 비용이 0이라 "일단 켜 두는" 구성이 가능하다.

2-3. **레포별 신뢰 3단(가장 이식할 값)** — `read-write` / `read-only` / `deny`를 **git remote 단위로 고정**하고 worktree·브랜치에 공통 적용한다. 즉 "이 레포에서는 기억을 읽고 쓴다, 저 레포는 읽기만, 남의 레포는 아예 안 준다"를 **프로젝트 경계**로 표현한다.

### 3) gstack — "병목 → 스킬 파일" 루프의 실행 형태

3-1. **루프** — 병목을 찾고 → 그 병목을 없애는 **파일(스킬)** 을 에이전트에게 쓰게 하고 → 될 때까지 반복. 결과물이 프롬프트가 아니라 **재사용 가능한 파일**이라는 점이 우리 `agent-toolkit`(병목마다 도구 하나)과 같은 사고틀이다.

3-2. **슬래시 역할** — `/office-hours`(아이디어 반박) · `/review`(프로덕션 버그 관점 리뷰) · `/qa`(실브라우저 테스트) · `/gstack-ship`(리뷰 패널 + 테스트 + PR). **다른 모델의 CLI가 로그인돼 있으면 2차 모델 리뷰를 자동 실행**한다.

3-3. **삭제 규칙** — "**테스트에 지는 스킬은 삭제**". 스킬을 자산이 아니라 **eval을 통과해야 유지되는 가설**로 다룬다(이번 회차의 ASSAY·`/doctor`와 같은 방향).

### 4) 두 제품을 함께 읽을 때

| 질문 | Hindsight | GBrain |
|---|---|---|
| 기억의 단위 | 레포(뱅크) | 레포(신뢰 등급) + 평문 파일 |
| 누가 쓰나 | 세션 종료 시 자동 retain | 에이전트가 결정을 파일로 남김 |
| 누가 읽나 | 다음 세션 첫 프롬프트(`reflect`) | 어느 도구든 MCP·CLI로 |
| 경계 | 프로바이더·구독 | `read-write`/`read-only`/`deny` |
| 실패 모드 | 잘못 배운 것을 계속 주입 | 오래된 파일이 최신처럼 읽힘 |

→ 둘 다 **"기억을 사람이 관리하지 않는다"** 를 목표로 하고, 그 대가로 **폐기·감쇠 규칙**(별도 문서)이 없으면 오염된다.

## 에이전트 적용 방안

### A. 지금 구조에서 이미 절반은 되어 있는 것

- 피클의 `memory/`는 **평문 마크다운**(`topics/`, `episodes/`, `diaries`)이고 `USER.md`·`MEMORY.md`가 색인 역할을 한다 — GBrain이 말하는 "사람이 읽고 diff하는 기억"의 형태를 이미 갖고 있다. 부족한 것은 **레포·프로젝트 단위 경계**와 **신뢰 등급**이다.
- `tech-archive`는 `relations` + `GRAPH.json`으로 문서 사이 관계를 이미 기계가 읽게 해 두었다. GBrain의 MCP 회수와 목적이 같다(검색이 아니라 **연결**).

### B. 도입할 것 3개 (작은 순)

| 순서 | 무엇 | 어떻게 | 근거 |
|---|---|---|---|
| 1 | **프로젝트별 기억 경계** | 주제 폴더를 프로젝트 단위로 나누고(`campo`, `control-room`, `shorts-pipeline`), 다른 프로젝트 주제는 그 작업에 주입하지 않는다 | per-repo 뱅크 |
| 2 | **신뢰 3단을 도구 권한에 대응** | 레포/서비스마다 `쓰기 가능` / `읽기만` / `금지`를 표로 고정하고, 에이전트가 그 표를 넘어 쓰지 않게 한다 | GBrain 신뢰 3단 |
| 3 | **세션 학습 루프** | 세션 끝에 "이번에 배운 것 1~3줄"을 다이어리에 남기고, 반복되는 것만 주제 파일로 승격한다 | Hindsight retain → reflect |

### C. "병목 → 스킬 파일" 루프를 우리 식으로

1. 병목을 **한 문장**으로 적는다(예: "문서 편입마다 형식 검사에서 두 번 되돌아온다").
2. 병목을 없애는 **파일 하나**를 만든다(스킬·스크립트·검사기 — `agent-toolkit`의 도구 하나).
3. **테스트를 붙이고, 지면 지운다**(gstack 규칙). 도구가 eval을 못 이기면 그건 병목이 아니었다는 뜻이다.
4. 크론·예약으로 자동화한다(`scheduled-actions`). 이때 **깨우는 조건**이 병목과 같은지 확인한다.

### 하지 말 것

- Hindsight를 "설치하면 기억이 저절로 좋아진다"로 읽지 않는다 — 주입되는 것이 **틀린 학습**이면 오염이 자동화된다(폐기 규칙 문서와 함께 본다).
- 게시글의 설치 명령을 그대로 복사하지 않는다(`@` 스코프 누락).
- LongMemEval SOTA·스타 수를 근거로 도입 결정을 내리지 않는다.
- 판매용 세팅팩(스킬 25선·프롬프트 8선)을 검증 없이 설치하지 않는다.

## 참고 링크

- Hindsight — https://github.com/hindsightai/hindsight · https://hindsight.ai/oss/sdks/integrations/coding-agents (MIT, 설치 `npx @vectorize-io/hindsight-coding-agents install all`)
- GBrain / gstack — https://github.com/garrytan/gbrain · https://github.com/garrytan/gstack (MIT)
- Anthropic 공식 글(게시글이 함께 소개) — 효과적인 에이전트 · 컨텍스트 엔지니어링 · 에이전트용 도구 작성
- Threads — https://www.threads.com/@secret_501_ · https://www.threads.com/@miki__7018
- 이 아카이브의 연결 문서 — [funes 로컬 메모리](2026-12-05-agent-memory-funes.md) · [Basic Memory MCP](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) · [기억 수명주기](2026-12-14-memory-lifecycle-tombstone-half-life.md) · [기억 선별](../00-threads-inbox/2026-12-02-agent-memory-salience.md) · [12-14 오버뷰](2026-12-14-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — funes는 결정론 인제스트로 "원문을 지킨다" — Hindsight는 "세션에서 배운 것을 정리해 다음에 쓴다"로 같은 문제의 다른 반쪽
- 🤝 함께 쓰기 (0.7): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — 이 문서는 "무엇을 어떻게 배우나", 저 문서는 "무엇을 언제 버리나" — 저장 규칙과 학습 루프가 짝을 이룬다
- 🔗 필수 선행 (0.6): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — Basic Memory가 이미 "마크다운 폴더 하나를 모든 AI의 공용 기억"으로 제안했다 — GBrain은 그 구조에 신뢰 3단·원격 MCP를 더한 현재판
- 🤝 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 2026-12-14 조사 67건 오버뷰의 메모리 갈래
- 🤝 함께 쓰기 (0.6): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](../00-threads-inbox/2026-12-02-agent-memory-salience.md) — 413개 노트 1배지 vs 9개 4배지 — 학습 루프가 늘리기만 하면 선별이 무너진다는 기존 결론의 보강

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — 같은 회차의 "학습하는 기억" — 저장·폐기 규칙(이 문서)과 세션에서 배우는 루프(저 문서)가 짝
- 🤝 이 문서와 함께 쓰기 (0.5): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — `LESSONS.md`·`HANDOFF.md`로 세션·모델이 바뀌어도 배운 것을 이어받는 발상

<!-- GRAPH_LINKS_END -->
