# funes — 여러 코딩 에이전트가 같은 로컬 메모리를 읽고 쓰는 단일 바이너리

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.8
    note: 같은 결론(원문 보존 + 하이브리드 검색 + 출처). Bridge가 최소 구현, funes는 제품 구현이다
  - type: synergy
    target: 2026-12-05-contextual-retrieval-chunking.md
    weight: 0.6
    note: 청크 앞에 문맥을 붙이는 규칙은 인제스트 단계에서 재사용할 수 있다
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.5
    note: 마크다운 기반 공용 기억과 세션 트레이스 기반 기억 — 저장 단위가 다르다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#에이전트메모리` `#funes` `#하이브리드검색` `#BM25` `#리랭킹` `#원문보존`

**한 줄** funes는 Claude Code·Codex·pi·Hermes가 **같은 로컬 메모리**를 읽고 쓰게 하는 단일 바이너리다 — 인제스트에 LLM을 쓰지 않고(결정론) 원문 구절과 출처를 그대로 돌려준다. 자체 평가는 hit@5 39/100이라 **한 번의 recall로 정답을 기대하면 안 된다** · **읽을 때** 여러 에이전트의 세션 기록을 한곳에서 찾고 싶을 때, "요약 기반 기억"과 "원문 기억" 중 무엇을 만들지 정할 때

## 원본 질문 & 캡처

- **원문**: @soundslikeclickclack · 2026-09-04 · https://www.threads.com/@soundslikeclickclack/post/Dc3W9FJFEGU
- **본문**

> "Hugging Face open-sourced Funes: a memory layer that lets Claude Code, Codex, pi, and Hermes all read and write to the same local memory … sessions get chunked, embedded locally, stored in a Lance dataset, and retrieved via hybrid vector+BM25 search with cross-encoder reranking. Free, self-hosted, private by default."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차(에이전트 메모리·검색 6건) 중 1번. 원자료 `downloads/threads_20261205_2.md`.

## 기술 핵심 요약

### 확인된 파이프라인(공식 블로그 2026-09-03)

저장소 `huggingface/funes`: **735★, Apache-2.0, Rust**. 소개 "Durable, searchable memory of your past agent sessions."

1. 각 에이전트 트레이스를 **turn/block 형태로 파싱 → 청킹**
2. **고정(pinned) 로컬 임베딩 모델**로 임베딩 → 로컬 **Lance** 데이터셋에 기록
3. 질의 시 **벡터 + BM25 결과를 융합 → cross-encoder 리랭크 → 최신성(recency) 가중 → 인접 청크 부착**

설계상 중요한 두 가지:
- **원문 보존** — "Nothing is distilled into a fact at write time". recall은 요약이 아니라 원문과 출처(에이전트·타임스탬프·세션·턴)를 돌려준다.
- **결정론적 인제스트** — 인제스트에 LLM을 쓰지 않는다. `RATIONALE.md`가 스스로 밝힌다: "retrieval machinery … is common to mature memory systems; funes does not differentiate on search. The difference is entirely upstream: deterministic no-LLM ingest, immutable passages, and provenance."

메모리는 **Hugging Face dataset**(기본 private)이라 여러 기기·팀원이 같은 메모리를 recall할 수 있고, 게시 전 **자격증명 redaction 게이트**를 통과한다.

### 자체 평가(HF 블로그) — 낮은 절대 성능을 그대로 읽어야 한다

| 항목 | 값 |
|---|---|
| 규모 | 19,195개 세션 · LongMemEval식 질문 100개 · M4 Pro |
| 인덱싱 | 전체 **2시간 03분** / 308k 청크, 질의당 **6.3초** |
| 기본 설정 | **hit@1 9/100 · hit@5 39/100 · found@50 71/100** |
| 저자 관찰 | "recency를 끄면 vector+rerank 조합이 표에서 가장 좋은 랭커" — 최신성 가중이 항상 이득은 아니다 |

hit@5 39%는 "그대로 쓰면 절반 이상 놓친다"는 뜻이다 → 에이전트가 recall을 **여러 번·질의를 바꿔** 호출하는 전제로 봐야 한다.

### 한계·미확인

