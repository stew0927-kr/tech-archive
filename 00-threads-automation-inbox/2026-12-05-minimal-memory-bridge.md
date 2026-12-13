# RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-agent-memory-funes.md
    weight: 0.8
    note: 원문 보존·출처·하이브리드 검색이라는 결론이 같다 — Bridge는 그 최소 구현이다
  - type: alternative
    target: 2026-12-05-hierarchical-memory-l0-l3.md
    weight: 0.7
    note: 그래프 DB·supersession·4계층 없이도 표준 벤치마크에서 동등하다는 반증
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.5
    note: 노트 체인은 마크다운 링크 구조와 개념이 겹친다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#논문` `#에이전트메모리` `#LongMemEval` `#BM25` `#RRF` `#최소구현`

**한 줄** 의도적으로 최소한 메모리(**블록별 관찰 노트 체인 + BM25·코사인 하이브리드 + 연대순 2단 렌더**, 그래프 DB 없음)가 LongMemEval-S·BEAM에서 상위 메모리 시스템과 **동등**, EverMemBench에서 최고 베이스라인을 **5.7~6.3점** 앞섰다 — 질의당 5~7K 토큰·모델 호출 1회. 단 **검색형 벤치마크 한정**이고, 규칙 적용 같은 행동 과제는 구조별로 승패가 갈린다 · **읽을 때** 기억 계층을 직접 만들기 직전, "그래프 DB를 넣어야 하나"를 판단할 때

## 원본 질문 & 캡처

- **원문**: @arunsasi99 · 2026-11-19 · https://www.threads.com/@arunsasi99/post/Df7eiYQmvey

> "a paper tests a minimal memory for agents. It uses chained notes, mixed search and time order. It needs about 5,000 to 7,000 prompt tokens per query. It needs one model call per query. It matched top agent memory systems on LongMemEval-S and BEAM. It beat the best memory baseline on EverMemBench by 5.7 to 6.3 points. The authors say the key is not what memory retrieves. It is what memory lets an agent do."

- **논문**: *RAG in a Trenchcoat: When Minimal Memory Is Enough for Agentic Systems, and When It Isn't* — Jingyu Liu, Zongze Li, Zach Xu, Zhanhui Zhou, Tahseen Rabbani, Dawn Song, Ce Zhang(UChicago/Berkeley), arXiv:2611.22179
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 4번(`downloads/threads_20261205_2.md`).

## 기술 핵심 요약

### Bridge의 구성 — 세 부품뿐

1. **관찰 노트 체인** — 블록마다 `{id, 앞 노트 id, 관찰 요약, 원문 참조, 시각}`을 남기고, 검색 시 체인의 앞뒤를 함께 렌더한다. **이게 그래프 DB를 대신한다.**
2. **하이브리드 검색** — BM25 + 코사인, 순위 융합.
3. **연대순 2단 렌더** — 최신→과거로 요약 → 상세 순으로 잘라 넣어 "오래된 자료가 최신 결정을 덮는" 문제를 막는다.

**없는 것**: 그래프 DB, supersession 계층, 에이전트 프레임워크 통합.

### 결과

| 항목 | 값 |
|---|---|
| LongMemEval-S·BEAM | **bootstrap CI 내 동등(parity)** |
| EverMemBench | 최고 메모리 베이스라인 대비 **+5.7~6.3점**(동일 리더 기준, 절대 점수 아님) |
| 비용 | 질의당 리더 프롬프트 **약 5~7K 토큰**(전문 대비 17~154배 적음), 인제스트 블록당 LLM 1회, 질의당 리더 1회 |

### 논문의 진짜 주장 — 벤치마크가 재지 못하는 것

"이 동등함이 결과다" — 표준 벤치마크는 메모리가 **무엇을 검색**하는지만 재고, 에이전트가 행동할 때 **무엇을 가능하게 하는지**는 재지 못한다. 그래서 5개의 적대적 프로브(규칙 적용 / 패턴 귀납 / 동적 멀티턴)를 새로 만들었고, 5프로브×20시나리오에서 **어떤 구조도 전부 이기지 못했다**:

- 원자적 사실 추출(LangMem)은 **규칙 적용**에서 이긴다.
- 블록 요약 메모리(Bridge)는 **패턴 귀납**에서 이긴다.
- 실패 이유도 다르다 — 원자 추출은 **시연된 패턴의 형태를 버리고**, 블록 요약은 **규칙을 검색했지만 리더가 행동하지 않는다**(규칙을 더 눈에 띄게 제시하면 대부분 메워짐).

### 한계·주의

