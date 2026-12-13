# 코드 그래프 색인 — grep 대신 미리 만든 지식그래프, 토큰 10배·탐색 호출 88% 절감

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.4
    note: '관계를 미리 계산해 두고 질의한다'는 공통 원리
  - type: guards
    target: 2026-12-04-remote-mcp-gpu-queue.md
    weight: 0.4
    note: MCP 도구를 붙일 때 권한·도구 노출 범위를 함께 정해야 한다
  - type: synergy
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.5
    note: '영향 범위'를 증거로 쓰면 증거 없는 done을 줄인다
  - type: guards
    target: 2026-12-05-pdd-kit-mutation-proof.md
    weight: 0.6
    note: 리팩토링은 배선을 바꾼다 — 호출 경로 계약을 그래프로 확인하는 쪽이 함수 단위 테스트보다 넓다
  - type: alternative
    target: 2026-12-05-git-worktree-parallel-agents.md
    weight: 0.4
    note: 탐색 비용을 줄이는 것과 편집 충돌을 줄이는 것은 다른 축이다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#코드그래프` `#MCP` `#tree-sitter` `#AST` `#토큰절감` `#논문` `#로컬도구` `#리팩토링가드` `#CodeGraph`

**한 줄** 저장소를 **영속 지식그래프**(함수·클래스·호출 체인)로 한 번 색인해 두고 에이전트가 grep·Read 대신 그래프에 질의하게 하면, **질문당 토큰 약 1/10·도구 호출 절반**(논문 1,000 vs 10,000 · 2.3 vs 4.8)에 품질은 탐색 에이전트의 **90%**이고, CodeGraph 재측정으로는 **툴 호출 88%↓·53% 빠름·파일 읽기 0회** — 대신 **응답에 남는 검색 context는 약 80% 늘고**, 매크로 많은 C와 전체 소스가 필요한 질문에서는 진다. `cycles`·`affected`는 그대로 **리팩토링 가드 CLI**가 된다 · **읽을 때** 에이전트가 파일 탐색에 토큰을 쏟을 때, "10배/99% 절감" 수치를 인용하려 할 때, 순환 임포트·영향 범위를 완료 조건에 넣고 싶을 때

> **합친 문서다** — 같은 발상("구조를 다시 유도하는 비용을 0으로 만든다")을 구현한 두 도구, **codebase-memory-mcp**(2026-07 게시글·논문)와 **CodeGraph**(2026-05 게시글·2026-08 재측정)를 한 장에 모았다. 결론이 같고 **수치 판본만 다르므로**, 인용할 때는 어느 판본의 숫자인지 밝히는 것이 이 문서의 요점이다.

## 원본 질문 & 캡처

### ① codebase-memory-mcp — "10배 적은 토큰" (2026-07-22)

- **원문**: @pixelshipper · 2026-07-22 · https://www.threads.com/@pixelshipper/post/DbGZXOpjOfk

> "codebase-memory-mcp indexes the repo once into a persistent knowledge graph: functions, classes, call chains, 158 languages. Your agent queries it over MCP instead of grepping around. Their paper claims 10x fewer tokens and half the tool calls. … single static binary, zero dependencies, 100% local. 34k stars, MIT."

- **같은 도구를 다룬 글**: @aiwithjainam(2026-06-23, "99% fewer tokens") · @kai_ch_chen(2026-06-20)
- **참여(관찰 시점)**: 미확인 · **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 6번(`downloads/threads_20261205_2.md`).

### ② CodeGraph — "파일 52번 → 3번" (2026-05-16)

- **원문**: @devkhpark · 2026-05-16 · https://www.threads.com/@devkhpark/post/DYahAUKjvDb

> "Claude Code가 파일 탐색에 툴을 52번 호출하는 걸 본 적 있나요? CodeGraph를 붙이면 3번으로 끝납니다. 시간은 1분 37초에서 17초로. tree-sitter로 AST 파싱 → SQLite FTS5 로컬 저장 → MCP 서버로 Claude에 시맨틱 쿼리 직접 노출. 6개 실제 코드베이스 평균 툴 호출 92% 감소, 탐색 속도 71% 향상. Swift 컴파일러 25,000파일도 4분 안에 272,898개 노드 인덱싱 완료. 주의할 점은 하나 — better-sqlite3 네이티브 바인딩이 없으면 WASM 폴백으로 최대 10배 느려집니다. … npx colbymchenry/codegraph · MIT · 100% 로컬 · 20개 언어."

