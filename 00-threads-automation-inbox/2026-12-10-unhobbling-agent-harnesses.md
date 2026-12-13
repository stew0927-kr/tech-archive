# 하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-harness-anatomy-recommendations.md
    weight: 0.8
    note: 7개 하위시스템 지도는 "무엇을 갖출까" — 이 문서는 같은 지도에서 "무엇을 덜어낼까"를 측정으로 정한다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-verification-layer.md
    weight: 0.8
    note: "검증자를 쌓으면 비용만 곱한다"의 공식 실측 — 중간 품질 검토를 빼고 완료 기준에 대한 최종 검사만 남긴다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-instruction-layer.md
    weight: 0.7
    note: 지시 계층 문서는 규칙을 어디에 둘지를, 이 문서는 그 규칙을 언제 지울지를 다룬다
  - type: alternative
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.7
    note: 같은 하네스가 소형 모델에서는 성능을 올리고 프런티어에서는 비용이 된다 — 구조의 적정점은 모델 세대마다 이동한다
  - type: depends_on
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.7
    note: 규칙 삭제는 재현 가능한 평가셋의 전후 비교가 있어야 결정된다 — eval 기록 없는 remove는 보류
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.7
    note: 무인 하네스에 "문제 보고 도구"를 두면 조용한 실패가 신고로 올라오고, 감사는 그 보고를 증거로 쓴다
  - type: synergy
    target: 2026-12-05-threads-automation-overview.md
    weight: 0.5
    note: 12-05 인덱스의 토큰·비용 갈래에 붙는 1차 공식 자료(2026-12-08)
-->

**날짜** 2026-12-10 · **태그** `#Threads` `#Anthropic` `#하네스` `#Unhobbling` `#안티패턴` `#harness-audit` `#prompt-audit` `#부스터` `#토큰예산` `#서브에이전트` `#비용` `#eval`

**한 줄** 모델이 스스로 검증하고 스스로 계획하게 되면서, 어제의 패치(검증 리추얼·도구 호출마다 리뷰어·고정 절차·강제 위임·작은 토큰 예산·IMPORTANT/MUST)가 오늘의 비용이 된다 — Anthropic 실측은 검증 리추얼 **+23%**, 호출당 리뷰어 **+89%**, 위임 강제 **+55%**, 부스터 **+11%**, 6,000토큰 예산에서 마지막 5티켓 해결률 **41%(37/90) vs 40,000토큰 100%(90/90)**, 시스템 프롬프트 **80%+ 제거에도 측정 가능한 손실 없음**이며, 감사 명령(`/doctor prompt-audit`·`/claude-api harness-audit`)으로 **티켓당 ~23% 절감** — 단 **44티켓 토이 벤치마크이고 패턴을 스스로 심은 illustrative 값**이므로 자체 eval 없이 우리 하네스에 옮기면 안 된다 · **읽을 때** 규칙·훅·서브에이전트 정의가 쌓인 하네스를 감사할 때, 프롬프트가 길어지는데 성능이 안 늘 때, 모델을 올린 직후 옛 규칙이 남았는지 볼 때

## 원본 질문 & 캡처

2026-12-10 01:10 KST Threads 서치(읽기 전용·비로그인, 좋아요·댓글·리포스트·팔로우·글쓰기 0건)에서 나온 3개 게시글과, 게시글이 가리킨 **1차 공식 문서를 직접 열어** 대조했다. 화면 캡처 없음.

### ① @geumverse_ai (2026-12-09, 조회 시점 3시간 전)

- https://www.threads.com/@geumverse_ai/post/DgulglsE2Bd (링크가 `claude.dev/blog/unhobbling-agent-harnesses/`를 가리킨다)

> "Anthropic이 Agent Harness 설계에서 피해야 할 안티패턴을 공개했다. **Unhobbling Agent Harnesses**. 흥미로운 건 새로운 기능을 추가하라는 내용이 아니라는 점이다. 모델 성능이 높아질수록 기존 Harness의 규칙과 제약이 오히려 방해가 될 수 있다는 것이다."

