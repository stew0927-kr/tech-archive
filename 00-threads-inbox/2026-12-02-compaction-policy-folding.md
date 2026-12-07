# 컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"

<!-- relations
relations:
  - type: synergy
    target: 2026-12-02-agent-memory-ssot.md
    weight: 0.8
    note: 압축에서 무엇을 보존할지 — SSOT의 '숫자·출처 보존' 규칙이 여기서 실행된다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.6
    note: 보내기 전 압축(headroom)과 실행 중 압축(compaction)은 다른 층
  - type: guards
    target: 2026-12-02-agent-runtime-harness-sandbox.md
    weight: 0.6
    note: 무인 실행의 '조용한 실패'를 막는 상한(압축 루프·예산)과 함께 본다
  - type: synergy
    target: 2026-12-02-harness-anatomy-recommendations.md
    weight: 0.7
    note: 기억·컨텍스트 하위시스템의 구체 정책 — 미들웨어 파이프라인 승격 사례
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#ClaudeCode` `#컴팩션` `#폴딩` `#컨텍스트` `#CHANGELOG` `#arXiv` `#헤드리스`

**한 줄** Claude Code가 1M 모델의 기본 압축 창을 **약 400K**(내부 버퍼 13,000토큰)로 낮추면서 `claude -p` 함대가 "압축→새 컨텍스트→압축" 루프에 빠졌고, 같은 주 arXiv 실측은 **폴딩(+8.6%)이 컴팩션(+0.3%)보다 낫다**고 말한다 → **헤드리스에는 창을 명시하고 실효 창을 로그로 남기며, 연속 압축 2회 초과면 중단**, 요약은 "덮어쓰기"가 아니라 **"한 줄 진단 다이제스트 + 원문 주소"** 로 · **읽을 때** 장기 실행·스케줄·서브에이전트에서 "답이 얇아졌다"는 느낌이 들 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 하네스 담론 6건의 2번. CHANGELOG·GitHub 이슈·arXiv로 교차 검증했다. 화면 캡처 없음.

**@sobri909** (2026-12-02 · 조회 650 · 좋아요 4 · 답글 7) — https://www.threads.com/@sobri909/post/DgbeQDDEUCj

> "The latest CC update (2.1.334) introduced auto compaction for claude -p runs at 370k. **That's been a disaster for my fleet, causing a fire to put out.** Some agents have got stuck in **continuous loops of auto compact, bootstrap fresh context, auto compact**, until I noticed what'd happened. … **A >60% reduction in usable context by default is a dramatic step down.**"

- 답글 `@rbrcurtis`: "When you use your own harness, this shit doesn't happen." → `@sobri909`: "**I'd rather not reinvent every wheel.**"
- Anthropic 쪽으로 보이는 `@lvchaoshuai`: "You can still keep the full 1M window by running `/autocompact 1m` or in /config … **maybe in `claude -p` it wasn't so obvious**. Agreed that feels like a breaking change to this flow."
- `@sobri909`: "We've already fixed the setting. **The problem was the rollout being a breaking change.**" / "My issue is with `claude -p` sessions. **Unless Claude is being shown those popups, they're of no use.**"
- `@farizagati`: "In my usage, the **quality (and cost) significantly rising after 500k context**. … about **350k–400k for opus**, and it went well."

**@adocomplete** — "New in Claude Code: idle compaction" (2026-10-16 · 좋아요 151 · 답글 52) — https://www.threads.com/@adocomplete/post/Dej4PRjAG85

> "The prompt cache lives 1h. Leave a 200K+ token session idle ~54 min and it gets auto-compacted, so you come back to a warm summary, not a cold re-cache. Set the Threshold: `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` / Turn Off: `\"idleCompaction\": false`"

**@martydevstory** (한국어, 2026-02-17, 토비 리의 Opus 1M 전략 요약): "200K: 70% 도달 전에 전체 요약(compact)이 필수 / 1M: 75% 선에서 관리, 전체 요약 → 부분 요약(granularity 조절), 오래된 tool call만 정리 … / 200K 초과 구간은 요금이 2배(input) / 1.5배(output)" — https://www.threads.com/@martydevstory/post/DU4uNDekmmI

