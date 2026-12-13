# 압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)

<!-- relations
relations:
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.8
    note: headroom은 호출 직전 로그·JSON을 가역 압축 — Pithio는 압축 결과가 자기 손실 수준을 신고하고 원문 handle로 되찾는 계약을 더한다
  - type: synergy
    target: 2026-12-05-context-compression-llmlingua.md
    weight: 0.7
    note: LLMLingua는 검색 문맥을 토큰 단위로 제거 — 이 문서는 "무엇을 생략했는지 말하게 하는" 형식이 빠져 있던 반쪽을 채운다
  - type: synergy
    target: 2026-12-05-code-graph-index.md
    weight: 0.6
    note: 코드 그래프 색인은 "읽지 않고 질의" — Context Mode의 Code Mode는 "읽지 않고 스크립트"로 같은 목적의 다른 구현
  - type: synergy
    target: 2026-12-14-assay-harness-eval-verification-loop.md
    weight: 0.6
    note: 압축 레벨·handle 보존 기간은 측정 대상 값 — eval 없이 기본값을 바꾸지 않는다는 규칙을 공유
  - type: synergy
    target: 2026-12-14-threads-automation-overview.md
    weight: 0.6
    note: 2026-12-14 조사 67건 오버뷰의 컨텍스트·토큰 갈래
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#토큰절감` `#Pithio` `#ContextMode` `#압축` `#handle` `#FTS5` `#CodeMode` `#ELv2` `#도구출력`

**한 줄** 도구 출력을 줄이는 다음 단계는 "더 세게 압축"이 아니라 **"얼마나 잃었는지 말하게 하는 것"** 이다 — Pithio는 출력 첫 줄에 **`lossless` / `repeats only` / `focused`** 3레벨과 생략 내용·원문 **handle**을 찍고(`[pithio: level 2, repeats only … original 1,204 tokens: kept locally as handle 3f2a9c1e8b7d6a54]`), `pithio more --about` · `--grep` · `q "count status = 500"`로 되찾으며, Context Mode는 도구 작업을 샌드박스에서 돌리고 전체 출력을 프로젝트별 **SQLite FTS5**에 두고 요청 조각만 반환해 큰 출력 36개 행에서 **중앙값 99.4% 바이트 감소**를 보고한다(단 **ELv2 source-available — MIT 아님**, Node **24.15.0+**) · **읽을 때** 테스트 로그·빌드 출력·원시 JSON을 통째로 컨텍스트에 넣고 있을 때, 압축 후 "무엇이 빠졌는지" 알 수 없어 판단이 흔들릴 때, 도구 출력 보관 기간·비밀값 처리를 정할 때

## 원본 질문 & 캡처

2026-12-10 ~ 12-14 Threads 조사(읽기 전용)의 게시글 3건과 1차 저장소·문서를 대조했다. 화면 캡처 없음. 이 회차에서 **게시글과 1차 출처가 어긋난 것 3건** 중 하나가 이 문서의 라이선스다.

### ① @everydev.ai — Pithio (2026-12-11 08:32 KST)

- https://www.threads.com/@everydev.ai/post/DgyV0pDj8sP

> "빌드 로그·테스트 출력·원시 JSON을 모델이 보기 전에 로컬에서 압축하고, **원문은 handle로 복구**. 오픈소스, Python/Node SDK, Claude Code·Codex CLI·Cursor·Copilot CLI·Gemini CLI·Aider."

### ② @fajar_mreza — Context Mode (2026-12-12) · ③ @secret_501_ 한국어판

- https://www.threads.com/@fajar_mreza/post/Dg1jjCPiMUR

> "코딩 에이전트에게 200KB 테스트 로그 전체는 필요 없다. 도구 작업은 샌드박스에서 돌리고, 전체 출력은 프로젝트별 SQLite FTS5에 저장한다."

- 설치: `claude plugin marketplace add mksglu/context-mode` + `claude plugin install context-mode@context-mode`, **Node 24.15+**.
- 게시글들이 "무료"라고만 적은 부분이 실제로는 **ELv2(source-available)** 다(§3-3).

### 1차 출처 확인

- **`github.com/allenjoseph05/pithio`** · **`pithio.dev`** — 설계·복구 명령·보존 정책 열람.
- **`github.com/mksglu/context-mode`** — **38,741 stars**, `stats.json` 기준 38K stars·npm 1.1M 다운로드(2026-12-13), `engines` **Node 24.15.0+**, 지원 **11개 에이전트**, 중앙값 **99.4%** 감소, **ELv2**.
- **미확인** — Pithio의 "6개 하네스 지원"은 게시글 기준. 저장소에 통합 목록은 있으나 **6종을 한 문장으로 확인하지는 못했다**.

