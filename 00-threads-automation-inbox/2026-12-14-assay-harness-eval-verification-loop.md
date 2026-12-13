# 하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사

<!-- relations
relations:
  - type: guards
    target: 2026-12-10-unhobbling-agent-harnesses.md
    weight: 0.8
    note: "지우기 전에 측정한다"는 원칙에 채점 절차를 붙인다 — ASSAY는 규칙 삭제를 가설로 실행하는 방법이고 /doctor는 그 측정의 첫 숫자를 준다
  - type: depends_on
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.8
    note: 페어 테스트의 전제는 재현 가능한 실패 기록 — 동결 평가셋과 실행 트레이스가 없으면 ASSAY를 돌릴 수 없다
  - type: synergy
    target: 2026-12-05-execcritic-test-freeze.md
    weight: 0.6
    note: 테스트를 쓰는 자와 고치는 자의 분리 — 한계를 낮춰 통과시키지 않게 만드는 장치가 채점에도 필요하다
  - type: synergy
    target: 2026-12-04-eval-context-isolation.md
    weight: 0.6
    note: 같은 실패를 재생하려면 검증자 컨텍스트가 격리돼야 한다 — 격리 없으면 페어 비교가 오염된다
  - type: synergy
    target: 2026-12-14-threads-automation-overview.md
    weight: 0.6
    note: 2026-12-14 조사 67건 오버뷰의 평가(eval) 갈래
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#eval` `#ASSAY` `#verificationloop` `#doctor` `#하네스` `#컨텍스트비용` `#측정가능한자율성` `#회귀` `#arXiv`

**한 줄** 하네스를 고치는 일 자체를 채점하는 도구가 나왔다 — ASSAY는 **에이전트가 실패한 지점에서 상태를 재생해 수정 δ를 넣은 실행과 뺀 실행을 2회씩** 돌려 `rescue`/`regression`/`no-change`로 분류하고(로컬 **P≥0.9·이득>0·상태≥4**, 홀드아웃 **P≥0.9**로 승인, 4개 테스트셋에서 최고 기준선 대비 **평균 +5.6점**), Claude Code `—/doctor`는 **5주간 안 쓴 스킬 16개가 매 세션 약 2k 토큰**을 먹고 로그인 안 한 커넥터 17개가 있음을 찾아 **수정안만 제시하고 승인 전에는 아무것도 바꾸지 않는다**(스킬 목록은 컨텍스트 창의 약 **1%** 예산으로 측정, `/skill-doctor`는 v2.1.252+) · **읽을 때** 프롬프트·훅·스킬을 고친 뒤 "좋아졌나"를 감으로 판정하고 있을 때, 모델을 올려 옛 규칙을 지울지 정할 때, 컨텍스트를 먹는 미사용 자산을 찾을 때

## 원본 질문 & 캡처

2026-12-10 ~ 12-14 Threads 조사(읽기 전용)의 게시글 6건과 1차 출처(arXiv·공식 문서)를 대조했다. 화면 캡처 없음.

### ① @arunsasi99 — ASSAY (2026-12-12 00:54 KST)

- https://www.threads.com/@arunsasi99/post/ (검색 결과 · arXiv 링크 포함)

> "하네스 편집을 에이전트가 실패하는 지점에서 페어 테스트. 4개 테스트셋에서 최고 기준선 대비 평균 +5.6점."

### ② @artiomleo12 — `/doctor` 실사용 (2026-12-14 01시경, 조회 시점 2시간 전)

- https://www.threads.com/@artiomleo12/post/ (claude.ai 링크 포함)

> "/doctor ran on my main project. It found **16 skills I hadn't used once in five weeks, adding about 2k tokens to every session**, and **17 connectors I never signed in to**. It proposes each fix and changes nothing until you approve."

### ③ 개념 글 3건 — "무엇을 채점하나"를 정의하는 쪽