- **참여(관찰 시점)**: 미확인(비로그인 공개 페이지에 수치 미표시) · **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 1번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

### 한 발상, 두 구현 — 비교

| 항목 | codebase-memory-mcp | CodeGraph |
|---|---|---|
| 파싱·저장 | tree-sitter → **영속 지식그래프**(함수·클래스·호출 체인) | tree-sitter AST → **로컬 SQLite(FTS5)** → 참조 해석으로 호출 그래프 |
| MCP 표면 | 그래프 질의 MCP | **`codegraph_explore` 하나가 기본 노출**(소스·호출 경로·blast radius를 한 응답에). `node`·`search`·`callers`·`callees`·`impact`·`files`·`status` 7개는 기본 비노출 |
| 언어 | 게시글 158 → README 164(버전별 표기 불일치) | Rust 커널 20개 언어(저장소 언어 목록은 그보다 넓음, 대략 34개) |
| 배포·비용 | 단일 정적 바이너리, 의존성 0, 100% 로컬, MIT, API 키 0 | `npx colbymchenry/codegraph`, MIT, 100% 로컬(`.codegraph/codegraph.db`만 생성) |
| 인덱스 | 49K 노드 6초 | Swift 25,000파일 272,898노드 4분 |
| 운영 명령 | 설치 후 에이전트 재시작 → "Index this repository" | `install`·`init`·`status --strict`·`cycles`·`affected`·`impact` |
| 우리에게 강한 점 | **논문 수치(재현 조건 명시)** | **리팩토링 가드 CLI**와 TSX 동적 디스패치 합성 |

### 논문이 가장 보수적이다 — codebase-memory의 기준값

*Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP*, arXiv:2603.27277 — **31개 실제 저장소(78~49,398 노드)**, 12개 질문 범주, Claude Opus 4.6 백엔드로 MCP 에이전트 vs grep/Read 탐색 에이전트 비교.

| 지표 | MCP 그래프 | 탐색 에이전트 |
|---|---|---|
| 품질 | 0.83 | 0.92(**90%**) |
| 질문당 토큰 | 약 **1,000** | 약 **10,000**(10배) |
| 도구 호출 | **2.3** | **4.8**(2.1배) |
| 질의 지연 | **<1ms** | 10~30초 |
| 인덱싱 | 49K 노드 **6초** | — |
| 약점 | **매크로 많은 C 0.58 vs 1.00**, 전체 소스 컨텍스트가 필요한 질문은 탐색 우세(16/31 언어) | — |

**수치 판본이 여러 개다** — 게시글(2026-07) 10배 / README v0.11.0 **99.2%(≈121배)**, 단 **5개 질의 단일 사례** / 논문(31저장소·12범주) 10배. → **재현 조건이 명시된 논문 수치(10배·2.1배)를 신뢰 기준으로** 삼는다.

### CodeGraph — 게시글과 현재 문서가 다른 곳

저장소 `colbymchenry/codegraph`(MIT, 2026-01-18 생성, 조회 시점 ★79,557)와 공식 문서 대조:

| 게시글 주장 | 확인된 사실 | 판정 |
|---|---|---|
| tree-sitter AST → SQLite FTS5 → MCP | ✅ README 그대로. 단 "Rust 커널이 문법 내장(20개 언어), 나머지는 같은 추출 로직의 이식 엔진" | ✅ |
| MCP로 시맨틱 쿼리 노출 | ✅ 기본 노출 도구는 **`codegraph_explore` 하나** | ✅ |
| 100% 로컬 | ✅ `.codegraph/codegraph.db`만 만든다. MCP 서버는 `~/.ssh` 같은 민감 폴더를 프로젝트로 쓰지 않는다 | ✅ |
| 툴 호출 92%↓·속도 71%↑·6저장소 | ⚠️ **현재 README 수치와 다르다.** 2026-08-05 Opus 4.8 재측정(7저장소·7언어·4회 중앙값): **툴 호출 88%↓·53% 빠름·토큰 62%↓·비용 44%↓·파일 읽기 0회** | ⚠️ |
| better-sqlite3 없으면 WASM 폴백 10배 느림 | ❌ **지금은 해당 없음.** 문서: "`node:sqlite`가 유일 백엔드, 네이티브 빌드도 WASM 폴백도 없다" | ❌ |
| 20개 언어 | ✅ Rust 커널 기준 20개 | ✅ |