## 기술 핵심 요약

### 1) Pithio — 압축이 자기 신뢰 수준을 신고한다

1-1. **3레벨**
| 레벨 | 뜻 | 모델이 아는 것 |
|---|---|---|
| `lossless` | 같은 데이터, 더 짧게 | 원문을 그대로 봤다고 믿어도 된다 |
| `repeats only` | 종류별 1줄 + 반복 횟수 | 몇 번 반복됐는지는 알지만 각 줄은 못 봄 |
| `focused` | 일부 생략 | **무엇을 어떻게 되찾는지**가 같이 온다 |

1-2. **출력 헤더가 곧 계약** — 예: `[pithio: level 2, repeats only … original 1,204 tokens: kept locally as handle 3f2a9c1e8b7d6a54]`. 모델은 이 한 줄로 "내가 지금 전체를 본 게 아니다"를 알고, 필요하면 handle로 더 요청한다. **요약이 조용히 일어나지 않는다**는 것이 headroom·LLMLingua와의 결정적 차이다.

1-3. **질문 인지 압축** — 요청·도구 호출 이유·인자로 문단별 관련도 점수를 **로컬 임베딩**으로 매긴다(모델 호출 없음). 코드·로그·표는 별도 정확 규칙으로 처리한다.

1-4. **복구 3종**
```bash
pithio more HANDLE --about "retry policy"    # 그 주제 관련 문단만
pithio more HANDLE --grep "timeout"          # 문자열 검색
pithio q   HANDLE "count status = 500"       # 표에 대한 정확 집계
```
마지막이 특히 중요하다 — **"몇 건 실패했나"를 요약본에서 세게 하지 않고 표에 질의**하게 만든다(값 대조의 문제를 압축 계층에서 해결).

1-5. **감사·보존** — `pithio audit`이 저장된 축약본을 그 note의 **약속과 대조**한다. 원문은 기본 **7일·500MB 상한** 보존, **비밀값으로 보이는 출력은 저장하지 않는다**.

### 2) Context Mode — 도구 출력을 컨텍스트 밖으로

2-1. **구조** — 도구 작업을 샌드박스에서 실행하고, 전체 출력은 `~/.context-mode`의 **프로젝트별 SQLite FTS5**에 저장한 뒤 에이전트가 요청한 **조각만** 반환한다. 오프라인 동작, 텔레메트리 0. 큰 출력 36개 행에서 **중앙값 99.4% 바이트 감소**.

2-2. **Code Mode가 진짜 핵심** — "에이전트가 데이터를 **읽는 대신 짧은 스크립트를 쓰고, 스크립트가 출력한 것만** 컨텍스트에 들어온다." 감소율보다 이 발상이 이식할 값이다(우리 `py-codegraph`·`output-guard`와 목적이 같고 구현이 다르다).

2-3. **주의 — 라이선스** — README는 **ELv2(source-available)** 이며 MIT가 아니다. "free forever"는 맞지만 **오픈소스 라이선스는 아니다**. 사내 재배포·수정 배포를 검토하면 여기서 막힌다.

2-4. **규모의 의미** — 38,741 stars·npm 1.1M 다운로드(게시자 `stats.json`)는 "도구 출력이 컨텍스트를 먹는 문제"가 얼마나 큰지를 보여주는 지표다. 단 이번 주 게시글의 스타 수는 서로 혼동돼 유통됐으므로 **품질 판정 근거로 쓰지 않는다**.

### 3) 기존 압축 문서와의 차이

| 축 | headroom | LLMLingua | Pithio | Context Mode |
|---|---|---|---|---|
| 대상 | 로그·JSON(가역) | 검색 문맥 토큰 | 도구 출력 전반 | 도구 출력(FTS5 인덱스) |
| 손실 신고 | 없음(가역) | 없음 | **3레벨 + handle** | 조각 요청(원문 보관) |
| 복구 | 원문 복원 | 불가 | `more`/`grep`/`q` | 인덱스 질의 |
| 실행 위치 | 호출 직전 in-process | 파이프라인 | 로컬 CLI·SDK | 샌드박스 + SQLite |
| 라이선스 | MIT 계열 | MIT | (저장소 기준) | **ELv2** |

## 에이전트 적용 방안

### A. 지금 바로 (부품 1개, 테스트 픽스처만)