- @thatvibecoder (2026-12-13 01:08): "다음 화두는 'agent factory'를 돌리기 위한 **verification loop**. 어떤 리뷰 게이트·eval을 쓰나."
- @arif.codes (2026-12-12 19:15): 프로덕션 준비 5문 — **허용 범위 · 정지 조건 · 나쁜 궤적 탐지 · 비가역 승인자 · 회귀 eval**. "해자는 자율성이 아니라 **측정 가능한 자율성**"(2026 State of Agent Engineering 설문 인용 — **미확인**).
- @rami.krispin.ds (2026-12-11 14:49): Evals 책(Shreya Shankar·Hamel Husain) — 트레이스에서 실패를 묶어 테스트로, 루브릭 합의도, LLM judge를 사람 평가에 대조, CI 회귀, **judge drift 감시**.

### 1차 출처 확인

- **ASSAY** — arXiv **2612.17171**. 벤치마크 4종: **WebShop · ScienceWorld · AppWorld · GAIA2**(모두 공개 벤치이나 우리 워크로드와 동일하지 않다).
- **Claude Code `/doctor`·`/skill-doctor`** — 공식 문서(`code.claude.com/docs/en/skills`, `/commands`). `/doctor`는 번들 스킬로 ① 설치 건강 ② **미사용 스킬·MCP·플러그인 vs 컨텍스트 비용** ③ `CLAUDE.md` 중복·유도 가능 내용 ④ 느린 훅 ⑤ 권한 ⑥ `/usage` 권고 반영을 점검하고, "발견 사항을 먼저 보고하고 **무엇이든 바꾸기 전에 확인을 구한다**". 스킬 목록은 **컨텍스트 창의 약 1%** 예산으로 측정. `/skill-doctor`(v2.1.252+)는 미사용 스킬 비용만 본다.
- **Andrew Ng, "Agent Harness Engineering"** — DeepLearning.AI 공식 강의(약 1시간) + Practice Build(AI Andrew가 채점). 확인.

## 기술 핵심 요약

### 1) ASSAY — 실패 지점에서 "수정이 그 실패를 구했나"만 본다

1-1. **왜 페어인가** — 하네스 편집은 보통 여러 규칙을 한꺼번에 바꾸므로, 전체 점수 변화로는 **어느 수정이 어떤 실패를 구했는지** 알 수 없다. ASSAY는 **에이전트가 실패한 지점의 상태를 재생**하고, 그 지점에서 수정 δ를 넣은 실행과 뺀 실행을 **2회 연속** 돌려 세 갈래로 분류한다.

| 판정 | 뜻 | 다음 행동 |
|---|---|---|
| `rescue` | δ 없으면 실패, δ 있으면 성공 | 채택 후보 |
| `regression` | δ 있으면 실패, 없으면 성공 | 즉시 폐기 |
| `no-change` | 둘 다 같은 결과 | 이 실패에 대해서는 근거 없음 |

1-2. **승인 게이트** — 로컬 실행에서 **P≥0.9 · 이득>0 · 상태 재현 ≥4회**, 홀드아웃에서 **P≥0.9**. 즉 "한 번 운 좋게 구했다"를 채택하지 않는다.

1-3. **편집을 가설로 만드는 두 장치**
- **트리거는 실행된 접두사만 읽는다** — 실패 지점 이후 정보(정답·로그 꼬리)를 규칙이 몰래 쓰지 못하게 한다. "에이전트가 모르는 정보를 쓴 규칙"은 하네스가 아니라 정답 누설이다.
- **오프라인 스크린(모델 호출 0회)** — 문법·중복·경로 같은 값은 모델 없이 먼저 거른다. 호출은 판단이 필요한 비교에만.

1-4. **한계** — ① 4개 벤치(WebShop·ScienceWorld·AppWorld·GAIA2)는 우리 워크로드가 아니다. **+5.6점의 일반화 근거가 아니다** ② 실패 지점 **재생**이 전제이므로 트레이스가 없으면 쓸 수 없다 ③ "실패"를 정의하는 사람이 곧 채점자다.

### 2) `/doctor` — 컨텍스트 비용을 사용 빈도와 함께 계량

2-1. **찾은 것** — 5주 동안 **한 번도 안 쓴 스킬 16개**가 매 세션 **약 2k 토큰**, **로그인 한 번 안 한 커넥터 17개**. "안 쓰는 자산"이 비용이라는 것을 **실측**으로 보여준 사례다.