## 기술 핵심 요약

### 1) 실제로 무엇이 바뀌었나 — CHANGELOG 원문

- **2.1.333**: "Changed auto-compact's per-model auto setting to **near 400K on most current 1M models, `-p` and SDK runs too** (rolling out; on now with third-party providers or telemetry off); see `/autocompact`"
- **2.1.334**: "Added an **Auto-compact window** row to `/config` to see and change the size that `/autocompact` sets" / "Fixed **needless auto-compaction**, or a false 'Prompt is too long' error, after a response hit the output token limit before it wrote any text" / "Fixed `/compact` and auto-compact sometimes keeping the model's draft notes in front of the conversation summary".
- **GitHub #54056**(2026-04, 2.1.119 시점): 1M 모델인데 **약 367K에서 하드 임계**로 압축이 걸린 사례 4건을 JSONL 토큰 타임라인으로 제시. Anthropic 답변: "we are experimenting with **defaulting to a 400k context window instead of 1m** to optimize rate limits vs performance, but u can always config it with `/autocompact`". → **400K 기본값은 성능·레이트리밋 실험이고, 임계는 대략 367~370K에서 걸린다.**
- **idle compaction**(v2.1.290+): "a 200K+ token conversation left idle for about 54 minutes is compacted **before its one-hour prompt cache expires**" + `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS`(기본 200K) + `"idleCompaction": false`. → 캐시 만료 직전에 요약을 만들어 "따뜻한 요약"으로 돌아오게 하는 **비용 최적화 기능**이다.

### 2) Claude Code 압축의 내부 상수 — 논문 §9.5

- 트리거: "Claude Code's compaction triggers when the running token estimate enters a buffer below the model's effective context window (**`AUTOCOMPACT_BUFFER_TOKENS = 13,000`**)".
- 절차: 이미지 제거(`[image]` 마커) → API 라운드 단위 그룹핑 → LLM 요약 → `SystemCompactBoundaryMessage`로 압축 전 이력과 요약 분리.
- **압축 후 복원**: "restores up to **5 files** (`POST_COMPACT_TOKEN_BUDGET = 50,000`)" + 스킬은 **스킬당 25,000토큰**으로 절단.
- 2.1.333 CHANGELOG: "uploaded files, downloads and saved tool results are no longer re-attached afterwards; Claude can read them again when it needs them" — **재첨부 대신 재열람**으로 방향이 바뀌었다.

### 3) 다른 하네스는 어떻게 하나 — 같은 논문의 비교

| 시스템 | 트리거 | 보존/요약 방식 | 우리에게 주는 힌트 |
|---|---|---|---|
| **Gemini CLI** | 히스토리가 한도의 **50%** 초과 | 최근 **30%를 원문 보존**, 상태 스냅샷 + `PreCompress` 훅 | "절반 차면 미리, 최근 30%는 그대로" |
| **Mistral Vibe** | 매 턴 전 `context_tokens >= auto_compact_threshold` | 요약본에 **이전 사용자 메시지를 재주입**(원래 목표 보존), `ContextTooLong` 시 **반응적으로 재실행** | 목표 문장은 압축 뒤에도 살려라 |
| **Pi** | `contextWindow − 16,384` (최근 20K 유지) | **이전 요약을 다시 입력해 병합**(from-scratch 재요약 금지) | 요약은 "덮어쓰기"가 아니라 "합치기" |
| **OpenCode** | `limit.input − 출력 여유`, chars/4 추정 | `<previous-summary>` 병합 + **정해진 5개 섹션**(Objective/Important Details/Work State/Next Move/Relevant Files), 최근 사용자 2턴 원문 유지 | 요약 스키마를 고정하면 손실이 줄어든다 |
| **Hermes** | 컨텍스트의 **50% − max_tokens**, **64K 하한** | 첫 3개 메시지 + 토큰 예산 tail 보존, 보조 모델 요약 **min(5%, 12K)**, **압축 = 세션 종료**(`end_reason='compression'`) 후 `parent_session_id`로 자식 세션 회전 | **이력 파괴 없이** 압축하는 가장 안전한 형태 |
| **Codex** | `model_auto_compact_token_limit` | `/responses/compact` 엔드포인트, 스레드별 토큰 예산·잔량 알림·소진 시 턴 중단 | 예산 소진을 "조용한 실패"로 두지 않는다 |

