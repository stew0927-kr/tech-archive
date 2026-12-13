# 압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-prompt-cache-operations.md
    weight: 0.6
    note: 압축은 접두사 변경이라 캐시와 상충한다 — 압축할 곳(검색 문맥)과 캐시할 곳(시스템·도구)을 나눈다
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.7
    note: headroom은 가역 압축 프록시, LLMLingua는 손실(추출식) 압축 — 되돌릴 수 있느냐가 갈린다
  - type: guards
    target: 2026-12-05-structured-output-value-check.md
    weight: 0.6
    note: 압축이 수치·고유명사를 뭉개므로 값 대조가 뒷단에 있어야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#컨텍스트압축` `#LLMLingua` `#RAG` `#토큰절감` `#A/B평가`

**한 줄** RAG 프롬프트는 `시스템 500 + 검색문맥 3,000 + 질문 100`으로 쪼개지고 **압축 가능한 것은 가운데뿐** — LLMLingua로 3,000→약 600, 전체 3,600→1,200(67% 감소), 하루 1만 질의면 2,400만 토큰. 다만 이것은 **손실 압축**이고 압축기 실행 비용이 매 요청마다 붙는다 · **읽을 때** 긴 로그·검색 결과·회의록을 모델에 넣기 전에 줄이려 할 때, "토큰 67% 절감" 같은 수치를 도입 근거로 삼으려 할 때

## 원본 질문 & 캡처

- **원문**: @therobertta · 2026-07-06 17:59 UTC(KST 07-07 02:59, Threads 표기 `07/06/26`) · https://www.threads.com/@therobertta/post/Dade-XiGola
- **참여(관찰 시점)**: 미확인
- **본문 요지**

> "A typical RAG prompt has 3 components: System instructions 500 tokens (low compressibility) / Retrieved context 3,000 tokens (high compressibility) / User query 100 tokens (do not compress). LLMLingua compresses the retrieved context from 3,000 to roughly 600 tokens. Total prompt goes from 3,600 to 1,200. That is a 67% reduction on every RAG query. At 10,000 queries per day, you save 24 million tokens daily."

- 산술 검산: (3,600−1,200)×10,000 = 24,000,000 — **계산은 맞다**. 단가를 곱하지 않았으므로 "토큰"이지 "비용"이 아니다.
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 1회차 3번(`downloads/threads_20261205_1.md`).

