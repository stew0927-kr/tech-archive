# 계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.8
    note: L0 원문 유지·RRF(k=60)·3중 상한은 Bridge와 같은 결론의 팀용 구현이다
  - type: alternative
    target: 2026-12-05-agent-memory-funes.md
    weight: 0.6
    note: 단일 바이너리(개인·로컬) vs 3서비스 팀 스택 — 설치 무게가 다르다
  - type: synergy
    target: 2026-12-05-spec-compaction-slots.md
    weight: 0.5
    note: L2 '시나리오' 블록은 세션 압축의 슬롯과 같은 발상(작업 맥락 복원)
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#에이전트메모리` `#계층메모리` `#RRF` `#BM25` `#TencentDB` `#팀메모리`

**한 줄** 대화(L0) → 원자 사실(L1) → 시나리오(L2) → 페르소나(L3)로 쌓고, 평소엔 L2/L3로 맥락을 부트스트랩하다 구체적 사실이 필요할 때 **BM25+벡터를 RRF(k=60)로 융합해 L1/L0로 폴백**한다 — 결과는 **항목 수·문자 예산·타임아웃 3중 상한**으로 자른다. 다만 이건 라이브러리가 아니라 **팀용 서버 스택**이다 · **읽을 때** 기억 계층을 직접 설계할 때, 팀 단위 메모리 허브를 검토할 때

## 원본 질문 & 캡처

- **원문**: @sergeinboca · 2026-08-06 · https://www.threads.com/@sergeinboca/post/Dbsq15MEez-
- **본문**

> "team-level memory hub … 4 reusable assets (Chat Memory, Skill, LLM-Wiki, Code-Graph). Uses BM25 + vector retrieval + RRF, 4-tier memory layers (L0–L3), and bumped PersonaMem from 48% → 76%. TypeScript, Node 22.16+."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 2번(`downloads/threads_20261205_2.md`).

## 기술 핵심 요약

### 계층 정의(README)

| 계층 | 내용 | 쓰임 |
|---|---|---|
| **L0 Conversation** | 원문 대화 | 정확한 표현·타임스탬프·출처 확인 |
| **L1 Atom** | 대화에서 추출한 사실·선호·제약·이벤트 | 구체적 사실 질의 |
| **L2 Scenario** | 프로젝트/시나리오 단위 지식 블록 | 작업 맥락 복원 |
| **L3 Core/Persona** | 장기 프로필·안정적 패턴 | 세션 시작 주입 |

검색 전략: 평소엔 L2/L3로 부트스트랩, 구체적 사실이 필요할 때 **BM25 + 벡터 + RRF로 L1/L0 폴백**. 결과는 **항목 수·문자 예산·타임아웃** 3중 상한으로 잘라 컨텍스트 팽창을 막는다.

### 코드로 확인한 구현(`MemoryCore/src/core/hooks/auto-recall.ts`)

- 전략이 `keyword`(FTS5 BM25) / `embedding` / `hybrid`(**RRF, k=60**)로 나뉜다.
- L3 페르소나 주입 + L2 씬 내비게이션이 앞단에 붙는다.
- FTS5가 없거나 결과가 없으면 키워드 쪽은 빈 결과, RRF는 임베딩 단독으로 동작(우아한 degrade).
- **함정 하나가 코드 주석에 있다**: "BM25 absolute scores are unreliable when the document set is very small (IDF→0)" — 소량 문서에서는 임계값을 무시하고 MATCH 순위를 신뢰하는 예외 처리. 하이브리드 검색을 직접 만들 때 그대로 참고할 만하다.

### 검증값과 한계

| 항목 | 확인 내용 |
|---|---|
| 저장소 | `TencentCloud/TencentDB-Agent-Memory` **31,344★**, LICENSE 원문 **MIT**(GitHub 메타데이터는 "Other" — 표기 불일치) |
| 벤치마크 | PersonaMem **48% → 76%**(+59% 상대) — 제작사 자체 측정 1개 |
| 설치 무게 | `memory-core` + `memory-hub` + `proxy` **3개 서비스**, `.env`에 **LLM 파라미터 2세트**, 패널 `localhost:8125` |
| 백엔드 | MongoDB는 README가 **experimental(기본 off)** |
| 기타 | 기본 브랜치 `feat/server_team`, 열린 이슈 862건 — 활발하지만 안정판 고정이 어렵다 |
| 게시글 주장 | "Node 22.16+" 요구 버전은 README 본문에서 확인 못함(**미확인**) |