### 4) "압축보다 폴딩" — arXiv 2611.28244

**K. K.-W. Tam et al., "Demystifying the Autoresearch Harness: How Context and Skills Shape Self-Evolving Agents", arXiv:2611.28244 (2026-11-20)** — https://arxiv.org/abs/2611.28244

- 문제: 시도 이력(attempt history)이 쌓이는 자기개선 에이전트에서 **무엇을 남길 것인가**.
- 세 전략: ① 기준선=최근성 절단 ② **폴딩**=모든 과거 시도를 **한 줄 진단 다이제스트**로 접고, 선택된 시도만 원문 전개(모든 시도가 계속 주소 지정 가능) ③ **컴팩션**=실행 요약 + 최근 tail(과거 시도 개별 접근 불가).
- 결과(6개 모델×벤치 설정): **폴딩 평균 +8.6%**(MLE-Bench +1.6~7.9%, KernelBench +8.3~19.2%), **컴팩션 +0.3%**(사실상 기준선과 동일, 모델에 따라 마이너스). 후반부(10% 이후) 신기록률: 폴딩 12.0% vs 기준선 10.2% vs 컴팩션 9.7%.
- 비용: 폴딩도 **12.1K 토큰**으로 컴팩션과 같다(기준선 18.4K). 그런데 **참조 가능한 과거 시도는 42.0개 vs 6.2개**.
- 스킬 라이브러리: 관리하지 않는 것보다 **삭제(+4.1%) > 승격(+3.0%) > 병합(+2.2%)**. 삭제 기준은 "**5회 연속 미선택**". MLE-Bench(gpt-oss-120b)에서 런 종료 시 스킬 31개(미관리 312개).
- 한계 ⚠️: 논문 본문에서 **시드·분산·신뢰구간 보고를 찾지 못했다**. 2차 요약도 "no variance, 서로 다른 과제 집합으로 비교"를 지적한다. **시스템 연구 증거로 읽고, 우리 과제에서 재측정**해야 한다.

## 에이전트 적용 방안

### A. 지금 당장(사고 예방) — 15분

1. **헤드리스 실행에 창을 명시**한다. `claude -p`를 쓰는 모든 경로(스케줄·서브에이전트·핸드오프)에 `/autocompact 1m`(또는 의도한 값)을 **세션 시작 시 고정**하거나 `CLAUDE_CODE_AUTO_COMPACT_WINDOW`를 설정 파일에 둔다. #54056의 교훈: **팝업은 사람에게만 뜬다.**
2. **실효 창을 로그로 남긴다.** 실행 로그에 `model`, `autoCompactWindow`, `compact 횟수`, 압축 전후 토큰을 1줄씩. "왜 답이 얇아졌지"를 **추측 없이** 답하려면 이 4개면 된다.
3. **압축 루프 상한**을 둔다: 한 실행에서 **연속 압축 2회 초과 → 중단·보고**(실패 시그니처 중단과 같은 장치).

### B. 2주 안(품질) — "폴딩"을 우리 작업 로그에 이식

우리 작업은 이미 `plan.md`·`log.md`·`handoffs/`로 **시도 단위 기록**이 남는다. 이걸 폴딩 형식으로 고정한다.

```markdown
## 시도 다이제스트 (압축 대상 아님, 항상 컨텍스트에)
- #12 [2026-12-02 14:03] 목표: 렌더러 교체 · 변경: ffmpeg → remotion · 결과: 실패(폰트 누락)
  증거: log.md#L88 · 원문: handoffs/shots-renderer/transcripts/... (열람 가능)
- #13 ... 성공(테스트 3/3)
```