## 기술 핵심 요약

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| LLMLingua가 문맥을 크게 줄인다 | "**최대 20배 압축** with minimal performance loss"(EMNLP'23). LongLLMLingua는 1/4 토큰으로 RAG 성능 **최대 21.4% 향상** | [LLMLingua README](https://github.com/microsoft/LLMLingua) · [ACL Anthology](https://aclanthology.org/2023.emnlp-main.825/) |
| 3,000→600(5배)이 현실적 | 가능 범위 안(최대 20배의 1/4). 다만 **5배는 게시글의 사례값**이고 논문의 보편 수치가 아니다 | ⚠️ |
| 압축이 정답률을 해치지 않는다 | "minimal performance loss"는 **그들 벤치마크(GSM8K·BBH·ShareGPT·Arxiv)** 기준. 코드·표·정확한 수치가 핵심인 작업은 별도 검증 필요 | ⚠️ |
| 무료인가 | 코드 **MIT**, 모델은 HuggingFace 무료. 단 **압축기 자체가 소형 LM**이라 CPU에서도 느리고 GPU·가중치가 사실상 필요 | ✅ / ⚠️ |
| 대안 | **LLMLingua-2**는 BERT급 인코더로 3~6배 빠르고 out-of-domain에 강함. SecurityLingua는 보안 특화 | README |

**실물 확인 — 손실 압축이다.** README의 예시 출력은 압축 결과가 문장을 깨뜨린다: `"He reanged five of boxes into packages of sixlters each…"`(원문 2,365 → 211 토큰, 11.2x). 즉 "의미 손실 없음"이 아니다.

### 적용 방법

```python
from llmlingua import PromptCompressor

fast = PromptCompressor(
    model_name="microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank",
    use_llmlingua2=True,
)
compressed_ctx = fast.compress_prompt(
    "\n\n".join(retrieved_chunks), rate=0.4,
    force_tokens=["\n", "?", ":", "-", "|"],
)["compressed_prompt"]

prompt = f"{SYSTEM}\n\n[CONTEXT]\n{compressed_ctx}\n\n[QUESTION]\n{QUERY}"
```

`force_tokens`에 구조 문자(`\n`, `|`, `:`), 코드면 들여쓰기·괄호를 넣어 **표·코드가 뭉개지지 않게** 한다.

**반드시 함께 도는 A/B**: 같은 검색 결과·같은 질문으로 `rate`를 1.0/0.5/0.4/0.3으로 돌려 **정답률(사람 채점)·수치 보존율·입력토큰·지연**의 곡선을 얻는다. 게시글의 "67% 감소"는 이 곡선 위의 한 점일 뿐이다.

### 맞는 곳 / 안 맞는 곳

- **맞는 곳**: 로그·검색 스니펫·회의록처럼 **중복이 많고 문장이 긴** 문맥 — morning-radar의 후보 30개 요약, shorts의 참고자료 덤프.
- **안 맞는 곳**: 코드 편집(구문이 깨지면 치명), 정확한 수치·법조문 인용, 500토큰 이하의 짧은 문맥(이득 < 비용).
- **비용 구조**: 압축기 실행이 **매 요청마다** 붙는다. 1만 질의면 압축 1만 번 — 절감액이 압축 비용을 넘는지 먼저 재야 한다.

### 한계·미확인

1. 게시글의 5배 사례 데이터·모델·프롬프트는 공개되지 않았다.
2. 한국어에서의 정답률 영향은 문서에 없다(영어 벤치마크 기준).
3. 압축기 모델 크기·지연은 GPU 환경 기준 서술이라, 사용자의 Windows PC에서의 실측이 필요하다.

## 에이전트 적용 방안

**stdlib 대안 `ctxpress`(추출식 압축기)** — 토큰 분류 모델 없이도 실무 이득의 상당 부분을 가져온다: 문장/줄 분절 → 질의 토큰 겹침·숫자·고유명사 가중·중복 문장 페널티로 점수화 → **예산 내 상위 문장 선택** → 원문 순서 유지. 모듈은 `re`·`math`·`collections.Counter`·`difflib`·`json`·`argparse`로 끝난다. 압축률은 보통 2~3배로 LLMLingua보다 낮지만, `--protect "숫자,코드,표"`로 **보존을 명시적으로 보장**할 수 있고 의존성이 0이다.

**tech-archive** — 외부 글을 인용해 문서를 쓸 때 본문 전체를 모델에 넣지 않고, `ctxpress`로 인용 후보 문단만 남긴 뒤 사람이 최종 선택. 압축 결과를 그대로 문서에 넣지 않는다(손실).

**morning-radar** — 후보 30건의 제목+요약은 압축 대상이 아니다(이미 짧다). **원문 페이지 본문을 요약 모델에 넣을 때**가 압축 지점이다. 여기서도 수치·날짜는 보호 대상으로 고정한다.

**shorts-pipeline** — 대본 작성의 참고자료 덤프(강의 노트·뉴스 원문)에 적용 가치가 가장 크다. 단 장면 텍스트·자막은 압축 금지.

## 참고 링크

- 원문 — https://www.threads.com/@therobertta/post/Dade-XiGola
- LLMLingua(MIT) — https://github.com/microsoft/LLMLingua
- LLMLingua, EMNLP 2023 — https://aclanthology.org/2023.emnlp-main.825/
- 이 아카이브의 연결 문서 — [headroom-token-compression](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) · [prompt-cache-operations](2026-12-05-prompt-cache-operations.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — headroom은 가역 압축 프록시, LLMLingua는 손실(추출식) 압축 — 되돌릴 수 있느냐가 갈린다
- 🛡️ 안전장치 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 압축이 수치·고유명사를 뭉개므로 값 대조가 뒷단에 있어야 한다
- 🤝 함께 쓰기 (0.6): [프롬프트 캐시 운영 — 접두사 계약(조립)과 TTL 워밍(유지)의 경제학](2026-12-05-prompt-cache-operations.md) — 압축은 접두사 변경이라 캐시와 상충한다 — 압축할 곳(검색 문맥)과 캐시할 곳(시스템·도구)을 나눈다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)](2026-12-14-pithio-context-mode-loss-disclosure.md) — LLMLingua는 검색 문맥을 토큰 단위로 제거 — 이 문서는 "무엇을 생략했는지 말하게 하는" 형식이 빠져 있던 반쪽을 채운다
- ↔️ 비교/대안으로 참조함 (0.5): [SpecCompact — 요약 슬롯을 병렬로 초안하고 타깃 모델이 줄 단위로 검증하는 세션 압축](2026-12-05-spec-compaction-slots.md) — 문맥을 '보내기 전에' 줄이는 압축과 대화를 '요약해 대체하는' 압축은 다른 층

<!-- GRAPH_LINKS_END -->
