# 쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-04-threads-automation-overview.md
    weight: 0.8
    note: 12-04의 '어디서 멈추게 했나'(검증·CI·관측)를 전제로, 이번 회차는 토큰·기억·수집·무인 복구 층을 더한다
  - type: synergy
    target: 2026-12-05-prompt-cache-operations.md
    weight: 0.7
    note: 토큰 갈래의 정본 — 접두사 계약(조립)과 TTL 워밍(유지), `cached_tokens` 계측
  - type: synergy
    target: 2026-12-05-minimal-memory-bridge.md
    weight: 0.7
    note: 기억 갈래의 정본 — 최소 메모리가 표준 벤치마크에서 동등하다는 반증
  - type: synergy
    target: 2026-12-05-execcritic-test-freeze.md
    weight: 0.7
    note: 개발 루프 갈래의 정본 — 테스트를 쓰는 자와 고치는 자의 분리
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.7
    note: 무인 운영 갈래의 정본 — 3중 계측(돌았나) + 저널·워치독(끝났나·어디까지) — 12-03 '조용히 비는 큐'와 통합
  - type: synergy
    target: 2026-12-05-structured-output-value-check.md
    weight: 0.6
    note: 수집 갈래의 정본 — 형식 통과와 값 대조의 분리
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: 26건을 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#자동화` `#리서치` `#인덱스` `#토큰절감` `#에이전트메모리` `#코드리뷰` `#무인운영` `#표준라이브러리`

**한 줄** 쓰레드에서 새로 나온 자동화를 4섹션 문서 **26개**로 정리했다(원 수집 26건에서 같은 발상을 다룬 2쌍을 합쳐 24건 + 이후 편입 2건) — 관통 결론은 **"아끼는 지점을 먼저 정하고, 실패는 예외가 아니라 '없음'에서 온다고 가정하며, 결정론으로 잡을 수 있는 것은 LLM에 맡기지 않는다"**: 토큰은 재사용·압축·로컬로 나눠 아끼고, 기억은 원문과 출처를 지키는 최소 구조에서 시작하고, 리뷰·테스트는 권한을 나누고, 가드는 비싼 단계 앞에 둔다 · **읽을 때** 다음에 붙일 자동화를 고르기 전에 "무엇을 아끼고 어디서 멈출지"를 먼저 정하고 싶을 때

## 원본 질문 & 캡처

사용자 요청(2026-12-05): 같은 날 다섯 회차로 나눠 수집된 쓰레드 리서치를 **한 폴더의 개별 문서 + 이 인덱스**로 편입했다. 2026-12-06에 `00-` 폴더 안 중복 정리를 한 번 해서, 지금은 **26문서 + 이 인덱스**다.

| 회차 | 범위 | 원자료(저장소 밖) | 이 폴더 문서 |
|---|---|---|---|
| 1 | 로컬 LLM·추론 최적화·캐시·압축 (6건) | `downloads/threads_20261205_1.md` | 1~6번 |
| 2 | 에이전트 장기 메모리·하이브리드 검색·지식그래프·청킹·리랭킹·세션 압축 (6건) | `downloads/threads_20261205_2.md` | 7~12번 |
| 3 | AST 분석·테스트 자동생성·코드 리뷰·워크트리 격리·형식 검증 (5건) | `downloads/threads_20261205_3.md` | 13~17번 |
| 4 | 웹 스크래핑·스키마 검증·스트리밍·비용/쿼터 가드 (5건) | `downloads/threads_20261205_4.md` | 18~22번 |
| 5 | 관측성·프롬프트 인젝션 방어·서킷 브레이커·토큰 비용 가드·무인 복구 (5건) | `downloads/threads_20261205_5.md` | 23~26번 |

**중복 통합 3건**