2-2. **태도** — 수정안을 **제시만 하고** 승인 전에는 아무것도 바꾸지 않는다. 하네스 감사가 파괴적이지 않다는 것을 제품 규칙으로 못 박은 형태다.

2-3. **우리 도구와의 관계** — 아카이브의 `hobble-audit`(정적 탐지: 문장 패턴)과 **상보적**이다. `hobble-audit`은 "이 문장이 장식인가"를, `/doctor`는 "이 자산이 비용인가·쓰이나"를 본다. 둘을 합치면 **장식/가드 판정**을 비용 쪽에서 닫을 수 있다.

2-4. **주의** — 스킬 목록의 1% 예산, 2k 토큰은 **그 프로젝트·그 계정**의 값이다. 우리 환경의 값은 우리가 `/doctor`를 돌려 얻어야 한다(문서의 수치를 예상값으로 쓰지 않는다).

### 3) "측정 가능한 자율성" 5문 — 채점표의 최소 단위

| # | 질문 | 우리 환경의 답(현재) |
|---|---|---|
| 1 | 허용 범위가 어디까지인가 | `ask_hard_to_undo` — 읽기·쉬운 되돌리기 허용, 외부 발신·결제·삭제는 동의 |
| 2 | **정지 조건**이 무엇인가 | 완료 기준·승인 대기·에러 예산(무인 실행 문서) |
| 3 | 나쁜 궤적을 어떻게 탐지하나 | 머지 게이트·형식 검사·출처 대조(부분) |
| 4 | 비가역 행동의 승인자가 누구인가 | 사용자(그리고 그 대리인인 메인 에이전트) |
| 5 | 회귀 eval이 있나 | `tests/`·`build_graph.py --check` — 있으나 **하네스 편집 전후 비교는 없음** |

→ 5번이 이 문서의 결론이다. 우리는 "회귀는 있지만 **하네스 변경의 회귀는 없다**".

## 에이전트 적용 방안

**원칙** — ① 하네스 편집은 **측정 대상**이다(취향으로 지우지 않는다) ② 채점은 **재현된 실패**에서만 한다 ③ 판정을 도구가 대신하지 않는다(도구는 후보·증거·원장).

### A. 지금 바로 (0원·되돌릴 것 없음)

1. **`/doctor` 1회 실행** — `claude update` 후 Claude Code에서 `/doctor`. 읽기 전용·수정안만. 결과(미사용 스킬 수·토큰·미로그인 커넥터)를 `hobble-audit` 원장에 `measure` 항목으로 적는다. 스킬만 빠르게 보려면 `/skill-doctor`.
2. **우리 저장소 3곳에 같은 측정** — `tech-archive`(이 `CLAUDE.md`), `agent-toolkit`(README 규칙 절), `control-room`(`CLAUDE.md`). 셋 다 "규칙이 많다"는 같은 문제를 갖고 있다.
3. **Codex 파괴적 변경 노출 확인** — `grep -rnE "codex (cloud|apply)" scripts/ .github/workflows/ Makefile package.json`. (자세한 것은 이번 회차 장기 실행 문서)

### B. ASSAY를 우리 규모로 축소한 실험 1개

| 단계 | 내용 | 도구 |
|---|---|---|
| 1 | **실패 하나를 고른다** — 예: "문서 편입 후 `build_graph.py --check`에서 형식이 두 번 되돌아온다" | 기존 기록 |
| 2 | **상태를 저장한다** — 그 시점의 입력 파일·프롬프트·도구 출력 | `run-journal`·`tool-results/` |
| 3 | **δ 하나만 정의한다** — 예: "참고 링크 절 형식 검사를 먼저 돌린다" 규칙 1줄 | 프롬프트·검사기 |
| 4 | **δ on/off 2회씩** 실행해 `rescue/regression/no-change` 판정 | 스크립트 1개 |
| 5 | 홀드아웃(다른 날 문서 3건)에서 재확인 | 같은 스크립트 |
| 6 | 결과를 원장에 `decide ... --eval-before/--eval-after`로 기록 | `hobble-audit decide` |

