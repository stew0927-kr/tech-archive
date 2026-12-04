# CodeGraph — grep 대신 AST 지식그래프 한 번, 파일 탐색 호출 88% 감소

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-codebase-memory-graph-mcp.md
    weight: 0.8
    note: 같은 발상의 다른 구현 — 이쪽은 TSX 동적 디스패치 합성과 CLI 가드(cycles/affected)가 강점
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

**날짜** 2026-12-05 · **태그** `#Threads` `#코드그래프` `#AST` `#tree-sitter` `#MCP` `#리팩토링가드` `#CodeGraph`

**한 줄** 에이전트가 파일을 52번 열어 헤매던 질문을 미리 만든 코드 그래프에 **한 번** 물어 끝낸다 — 2026-08 재측정(7저장소·Opus 4.8)에서 **툴 호출 88%↓·53% 빠름·토큰 62%↓·파일 읽기 0회**, 대신 **응답이 남기는 검색 context는 약 80% 더 많다**. `cycles`·`affected`는 그대로 리팩토링 가드 CLI가 된다 · **읽을 때** 에이전트 탐색에 토큰을 쏟을 때, 순환 임포트·영향 범위를 완료 조건에 넣고 싶을 때

## 원본 질문 & 캡처

- **원문**: @devkhpark · 2026-05-16 · https://www.threads.com/@devkhpark/post/DYahAUKjvDb

> "Claude Code가 파일 탐색에 툴을 52번 호출하는 걸 본 적 있나요? CodeGraph를 붙이면 3번으로 끝납니다. 시간은 1분 37초에서 17초로. tree-sitter로 AST 파싱 → SQLite FTS5 로컬 저장 → MCP 서버로 Claude에 시맨틱 쿼리 직접 노출. 6개 실제 코드베이스 평균 툴 호출 92% 감소, 탐색 속도 71% 향상. Swift 컴파일러 25,000파일도 4분 안에 272,898개 노드 인덱싱 완료. 주의할 점은 하나 — better-sqlite3 네이티브 바인딩이 없으면 WASM 폴백으로 최대 10배 느려집니다. … npx colbymchenry/codegraph · MIT · 100% 로컬 · 20개 언어."

- **참여(관찰 시점)**: 미확인(비로그인 공개 페이지에 수치 미표시)
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 1번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

네 단계: ① tree-sitter로 AST를 파싱해 심볼(노드)·호출·임포트·상속(엣지) 추출 ② 로컬 SQLite(FTS5) ③ 참조 해석으로 호출 그래프 ④ 파일 변경 감시·증분 동기화. 에이전트는 MCP 도구 하나로 질문한다.

### 게시글 vs 현재 문서 — 두 곳이 틀렸다

저장소 `colbymchenry/codegraph`(MIT, 2026-01-18 생성, 조회 시점 ★79,557)와 공식 문서 대조:

| 게시글 주장 | 확인된 사실 | 판정 |
|---|---|---|
| tree-sitter AST → SQLite FTS5 → MCP | ✅ README 그대로. 단 "Rust 커널이 문법 내장(20개 언어), 나머지는 같은 추출 로직의 이식 엔진" | ✅ |
| MCP로 시맨틱 쿼리 노출 | ✅ 기본 노출 도구는 **`codegraph_explore` 하나**. 소스·호출 경로·blast radius를 한 응답에 준다. 나머지 7개(`node`·`search`·`callers`·`callees`·`impact`·`files`·`status`)는 기본 비노출 | ✅ |
| 100% 로컬 | ✅ `.codegraph/codegraph.db`만 만든다. MCP 서버는 `~/.ssh` 같은 민감 폴더를 프로젝트로 쓰지 않는다 | ✅ |
| 툴 호출 92%↓·속도 71%↑·6저장소 | ⚠️ **현재 README 수치와 다르다.** 2026-08-05 Opus 4.8 재측정(7저장소·7언어·4회 중앙값): **툴 호출 88%↓·53% 빠름·토큰 62%↓·비용 44%↓·파일 읽기 0회** | ⚠️ |
| better-sqlite3 없으면 WASM 폴백 10배 느림 | ❌ **지금은 해당 없음.** 문서: "`node:sqlite`가 유일 백엔드, 네이티브 빌드도 WASM 폴백도 없다" | ❌ |
| 20개 언어 | ✅ Rust 커널 기준 20개. 저장소 언어 목록은 그보다 넓다(대략 34개) | ✅ |

### 핵심 원리 — "LLM이 코드를 더 잘 읽는다"가 아니다

**"구조를 다시 유도하는 비용을 0으로 만든다"** 이다. grep·glob·Read로 호출 경로를 손으로 잇는 작업을 인덱스가 대신하고, 에이전트는 질문 한 번으로 소스·경로·영향 범위를 받는다.

### 한계·미확인(반대급부를 먼저 읽어야 한다)