1. **`output-guard` 헤더에 손실 신고 한 줄** — 지금은 "몇 바이트 줄였다"만 남긴다면, `level`(lossless/repeats/focused)·`생략한 것`·`원문 경로` 3개 필드를 헤더에 넣는다. Pithio의 형식을 그대로 베끼지 않고 **우리 경로 규칙**(`tool-results/`, 보관 7일)에 맞춘다.
2. **표 집계는 요약본에서 세지 않는다** — "실패 3건"을 압축문에서 읽어 쓰지 말고, 원문 표에 `count` 질의를 던지는 도구를 하나 둔다(`pithio q`의 역할).
3. **비밀값 출력은 저장하지 않는다** — 이미 규칙이 있으면 로그 경로에 그 판정을 넣고, 판정기가 없으면 **저장을 멈춘다**(fail-closed).

### B. 도구 출력 파이프라인 손질

| 단계 | 지금 | 바꿀 방향 |
|---|---|---|
| 수집 | 전체를 컨텍스트에 | 전체는 `tool-results/`에, 컨텍스트에는 포인터·헤더 |
| 요약 | 사람이 읽을 요약 | **모델이 읽을 요약**에는 손실 레벨을 명시 |
| 재조회 | 다시 실행 | **handle로 부분 재조회**(실행 비용 0) |
| 보관 | 무기한 | 기간·용량 상한 + 비밀값 제외 |
| 감사 | 없음 | 주기 1회, "약속한 레벨대로 압축됐나" 대조 |

### C. 도입 판단

- **Pithio**: 발상(자기신고·handle)은 **지금 이식**, 제품 설치는 보류. 우리 파이프라인이 Python stdlib 중심이라 SDK 의존을 늘릴 이유가 아직 없다.
- **Context Mode**: **설치하지 않는다.** ① ELv2 ② Node 24.15+ 요구 ③ 샌드박스 실행은 우리 브라우저·셸 경계와 겹친다. `Code Mode`(스크립트가 출력한 것만)와 `FTS5 조각 요청`만 우리 도구에 베낀다.

### 하지 말 것

- 압축 후 "전체를 봤다"고 가정하고 판단하게 두지 않는다(레벨 표기 없는 압축 금지).
- 99.4%를 우리 워크로드 기대값으로 쓰지 않는다(큰 출력 36개 행 기준 중앙값).
- ELv2 코드를 저장소에 복사·재배포하지 않는다.
- 원문 보관을 무기한으로 두지 않는다(비밀값·개인정보가 쌓인다).

## 참고 링크

- Pithio — https://github.com/allenjoseph05/pithio · https://pithio.dev/docs
- Context Mode — https://github.com/mksglu/context-mode (ELv2, Node 24.15.0+)
- Threads — https://www.threads.com/@everydev.ai/post/DgyV0pDj8sP · https://www.threads.com/@fajar_mreza/post/Dg1jjCPiMUR
- 이 아카이브의 연결 문서 — [headroom 압축](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) · [LLMLingua 문맥 압축](2026-12-05-context-compression-llmlingua.md) · [코드 그래프 색인](2026-12-05-code-graph-index.md) · [하네스 편집 채점](2026-12-14-assay-harness-eval-verification-loop.md) · [12-14 오버뷰](2026-12-14-threads-automation-overview.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.8): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — headroom은 호출 직전 로그·JSON을 가역 압축 — Pithio는 압축 결과가 자기 손실 수준을 신고하고 원문 handle로 되찾는 계약을 더한다
- 🤝 함께 쓰기 (0.7): [압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가](2026-12-05-context-compression-llmlingua.md) — LLMLingua는 검색 문맥을 토큰 단위로 제거 — 이 문서는 "무엇을 생략했는지 말하게 하는" 형식이 빠져 있던 반쪽을 채운다
- 🤝 함께 쓰기 (0.6): [코드 그래프 색인 — grep 대신 미리 만든 지식그래프, 토큰 10배·탐색 호출 88% 절감](2026-12-05-code-graph-index.md) — 코드 그래프 색인은 "읽지 않고 질의" — Context Mode의 Code Mode는 "읽지 않고 스크립트"로 같은 목적의 다른 구현
- 🤝 함께 쓰기 (0.6): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — 압축 레벨·handle 보존 기간은 측정 대상 값 — eval 없이 기본값을 바꾸지 않는다는 규칙을 공유
- 🤝 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](2026-12-14-threads-automation-overview.md) — 2026-12-14 조사 67건 오버뷰의 컨텍스트·토큰 갈래

<!-- GRAPH_LINKS_END -->
