# 기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-hierarchical-memory-l0-l3.md
    weight: 0.8
    note: L0~L3는 "무엇을 어느 층에 두나" — 이 문서는 같은 층에서 "무엇을 언제 폐기·감쇠시키나"
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-memory-ssot.md
    weight: 0.7
    note: SSOT 원칙(쓰기는 한 곳)에 "덮어쓰지 않고 표시한다"를 더하면 충돌 이력이 남는다
  - type: alternative
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.6
    note: 최소 메모리는 "장치를 줄여라" — 이 문서는 장치를 늘리지 않고 신호 감쇠·표시만 더하는 쪽
  - type: synergy
    target: 2026-12-14-hindsight-gbrain-learning-memory.md
    weight: 0.7
    note: 같은 회차의 "학습하는 기억" — 저장·폐기 규칙(이 문서)과 세션에서 배우는 루프(저 문서)가 짝
  - type: synergy
    target: 2026-12-14-threads-automation-overview.md
    weight: 0.6
    note: 2026-12-14 조사 67건 오버뷰의 메모리 갈래
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#에이전트메모리` `#툼스톤` `#반감기` `#post-graph-rag` `#memory-os` `#주입게이트` `#비밀마스킹` `#PostgreSQL` `#검색`

**한 줄** 장기 기억은 색인 품질이 아니라 **폐기·감쇠**에서 무너진다 — post-graph-rag는 삭제 대신 UPDATE **툼스톤**(원문 행 100% 보존)·시간 **반감기** 신호(기본 trust 90일/ salience 14일/ relevance 30일)·**pre-top_k 배제**로 Boeing 10-K 5건에서 live 청크 회수 **2.64배**(3.85→10.15, DELETE 0)를 얻었으나 LongMemEval 지식 갱신 **97.44%(76/78)는 baseline 96.2%(75/78) 대비 +1.3점**에 불과하고, 논문의 진짜 결론은 **하드 청크 억제가 역사·비교 질문 정확도를 100%→28.6%로 붕괴**시켰다는 것(McNemar p=0.0020)이며, memory-os는 **질문의 내용어가 없으면 주입 거부**·**주입 직전 비밀값 마스킹**을 코드로 강제한다 · **읽을 때** 메모리를 어디에 저장할지가 아니라 **무엇을 언제 버릴지** 정할 때, 오래된 기억이 현재 답을 오염시킬 때, 메모리 검색이 자체 평가지표에서만 좋아 보일 때

## 원본 질문 & 캡처

2026-12-10 ~ 12-14 Threads 조사(읽기 전용 — 좋아요·댓글·리포스트·북마크·글쓰기 0건)에서 나온 게시글 2건과, 게시글이 가리킨 1차 출처(arXiv 논문·GitHub 저장소)를 직접 열어 대조했다. 화면 캡처 없음. 인용은 게시글 본문, 판정은 1차 출처 기준이다.

### ① @ax_central — «Living, Governed Agent Memory in PostgreSQL» (2026-12-11 13:29 KST)

- https://www.threads.com/@ax_central/post/Dgy3xy2EXMH

> "장기 기억은 검색할 때만 실패하지 않는다. 색인 이후 출처가 폐기되거나 시점이 다른 사실이 충돌할 때 무너진다."

- 게시글이 정리한 것: 별도 벡터DB 없이 **PostgreSQL 18 하나**에서 ① 삭제 대신 UPDATE 기반 **툼스톤**(감사 로그 보존) ② **시간 반감기 감쇠** ③ **개념 오버레이**. LongMemEval 지식 갱신 78개 항목에서 **97.44%**.
- 게시글에서 빠진 것: 같은 78건의 baseline이 **96.2%(75/78)** 라는 비교, 그리고 **하드 청크 필터가 역사·비교 질문을 붕괴시킨 수치**(아래 §1-3).

### ② @dooo.sth.design — memory-os, Hermes 전용 7계층 (2026-12-10 22:32 KST)

- https://www.threads.com/@dooo.sth.design/post/DgxRLjkE-SQ