**주의** — 2회·3회는 **통계가 아니라 위양성 거르기**다. "P≥0.9"를 우리가 흉내 내려면 표본이 더 필요하고, 표본을 못 늘리면 **판정을 '채택'이 아니라 '재검토'로** 적는다.

### C. 게이트에 붙이는 규칙

- **eval 없는 규칙 삭제는 차단**(이미 `hobble-audit` BLOCK 규칙). 이 문서는 그 규칙의 **실행 절차**를 채운다.
- **하네스 변경 커밋에 한 줄** — `EVAL: <실패 id> / δ=<한 줄> / 결과=rescue|regression|no-change / 표본 n`. `merge-gate`의 `EVIDENCE:` 자리에 들어간다.
- **judge drift 감시** — 채점을 모델에게 맡겼다면, 사람이 매긴 표본 10건과 주기적으로 대조한다(Evals 책의 6주제 중 가장 운영에 직결되는 항목).

### 하지 말 것

- +5.6점을 우리 기대값으로 인용하지 않는다.
- 실패를 재현하지 않고 "느낌상 좋아졌다"로 규칙을 유지·삭제하지 않는다.
- `/doctor` 제안 diff를 검토 없이 일괄 적용하지 않는다(스킬 삭제가 경계를 없앨 수 있다).
- self-improvement 저장소 목록(@beinginvested의 20개 — **저장소명 미확인**)을 성과 근거로 쓰지 않는다. 그 게시글의 문장 "**점수는 당신이 정의한 것에 대해서만 좋아진다**"만 원칙으로 남긴다.

## 참고 링크

- ASSAY — arXiv 2612.17171 · Threads https://www.threads.com/@arunsasi99/post/
- Claude Code `/doctor`·`/skill-doctor` — https://code.claude.com/docs/en/skills · https://code.claude.com/docs/en/commands
- `/doctor` 실사용 — https://www.threads.com/@artiomleo12/post/
- 개념 — https://www.threads.com/@thatvibecoder/post/ · https://www.threads.com/@arif.codes/post/ · https://www.threads.com/@rami.krispin.ds/post/
- Andrew Ng, Agent Harness Engineering — https://www.deeplearning.ai/courses/agent-harness-engineering
- 이 아카이브의 연결 문서 — [하네스 덜어내기(안티패턴 9종)](2026-12-10-unhobbling-agent-harnesses.md) · [MergeReady 평가셋](2026-12-04-merge-ready-eval-set.md) · [ExecCritic 테스트 동결](2026-12-05-execcritic-test-freeze.md) · [검증자 컨텍스트 격리](2026-12-04-eval-context-isolation.md) · [12-14 오버뷰](2026-12-14-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 페어 테스트의 전제는 재현 가능한 실패 기록 — 동결 평가셋과 실행 트레이스가 없으면 ASSAY를 돌릴 수 없다
- 🛡️ 안전장치 (0.8): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](2026-12-10-unhobbling-agent-harnesses.md) — "지우기 전에 측정한다"는 원칙에 채점 절차를 붙인다 — ASSAY는 규칙 삭제를 가설로 실행하는 방법이고 /doctor는 그 측정의 첫 숫자를 준다
- 🤝 함께 쓰기 (0.6): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](2026-12-04-eval-context-isolation.md) — 같은 실패를 재생하려면 검증자 컨텍스트가 격리돼야 한다 — 격리 없으면 페어 비교가 오염된다
- 🤝 함께 쓰기 (0.6): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 테스트를 쓰는 자와 고치는 자의 분리 — 한계를 낮춰 통과시키지 않게 만드는 장치가 채점에도 필요하다
- 🤝 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 2026-12-14 조사 67건 오버뷰의 평가(eval) 갈래

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)](2026-12-14-pithio-context-mode-loss-disclosure.md) — 압축 레벨·handle 보존 기간은 측정 대상 값 — eval 없이 기본값을 바꾸지 않는다는 규칙을 공유

<!-- GRAPH_LINKS_END -->