1. "최소 메모리가 충분하다"는 결론은 **검색형 벤치마크 한정**. 응용 행동(always-on rule application)에서는 구조별 승패가 갈린다.
2. EverMemBench +5.7~6.3점은 "최고 베이스라인 대비"이며 절대 점수가 아니다.
3. 5~7K 토큰/질의는 싼 편이지만 매 턴 붙이면 누적된다(세션당 수십 회 → 100K 토큰대).
4. 인제스트에 블록당 LLM 1회 필요 → **완전 무료는 아니다**(로컬 소형 모델로 대체 가능).

## 에이전트 적용 방안

**stdlib로 거의 그대로 된다 — 이 26건 중 재현 장벽이 가장 낮다.**

| 부품 | stdlib 구현 |
|---|---|
| BM25 | `sqlite3` FTS5 `bm25()`(이 환경 Python 3.12.16/SQLite 3.46.1에서 동작 확인) |
| 코사인 | 벡터를 `array('f')`/`struct` BLOB로 저장, 순수 파이썬 내적(수천 문서 규모 충분) |
| 융합 | RRF 20줄 — `Σ 1/(k + rank)`, k=60 |
| 노트 체인 | `notes(id, prev_id, ts, summary, source_ref)` + **재귀 CTE**로 앞뒤 문맥 수집 |
| 연대순 2단 렌더 | 문자열 조립 |

```sql
WITH RECURSIVE chain(id, prev_id, depth) AS (
  SELECT id, prev_id, 0 FROM notes WHERE id = :hit
  UNION ALL
  SELECT n.id, n.prev_id, c.depth+1 FROM notes n JOIN chain c ON n.id = c.prev_id
  WHERE c.depth < 3
) SELECT * FROM chain;
```

**control-room** — `memory/history/`는 이미 "블록(대화 단위)"의 연속이다. 여기에 `notes` 테이블 대신 **파일 링크**(`앞 대화`/`다음 대화`)만 남겨도 노트 체인의 절반이 된다. 검색은 FTS5 단독으로 시작하고, 임베딩은 필요해질 때 선택 의존으로.

**핵심 처방 — 규칙은 검색 결과 맨 앞에 고정 블록으로.** 논문 §4.3: 규칙을 더 눈에 띄게 제시하는 것만으로 규칙 적용 격차가 대부분 메워졌다. 이건 **코드가 아니라 프롬프트 배치 문제라 비용 0**이다. control-room은 `USER.md`의 "하지 말 것"과 `CLAUDE.md`의 "반드시 지킬 것"을 recall 결과 앞에 고정 배치한다.

**판단 규칙** — 그래프 DB·supersession·reflection을 넣기 전에 **"BM25+코사인+연대순" 베이스라인을 먼저 만들고, 그것을 이기는지로** 복잡도를 정당화한다.

## 참고 링크

- 원문 — https://www.threads.com/@arunsasi99/post/Df7eiYQmvey
- 논문 — https://arxiv.org/abs/2611.22179
- 코드 — https://github.com/Jingyu6/rag-in-a-trenchcoat
- 이 아카이브의 연결 문서 — [agent-memory-funes](2026-12-05-agent-memory-funes.md) · [hierarchical-memory-l0-l3](2026-12-05-hierarchical-memory-l0-l3.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — 원문 보존·출처·하이브리드 검색이라는 결론이 같다 — Bridge는 그 최소 구현이다
- ↔️ 비교/대안 (0.7): [계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory](2026-12-05-hierarchical-memory-l0-l3.md) — 그래프 DB·supersession·4계층 없이도 표준 벤치마크에서 동등하다는 반증
- 🤝 함께 쓰기 (0.5): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — 노트 체인은 마크다운 링크 구조와 개념이 겹친다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — 같은 결론(원문 보존 + 하이브리드 검색 + 출처). Bridge가 최소 구현, funes는 제품 구현이다
- 🤝 이 문서와 함께 쓰기 (0.8): [계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory](2026-12-05-hierarchical-memory-l0-l3.md) — L0 원문 유지·RRF(k=60)·3중 상한은 Bridge와 같은 결론의 팀용 구현이다
- 🤝 이 문서와 함께 쓰기 (0.7): [Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25](2026-12-05-contextual-retrieval-chunking.md) — 하이브리드(BM25+벡터)+리랭킹이 기본값이라는 결론이 같다 — 이 문서는 그중 인덱싱 쪽
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 기억 갈래의 정본 — 최소 메모리가 표준 벤치마크에서 동등하다는 반증
- ↔️ 비교/대안으로 참조함 (0.6): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — 최소 메모리는 "장치를 줄여라" — 이 문서는 장치를 늘리지 않고 신호 감쇠·표시만 더하는 쪽
- 🔗 이 문서를 선행 조건으로 참조함 (0.4): [코드 그래프 색인 — grep 대신 미리 만든 지식그래프, 토큰 10배·탐색 호출 88% 절감](2026-12-05-code-graph-index.md) — '관계를 미리 계산해 두고 질의한다'는 공통 원리

<!-- GRAPH_LINKS_END -->