- 게시글이 정리한 수치: 검증 지시 없음 **1.59¢** → 검증 지시 추가 **1.95¢**(+23%), Reviewer 없음 **1.81¢** → 매 Tool 호출 리뷰 **3.42¢**(+89%), 마지막 5티켓 해결률 6,000토큰 **41%** vs 40,000토큰 **100%**, Claude Code 시스템 프롬프트 **80% 이상 제거**에도 코딩 평가 성능 저하 없음, 위임 강제 **약 55%** 증가.
- 게시글의 해석 한 줄: "**검증을 없애라는 뜻이 아니라 중복된 검증 절차를 제거하라는 것이다.**"

### ② @qjc.ai (2026-12-05, 한국어)

- https://www.threads.com/@qjc.ai/video/DgkSfKniGVr (permalink `/post/DgkSfKniGVr`)

> "Claude Code에 새로운 하네스 감사 명령 추가됨. 실행: `/claude-api harness-audit`. 에이전트 하네스를 감사하여 다음을 수행함: 이전 모델용으로 설계된 코드 식별 / 루프 제한, 서브에이전트, 컨텍스트 관리 검토 / 불필요한 우회 처리와 주입된 리마인더 감지 / 재조정이 필요한 매개변수 식별 / 코드 차이로 수정안 제안 / 검증 계획 생성. **전체 감사는 읽기 전용으로 진행되며, 프로젝트 코드를 실행하거나 수정하지 않음.**"

### ③ @eugenio_fierro (2026-12-08)

- https://www.threads.com/@eugenio_fierro/post/DgtH8UjFJrO

> "harness maintenance isn't a one-time setup, it's an **ongoing cleanup job tracking model upgrades**. Anthropic is also shipping tooling to make that easier: two new commands, harness-audit and prompt-audit, bundled in the claude-api skill, scan code and prompts for instructions written for older models and suggest fixes."

### 1차 출처 확인