1. **같은 게시글 1건** — 4회차 4번과 5회차 4번은 **같은 글**(`@cs2pm_ghost` · https://www.threads.com/@cs2pm_ghost/post/Df9_QkroGsk)이다. 한 문서([litellm-budget-gate](2026-12-05-litellm-budget-gate.md))로 합치고 두 자료의 확인값(예산 스코프·`budget_reservation`·`fail_closed`·`max_budget:0`·`/key/info`·DB 필수)을 모두 담았다.
2. **1·6번 → [prompt-cache-operations](2026-12-05-prompt-cache-operations.md)** — 접두사 계약(조립)과 TTL 워밍(유지)은 같은 캐시의 앞뒤 단계라 한 장으로 합쳤다. 조립이 틀리면 워밍이 무의미하다.
3. **12·13번 → [code-graph-index](2026-12-05-code-graph-index.md)** — 같은 발상(구조를 미리 인덱싱해 탐색을 없앤다)의 두 구현(codebase-memory-mcp·CodeGraph). 결론이 같고 수치 판본만 달라, 인용할 때 어느 판본인지 밝히는 것이 핵심이라 한 장에 모았다.

그래서 27−1 = 26건이고, 26건 중 1·6과 12·13을 합쳐 **24문서**가 됐다. 이후 편입 2건([ai-ux-simulation-agents](2026-12-05-ai-ux-simulation-agents.md) · [llm-wiki-on-dynamodb](2026-12-05-llm-wiki-on-dynamodb.md))을 더해 이 폴더 12-05 문서는 **26개**다.

**수집·검증 원칙(다섯 회차 공통 — 조사 노트에 적힌 그대로)**

1. Threads는 **읽기 전용**으로만 열람했다(좋아요·답글·리포스트·저장·글쓰기 0건). 회차 1·3·5는 로그인 세션 없이 공개 페이지를, 회차 4도 `web_search`+`web_fetch`로 공개 페이지만 읽었다.
2. 게시글 = **작성자의 경험·주장**, 기능·요금·API·정책 = **1차 문서·저장소·논문**으로 대체 확인. 확인 못 한 값은 **"미확인"**.
3. 원문과 문서가 다르면 **문서를 따르고 차이를 기록**했다(예: CodeGraph의 "WASM 폴백 10배 느림" → 현재 버전엔 해당 없음, Scrapling "774배" → README에 벤치마크 없음).
4. **홍보·자사 제품 글**은 사례로 쓰지 않거나 메커니즘만 검증했다(`@ingoampt_apps`의 자사 기사, `@roach_log`의 "OmO Native 98~99%").

**한계(그대로 남긴다)** — ① 조회·좋아요 수는 `web_fetch`·비로그인 페이지에서 보이지 않아 **대부분 미확인** ② Threads 검색은 질의당 5~8건으로 얇고 오래된 글이 섞인다 ③ 일부 글은 프로필에서만 확인돼 permalink가 프로필 URL ④ 답글은 접혀 전부 읽지 못한 경우가 있다.

## 기술 핵심 요약

### 26문서 한눈에

> 번호는 원 수집 순서를 유지했다 — **1·6**, **12·13**은 같은 대상이라 한 문서로 합쳤고, **27·28**은 이후 편입분이다(문서 수 26).

| # | 사례 | 출처(쓰레드) | 핵심 기술 | 실제 비용(확인값) | 검증 상태 | 문서 |
|---|---|---|---|---|---|---|
| 1·6 | 프롬프트 캐시 운영 | `@choi.openai`·`@roach_log` | 접두사 계약(도구 순서 고정·append-only) + TTL 워밍 손익 | 0원(읽기 0.1×)·워밍은 과금 | 공식 문서 확인(Codex 관행·"98~99%" ⚠️) | [prompt-cache](2026-12-05-prompt-cache-operations.md) |
| 2 | 의미 캐시는 정답률로 | `@alwayspriyesh` | 값·부정·테넌트·신선도 가드, FPR 계측 | 0원 | 1차 실험과 수치 일치 | [cache-guards](2026-12-05-semantic-cache-guards.md) |
| 3 | 압축은 검색 문맥만 | `@therobertta` | LLMLingua-2·`force_tokens`·rate A/B | MIT(모델 무료, 압축 비용) | 20배 확인·5배 사례 ⚠️ | [llmlingua](2026-12-05-context-compression-llmlingua.md) |
| 4 | 로컬 추론은 그리드로 | `@c1t1zen` | llama-bench 조합·깊이 측정·JSON | 0원 | 도구 ✅·개인 수치 ❌ | [llama-bench](2026-12-05-llama-bench-param-sweep.md) |
| 5 | 양자화는 크기 예산으로 | `@ingoampt_apps` | `--target-size`/`--target-bpw`·imatrix | 0원(MIT) | PR #15550 확인 | [gguf-budget](2026-12-05-gguf-target-size-budget.md) |
| 7 | funes 로컬 메모리 | `@soundslikeclickclack` | 결정론 인제스트·원문 보존·하이브리드 | 0원(Apache-2.0) | 저장소·블로그 ✅·hit@5 39/100 | [funes](2026-12-05-agent-memory-funes.md) |
| 8 | L0~L3 계층 메모리 | `@sergeinboca` | 4계층·RRF(k=60)·3중 상한 | MIT(LLM 비용 별도) | 코드·README 확인(라이선스 표기 불일치) | [l0-l3](2026-12-05-hierarchical-memory-l0-l3.md) |
| 9 | 문맥 청킹 + 문맥 BM25 | `@coders.stop` | 50~100토큰 접두·리랭킹(49%→67%) | Claude API | Anthropic 공식 ✅ | [contextual](2026-12-05-contextual-retrieval-chunking.md) |
| 10 | 최소 메모리(Bridge) | `@arunsasi99` | 노트 체인·BM25+코사인·연대순 2단 | 5~7K 토큰/질의 | 논문 ✅(검색형 한정) | [bridge](2026-12-05-minimal-memory-bridge.md) |
| 11 | 세션 압축(SpecCompact) | `@arunsasi99` | 6슬롯·줄 단위 근거 검증 | 드래프터 학습 GPU | 논문 ✅·재현 미확인 | [compaction](2026-12-05-spec-compaction-slots.md) |
| 12·13 | 코드 그래프 색인 | `@pixelshipper`·`@devkhpark` | tree-sitter 지식그래프·MCP 질의, `cycles`·`affected` 가드 | 0원(MIT) | 논문 토큰 10배·호출 2.1배 / 2026-08 재측정 88%↓ | [code-graph](2026-12-05-code-graph-index.md) |
| 14 | 테스트 동결(ExecCritic) | `@conanssam` | fail-closed 자격·권한 분리 | 하네스 무료/학습 GPU | 논문 ✅(약한 테스트 −3.9p) | [execcritic](2026-12-05-execcritic-test-freeze.md) |
| 15 | 결정론 코드 리뷰 | `@paeyoung.park` | 파일 선택·번들·규칙 고정, LLM은 판단만 | 도구 무료·토큰 유료 | README 벤치(AACR-Bench) | [ocr](2026-12-05-open-code-review-hybrid.md) |
| 16 | worktree 병렬 | `@unclejobs.ai` | 패널=worktree=브랜치, 라이프사이클 훅 | 0원(MIT) | README ✅(A/B 명칭 없음) | [worktree](2026-12-05-git-worktree-parallel-agents.md) |
| 17 | 의도 리뷰(PDD Kit) | `@kimform2024` | 변이 검사·증거 등급·CI 증명 | 연구 프리뷰(Chopin 자체호스팅) | GitHub Next·MSR ✅ | [pdd-kit](2026-12-05-pdd-kit-mutation-proof.md) |
| 18 | `r.jina.ai` 한 줄 | `@unclejobs.ai` | Reader 헤더·20 RPM·robots 옵션 | 키 없이 20 RPM | 요율·파라미터 문서 일치 | [jina](2026-12-05-jina-reader-webfetch.md) |
| 19 | Scrapling 적응형 추적 | `@ai.winey_ny` | Smart Element Tracking·robots 옵션 | 0원(BSD-3) | 기능 ✅·"774배" ❌ | [scrapling](2026-12-05-scrapling-adaptive-selectors.md) |
| 20 | 형식만 보장(값은 따로) | `@jason.jaewon.hur` | 스키마 subset·원문 대조·`Decimal` | 0원 | Gemini·OpenAI 문서 일치 | [value-check](2026-12-05-structured-output-value-check.md) |
| 21 | 예산은 호출 전에 | `@cs2pm_ghost` | 가상 키·`max_budget`·422·예약 | 셀프호스트 무료(DB 필수) | 문서·저장소 확인 | [litellm](2026-12-05-litellm-budget-gate.md) |
| 22 | 스트리밍 취소 전파 | `@yozum.vibe` | SSE 꼬리 보존·`signal` 전파 | 0원 | 원문 글·API 문서 일치 | [sse](2026-12-05-sse-stream-cancel.md) |
| 23 | 에이전트 트레이스 | `@sergebevzenko` | Langfuse v4·OTLP/JSON | 셀프호스트 무료(코어 MIT) | 저장소·문서(전송 미검증) | [langfuse](2026-12-05-langfuse-otlp-tracing.md) |
| 24 | 도구 호출 실행 전 게이트 | `@jaepil.youn` | ASR 48.7%→0.9%·과차단 1% | 유료·Preview | Google 문서·벤치 ✅ | [tool-gate](2026-12-05-semantic-governance-tool-gate.md) |
| 25 | 타임아웃·서킷·벌크헤드 | `@tech_pm_kimpm` | 느린 호출 비율로 OPEN·SQLite 상태 | 0원(Apache-2.0) | AWS·resilience4j 확인 | [circuit](2026-12-05-circuit-breaker-bulkhead.md) |
| 26 | 무인 운영(워치독·저널) | `@tripleh.ai`·`@somilabs.ai` | 3중 계측 + 조건 재확인·완료분 건너뛰기·대기 상한 | 0원(패턴) | CHANGELOG 문장 일치·서비스 문서 | [unattended](2026-12-05-unattended-run-recovery.md) |
| 27 | 페르소나 에이전트 UX 측정 | `@miniminim71` | 실제 브라우저 과제·도달 여부·행동 수·멈칫 지점 | 0원(도구별) | 캐러셀 1장만 열림(문서 본문 참조) | [ai-ux](2026-12-05-ai-ux-simulation-agents.md) |
| 28 | 마크다운 위키 → DynamoDB | `@bear_dba` | 문서=아이템·링크=인접 리스트·태그=GSI | AWS 사용량 | 캐러셀 1장만 열림(문서 본문 참조) | [llm-wiki](2026-12-05-llm-wiki-on-dynamodb.md) |

### 교차 결론 — 26문서를 꿰는 6문장

1. **"토큰을 아낀다"는 말은 여섯 가지 다른 일이다.** #1·#6은 **다시 읽는 양**(캐시 재사용), #2는 **아예 안 보내는 양**(응답 재사용), #3은 **보내는 양**(압축), #4·#5는 **로컬에서 감당하는 양**(스윕·양자화). 하나를 고르면 나머지 효과가 가려지므로 **계측 필드(캐시 히트 토큰·입력 토큰·재처리 토큰)를 먼저 통일**하는 것이 순서다.
2. **기억은 "많이 쌓기"가 아니라 "다시 찾기"이고, 원문과 출처가 요약보다 안전하다.** #7(결정론 인제스트)·#8(L0 보존)·#10(노트 체인)이 같은 말을 한다. 요약은 언제나 손실이고, 손실된 이유·맥락은 나중에 복구되지 않는다.
3. **복잡도는 값을 증명해야 한다.** #10이 그래프 DB·supersession 없이 표준 벤치마크에서 동등함을 보였다. 그러니 **"BM25+코사인+연대순" 베이스라인을 먼저 만들고** 그것을 이기는지로 판단한다.
4. **결정론으로 잡을 수 있는 것은 LLM에 맡기지 않는다.** #15(파일 선택·번들·규칙 매칭), #20(스키마 형식), #12·13(호출 경로), #17(변이 검사)이 같은 처방이다. LLM은 "판단이 필요한 곳"(취약점 의미·요약·의도)에만.
5. **자동화의 값은 "어디서 멈추게 했나"에서 나온다 — 이번 회차는 그 '멈춤'이 세 층으로 늘었다.** #25(외부 호출), #26(끝나지 않은 실행), #21(지출), #24(도구 호출), #22(끊긴 스트림). 12-04가 CI·관측·상태를 맡았다면, 이번은 **런타임**이다.
6. **실패는 예외보다 "조용함"에서 온다.** 셀렉터가 깨져 0건(#19), `minLength`가 소리 없이 제거됨(#20), SSE 꼬리가 버려져 문장이 잘림(#22), Stop 뒤에도 토큰이 계속 생성(#22), 테스트가 아무것도 지키지 않음(#14·#17). 다섯 다 **에러가 나지 않는다** → "없음을 소리 내게 하는 장치"가 먼저다.

### 원자료가 서로 다른 말을 하는 지점(그대로 남긴다)

| 주제 | 한쪽 | 다른 쪽 | 판정 |
|---|---|---|---|
| 기억 구조(#8 vs #10) | 4계층 L0~L3 + RRF + 3중 상한(팀 스택) | 그래프 DB·계층 없이 최소로(개인) | **규모 문제** — 팀이면 #8, 개인이면 #10. 둘 다 L0 보존은 공통 |
| 코드 탐색(12·13) | 논문 10배·도구 호출 2.1배(보수적) | README 99.2%·88%↓(판본 다름) | **논문 수치를 기준** — 재현 조건이 명시된 쪽 |
| 테스트(#14 vs #17) | 생성 테스트를 동결 | 형식 증명 + 조항별 변이 | **층이 다르다** — 증명이 가능한 곳(Rust)은 #17, 아니면 #14 |
| 리뷰(#15 vs #24) | 재현율을 버리고 정밀도 | 공격 성공률 0.9%(과차단 1%) | **목적이 다르다** — 리뷰는 발견, 게이트는 차단. 보안은 #24+#15 조합 |
| 압축(#3 vs #11) | 검색 문맥을 토큰 단위로 제거(손실) | 대화를 슬롯으로 요약(의미 보존 지향) | **대상이 다르다** — 입력 문맥 vs 대화 이력 |

## 에이전트 적용 방안

### 4주 적용 순서 (비용 최소·되돌리기 쉬운 순)

| 주 | 무엇 | 근거 | 산출물 | 비용 |
|---|---|---|---|---|
| 1주 | **토큰 계측 + 요청 조립 규칙**: `log_cache.py`(히트율·도구 순서 해시), 시스템/도구/동적 값 배치 고정 | 1 | 로그 필드 3개, 조립 규칙 5줄 | 0원 |
| 2주 | **런타임 가드 3종**: `breaker`(타임아웃+SQLite 서킷)·`runlog`(저널·워치독)·`budgetctl`(일/월 한도) | 25·26·21 | 래퍼 CLI 3개, 단위 테스트 | 0원 |
| 3주 | **형식·값 2단 검증**: `contract.py`(stdlib 스키마 subset + `Decimal` 원문 대조) | 20 | 검증기 1개, 테스트 3개(누락 키·타입·금액 불일치) | 0원 |
| 4주 | **기억 베이스라인**: SQLite FTS5 + 노트 체인 + RRF + 3중 상한 | 10·8 | `memory.db`, recall CLI | 0원 |

**그다음(선택)** — #12·13 코드 그래프(파이썬은 stdlib 미니 버전부터), #14 동결 테스트 번들, #17 조항별 변이 러너, #22 SSE 소비 CLI, #18 Reader 2차 경로, #6 워밍(`--dry-run` 기본).

**지금 단계에서 하지 말 것** — ① 개인 프로젝트에 LiteLLM+Postgres를 먼저 띄우기 ② Langfuse 4저장소를 오라클 A1에 올리기 ③ 의미 캐시를 임계값 하나로 안전하다고 믿기 ④ Cloudflare/Akamai 우회를 수집 경로에 넣기 ⑤ `minLength` 같은 미강제 제약에 의존 ⑥ 부분 JSON을 그대로 DB에 저장 ⑦ 무활동에도 도는 캐시 워밍 루프 ⑧ worktree를 보안 격리로 착각

### 프로젝트에 붙이는 지점

- **control-room** — #1(조립·계측), #14(동결 테스트), #11(6슬롯 압축), #25·#26·#21(런타임 가드), #24(`tool-gate`), #10(`memory.db`), #12·13(`cycles`·`affected`를 acceptance에).
- **shorts-pipeline** — #3(참고자료 압축), #20(대본 JSON 3단 게이트), #16(병렬 P2만 worktree), #22(부분 결과 보존).
- **morning-radar** — #18(2차 수집 경로), #19(셀렉터 드리프트 감지), #20(브리핑 숫자 원문 대조), #25(수집 대상별 서킷).
- **tech-archive** — #7·#9(문서 청크에 경로·제목·한 줄 접두), #17(조항별 변이 fixture 1개), #18(인용 원문 `fetched_at`·`sha256`).
- **campo** — #12·13(TSX 탐색·`status --strict`), #15(팀 규칙을 규칙 매칭에), #14(테스트 동결 한 줄).

### 이 폴더의 상태

`00-threads-automation-inbox/`는 **검수 대기**다(2026-12-05 기준 **60문서** = 2026-12-03 16 + 2026-12-04 17 + 2026-12-05 27). `01-`~`06-`와 같은 형식(4섹션 + `relations` + 2줄 메타데이터)을 따르고 `build_graph.py` 검증도 통과하지만, 아직 카테고리로 옮기지 않았다. 옮길 때는 ① 상단 `relations`의 `target` 경로 ② 본문 상대 링크를 새 위치 기준으로 고치고 ③ `python3 scripts/build_graph.py`를 다시 실행한다.

**남은 미확인 목록** — ① `@choi.openai`의 "Codex 팀 관습" ② `@c1t1zen`의 40 tok/s·모델명 ③ `@roach_log`의 `OmO Native`·98~99% ④ prewarm 호출의 과금 방식 ⑤ 의미 캐시의 한국어 오탐률 ⑥ funes의 한국어 검색 품질 ⑦ TencentDB의 Node 최소 버전 ⑧ codebase-memory-mcp의 현재 언어 수(158/162/164 혼재) ⑨ CodeGraph 2026-05 수치의 원 측정 문서 ⑩ open-code-review AACR-Bench 독립 재현 ⑪ ExecCritic 언어 전이 수치(논문 원표) ⑫ dmux의 "A/B" 명칭 ⑬ Jina 무료 토큰 충전량 ⑭ LiteLLM 호스팅 요금 ⑮ Claude Code `CLAUDE_CODE_RETRY_WATCHDOG` 기본값 ⑯ `pybreaker` 유지보수 상태 ⑰ Langfuse 클라우드 요금 ⑱ ExecCritic·SpecCompact·Bridge의 한국어 코퍼스 효과.

## 참고 링크

**원자료 (저장소 밖 작업 폴더)**

- `downloads/threads_20261205_1.md` — 로컬 LLM·캐시·압축 6건
- `downloads/threads_20261205_2.md` — 에이전트 메모리·검색 6건
- `downloads/threads_20261205_3.md` — 개발자 생산성·AST·리뷰·워크트리 5건
- `downloads/threads_20261205_4.md` — 스크래핑·검증·스트리밍·가드 5건
- `downloads/threads_20261205_5.md` — 관측성·인젝션 방어·서킷·예산·무인 복구 5건

**원문 (Threads)**

- https://www.threads.com/@choi.openai/post/DT3oMqmDJAT · https://www.threads.com/@alwayspriyesh/post/Df1rXrWDTXZ · https://www.threads.com/@therobertta/post/Dade-XiGola · https://www.threads.com/@c1t1zen/post/DdWsdFflBzi · https://www.threads.com/@ingoampt_apps/post/DgHKnaUFdqD · https://www.threads.com/@roach_log/post/DbaBsIvoIUS
- https://www.threads.com/@soundslikeclickclack/post/Dc3W9FJFEGU · https://www.threads.com/@sergeinboca/post/Dbsq15MEez- · https://www.threads.com/@coders.stop/post/Dbf5im8k-Sw · https://www.threads.com/@arunsasi99/post/Df7eiYQmvey · https://www.threads.com/@arunsasi99/post/DfXY9OiFBqc · https://www.threads.com/@pixelshipper/post/DbGZXOpjOfk
- https://www.threads.com/@devkhpark/post/DYahAUKjvDb · https://www.threads.com/@conanssam/post/DdFoSM3k4vi · https://www.threads.com/@paeyoung.park/post/DfrgNqNIswg · https://www.threads.com/@unclejobs.ai/post/DVQCUwZCfDx · https://www.threads.com/@kimform2024/post/DeyFRqVE5bE
- https://www.threads.com/@unclejobs.ai/post/DWNi3dMCYU9 · https://www.threads.com/@ai.winey_ny/post/DVnI40iEjkz · https://www.threads.com/@jason.jaewon.hur/post/De1dIIuieRx · https://www.threads.com/@cs2pm_ghost/post/Df9_QkroGsk · https://www.threads.com/@yozum.vibe/post/DYI0HFPEhu7
- https://www.threads.com/@sergebevzenko/post/DTn5ptMjNyg · https://www.threads.com/@jaepil.youn/post/DgGvEdTn7vB · https://www.threads.com/@tech_pm_kimpm/post/DbRd_y_E4RQ · https://www.threads.com/@tripleh.ai/post/DevNTfVH_mt

**1차 문서(공통)**

- OpenAI Prompt caching / Anthropic Prompt caching — https://platform.openai.com/docs/guides/prompt-caching · https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- LLMLingua — https://github.com/microsoft/LLMLingua · llama.cpp(llama-bench·quantize·PR #15550) — https://github.com/ggml-org/llama.cpp
- funes — https://github.com/huggingface/funes · TencentDB Agent Memory — https://github.com/TencentCloud/TencentDB-Agent-Memory · Contextual Retrieval — https://www.anthropic.com/news/contextual-retrieval
- arXiv:2611.22179(Bridge) · arXiv:2611.06876(SpecCompact) · arXiv:2603.27277(Codebase-Memory) · arXiv:2609.09133(ExecCritic)
- CodeGraph — https://github.com/colbymchenry/codegraph · open-code-review — https://github.com/alibaba/open-code-review · dmux — https://github.com/standardagents/dmux · PDD Kit — https://githubnext.com/projects/pdd-kit/
- Jina Reader — https://jina.ai/reader/ · Scrapling — https://github.com/D4Vinci/Scrapling · Gemini 구조화 출력 — https://ai.google.dev/gemini-api/docs/structured-output · OpenAI Structured Outputs — https://developers.openai.com/api/docs/guides/structured-outputs
- LiteLLM budgets — https://docs.litellm.ai/docs/proxy/budgets · Langfuse self-hosting — https://langfuse.com/self-hosting · AWS Builders' Library — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ · resilience4j — https://resilience4j.readme.io/docs/circuitbreaker
- Claude Code CHANGELOG — https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md

**이 아카이브의 연결 문서**

- 전 회차 인덱스 — [threads-automation-overview (2026-12-04)](2026-12-04-threads-automation-overview.md) · [threads-automation-overview (2026-12-03)](2026-12-03-threads-automation-overview.md)
- 앞선 리서치 인덱스 — [threads-research-overview](../00-threads-inbox/2026-12-02-threads-research-overview.md)
- 적용 순서 — [agent-architecture-roadmap](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 12-04의 '어디서 멈추게 했나'(검증·CI·관측)를 전제로, 이번 회차는 토큰·기억·수집·무인 복구 층을 더한다
- 🤝 함께 쓰기 (0.7): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 개발 루프 갈래의 정본 — 테스트를 쓰는 자와 고치는 자의 분리
- 🤝 함께 쓰기 (0.7): [RAG in a Trenchcoat(Bridge) — "복잡한 메모리 장치가 값을 못 한다"는 반증 실험](2026-12-05-minimal-memory-bridge.md) — 기억 갈래의 정본 — 최소 메모리가 표준 벤치마크에서 동등하다는 반증
- 🤝 함께 쓰기 (0.7): [프롬프트 캐시 운영 — 접두사 계약(조립)과 TTL 워밍(유지)의 경제학](2026-12-05-prompt-cache-operations.md) — 토큰 갈래의 정본 — 접두사 계약(조립)과 TTL 워밍(유지), `cached_tokens` 계측
- 🤝 함께 쓰기 (0.7): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 무인 운영 갈래의 정본 — 3중 계측(돌았나) + 저널·워치독(끝났나·어디까지) — 12-03 '조용히 비는 큐'와 통합
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 26건을 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
- 🤝 함께 쓰기 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 수집 갈래의 정본 — 형식 통과와 값 대조의 분리

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 12-05 인덱스의 토큰·기억·무인 운영 갈래가 12-14에 각각 "수명주기·손실신고·사건 깨우기"로 성숙한 경로
- 🤝 이 문서와 함께 쓰기 (0.5): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](2026-12-10-unhobbling-agent-harnesses.md) — 12-05 인덱스의 토큰·비용 갈래에 붙는 1차 공식 자료(2026-12-08)

<!-- GRAPH_LINKS_END -->
