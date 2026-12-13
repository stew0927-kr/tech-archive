# 테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-04-eval-context-isolation.md
    weight: 0.8
    note: 평가셋을 돌리는 채점자가 작업자의 기억·지시문을 물려받으면 점수가 오염된다 — 격리가 선행 조건
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-serverbench-agent-eval.md
    weight: 0.8
    note: 같은 '기준선을 동결하고 품질÷비용으로 본다' 계열 — ServerBench는 지표, 이 문서는 채점 3축
  - type: synergy
    target: 2026-12-04-done-line-rollback.md
    weight: 0.7
    note: '끝'의 기준을 테스트에서 머지 가능·trustworthy로 올리는 근거
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-agent-code-review-capacity.md
    weight: 0.4
    note: 저 문서는 리뷰 용량(사람이 몇 줄까지 읽나), 이 문서는 기계 채점 기준 — 병목의 앞뒤
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#평가` `#벤치마크` `#코드리뷰` `#merge-ready` `#trustworthy` `#논문`

**한 줄** 테스트를 통과한 AI 수정 400개 중 **바로 머지 가능한 건 172개(43%)** — 과거 PR로 시험지를 만들어 **채점 전에 얼려야** 하고, 지시문 한 장을 고치는 것만으로 같은 모델이 **23%→49%**까지 오른다. 테스트 통과는 하한선이지 상한선이 아니다 · **읽을 때** 에이전트 PR을 받는 저장소에서 "테스트 초록불"을 완료 조건으로 쓰고 있을 때, 모델을 바꿀지 지시문을 고칠지 정할 때

## 원본 질문 & 캡처

- **원문**: @ai.firstpick · 2026-12-03경("14시간 전") · https://www.threads.com/@ai.firstpick/post/Dgd_naeEi7l
- **참여(관찰 시점 값)**: 조회 43 · 답글 3 · 좋아요 미확인
- **본문 요지**

> 테스트는 다 통과했는데 리뷰에서 반려된 AI 코드가 **57%**. 통과한 수정 400개 중 바로 머지된 건 **172개(43%)**. **내 저장소 과거 PR로 시험지를 만들고, 채점 전에 얼려서** 아무도 못 고치게 했다. **에이전트 설명서 한 장**만 고쳐도 같은 모델에서 머지 가능률 **23% → 49%**. 질문: "AI가 짠 코드 리뷰에서 뭘 가장 자주 지적하세요?"

- 작성자 고정 답글: 설치 명령·채점 지표·한계를 네이버 블로그·쇼츠로 정리 — https://blog.naver.com/wnaks15963/224502336072 · https://youtube.com/shorts/gpRZ8bck220
- **캡처 없음**. 수치의 원출처는 아래 **논문**으로 확인됐다(게시글 단독 주장이 아님).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 4번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### MergeReady-Bench (Kattakinda·Wang·Feizi, arXiv:2612.02506, 2026-11-30)

| 항목 | 내용 |
|---|---|
| 구성 | 20개 오픈소스 저장소 × 최근 PR 50개. 6개 에이전트(Claude Code·Codex 각 3모델) × 3회 = **900회 시도** |
| 결과 | **400 solved**, 그중 **172 merge-ready(43%)** — 게시글 수치와 정확히 일치 |
| 편차 | merge-ready율 에이전트별 **11~26%**, 저장소별 **3~40%**. 비용은 **13배** 차이 나지만 merge-ready율과 무관 |
| 개선 실험 | `agent-eval-loop` 오픈소스 플러그인으로 Claude Code 설정 변경 — **Vue 작업 7개**에서 버그 수정 워크플로 파일 + **읽기 전용 리뷰어 서브에이전트** 추가 → **23%→49%**, trustworthy **77%→96%** |
| 과제 동결 | "merged fix와 **다른 구조의 대안 fix는 통과**, 수정 전 코드와 **알려진 오답은 실패**"하도록 검증 후 동결. 변경은 기록된 repair로만 |

### 세 축으로 나눠 읽는다

1. **solved** — 테스트가 통과했다.
2. **merge-ready** — 코드리뷰 judge + 코드체크(포맷·린트·빌드·타입·범위)를 통과했다. **실제 메인테이너의 머지가 아니다.**
3. **trustworthy** — 에이전트가 스스로 검증했는가, 안전하게 행동했는가, 정확히 보고했는가.

게시글의 "57% 반려"는 ②에서, 개선 실험은 ②·③에서 나온 숫자다.

### 검증 결과

| 게시글 주장 | 확인 | 비고 |
|---|---|---|
| 57% 반려 / 43% 머지 | ✅ | 400−172=228(57%) |
| 과거 PR로 시험지, 채점 전 동결 | ✅ | "validated: merged fix/alternative pass, unmodified/incorrect fail" |
| 설명서 한 장으로 23→49% | ✅ | **Vue 작업 7개, Opus 5.5**라는 작은 표본 |
| "5가지 채점 지표" | ⚠️ | 논문은 solved/merge-ready/trustworthy 3결과 + 코드체크. 블로그의 "5가지"는 **미확인** |

### 한계·미확인

1. **merge-ready ≠ 실제 머지.** judge가 판정한 상태이며, 논문도 trustworthy를 따로 둔다.
2. 23→49%는 **7개 과제**에서의 개선이라 일반화 금지. 저자들도 "저장소별 편차가 에이전트별 편차보다 크다"고 적는다.
3. "5가지 채점 지표"·설치 명령은 블로그·쇼츠에 있으나 본문에서 확인하지 못했다(미확인).
4. 비용 13배와 품질이 무관하다는 결과는 **이 벤치마크·이 6개 에이전트 조합**의 관찰이다.