> "A 7-layer memory operating system for Hermes Agent — Qdrant, structured facts, fabric recall, auto-curated wiki, surgical context injection. Runs locally, any LLM provider. ⭐1432."

- 게시글에는 없지만 저장소 README가 스스로 밝힌 것이 이 제품의 진짜 값이다: **README와 코드를 줄 단위로 대조해 미이행 약속을 고쳤고**, 일회용 Ubuntu VM에서 라이브 세션 16회로 **결함 12건**을 추가 발견해 수정 후 재검증했으며, offline 테스트가 **333 unittest + 8 standalone suites**다.

### 1차 출처 확인

- **arXiv 2612.14093** (Chandan Rajah, 2026-12-08) — 본문·표·각주 열람. 라이선스 **Apache-2.0**, PyPI `post-graph-rag`(v1.31.0까지 확인).
- **`github.com/ClaudioDrews/memory-os`** — README·검증 기록 절 열람. **1,435 stars**(게시글 1,432), MIT, Python·Docker·Qdrant, **Hermes v1.0 필요**(`setup.sh`가 Hermes의 holographic fact provider를 설치).

## 기술 핵심 요약

### 1) post-graph-rag — 문제 정의가 "검색"이 아니라 "시간"

1-1. **전제** — 별도 벡터DB를 두지 않고 PostgreSQL 18 한 인스턴스에서 벡터·관계·감사 로그를 함께 다룬다. 저자의 문제 진술은 "색인 이후에 출처가 폐기되거나, 시점이 다른 사실이 충돌할 때 기억이 무너진다"이다. 즉 이 논문이 다루는 것은 유사도 검색의 정확도가 아니라 **기억의 유효기간과 충돌 처리**다.

1-2. **툼스톤 — 삭제하지 않는다** — 폐기된 지식도 행을 지우지 않고 UPDATE로 "죽었음"을 표시한다(감사 추적·원문 보존). Boeing 10-K 문서 5건 실험에서 **DELETE 0건**, 툼스톤으로 표시된 항목을 검색 단계 **앞**(pgvector `WHERE`)에서 배제하자 live 청크 회수가 **3.85 → 10.15(2.64배)** 로 올랐다. 필터를 검색 **뒤**(top_k 절단 이후)에 두면 이미 잘려나간 뒤라 효과가 없다는 것이 `pre-top_k`라는 이름의 뜻이다.

1-3. **덮어쓰기 금지가 논문의 진짜 결론** — 하드 청크 억제(현재 사실만 남기고 이전 사실은 검색에서 제거)는 현재 상태 질문에는 이득이지만, **역사·비교 질문 정확도를 100% → 28.6%로 떨어뜨렸다**(McNemar **p=0.0020**). 그래서 억제는 **저장 시점의 삭제가 아니라 질의 시점의 옵션**이어야 한다. 게시글이 강조한 "97.44%"보다 이 붕괴 수치가 이식할 값이다.

1-4. **반감기 신호** — 노드마다 (직접·전파) 잠재 누적자와 반감기를 두고, 읽기 시점에 `tanh`로 판독해 감쇠시킨다(크론 배치 없음). 기본 반감기는 **trust 90일 / salience 14일 / relevance 30일** — 신뢰는 천천히, 현저성은 빨리 잊는다.

1-5. **성능 수치의 정확한 의미** — LongMemEval 지식 갱신 78항목에서 **97.44% = 76/78**(relation-only 신호), 랭크 중립성 100%. 같은 78건 전체 기준 baseline이 **75/78 = 96.2%** 이므로 **+1.3점**이다. 게시글은 이 비교를 빼고 인용했다.

1-6. **한계** — 저자 1인·자체 평가 스위트(7종)·**독립 재현 없음**(2차 기사도 같은 지적). 벤치마크가 우리 워크로드(문서 편입·설문 순회·코드 구현)와 다르다.

### 2) memory-os — 주입을 "게이트"로 만든 구현

2-1. **7계층** — Qdrant 벡터, 구조화 사실(structured facts), fabric recall, 자동 큐레이션 위키, 외과적 컨텍스트 주입. 로컬 실행, LLM 프로바이더 무관. 전제는 **Hermes v1.0**.

