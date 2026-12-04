# Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-agent-memory-funes.md
    weight: 0.6
    note: 청크 앞에 '이 청크가 무엇인지'를 붙이는 인제스트 규칙이 공통이다
  - type: synergy
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.7
    note: 하이브리드(BM25+벡터)+리랭킹이 기본값이라는 결론이 같다 — 이 문서는 그중 인덱싱 쪽
  - type: depends_on
    target: 2026-12-04-pdf-parsing-opendataloader-docling.md
    weight: 0.5
    note: 문맥을 붙이려면 청크가 '문서 구조'를 갖고 있어야 한다 — 파서가 앞단이다
  - type: guards
    target: ../00-threads-inbox/2026-12-02-agent-memory-salience.md
    weight: 0.4
    note: 무엇을 기억할지 고르는 규칙과 무엇을 색인할지 고르는 규칙은 다르다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#RAG` `#ContextualRetrieval` `#BM25` `#리랭킹` `#청킹` `#Anthropic`

**한 줄** 검색 실패의 대부분은 **문맥 없는 청크**에서 온다 — 청크마다 50~100토큰짜리 "이 청크가 문서 어디에 있는지" 설명을 **앞에 붙여** 임베딩과 BM25 색인을 둘 다 만들면 검색 실패가 **49% 감소**, 리랭킹을 더하면 **67% 감소**. 요약을 붙이는 방식은 효과가 거의 없었다 · **읽을 때** 개인 위키·문서 아카이브를 RAG로 검색할 때, "청크를 잘게 쪼갰는데 엉뚱한 게 나온다"는 상황

## 원본 질문 & 캡처

- **원문**: @coders.stop · 2026-08-01 · https://www.threads.com/@coders.stop/post/Dbf5im8k-Sw

> "RAG retrieval failures cause most bad LLM answers: naive chunking, context-free chunks, no reranker … Anthropic measured 49% fewer retrieval failures from contextual embeddings plus contextual BM25, and 67% fewer with reranking on top."

- **같은 주제의 짧은 글**: @therobertta · 2026-07-07 · https://www.threads.com/@therobertta/post/Daf13AMGnpS — "Before embedding a chunk, prepend a short description of what the chunk is about. That is the entire innovation."
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 3번(`downloads/threads_20261205_2.md`).

## 기술 핵심 요약

### 문제와 해법(Anthropic 공식, 2024-09-19)

- 문제: 문서를 수백 토큰 청크로 쪼개 임베딩하면 **청크만 봐서는 무엇에 대한 것인지 알 수 없다**. 예: "The company's revenue grew by 3% over the previous quarter." — 어느 회사, 어느 분기인지 없다.
- 해법 두 가지:
  1. **Contextual Embeddings** — Claude로 청크별 문맥(보통 **50~100토큰**)을 생성해 청크 **앞에 붙인 뒤** 임베딩.
  2. **Contextual BM25** — 같은 문맥 붙인 텍스트로 BM25 색인도 만든다.
- 공식 프롬프트: `<document>{{WHOLE_DOCUMENT}}</document>` + `<chunk>{{CHUNK_CONTENT}}</chunk>` + "Please give a short succinct context to situate this chunk within the overall document for the purposes of improving search retrieval of the chunk. Answer only with the succinct context and nothing else." — Claude 3 Haiku 사용.
- 효과(공식): 문맥 임베딩 + 문맥 BM25로 **검색 실패 49% 감소**, 리랭킹 추가로 **67% 감소**.
- 비용 절감: 문서 전체를 **prompt caching**에 올려 청크마다 반복 입력하지 않는다(지연 2배 이상 감소, 비용 최대 90% 절감).
- **먼저 읽어야 할 문장**: 공식 글은 "지식베이스가 **20만 토큰(약 500페이지) 이하**라면 RAG 없이 전문을 프롬프트에 넣는 게 낫다"고 못 박는다.

### 한계·주의