### 핵심 원리 — "LLM이 코드를 더 잘 읽는다"가 아니다

**"구조를 다시 유도하는 비용을 0으로 만든다"** 이다. grep·glob·Read로 호출 경로를 손으로 잇는 작업을 인덱스가 대신하고, 에이전트는 질문 한 번으로 소스·경로·영향 범위를 받는다. 두 도구가 같은 결론에 도달한 이유가 이것이다.

### 두 도구에 공통인 한계 — 반대급부를 먼저 읽는다

1. **context를 아낀 게 아니다.** CodeGraph README 직접 명시: 같은 7저장소 다중 턴 세션에서 **응답이 남기는 검색 context가 약 80% 더 많다**(VS Code 기준 67k vs 18k 토큰). "처리한 토큰"은 줄고 "창에 남는 양"은 늘어난다 → 작은 창에서 긴 세션을 돌리면 손해.
2. **인덱스는 신선도가 생명.** 오래된 그래프는 조용히 틀린 답을 준다. 커밋 SHA를 함께 기록하고, 엔진 업그레이드 뒤 재빌드해야 한다(CodeGraph `status`가 지은 버전을 알려준다). 인덱스를 커밋에 넣지 않는다(저장소 비대).
3. **동적 디스패치는 부분적으로만 잇는다.** 콜백·옵저버·React 리렌더·JSX children은 합성기로 잇지만 런타임 결정 호출은 그래프에 없다. C 코드는 매크로에서 약하고(0.58 vs 1.00), **전체 소스 컨텍스트가 필요한 질문**은 탐색이 이긴다(16/31 언어).
4. **수치 판본·언어 수 표기가 버전마다 다르다.** 인용할 때 "어느 버전·어느 측정"인지 붙인다. 논문은 저자 1인 채점·단일 LLM 백엔드라는 내부 타당도 한계를 스스로 적는다.

## 에이전트 적용 방안

**control-room(FastAPI+SQLite) — "파일 탐색 루프"를 계측 대상에서 제거**

```bash
codegraph install          # 에이전트에 MCP 서버 배선
codegraph init .           # .codegraph/ 생성 + 그래프 빌드
codegraph status --strict  # CI 게이트: 인덱스가 최신·완전하지 않으면 exit 1
```

```powershell
# codebase-memory-mcp 는 Windows(PowerShell) 설치
Invoke-WebRequest -Uri https://raw.githubusercontent.com/DeusData/codebase-memory-mcp/main/install.ps1 -OutFile install.ps1
Unblock-File .\install.ps1 ; .\install.ps1
# 설치 후 에이전트 재시작 → "Index this repository" 요청
```

- **리팩토링 가드로 바로 쓴다**: `codegraph cycles`는 순환 임포트가 있으면 **exit 1**, `codegraph affected <바뀐 파일…>`는 그 변경이 건드리는 테스트 파일을 알려준다. 완료 게이트 acceptance에 둘을 넣으면 "구조를 망가뜨린 done"을 기계가 잡는다. `codegraph impact <심볼>`은 "이 함수를 바꾸면 어디가 영향받나"를 그래프로 답해 **증거 없는 done**의 증거로 쓰기 좋다.
- **에이전트 지시문에 역할을 나눠 적는다**: **구조 질문(함수 찾기·호출 추적·라우트 목록)은 그래프 도구, 정확한 소스 인용은 파일 읽기**. 논문의 우세/열세 구분과 일치한다.
- `control-room`은 "이 요청이 DB까지 어떻게 가나" 같은 질문이 그래프 질의 한 번으로 끝난다. C가 아니라 Python이므로 매크로 약점은 해당 없고, 대신 **동적 디스패치**(`getattr`, 데코레이터)는 그래프에 없다는 한계를 인지한다.