**무료 여부** — MIT·셀프호스트 무료. 단 **LLM 호출 비용은 사용자 부담**(추출·프록시 양쪽).

## 에이전트 적용 방안

**판단: 개인 프로젝트에는 전체 스택을 들이지 않는다.** 대신 **세 가지 부품**을 떼어 가져온다.

1. **L0 보존** — 요약만 남기면 "왜 그렇게 결정했나"가 사라진다. control-room은 이미 `memory/history/`에 원문이 있으므로, L1(원자 사실)을 만들어도 **L0를 지우지 않는다**는 규칙만 정하면 된다.
2. **RRF(k=60) 20줄** — `score = Σ 1/(60 + rank)`. 키워드 결과와 (있다면) 벡터 결과를 합치는 가장 싼 방법. 융합 전에 각 목록을 순위로만 바꾸므로 점수 스케일 문제가 사라진다.
3. **3중 상한** — `max_items`·`max_chars`·`deadline_ms`를 넘기면 자른다. `time.monotonic()` + 슬라이싱으로 끝난다. 이게 없으면 recall이 컨텍스트를 잡아먹는다.

**stdlib 재현(경량 메모리 CLI)**

- `sqlite3` 테이블 2개(`l0_turns`, `l1_atoms`) + **FTS5(`bm25()`)** 로 키워드 축
- 벡터는 BLOB(`struct`/`array`) + 순수 파이썬 코사인 — 수천 문서 규모면 충분
- L2/L3는 JSON/Markdown 파일로 두고 **세션 시작 시 앞에 주입**(DB 불필요)
- `--no-extract` 플래그로 **L0 원문만** 모드 → 완전 무료·오프라인(L0→L1 추출만 LLM이 필요하다)

**control-room** — 세션 시작 시 L3(사용자 규칙·선호)·L2(현재 프로젝트 상태)를 주입하고, 작업 중 구체적 사실은 L1/L0에서 찾는 구조가 자연스럽다. `USER.md`가 이미 L3, `topics/`가 L2, `history/`가 L0에 해당한다 — **새 저장소를 만들 필요 없이 계층 이름만 붙이면 된다**.

**하지 말 것** — MongoDB experimental 백엔드, 안정판 고정 없는 `feat/*` 기본 브랜치 의존, 3서비스 운영을 개인 노트북에 올리기.

## 참고 링크

- 원문 — https://www.threads.com/@sergeinboca/post/Dbsq15MEez-
- 저장소 — https://github.com/TencentCloud/TencentDB-Agent-Memory
- 이 아카이브의 연결 문서 — [minimal-memory-bridge](2026-12-05-minimal-memory-bridge.md) · [agent-memory-funes](2026-12-05-agent-memory-funes.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — L0 원문 유지·RRF(k=60)·3중 상한은 Bridge와 같은 결론의 팀용 구현이다
- ↔️ 비교/대안 (0.6): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — 단일 바이너리(개인·로컬) vs 3서비스 팀 스택 — 설치 무게가 다르다
- 🤝 함께 쓰기 (0.5): [SpecCompact — 요약 슬롯을 병렬로 초안하고 타깃 모델이 줄 단위로 검증하는 세션 압축](2026-12-05-spec-compaction-slots.md) — L2 '시나리오' 블록은 세션 압축의 슬롯과 같은 발상(작업 맥락 복원)

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — L0~L3는 "무엇을 어느 층에 두나" — 이 문서는 같은 층에서 "무엇을 언제 폐기·감쇠시키나"
- 🤝 이 문서와 함께 쓰기 (0.7): [LLM Wiki를 DynamoDB에 올리는 이유와 테이블 설계 — 여러 에이전트가 같은 지식을 동시에 쓸 때](2026-12-05-llm-wiki-on-dynamodb.md) — 기억을 계층으로 나누는 것과, 그 계층을 어디에 저장하느냐는 별개 문제 — 이 문서는 저장소 쪽
- ↔️ 비교/대안으로 참조함 (0.7): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 그래프 DB·supersession·4계층 없이도 표준 벤치마크에서 동등하다는 반증

<!-- GRAPH_LINKS_END -->