1. **핵심 단계가 LLM 호출**이다. 청크 수 × 문서 전체 토큰이 입력되므로(캐싱 없이) 인덱싱 비용이 급증한다.
2. 49%/67%는 Anthropic 자체 데이터셋 측정이며 **한국어 재현 수치는 없다(미확인)**.
3. 리랭킹은 별도 모델(Cohere rerank·Voyage reranker)이 필요 — 무료·로컬 경로는 cross-encoder 소형 모델.
4. **"문서 요약을 청크에 붙이는 방식은 이득이 거의 없었다"** — 요약이 아니라 **그 청크를 문서 안에서 위치시키는 문맥**이어야 한다.

## 에이전트 적용 방안

**stdlib 근사가 실속 있다 — 결정론적 문맥 접두.** LLM 없이 `파일경로 > 섹션제목 > 직전 문단 첫 문장`을 1~2줄로 만들어 청크 앞에 붙이면, "무엇에 대한 청크인가"의 상당 부분이 **공짜로** 해결된다. 이 근사는 **문맥 BM25(정확어 매칭)** 에서 특히 효과가 크다 — 경로·식별자·함수명이 BM25에 걸린다.

```python
def context_prefix(path: str, heading: str, prev_first_sentence: str) -> str:
    parts = [path, heading, prev_first_sentence.strip()[:120]]
    return " > ".join(p for p in parts if p)

contextual_chunk = f"{context_prefix(...)}\n\n{chunk}"
# 이후: contextual_chunk로 (a) 임베딩 인덱스 (b) FTS5(BM25) 인덱스 둘 다 만든다
```

**LLM 경로를 쓸 때의 절약** — 문서 단위로 `cache_control`을 걸어 본문을 캐시하고 청크만 바꿔 호출한다. 100청크 배치면 1회 문서 입력 + 100회 캐시 히트.

**검색 조합** — (임베딩 top-k) ∪ (BM25 top-k) → 중복 제거 → 리랭커 top-20 → **상위 5~10개만** 프롬프트에.

**tech-archive 적용** — 이 저장소는 이미 `{카테고리}/{날짜}-{slug}.md` 구조와 `**한 줄**` 메타데이터가 있다. 문서를 청킹할 때 **경로+제목+한 줄을 접두로 붙이면** 문맥 청킹의 절반이 자동으로 된다. 검색 대상이 150문서(20만 토큰 이하)라면, 공식 글의 조언대로 **RAG보다 전문 주입 + 파일 선택**이 먼저다.

**control-room** — `memory/topics/*/TOPIC.md`가 이미 "섹션 제목 + 누적 지식" 구조다. 청크 접두에 `토픽 > 섹션`만 붙여도 검색 실패가 크게 줄어든다.

**하지 말 것** — 청크마다 문서 **요약**을 붙이기(효과 없음), 캐싱 없이 청크 수만큼 문서 전체를 재입력하기.

## 참고 링크

- 원문 — https://www.threads.com/@coders.stop/post/Dbf5im8k-Sw
- 보조 — https://www.threads.com/@therobertta/post/Daf13AMGnpS
- Anthropic Contextual Retrieval — https://www.anthropic.com/news/contextual-retrieval
- 이 아카이브의 연결 문서 — [minimal-memory-bridge](2026-12-05-minimal-memory-bridge.md) · [pdf-parsing-opendataloader-docling](2026-12-04-pdf-parsing-opendataloader-docling.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 하이브리드(BM25+벡터)+리랭킹이 기본값이라는 결론이 같다 — 이 문서는 그중 인덱싱 쪽
- 🤝 함께 쓰기 (0.6): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — 청크 앞에 '이 청크가 무엇인지'를 붙이는 인제스트 규칙이 공통이다
- 🔗 필수 선행 (0.5): [PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling](2026-12-04-pdf-parsing-opendataloader-docling.md) — 문맥을 붙이려면 청크가 '문서 구조'를 갖고 있어야 한다 — 파서가 앞단이다
- 🛡️ 안전장치 (0.4): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](../00-threads-inbox/2026-12-02-agent-memory-salience.md) — 무엇을 기억할지 고르는 규칙과 무엇을 색인할지 고르는 규칙은 다르다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리](2026-12-05-agent-memory-funes.md) — 청크 앞에 문맥을 붙이는 규칙은 인제스트 단계에서 재사용할 수 있다

<!-- GRAPH_LINKS_END -->