1. **context를 아낀 게 아니다.** README 직접 명시: 같은 7저장소 다중 턴 세션에서 **응답이 남기는 검색 context가 약 80% 더 많다**(VS Code 기준 67k vs 18k 토큰). "처리한 토큰"은 줄고 "창에 남는 양"은 늘어난다 → 작은 창에서 긴 세션을 돌리면 손해.
2. 수치 판본이 여러 개다 — 게시글(2026-05)과 README(2026-08)가 다르다. 인용 시 "5월 측정"을 붙인다.
3. 인덱스는 **신선도가 생명**. auto-sync가 기본이지만 엔진 업그레이드 뒤 `codegraph index` 재빌드 필요(`status`가 지은 버전을 알려준다).
4. 동적 디스패치는 부분적으로만 잇는다 — 콜백·옵저버·React 리렌더·JSX children은 합성기로 잇지만 런타임 결정 호출은 그래프에 없다.
5. 게시글의 "WASM 폴백" 주의는 **현재 버전 기준 틀린 정보**다.

## 에이전트 적용 방안

**control-room — "파일 탐색 루프"를 계측 대상에서 제거**

```bash
codegraph install          # 에이전트에 MCP 서버 배선
codegraph init .           # .codegraph/ 생성 + 그래프 빌드
codegraph status --strict  # CI 게이트: 인덱스가 최신·완전하지 않으면 exit 1
```

- **리팩토링 가드로 바로 쓴다**: `codegraph cycles`는 순환 임포트가 있으면 **exit 1**, `codegraph affected <바뀐 파일…>`는 그 변경이 건드리는 테스트 파일을 알려준다. 완료 게이트 acceptance에 둘을 넣으면 "구조를 망가뜨린 done"을 기계가 잡는다.
- `codegraph impact <심볼>`은 "이 함수를 바꾸면 어디가 영향받나"를 그래프로 답한다 — `known-issues` #5(증거 없는 done)의 **증거**로 쓰기 좋다.
- `.codegraph/`는 `.gitignore`가 안에 들어 있어 인덱스가 커밋되지 않는다. 개인용이면 `codegraph init --local-only`.

**CAMPO(Expo/React Native, TS/TSX)** — 이득이 큰 쪽이다. TSX는 컴포넌트 재렌더·children 같은 동적 디스패치가 많아 grep이 특히 약하고, 그래프가 그 구간을 합성으로 잇는다. 73개 브랜치·267커밋 상태에서 "이 화면이 어느 훅을 타는지"를 파일 20개 열어 추적하는 대신 `callers`/`explore`로 끝낸다. CI에는 `status --strict`만 걸어도 "인덱스가 낡은 채로 리뷰"하는 사고를 막는다.

**shorts-pipeline / tech-archive** — 규모가 작아 이득은 작다. 다만 tech-archive의 `build_graph.py`가 **"관계를 미리 계산해 두고 질의한다"** 는 같은 설계를 문서 그래프에 이미 쓰고 있다는 점을 확인하는 정도로 충분하다.

**stdlib 미니 버전** — 파이썬 한정이면 `ast` + `sqlite3` + FTS5로 700~1,200줄에 핵심 80%. `nodes(id, kind, name, qualname, file, line)` / `edges(src, dst, kind, line)` + 재귀 CTE. **`cycles` 서브커맨드만으로도 리팩토링 가드 CLI가 완성된다.** 불가능한 것은 tree-sitter 다언어·타입 추론·TSX 합성.

## 참고 링크

- 원문 — https://www.threads.com/@devkhpark/post/DYahAUKjvDb
- 저장소 — https://github.com/colbymchenry/codegraph (MIT)
- 문서 — https://colbymchenry.github.io/codegraph/ (Introduction · How It Works · MCP Server · CLI)
- CLI 레퍼런스 — https://colbymchenry.github.io/codegraph/reference/cli/
- 이 아카이브의 연결 문서 — [codebase-memory-graph-mcp](2026-12-05-codebase-memory-graph-mcp.md) · [pdd-kit-mutation-proof](2026-12-05-pdd-kit-mutation-proof.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [codebase-memory-mcp — 저장소를 지식그래프로 색인해 MCP로 질의, 토큰 10배 절감(논문 기준)](2026-12-05-codebase-memory-graph-mcp.md) — 같은 발상의 다른 구현 — 이쪽은 TSX 동적 디스패치 합성과 CLI 가드(cycles/affected)가 강점
- 🛡️ 안전장치 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약을 그래프로 확인하는 쪽이 함수 단위 테스트보다 넓다
- 🤝 함께 쓰기 (0.5): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — '영향 범위'를 증거로 쓰면 증거 없는 done을 줄인다
- ↔️ 비교/대안 (0.4): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](2026-12-05-git-worktree-parallel-agents.md) — 탐색 비용을 줄이는 것과 편집 충돌을 줄이는 것은 다른 축이다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [codebase-memory-mcp — 저장소를 지식그래프로 색인해 MCP로 질의, 토큰 10배 절감(논문 기준)](2026-12-05-codebase-memory-graph-mcp.md) — 같은 발상(구조를 미리 인덱싱해 탐색을 없앤다)의 다른 구현 — 언어 범위와 수치 판본이 다르다
- 🤝 이 문서와 함께 쓰기 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약은 그래프로, 조항 준수는 변이로

<!-- GRAPH_LINKS_END -->