1. 검색 수치는 **자체 평가(100문항)** 이며 표준 리더보드가 아니다.
2. 메모리 하나에는 **임베딩 모델 하나**만 — 바꾸려면 트랜스크립트에서 재빌드. **한국어 검색 품질 수치는 문서에 없다(미확인)**.
3. Rust 바이너리 + Lance 네이티브 의존. `funes compact`는 **인덱스 압축**이고 대화 문맥 압축과 다르다(혼동 주의).
4. 임베딩·리랭킹 모델 가중치를 로컬에서 받아야 한다(최초 다운로드 비용, 크기 미확인).

## 에이전트 적용 방안

**먼저 판단할 것** — 세션 기억을 **도구로 붙일지**, **직접 만들지**. funes의 값은 검색 알고리즘이 아니라 **"LLM 없이 결정론적으로 인제스트하고 원문·출처를 보존한다"** 는 설계 결정이다. 그 결정만 가져와도 절반은 얻는다.

**도입 시 최소 절차**

```bash
# Windows
irm "https://huggingface.co/buckets/huggingface/funes/resolve/install.ps1?src=readme" | iex
funes add claude          # recall/get 도구 + 턴마다 자동 인덱싱 훅
funes status
funes recall "왜 스트리밍 파서를 버렸지"
funes mcp                 # MCP 클라이언트로 붙일 때
```

- 인덱싱 비용을 줄이려면 **세션 종료 훅에서 증분 인덱싱**만, 과거분은 `funes index`로 배치 backfill.
- `funes compact`는 인덱스 압축이므로 "문맥 압축"과 섞지 않는다.

**직접 만들 때의 stdlib 절반(권장 경로)** — 트랜스크립트 파싱 → 청킹 → `sqlite3` + **FTS5(BM25)** 색인 + 출처 컬럼 → **RRF 융합** → 연대순 렌더. 이 조합이면 "출처가 남는 세션 메모리 CLI"를 단일 파일로 만들 수 있다. 임베딩이 필요하면 로컬 HTTP 임베딩 서버(ollama 등)를 **선택적 의존**으로 두고, 없으면 BM25 단독으로 degrade.

**control-room** — `memory/history/*.md`가 이미 세션 기록이다. 여기에 FTS5 색인과 출처 컬럼만 붙이면 funes식 기억의 핵심을 무료로 얻는다. 단 **recall 결과를 그대로 믿지 않고**, 에이전트가 질의를 2~3회 바꿔 부르는 규칙을 함께 넣는다(hit@5 39%의 교훈).

**주의** — 여러 에이전트가 같은 메모리에 쓰면 **비밀값 redaction을 먼저** 정한다(funes도 게시 전 게이트를 둔다). 이 저장소 `CLAUDE.md`의 "비밀값을 쓰지 않는다" 규칙과 같은 이유.

## 참고 링크

- 원문 — https://www.threads.com/@soundslikeclickclack/post/Dc3W9FJFEGU
- 저장소 — https://github.com/huggingface/funes
- 공식 블로그 — https://huggingface.co/blog/funes
- 이 아카이브의 연결 문서 — [minimal-memory-bridge](2026-12-05-minimal-memory-bridge.md) · [basic-memory-mcp](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 같은 결론(원문 보존 + 하이브리드 검색 + 출처). Bridge가 최소 구현, funes는 제품 구현이다
- 🤝 함께 쓰기 (0.6): [Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25](2026-12-05-contextual-retrieval-chunking.md) — 청크 앞에 문맥을 붙이는 규칙은 인제스트 단계에서 재사용할 수 있다
- ↔️ 비교/대안 (0.5): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — 마크다운 기반 공용 기억과 세션 트레이스 기반 기억 — 저장 단위가 다르다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 원문 보존·출처·하이브리드 검색이라는 결론이 같다 — Bridge는 그 최소 구현이다
- 🤝 이 문서와 함께 쓰기 (0.7): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](2026-12-14-hindsight-gbrain-learning-memory.md) — funes는 결정론 인제스트로 "원문을 지킨다" — Hindsight는 "세션에서 배운 것을 정리해 다음에 쓴다"로 같은 문제의 다른 반쪽
- 🤝 이 문서와 함께 쓰기 (0.6): [Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25](2026-12-05-contextual-retrieval-chunking.md) — 청크 앞에 '이 청크가 무엇인지'를 붙이는 인제스트 규칙이 공통이다
- ↔️ 비교/대안으로 참조함 (0.6): [계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory](2026-12-05-hierarchical-memory-l0-l3.md) — 단일 바이너리(개인·로컬) vs 3서비스 팀 스택 — 설치 무게가 다르다

<!-- GRAPH_LINKS_END -->