- **규칙**: ① 시도마다 `id·시각·목표·변경·결과·실패원인 1줄·원문 경로` ② 컨텍스트에는 다이제스트만 ③ 모델이 필요하면 `원문 경로`를 열어 전개 ④ **요약은 "합치기"**(이전 요약을 입력으로).
- **요약 스키마 고정**(OpenCode 방식): `Objective / Important Details / Work State / Next Move / Relevant Files`. 우리 `plan.md` 4항목과 거의 같으니 **그 형식을 그대로 압축 프롬프트에 넣는다.**

### C. 하지 말 것

- **요약에서 수치·출처를 빼지 말 것.** compaction은 조용히 숫자를 잃는다. 스키마에 "수치·출처" 칸을 둔다.
- **1M까지 습관적으로 채우지 말 것.** `@farizagati`의 체감(500K 이후 품질·비용 상승)과 200K 초과 구간 2배 요금은 **게시글 주장**이지만, 400K 기본값이라는 Anthropic의 선택과 방향이 같다.
- **압축을 "무료 최적화"로 보지 말 것.** 2611.28244 기준 컴팩션의 성능 이득은 **0.3%**(= 없음)이고, 비용 절감은 확실하다. **비용 기능과 품질 기능을 분리해서 켜라.**

**주의점**

- `@sobri909`의 "370k"와 CHANGELOG의 "near 400K"의 정확한 관계는 **공식 문서에 임계 산식이 명시되지 않았다**. GitHub #54056의 367~370K 실측이 가장 가까운 근거다.
- idle compaction은 **캐시 유지**를 위한 기능이지 품질 기능이 아니다. 54분 유휴 후 돌아오면 "따뜻한 요약"이지만, 원문 정밀도는 떨어진다.
- Threads의 좋아요·조회수는 2026-12-02 확인 값이다.

## 참고 링크

**Threads**
- @sobri909 (2026-12-02) — https://www.threads.com/@sobri909/post/DgbeQDDEUCj
- @adocomplete idle compaction (2026-10-16) — https://www.threads.com/@adocomplete/post/Dej4PRjAG85
- @martydevstory (2026-02-17, 한국어) — https://www.threads.com/@martydevstory/post/DU4uNDekmmI

**1차**
- Claude Code CHANGELOG(2.1.333·2.1.334) — https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md
- anthropics/claude-code Issue #54056 (400K 기본값 실험·367K 임계) — https://github.com/anthropics/claude-code/issues/54056
- arXiv:2609.00006 §9.5 Threshold Compaction — https://arxiv.org/abs/2609.00006
- arXiv:2611.28244 (Folding vs Compaction) — https://arxiv.org/abs/2611.28244

**이 아카이브의 연결 문서**
- 기억 계층: [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md)
- 입력 압축: [`headroom-token-compression`](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md)
- 실행 계층: [`agent-runtime-harness-sandbox`](2026-12-02-agent-runtime-harness-sandbox.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](2026-12-02-agent-memory-ssot.md) — 압축에서 무엇을 보존할지 — SSOT의 '숫자·출처 보존' 규칙이 여기서 실행된다
- 🤝 함께 쓰기 (0.7): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](2026-12-02-harness-anatomy-recommendations.md) — 기억·컨텍스트 하위시스템의 구체 정책 — 미들웨어 파이프라인 승격 사례
- 🛡️ 안전장치 (0.6): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](2026-12-02-agent-runtime-harness-sandbox.md) — 무인 실행의 '조용한 실패'를 막는 상한(압축 루프·예산)과 함께 본다
- 🤝 함께 쓰기 (0.6): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 보내기 전 압축(headroom)과 실행 중 압축(compaction)은 다른 층

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [SpecCompact — 요약 슬롯을 병렬로 초안하고 타깃 모델이 줄 단위로 검증하는 세션 압축](../00-threads-automation-inbox/2026-12-05-spec-compaction-slots.md) — 언제 압축할지(정책)는 그 문서, 무엇을 남길지(슬롯)는 이 문서
- ↔️ 비교/대안으로 참조함 (0.4): [의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75](../00-threads-automation-inbox/2026-12-05-semantic-cache-guards.md) — 둘 다 토큰을 아끼지만 이 문서는 '틀린 답을 재사용하는 실패 모드'를 다룬다

<!-- GRAPH_LINKS_END -->