2-2. **주입 게이트(가장 이식할 값)** — 질문의 **내용어**가 없으면 어떤 레이어도 주입하지 않는다. 지시어·부사·축약형·공통어는 증거로 인정하지 않는다. 이 규칙이 없을 때 실제로 일어난 실패가 "**무관한 기억이 프롬프트에 섞임**"이었다.

2-3. **비밀값 사전 마스킹** — 주입 직전 제목·스니펫에서 알려진 형식의 비밀값을 지우고, **마스킹 모듈이 없으면 주입 자체를 중단**한다( fail-open이 아니라 fail-closed). 실패 사례가 "비밀값 유출"이었다.

2-4. **검증 방식** — README의 약속을 코드와 줄 단위로 대조해 미이행을 고치고, 일회용 VM에서 라이브 세션 16회로 결함 12건을 더 찾았다. offline 테스트 333 unittest + 8 standalone suites. 10분마다 세션 인덱싱.

### 3) 두 출처를 함께 읽을 때 남는 원칙 4줄

| # | 원칙 | 근거 |
|---|---|---|
| 1 | **지우지 말고 표시한다** — 삭제는 이력과 감사 추적을 함께 지운다 | 툼스톤, DELETE 0건 |
| 2 | **폐기는 질의 시점 옵션으로** — 저장을 고쳐 되돌릴 수 없게 만들지 않는다 | 하드 필터 100→28.6% |
| 3 | **감쇠는 신호마다 다르게, 읽을 때 계산한다** | trust 90 / salience 14 / relevance 30일 |
| 4 | **주입은 요구를 통과한 것만, 비밀은 지운 뒤에** | memory-os 게이트·마스킹 |

## 에이전트 적용 방안

**원칙** — ① 이 아카이브와 `memory/`에는 "덮어쓰지 않고 표시한다"만 먼저 넣는다 ② 반감기·툼스톤을 제품으로 들이지 않는다(PostgreSQL 18·독립 재현 없음) ③ 게이트와 마스킹은 지금 구조에 **두 줄**로 붙는다.

### A. 지금 바로 (무료·되돌릴 것 없음)

1. **메모리 주제 파일에 supersede 규칙 한 줄** — 기존 결론을 지우지 않고 `~~옛 내용~~ → (2026-12-14 갱신) 새 내용`처럼 표시하고 날짜를 남긴다. `memory/topics/*/TOPIC.md`는 이미 날짜·출처 각주가 있으므로 **각주만 늘리는 방식**이 가장 싸다.
2. **주입 게이트** — 세션 시작 시 주제·과거 다이어리를 붙일 때 "이번 요청의 내용어가 이 문서 제목·태그·한 줄에 있는가"를 먼저 확인하고, 없으면 붙이지 않는다. `tech-archive`의 `**한 줄**`·`**읽을 때**` 필드가 이미 그 판정 재료다.
3. **마스킹 선행** — vault·프로필에서 온 값(번호·주소·카드)을 문서·로그에 쓰는 경로에는 마스킹을 **쓰기 직전**에 둔다. 마스킹 경로가 없으면 쓰기를 멈춘다(memory-os의 fail-closed).

### B. 검색 품질을 볼 때의 순서 (측정)

| 순서 | 할 일 | 이유 |
|---|---|---|
| 1 | 현재 답을 **현재 사실 질문 / 역사·비교 질문**으로 나눠 기록 | 하드 억제가 한쪽만 망친다 |
| 2 | 역사·비교 질문에서 "예전 값"이 검색되는지 확인 | 툼스톤 없이 덮어쓰면 여기서 0건이 된다 |
| 3 | 필터를 **검색 전**에 둘 수 있는지 확인 | pre-top_k 2.64배는 절단 뒤 필터로는 안 나온다 |
| 4 | 감쇠를 넣는다면 신호별 반감기를 **먼저 정하고** 로그에 남긴다 | trust/salience/relevance를 한 값으로 쓰면 신뢰가 현저성 속도로 사라진다 |

