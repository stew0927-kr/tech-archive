# codebase-memory-mcp — 저장소를 지식그래프로 색인해 MCP로 질의, 토큰 10배 절감(논문 기준)

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-codegraph-ast-index.md
    weight: 0.8
    note: 같은 발상(구조를 미리 인덱싱해 탐색을 없앤다)의 다른 구현 — 언어 범위와 수치 판본이 다르다
  - type: depends_on
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.4
    note: '관계를 미리 계산해 두고 질의한다'는 공통 원리
  - type: guards
    target: 2026-12-04-remote-mcp-gpu-queue.md
    weight: 0.4
    note: MCP 도구를 붙일 때 권한·도구 노출 범위를 함께 정해야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#코드그래프` `#MCP` `#tree-sitter` `#토큰절감` `#논문` `#로컬도구`

**한 줄** 저장소를 **영속 지식그래프**(함수·클래스·호출 체인)로 한 번 색인하고 에이전트가 grep 대신 MCP로 질의하면, 논문 기준 **질문당 토큰 약 1,000 vs 10,000(10배)·도구 호출 2.3 vs 4.8**에 품질은 탐색 에이전트의 90% — 대신 **매크로 많은 C(0.58 vs 1.00)** 와 전체 소스가 필요한 질문에서는 진다 · **읽을 때** 에이전트가 파일 탐색에 토큰을 쏟을 때, "10배/99% 절감" 수치를 인용하려 할 때

## 원본 질문 & 캡처

- **원문**: @pixelshipper · 2026-07-22 · https://www.threads.com/@pixelshipper/post/DbGZXOpjOfk

> "codebase-memory-mcp indexes the repo once into a persistent knowledge graph: functions, classes, call chains, 158 languages. Your agent queries it over MCP instead of grepping around. Their paper claims 10x fewer tokens and half the tool calls. … single static binary, zero dependencies, 100% local. 34k stars, MIT."

- **같은 도구를 다룬 글**: @aiwithjainam(2026-06-23, "99% fewer tokens") · @kai_ch_chen(2026-06-20)
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 6번(`downloads/threads_20261205_2.md`).

## 기술 핵심 요약

### 논문이 가장 보수적이다 — 이 수치를 기준으로 삼는다

*Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP*, arXiv:2603.27277 — **31개 실제 저장소(78~49,398 노드)**, 12개 질문 범주, Claude Opus 4.6 백엔드로 MCP 에이전트 vs grep/Read 탐색 에이전트 비교.

| 지표 | MCP 그래프 | 탐색 에이전트 |
|---|---|---|
| 품질 | 0.83 | 0.92(**90%**) |
| 질문당 토큰 | 약 **1,000** | 약 **10,000**(10배) |
| 도구 호출 | **2.3** | **4.8**(2.1배) |
| 질의 지연 | **<1ms** | 10~30초 |
| 인덱싱 | 49K 노드 **6초** | — |
| 약점 | **매크로 많은 C 0.58 vs 1.00**, 전체 소스 컨텍스트가 필요한 질문은 탐색 우세(16/31 언어) | — |

README의 "5개 구조 질의 ~3,400 vs ~412,000 토큰(99.2% 감소)"는 v0.11.0 자체 측정이며 **5개 질의 단일 사례**다.

### 수치 판본이 여러 개다

| 출처 | 토큰 절감 |
|---|---|
| 게시글(2026-07) | 10배 |
| README v0.11.0 | 99.2%(≈121배) — 5개 질의 단일 사례 |
| 논문(31저장소·12범주) | 10배 |

**재현 조건이 명시된 논문 수치(10배/2.1배)를 신뢰 기준으로** 삼는다.

### 한계·주의

1. **언어 수 표기 불일치**: 게시글 158 → README v0.9.0 158 → 현재 README 164 → 서드파티 162. 인용할 때 버전 명시 필요.
2. 스타 수: 게시글 34k(2026-07) → 조회 시점 **49,597**.
3. 논문은 저자 1인이 채점했고 단일 LLM 백엔드라는 내부 타당도 한계를 스스로 적는다.
4. CBM Lens(시각화)는 **오픈 베타**. Windows 설치 스크립트는 Defender 오탐 안내가 README에 있다.
5. 무료·MIT·단일 정적 바이너리·100% 로컬·API 키 0.

## 에이전트 적용 방안

```powershell
# Windows(PowerShell)
Invoke-WebRequest -Uri https://raw.githubusercontent.com/DeusData/codebase-memory-mcp/main/install.ps1 -OutFile install.ps1
Unblock-File .\install.ps1 ; .\install.ps1
# 설치 후 에이전트 재시작 → "Index this repository" 요청
```

**운용 요령**
- 저장소 루트에 인덱스를 두고 **커밋 SHA를 함께 기록**해 "언제 색인했는지"를 남긴다. 변경 후 증분 재색인.
- 에이전트 지시문에 역할을 나눠 적는다: **구조 질문(함수 찾기·호출 추적·라우트 목록)은 그래프 도구, 정확한 소스 인용은 파일 읽기**. 논문의 우세/열세 구분과 일치한다.

**control-room(FastAPI+SQLite)** — "이 요청이 DB까지 어떻게 가나" 같은 질문이 그래프 질의 한 번으로 끝난다. 단 C 코드가 아니라 Python이므로 매크로 약점은 해당 없고, 대신 **동적 디스패치**(`getattr`, 데코레이터)는 그래프에 없다는 한계를 인지한다.

**CAMPO(Expo/React Native)** — TSX는 동적 디스패치가 많아 grep이 약하다. 다만 이 도구의 언어 지원 목록 버전을 확인한 뒤 붙인다. 대안은 [codegraph-ast-index](2026-12-05-codegraph-ast-index.md) — 그쪽은 TSX 합성기를 따로 다룬다.

**stdlib 미니 버전** — 파이썬 한정이면 `ast` + `sqlite3`로 핵심이 된다(자세한 골격은 codegraph 문서). 다른 언어·타입 해석은 불가.

**하지 말 것** — 인덱스를 커밋에 넣기(저장소 비대), 인덱스 신선도 확인 없이 리뷰에 쓰기(낡은 그래프는 조용히 틀린 답을 준다).

## 참고 링크

- 원문 — https://www.threads.com/@pixelshipper/post/DbGZXOpjOfk
- 저장소 — https://github.com/DeusData/codebase-memory-mcp (MIT)
- 논문 — https://arxiv.org/abs/2603.27277
- 이 아카이브의 연결 문서 — [codegraph-ast-index](2026-12-05-codegraph-ast-index.md) · [minimal-memory-bridge](2026-12-05-minimal-memory-bridge.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [CodeGraph — grep 대신 AST 지식그래프 한 번, 파일 탐색 호출 88% 감소](2026-12-05-codegraph-ast-index.md) — 같은 발상(구조를 미리 인덱싱해 탐색을 없앤다)의 다른 구현 — 언어 범위와 수치 판본이 다르다
- 🔗 필수 선행 (0.4): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — '관계를 미리 계산해 두고 질의한다'는 공통 원리
- 🛡️ 안전장치 (0.4): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — MCP 도구를 붙일 때 권한·도구 노출 범위를 함께 정해야 한다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [CodeGraph — grep 대신 AST 지식그래프 한 번, 파일 탐색 호출 88% 감소](2026-12-05-codegraph-ast-index.md) — 같은 발상의 다른 구현 — 이쪽은 TSX 동적 디스패치 합성과 CLI 가드(cycles/affected)가 강점

<!-- GRAPH_LINKS_END -->