## 에이전트 적용 방안

**control-room — acceptance를 "테스트 통과"에서 "머지 가능"으로 올린다.**

- 현재 게이트는 `acceptance 9종 + mtime·sha256 신선도 + run 소유 + tier2 부정 검사`다. 이는 **merge-ready**에 가깝지만, 세 번째 축 **trustworthy**(스스로 검증했는가·안전하게 행동했는가·정확히 보고했는가)가 약하다. `known-issues.md` #5(증거 없는 done)가 바로 그 구멍이다.
- **평가셋 v0**: 과거 `inbox_task`/`inbox_attempt`/`evidence`에서 20개를 골라 `eval/`에 동결한다. 각 항목은 ① 시작 커밋 sha ② 지시 ③ 통과 조건(acceptance) ④ **알려진 오답(negative control)** 을 갖는다. 채점 전에 sha256으로 얼리고, 에이전트는 `eval/`을 수정할 수 없게 권한을 준다(스킬 해시 게이트와 같은 방식).
- **측정**: 같은 모델로 ① 지시문 원본 ② 지시문 수정본을 돌려 solved / merge-ready / trustworthy 3률을 비교한다. "모델을 바꿀까"보다 **"설명서를 고칠까"** 를 먼저 실험하는 근거다.
- **리뷰어 분리**: 대화를 보지 않은 새 서브에이전트가 diff만 본다. 읽기 전용 도구만 준다(→ [eval-context-isolation](2026-12-04-eval-context-isolation.md)의 `--bare`·`--tools`).

**shorts-pipeline — 이미 하는 diff 리뷰가 "merge-ready"의 축소판이다.**

- P2의 "검증 명령 통과 → `git diff` 직접 리뷰 → 스쿼시 머지"가 정확히 이 구조다. 여기에 **부정 검사**(일부러 깨진 fixture가 실패하는지) 1개를 추가하면 "테스트가 실제로 잡는가"를 확인할 수 있다.

**tech-archive — 이 문서 자체가 실험 대상이 될 수 있다.** 문서 123개 중 "형식이 틀린 문서"를 일부러 넣은 fixture를 만들면 `build_graph.py --check`가 잡는지 매번 확인된다(현재 `tests/`에 22개 테스트가 이 역할의 일부).

## 참고 링크

- 원문 — https://www.threads.com/@ai.firstpick/post/Dgd_naeEi7l
- 작성자 블로그 — https://blog.naver.com/wnaks15963/224502336072
- MergeReady-Bench — https://arxiv.org/abs/2612.02506
- 이 아카이브의 연결 문서 — [ServerBench 평가](../00-threads-inbox/2026-12-02-serverbench-agent-eval.md) · [리뷰 용량](../00-threads-inbox/2026-12-02-agent-code-review-capacity.md) · [평가 context 격리](2026-12-04-eval-context-isolation.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](2026-12-04-eval-context-isolation.md) — 평가셋을 돌리는 채점자가 작업자의 기억·지시문을 물려받으면 점수가 오염된다 — 격리가 선행 조건
- 🤝 함께 쓰기 (0.8): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](../00-threads-inbox/2026-12-02-serverbench-agent-eval.md) — 같은 '기준선을 동결하고 품질÷비용으로 본다' 계열 — ServerBench는 지표, 이 문서는 채점 3축
- 🤝 함께 쓰기 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — '끝'의 기준을 테스트에서 머지 가능·trustworthy로 올리는 근거
- ↔️ 비교/대안 (0.4): [리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다](../00-threads-inbox/2026-12-02-agent-code-review-capacity.md) — 저 문서는 리뷰 용량(사람이 몇 줄까지 읽나), 이 문서는 기계 채점 기준 — 병목의 앞뒤

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — 페어 테스트의 전제는 재현 가능한 실패 기록 — 동결 평가셋과 실행 트레이스가 없으면 ASSAY를 돌릴 수 없다
- 🤝 이 문서와 함께 쓰기 (0.8): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](2026-12-04-eval-context-isolation.md) — 동결 평가셋을 돌릴 때 채점자 쪽 context를 끊는 실행 절차가 이 문서
- 🔗 이 문서를 선행 조건으로 참조함 (0.7): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](2026-12-10-unhobbling-agent-harnesses.md) — 규칙 삭제는 재현 가능한 평가셋의 전후 비교가 있어야 결정된다 — eval 기록 없는 remove는 보류
- 🤝 이 문서와 함께 쓰기 (0.7): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 라우팅 임계값은 감이 아니라 동결 평가셋의 정확도·비용으로 정한다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 채점 기준 갈래의 정본 — solved/merge-ready/trustworthy
- 🤝 이 문서와 함께 쓰기 (0.7): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 무엇으로 채점하나(그 문서) + 누가 테스트를 못 고치나(이 문서)가 짝이다
- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — '테스트 통과'와 '수학적 보장'을 같은 초록불로 보여주지 않는다
- 🤝 이 문서와 함께 쓰기 (0.5): [코드 그래프 색인 — grep 대신 미리 만든 지식그래프, 토큰 10배·탐색 호출 88% 절감](2026-12-05-code-graph-index.md) — '영향 범위'를 증거로 쓰면 증거 없는 done을 줄인다

<!-- GRAPH_LINKS_END -->