**CAMPO(Expo/React Native, TS/TSX)** — 이득이 큰 쪽이다. TSX는 컴포넌트 재렌더·children 같은 동적 디스패치가 많아 grep이 특히 약하고, 그래프가 그 구간을 합성으로 잇는다(CodeGraph 쪽 강점). 73개 브랜치·267커밋 상태에서 "이 화면이 어느 훅을 타는지"를 파일 20개 열어 추적하는 대신 `callers`/`explore`로 끝낸다. CI에는 `status --strict`만 걸어도 "인덱스가 낡은 채로 리뷰"하는 사고를 막는다. codebase-memory를 붙일 때는 **언어 지원 목록의 버전**을 먼저 확인한다.

**shorts-pipeline / tech-archive** — 규모가 작아 이득은 작다. 다만 tech-archive의 `build_graph.py`가 **"관계를 미리 계산해 두고 질의한다"** 는 같은 설계를 문서 그래프에 이미 쓰고 있다는 점을 확인하는 정도로 충분하다.

**stdlib 미니 버전** — 파이썬 한정이면 `ast` + `sqlite3` + FTS5로 700~1,200줄에 핵심 80%. `nodes(id, kind, name, qualname, file, line)` / `edges(src, dst, kind, line)` + 재귀 CTE. **`cycles` 서브커맨드만으로도 리팩토링 가드 CLI가 완성된다.** 불가능한 것은 tree-sitter 다언어·타입 추론·TSX 합성.

**하지 말 것** — 인덱스를 커밋에 넣기, 인덱스 신선도 확인 없이 리뷰에 쓰기, "10배/99%"를 판본 표기 없이 인용하기, 그래프 답만 믿고 소스 인용을 생략하기(품질은 탐색의 90%다).

## 참고 링크

**Threads 원문**
- @pixelshipper (2026-07-22) — https://www.threads.com/@pixelshipper/post/DbGZXOpjOfk
- @devkhpark (2026-05-16) — https://www.threads.com/@devkhpark/post/DYahAUKjvDb

**1차 문서**
- codebase-memory-mcp — https://github.com/DeusData/codebase-memory-mcp (MIT) · 논문 https://arxiv.org/abs/2603.27277
- CodeGraph — https://github.com/colbymchenry/codegraph (MIT) · 문서 https://colbymchenry.github.io/codegraph/ · CLI 레퍼런스 https://colbymchenry.github.io/codegraph/reference/cli/

**이 아카이브의 연결 문서** — [minimal-memory-bridge](2026-12-05-minimal-memory-bridge.md) · [pdd-kit-mutation-proof](2026-12-05-pdd-kit-mutation-proof.md) · [merge-ready-eval-set](2026-12-04-merge-ready-eval-set.md) · [git-worktree-parallel-agents](2026-12-05-git-worktree-parallel-agents.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약을 그래프로 확인하는 쪽이 함수 단위 테스트보다 넓다
- 🤝 함께 쓰기 (0.5): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — '영향 범위'를 증거로 쓰면 증거 없는 done을 줄인다
- 🔗 필수 선행 (0.4): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — '관계를 미리 계산해 두고 질의한다'는 공통 원리
- 🛡️ 안전장치 (0.4): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — MCP 도구를 붙일 때 권한·도구 노출 범위를 함께 정해야 한다
- ↔️ 비교/대안 (0.4): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](2026-12-05-git-worktree-parallel-agents.md) — 탐색 비용을 줄이는 것과 편집 충돌을 줄이는 것은 다른 축이다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약은 그래프로, 조항 준수는 변이로
- 🤝 이 문서와 함께 쓰기 (0.6): [압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)](2026-12-14-pithio-context-mode-loss-disclosure.md) — 코드 그래프 색인은 "읽지 않고 질의" — Context Mode의 Code Mode는 "읽지 않고 스크립트"로 같은 목적의 다른 구현

<!-- GRAPH_LINKS_END -->