### C. 우리 구조에 붙이는 지점

- **`memory/`(피클 기억)** — 다이어리(`episodes/`)는 append-only로 두고, 주제(`topics/`)만 표시·갱신 대상으로 삼는다. 이미 "과거 기록은 고치지 않는다"와 같은 방향이다.
- **`tech-archive`** — 문서 `**날짜**`가 이미 유효기간이다. 낡은 문서는 본문을 고치지 않고 `replaces`/`depends_on` 관계로 최신 문서를 가리킨다(이 저장소의 기존 규칙과 툼스톤 원칙이 같다).
- **`control-room`·`agent-toolkit`** — 세션 간 기억을 붙이는 지점에 게이트(내용어)와 마스킹을 각각 함수 하나로 둔다. 툼스톤·반감기는 SQLite에서 `deleted_at`·`superseded_by` 컬럼 두 개로 시작할 수 있으나, **먼저 측정할 질문 목록**이 생긴 뒤에 한다.

### 하지 말 것

- 97.44%를 baseline 비교 없이 인용하지 않는다(+1.3점).
- 단일 저자·자체 스위트 수치를 우리 워크로드 일반화 근거로 쓰지 않는다.
- "오래된 기억 자동 삭제"를 기본값으로 두지 않는다 — 이 논문이 보여준 실패가 정확히 그것이다.
- memory-os를 Hermes 없이 부분 도입하지 않는다(전제가 Hermes v1.0·holographic fact provider). **규칙 두 개만** 가져온다.

## 참고 링크

- 논문 — post-graph-rag, arXiv 2612.14093 (2026-12-08) — https://arxiv.org/abs/2612.14093 · PyPI `post-graph-rag` (Apache-2.0)
- 저장소 — memory-os — https://github.com/ClaudioDrews/memory-os (MIT, Hermes v1.0 전제)
- Threads — https://www.threads.com/@ax_central/post/Dgy3xy2EXMH · https://www.threads.com/@dooo.sth.design/post/DgxRLjkE-SQ
- LongMemEval — 지식 갱신 78항목 평가셋(논문 내 표)
- 이 아카이브의 연결 문서 — [L0~L3 계층 메모리](2026-12-05-hierarchical-memory-l0-l3.md) · [기억 SSOT](../00-threads-inbox/2026-12-02-agent-memory-ssot.md) · [최소 메모리 Bridge](2026-12-05-minimal-memory-bridge.md) · [Hindsight·GBrain](2026-12-14-hindsight-gbrain-learning-memory.md) · [12-14 오버뷰](2026-12-14-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory](2026-12-05-hierarchical-memory-l0-l3.md) — L0~L3는 "무엇을 어느 층에 두나" — 이 문서는 같은 층에서 "무엇을 언제 폐기·감쇠시키나"
- 🤝 함께 쓰기 (0.7): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](2026-12-14-hindsight-gbrain-learning-memory.md) — 같은 회차의 "학습하는 기억" — 저장·폐기 규칙(이 문서)과 세션에서 배우는 루프(저 문서)가 짝
- 🤝 함께 쓰기 (0.7): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](../00-threads-inbox/2026-12-02-agent-memory-ssot.md) — SSOT 원칙(쓰기는 한 곳)에 "덮어쓰지 않고 표시한다"를 더하면 충돌 이력이 남는다
- 🤝 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 2026-12-14 조사 67건 오버뷰의 메모리 갈래
- ↔️ 비교/대안 (0.6): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 최소 메모리는 "장치를 줄여라" — 이 문서는 장치를 늘리지 않고 신호 감쇠·표시만 더하는 쪽

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](2026-12-14-hindsight-gbrain-learning-memory.md) — 이 문서는 "무엇을 어떻게 배우나", 저 문서는 "무엇을 언제 버리나" — 저장 규칙과 학습 루프가 짝을 이룬다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 이번 회차 메모리 갈래의 정본 — 툼스톤·반감기·주입 게이트

<!-- GRAPH_LINKS_END -->