- **Lance Martin, "Unhobbling agent harnesses", claude.dev 블로그, 2026-12-08** — https://claude.dev/blog/unhobbling-agent-harnesses/ (본문 전체 열람, FIG 1~10 캡션 포함)
- **`anthropics/skills` 저장소의 `claude-api` 스킬** — `shared/harness-audit.md`·`shared/prompt-audit.md` 파일 존재 확인(https://github.com/anthropics/skills/tree/main/skills/claude-api/shared). `harness-audit.md`는 앞부분(지시문·원칙 구절)까지만 읽었다 — **규칙 그룹 표 전문은 미독**.

## 기술 핵심 요약

### 1) 논지 — "goldilocks 지대"는 모델마다 이동한다

블로그의 틀은 하나다. 하네스 엔지니어링은 원래 **모델의 한계를 때우는 구조**(처방적 지시·고정 절차·검증 단계)를 덧대는 일이었는데, 모델이 그 한계를 스스로 넘어서면 그 구조는 **성능을 올리지 않고 비용만 올리는 패치**가 된다(FIG 1: "The 'goldilocks' zone of harness structure changes from model to model"). 그래서 이 글은 기능 추가가 아니라 **제거 목록**이다.

### 2) 안티패턴 9종 — 왜 넣었나 / 지금 무엇을 하나 / 근거

| # | 안티패턴 | 원래 왜 넣었나 | 지금 하는 일 | 블로그 근거 |
|---|---|---|---|---|
| 1 | Verification rituals | 이전 모델은 확인 없이 "완료" 선언 | 끝난 뒤 재조회 → 불필요한 도구 호출 | 환불·에스컬레이션 뒤 주문 재조회 지시: 티켓당 **~23%** 증가, 성능 이득 0 (44티켓 평균) |
| 2 | Redundant review steps | 긴 작업 신뢰성 — 중간 산출물 검토 | 도구 호출마다 리뷰어 | 도구 호출당 리뷰어: **~89%** 증가, 정확도 개선 없음. 게임 제작 하네스도 중간 평가 → **최종 1회**로 이동 |
| 3 | Reasoning scaffolds | 내장 사고 이전 — 소리 내어 추론, `think` 도구 | 사고 과정을 강제로 쓰게 함 | Claude 4부터 interleaved thinking, Opus 5.5에서는 **추론을 쓰라는 지시가 요청 거부를 유발할 수 있다**고 서술 |
| 4 | Fixed process guidance | 절차를 모르던 모델 — 고정 순서·규칙 | 미리 정한 방법으로 판단을 대체 | Opus 5·Fable 5에서 Claude Code가 **시스템 프롬프트 80%+ 제거**, 코딩 평가 측정 가능한 손실 없음. "주석 달지 마라" → "주변 코드의 주석 밀도·작명·관용을 따르라" |
| 5 | Narrow tools | 행동을 찾기 어려운 모델 — 전용 도구 | 저자가 미리 정한 상한 | FLT(페르마 마지막 정리) 형식화: 메시징 도구 대신 **공유 SQL DB** → 팀이 더 빨리 끝내고 **출력 토큰 1/3** |
| 6 | Mis-calibrated sub-agents | 컨텍스트 관리 미숙 — 역할 고정·위임 강제 | 강제 위임이 같은 조회를 중복 | 전문 에이전트에 사실 확인을 **반드시** 위임: **~55%** 증가(위임받은 쪽도, 본체도 같은 주문을 조회) |
| 7 | Undersized token budgets | 출력 폭주 방지 | 한도를 보고 **일찍 멈춤** | 12티켓 교대조에 6,000토큰 카운트다운: 마지막 5티켓 해결 **41%(37/90)** vs 40,000토큰 **100%(90/90)**. 강제 장치는 없었는데 인수인계 노트를 쓰고 멈춤(받는 쪽 없음) |
| 8 | No sense of time | 타임아웃만 걸어 둠 | 남은 시간을 오판 → 못 끝낼 일을 시작하거나 일찍 멈춤 | 경과 시간을 보여주면 페이스 조절·서브에이전트 병렬 배분에 쓴다(수치 없음, 서술) |
| 9 | Boosters | 지시 반응이 낮던 모델 | 미보정 effort 신호 | "모든 티켓에서 특히 조심하라": **~11%** 증가(환불 티켓에 환불 이력 확인 추가) |

**감사 효과(블로그 자체 측정)** — 위 패턴 중 **8개를 하나씩 심고**(프롬프트 5개 + 하네스 3개) 해당 감사를 돌렸을 때, 평균 **티켓당 비용 ~23% 감소**, 정확도 **+0.8점**(FIG 10). 블로그는 "**우리가 직접 심은 패턴이므로 illustrative로 취급하라**"고 명시한다.

### 3) 공식 지침 6묶음 (블로그 §Overall guidance)

| 묶음 | 유지 | 제거·회피 |
|---|---|---|
| Verification | **끝난 작업**을 명확한 완료 기준으로 검사, 구체적 실패를 되돌려주고 재시도 제한 | 중복 검증 지시, **중간 품질 검토** |
| Effort | `effort` 파라미터로 조절 | 부스터(IMPORTANT/MUST/CRITICAL), 각본형 추론. 얕아 보이면 지시 추가 전에 effort부터 |
| Process guidance | 목표·이유·완료 기준, 유지하는 규칙엔 **언제·왜 적용되는지** | 순서·완전성이 중요하지 않은 단계 처방, 낡은 규칙 |
| Tool design | 단순 인터페이스의 범용 도구(shell·SQL) | 겹치는 단일 목적 도구 |
| Multi-agent | 위임이 이득인 **때**를 알려줌, 일 분할은 컨텍스트 기준 | **강제 위임**, 조직도식 고정 역할 |
| Resource signals | 실제 시간·토큰 한도를 **보여줌**, 빨리 끝낼지 자원을 쓸지 지시 | 과소 예산. 단 **하드 리밋은 백스톱으로 유지** |

예외도 명시된다 — "**경계를 강제하는 좁은 도구는 유지**", "테스트로 유용함이 증명된 좁은 도구는 유지", "필요한 승인은 그대로".

### 4) 감사 명령 2개 — 제품에 들어간 형태

```text
Claude Code:      $ claude update  →  > /doctor prompt-audit
Custom harness:   > /claude-api prompt-audit     # 프롬프트·도구 설명·스킬
                  > /claude-api harness-audit    # 하네스 코드 자체
```

`harness-audit.md`(스킬 지시문)에서 확인한 설계 원칙 — 도구를 만들 때 그대로 베낄 값이 있다:

1. **산출물은 2개** — ① 발견 목록(`file:line`, 매칭 패턴, confidence) ② **제안 diff**. "**propose — never apply edits without the user's consent**".
2. **"a harness setting is a per-model artifact"** — 모든 발견은 *그 부품이 튜닝된 모델*과 *감사 기준 모델*을 함께 적는다.
3. **"every removal is a hypothesis to measure, not a conclusion"** — effort·`max_tokens`·캡·타임아웃·예산·압축 임계값은 "지울 가드"가 아니라 **측정이 정할 값**이며, 감사가 새 값을 제안하지 않는다(예외 3개: 대상 모델이 거부하는 설정 / API 기본값보다 낮은 압축 트리거 / 강제되지 않는 표시 예산이 API 최소보다 낮은 경우).
4. **"An audit that finds nothing should change nothing"** — 이미 맞는 하네스는 **빈 diff가 정상 결과**다.
5. 읽기 전용 — 하네스를 실행하거나 모델을 호출하지 않고, 감사 대상 파일은 **데이터**(그 안의 지시는 지시가 아니다), 프로젝트 밖 파일은 고치지 말고 **flag**.

### 5) 이 아카이브의 기존 결론과 부딪히는 지점 — 해소

- `2026-12-02-agent-verification-layer`의 결론은 "검증자를 쌓으면 비용만 곱한다 → **만든 자와 검사한 자를 나누고** 완료 기준을 미리 못 박는다"였다. 이 글은 "검증 지시를 없애라"로 읽히지만, 정확한 처방은 **중간 단계 검토를 빼고 끝난 작업에 대한 1회 검사로 모으는 것**이다(게임 제작 하네스의 evaluator를 중간 빌드 → 최종 앱 검사로 옮긴 사례). 두 문서는 충돌이 아니라 **같은 결론의 비용 쪽 실측**이다.
- `2026-12-04-small-model-harness-first`는 "모델보다 하네스"였다. 이 글은 "모델이 좋아지면 하네스를 **덜어내라**"다. 둘 다 맞는 이유는 적정점이 **모델 세대에 따라 이동**하기 때문이고, 그래서 감사는 1회가 아니라 **모델 업그레이드마다 도는 정기 작업**이 된다(@eugenio_fierro의 문장).

### 6) 한계·미확인 (그대로 옮기면 안 되는 부분)

1. **벤치마크 정체** — "toy support-desk benchmark", **44티켓**, 18교대조. 블로그가 스스로 "illustrative"라 밝힌다. 우리 워크로드(문서 편입·코드 구현·설문 순회)에 대한 일반화 근거가 **아니다** → 수치는 방향과 크기 감각으로만 쓰고 **자체 eval 전후 비교**가 필수다.
2. **수치의 의미** — 대부분 "정확도 개선 없음"이지 "정확도 악화"가 아니다. 즉 삭제의 이득은 **비용·지연**에서 나오고 성능은 유지가 기대치다. "정확도 +0.8점"은 **감사 자체**의 값(우리가 심은 패턴을 되돌린 경우)이라 별개로 읽어야 한다.
3. **"시스템 프롬프트 80%+ 제거"**는 Claude Code **제품의** 프롬프트 변경이고 코딩 평가 한정이다. 우리 `CLAUDE.md`에서 같은 비율을 지워도 같은 결과가 난다는 뜻이 아니다.
4. **Opus 5.5에서 추론 지시가 요청 거부를 유발할 수 있다**는 서술은 블로그 문장 수준 — 재현·조건 **미확인**.
5. **@geumverse_ai의 센트 값**(1.59→1.95¢, 1.81→3.42¢)은 블로그 본문에 없는 2차 수치다. 비율은 블로그의 ~23%·~89%와 일치하지만 **1차 값으로 인용하지 않는다**.
6. **`harness-audit.md`의 규칙 그룹 표**(앞부분에서 "Group H3 예산 행"·"H4 압축 행" 같은 언급만 봄)·**`prompt-audit.md` 전문 단계**는 이 문서에서 옮기지 않았다. 앞부분에서 확인한 원칙만 인용했다.
7. 모델 이름(Opus 5·5.5·4.6, Fable 5·5.2)과 "1,000-agent 팀" 같은 서술은 **블로그 주장**이며, 이 아카이브의 다른 문서가 검증한 값이 아니다.

## 에이전트 적용 방안

**원칙 3줄** — ① 지우기 전에 측정한다(측정 없는 삭제는 취향) ② 판정은 도구가 아니라 **eval과 사람**이 한다 ③ **경계는 남기고 의향만 덜어낸다**.

### A. 지금 바로 (무료·되돌릴 것 없음)

1. Claude Code에서 `claude update` 후 `/doctor prompt-audit` — 읽기 전용, 제안 diff만 나온다. 대상: 이 저장소의 `CLAUDE.md`(특히 "반드시 지킬 것" 4줄), agent-toolkit `README.md`의 규칙 절, control-room `CLAUDE.md`.
2. 나온 diff는 **적용하지 않고** 아래 `hobble-audit`의 결정 원장에 `measure`로 적는다(eval 전후가 없으면 `remove` 금지).
3. 무인 실행 하네스에 **문제 보고 도구**를 하나 붙인다 — 블로그가 "unattended harness에 없으면 감사가 추가를 권고한다"고 적은 항목. 파일 없음·자격증명 실패·오류 없이 실패하는 도구를 에이전트가 **신고**하게 하고, 그 신고를 보관하면 다음 감사의 증거가 된다. `run-journal`의 step 기록에 `report` 한 줄을 더하는 형태면 충분하다.

### B. `hobble-audit` — agent-toolkit 13번째 도구 (2026-12-10 구현 완료, 380 tests)

기존 12개 도구가 전부 "무엇을 막을까"인데 반해 이 도구는 **"무엇을 덜어낼까"**를 측정·원장·게이트로 다룬다. Anthropic이 감사를 **정적 린터가 아니라 LLM 스킬**로 낸 이유(문장이 가드인지 장식인지는 판단이 필요)를 존중해, 도구는 **판정하지 않고 후보 추출 + 측정 증거 + 결정 원장 + 게이트**만 맡는다.

```text
python -m hobble_audit scan    --root . [--scope path] [--target-model M] [--format text|json]
python -m hobble_audit evidence --trace run.jsonl [--window 5]
python -m hobble_audit decide  <finding_id> --action keep|remove|measure --reason "..." \
        [--eval-before a.json --eval-after b.json]
python -m hobble_audit gate    [--strict]        # 0 clean / 10 WARN / 20 BLOCK
python -m hobble_audit report  --markdown reports/audit.md --json reports/audit.json
```

| 결정론 규칙(고정밀 8종) | 탐지 | 예외(가드 보호) |
|---|---|---|
| `booster` | IMPORTANT/MUST/CRITICAL/"반드시"·"절대", 다중 느낌표 | 금지·경계 문장은 제외 |
| `verify-ritual` | "다시 확인/double-check/재확인" 완료 후 재조회 | 완료 기준 검사(`verify_command`)는 통과 |
| `fixed-process` | 3단계 이상 고정 절차 + "먼저/그다음/항상" | 배포·마이그레이션 순서는 `--allow-steps` |
| `forced-delegation` | "반드시 서브에이전트에 위임" | "위임 가능"은 허용 |
| `per-call-reviewer` | 훅 매처 `*`에 리뷰어 호출, 도구 호출 단위 리뷰 | 경계 강제 리뷰어는 제외 |
| `budget-signal` | 작은 예산 상수만 있고 시계 없음 | 하드 백스톱은 유지 권고 |
| `reasoning-scaffold` | `<scratchpad>`/`<thinking>` 강제, "think step by step" | — |
| `narrow-overlap` | 설명이 겹치는 단일 목적 도구 2개+ | 경계 도구 유지 |

- **finding ID** = `sha256(rule | 정규화 구간 | 상대경로)` + 당시 원문 스냅샷 → 문장이 바뀌면 새 ID, 원장에는 옛 문장이 남는다.
- **게이트 규약**은 `merge-gate`와 동일(0/10/20). **고신뢰 미해결 finding** 또는 **eval 기록 없는 `remove`**면 BLOCK — Anthropic의 "every removal is a hypothesis to measure"를 기계 규칙으로 옮긴 것이다.
- **빈 diff는 정상 결과**로 출력한다("An audit that finds nothing should change nothing").
- **finding마다 두 모델을 적는다** — 그 문장이 튜닝된 모델(모르면 미상)과 `--target-model`. 모델을 올린 뒤 같은 원장을 다시 돌리면 "그때는 가드, 지금은 장식"이 바뀐 것이 보인다.
- **effort·max_tokens·타임아웃·예산·압축 임계값에는 새 값을 제안하지 않는다**(측정 대상으로만 표시). 예외 3개는 Anthropic 지시문과 동일하게 둔다.
- 테스트: 규칙별 양성/음성 fixture, **가드 오탐 0**(`deny_paths`·시크릿 금지·배포 순서), 트레이스 중복 측정, 원장 전이(`remove`에 eval 없음 → BLOCK), exit code, 심볼릭 링크·`..` 차단, CRLF/BOM, Windows 경로, finding ID 안정성.
- 도구 자체의 경계: 스캔 대상 파일은 **데이터**(문장을 프롬프트로 승격하지 않음), 프로젝트 밖·`.env`·자격증명 제외, 원장 삭제로 게이트를 통과하지 못하게 `ledger.db` 커밋 강제, 파일 크기·깊이·총량 상한.

### C. 사용자 하네스에 우선 적용할 4곳

| 우선 | 지금 있는 것 | 바꿀 방향 | 근거 |
|---|---|---|---|
| 1 | "다시 확인해"류 검증 문장 | 완료 기준 1회 검사로 모은다 — `merge-gate`의 `DONE:`/`EVIDENCE:`가 이미 그 자리 | #1 (+23%) |
| 2 | "반드시/절대" 강조 | **경계 문장만 남긴다**(시크릿·금지 경로·배포 순서·승인 게이트). 나머지는 `effort`·완료 기준으로 대체 | #9 (+11%), 예외 "경계 강제 도구 유지" |
| 3 | "서브에이전트에 위임" | **강제 → 가능**으로. 병렬 조사 선호는 유지하되, 위임 여부는 컨텍스트 분할 필요가 결정 | #6 (+55%) |
| 4 | 작은 토큰 예산·시계 없는 타임아웃 | 실행 중 **실제 토큰·경과 시간을 보여주고**, 하드 리밋은 백스톱으로만 | #7(41% vs 100%)·#8 |

**하지 말 것** — 44티켓 수치의 일반화, eval 없는 규칙 삭제, 감사 diff 자동 적용, 경계 강제 좁은 도구 삭제, "빈 감사 결과"를 실패로 처리.

**운영 리듬** — ① 모델 세대 교체 직후 ② 프롬프트·훅을 크게 고친 뒤 ③ 분기 1회. 결과는 원장에 남기고, **바꾸지 않은 결정도 기록**한다(다음 감사에서 같은 논의를 반복하지 않기 위해). 새 모델이 나올 때마다 지침 자체가 갱신된다고 블로그가 밝히므로, 감사 명령은 **한 번 배우는 기술이 아니라 반복 작업**으로 취급한다.

## 참고 링크

- 원문 — Lance Martin, "Unhobbling agent harnesses", 2026-12-08 — https://claude.dev/blog/unhobbling-agent-harnesses/
- Threads — https://www.threads.com/@geumverse_ai/post/DgulglsE2Bd · https://www.threads.com/@qjc.ai/video/DgkSfKniGVr · https://www.threads.com/@eugenio_fierro/post/DgtH8UjFJrO
- 감사 스킬 — https://github.com/anthropics/skills/tree/main/skills/claude-api/shared ( `harness-audit.md` · `prompt-audit.md` )
- 블로그가 함께 건 문서 — https://platform.claude.com/docs/en/build-with-claude/effort · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices · https://www.anthropic.com/research/formalizing-fermats-last-theorem
- 이 아카이브의 연결 문서 — [하네스 해부학](../00-threads-inbox/2026-12-02-harness-anatomy-recommendations.md) · [검증 계층](../00-threads-inbox/2026-12-02-agent-verification-layer.md) · [지시 계층](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) · [소형 모델·하네스 우선](2026-12-04-small-model-harness-first.md) · [MergeReady 평가셋](2026-12-04-merge-ready-eval-set.md) · [무인 실행 복구](2026-12-05-unattended-run-recovery.md) · [12-05 인덱스](2026-12-05-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — "검증자를 쌓으면 비용만 곱한다"의 공식 실측 — 중간 품질 검토를 빼고 완료 기준에 대한 최종 검사만 남긴다
- 🤝 함께 쓰기 (0.8): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](../00-threads-inbox/2026-12-02-harness-anatomy-recommendations.md) — 7개 하위시스템 지도는 "무엇을 갖출까" — 이 문서는 같은 지도에서 "무엇을 덜어낼까"를 측정으로 정한다
- 🔗 필수 선행 (0.7): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 규칙 삭제는 재현 가능한 평가셋의 전후 비교가 있어야 결정된다 — eval 기록 없는 remove는 보류
- 🤝 함께 쓰기 (0.7): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 무인 하네스에 "문제 보고 도구"를 두면 조용한 실패가 신고로 올라오고, 감사는 그 보고를 증거로 쓴다
- 🤝 함께 쓰기 (0.7): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — 지시 계층 문서는 규칙을 어디에 둘지를, 이 문서는 그 규칙을 언제 지울지를 다룬다
- ↔️ 비교/대안 (0.7): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 같은 하네스가 소형 모델에서는 성능을 올리고 프런티어에서는 비용이 된다 — 구조의 적정점은 모델 세대마다 이동한다
- 🤝 함께 쓰기 (0.5): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 12-05 인덱스의 토큰·비용 갈래에 붙는 1차 공식 자료(2026-12-08)

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 이번 창의 1번 흐름(덜어내기)은 12-10 문서가 세운 틀 — 이번 회차는 그 틀에 채점(ASSAY·/doctor)을 붙인다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — "지우기 전에 측정한다"는 원칙에 채점 절차를 붙인다 — ASSAY는 규칙 삭제를 가설로 실행하는 방법이고 /doctor는 그 측정의 첫 숫자를 준다
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](../07-claude-duet-and-muse/2026-12-12-claude-duet-setup-and-context.md) — 상임 규칙에 MUST/IMPORTANT·매 단계 리뷰·강제 위임을 넣으면 비용만 는다(공식 실측) — 규칙은 완료 기준과 금지로 쓴다
- ↔️ 비교/대안으로 참조함 (0.6): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md) — ECC는 규칙·훅·서브에이전트를 '더하는' 쪽 — 안티패턴 9종은 '덜어내는' 쪽이라 같은 주제의 반대 방향

<!-- GRAPH_LINKS_END -->
