# 지식의 네 층 — '학습'이라는 단어가 감추는 수명 차이

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-02-agent-memory-ssot.md
    weight: 0.9
    note: '어디에 저장하나' 전에 '무엇이 세션 밖에 남나'를 정하는 층위 구분
  - type: synergy
    target: 2026-12-02-agent-memory-salience.md
    weight: 0.8
    note: 층위(이 문서)와 선별 기준(저 문서)은 한 세트 — 남는 것 중 무엇을 남길지
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.7
    note: 파일 기반 기억 vs 공용 MCP — 같은 '기억 파일' 층의 두 구현
  - type: guards
    target: 2026-12-02-google-workspace-mcp-addendum.md
    weight: 0.7
    note: Gmail·Drive 파생 지식의 30일 보관·연결 해제 규칙 — 기억 파일에 TTL이 필요한 근거
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#로그인리서치` `#incontextlearning` `#파인튜닝` `#RAG` `#기억파일` `#TTL` `#용어`

**한 줄** "자료를 컨텍스트에 넣어도 가중치는 안 변한다"는 지적과 "In-Context Learning도 학습이라 부른다"는 반론은 **둘 다 맞고, 다른 층을 말한 것**이다 → 실무에서 중요한 것은 '학습했나'가 아니라 **무엇이 세션·압축·모델 교체를 넘어 남나**이고, 가중치·컨텍스트·검색·기억 파일은 **수명·갱신 비용·삭제 가능성이 전부 다르다** · **읽을 때** "AI한테 학습시켰다"는 말이 나올 때, 기억 파일에 TTL·출처를 붙일지 정할 때, 파인튜닝을 검토할 때

## 원본 질문 & 캡처

2026-12-02 **로그인 상태** Threads 리서치(읽기 전용) 중 `컨텍스트 엔지니어링` 검색에서 나온 논쟁 글. 답글 56개 중 9개 내외만 열람했다. 화면 캡처 없음.

**@miniminim71** ("왕초보를 위한 가장 친절한 AI 입문 노트", 팔로워 2,743) · 2026-11-27경 · 좋아요 110 · 답글 56 · 리포스트 8 · 공유 15 · 조회 5.9만
https://www.threads.com/@miniminim71/post/DgPDulomKyF

> "왜 다들 AI를 학습시킨다고 하시나요..?? **자료를 아무리 컨텍스트에 넣어도 가중치는 변하지 않는데..**"

**읽은 답글 (요지)**

| 작성자 | 내용 | 반응 |
|---|---|---|
| **@sehan_dev** (좋아요 110) | *"연구와 논문들에서도 **In Context Learning, Training-Free Test Time Adaptation**으로 말하는 개념입니다. 가중치가 변하지 않아도 Post-Training(finetuning이 이것의 한 종류)한 것처럼 predict하기 때문에 그렇게 말합니다. 그러니까 **RAG, CAG, KAG** 등의 기법부터 단순히 프롬프트를 정교하게 짜는 행위, 레퍼런스나 템플릿을 주고 비슷하게 따라하라는 행위 모두 학습시켰다고 해도 틀린 말은 아니죠."* | 작성자: "엄청난 내공이 느껴지는 답변" |
| **@wissenferme** (좋아요 9) | *"일반적으로 학습이란 개념은 결과의 퀄리티가 달라진다는데 쓰는 개념이 아니라 **모델의 항구적 성능이 변하도록** 하는 걸 말하죠. '학습된 것과 같은 효과가 나온다'와 '학습한다'는 명백히 다릅니다."* | — |
| @dayum_gud | "거기까지 인식이 도달하지 않기 때문이죠. 그리고 **학습된 것처럼 행동하는 메모리**가 있어서 착각을 하는 거죠" | 작성자: "학습이라 하면 파인튜닝만 생각했었는데, 메모리도 학습이라면 학습이겠네요" |
| @printf_gwa | "학습시킨다길래 **대체 얼마나 부자길래** 실사용할 만한 모델을 파인튜닝하는 건가 생각했는데, 컨텍스트 먹이면서 학습이라 하는 거 보고 할 말을 잃음" | 작성자: "GPU 너무 부러웠었는데…" |
| @focusrefresh | "**한국어 문제**입니다. 학습이라는 단어로 퉁쳐서 생기는 레이어 압축 혼동." | — |
| @earlthink | "그거 따질 시간에 AI 더 써보면 됨. 가중치 몰라도 AI 잘 돌아감" | 작성자: "어떤 방식으로 사용하고 계신가요??" |
| @lov_entp | "메모리 업데이트 😆" | — |

## 기술 핵심 요약

### 1) 두 사람 모두 틀리지 않았다 — 다른 것을 '학습'이라 부르고 있다

- **가중치 학습(ML의 학습)**: GPT-3 원논문(Brown et al., 2020)은 자기 실험을 *"without any gradient updates or fine-tuning, with tasks and few-shot demonstrations specified purely via text interaction"* 이라고 못 박고, 이를 **in-context learning**이라 부른다. 즉 **경사하강으로 가중치를 바꾸는 것과 구분**하려고 만든 말이다.
- **추론 중 적응**: Stanford CS224u 정의 — *"In-context learning: **a frozen LM** performs a task only by conditioning on the prompt text."* 모델은 얼어 있고, 프롬프트가 과제를 지정한다.
- **용어의 확장**: @sehan_dev가 든 "Training-Free Test-Time Adaptation"은 **가중치를 고치지 않고 추론 시점에 적응한다**는 뜻으로, 예측 행동이 post-training과 비슷해 보이는 현상을 가리킨다. 다만 이것이 **영구적**이라는 뜻은 아니다.

### 2) 실무에서 중요한 것은 '학습했나'가 아니라 '무엇이 남나'다

같은 지식을 넣는 네 가지 방법은 **수명이 전부 다르다**:

| 층 | 넣는 방법 | 세션이 바뀌면 | 압축(compaction)되면 | 모델을 바꾸면 | 모델이 업그레이드되면 | 갱신 비용 |
|---|---|---|---|---|---|---|
| **가중치** | 파인튜닝·LoRA | 남음 | 남음 | 남음 | **다시 해야 함** | 높음(데이터·GPU) |
| **컨텍스트** | 프롬프트·대화 | **사라짐** | **요약되며 손실** | 따라감 | 따라감 | 낮음(매번 토큰) |
| **검색(RAG)** | 인덱스 질의 | 남음(원본) | 남음 | 남음 | 남음 | 중간(인덱스 신선도) |
| **기억 파일** | `USER.md`·`topics/` | **남음** | 남음 | 남음 | 남음 | 낮음(사람이 관리) |

→ 이 표가 이 스레드의 실질적 답이다. "학습시켰다"고 말해도 **세션이 바뀌면 사라지는 것**은 학습이 아니라 **컨텍스트**다. @dayum_gud의 "학습된 것처럼 행동하는 메모리"가 정확히 이 함정이다.

### 3) 파인튜닝은 '지식 주입'에 쓰면 안 된다 — 공식 가이드가 명시한다

OpenAI 파인튜닝 가이드(Steven Heidel):
- **좋은 용도**: 특정 **형식·톤** 따르기, 복잡한 지시 처리, **지연·토큰 절감**.
- **나쁜 용도**: **새 지식 가르치기**(→ RAG·커스텀 모델), 서로 무관한 여러 과제, **최신 정보 반영**.
- 실제 사고 사례: 사내 Slack 코퍼스로 온보딩 봇을 파인튜닝했더니 **지식이 아니라 Slack 말투를 배워서** "내일 할게요"만 답했다 → RAG가 맞는 접근.

### 4) '학습'이라는 단어는 규정·비용 문제를 가린다

- 기억 파일은 **삭제 요청·보관 기한**의 대상이 된다. Google Workspace AI Tools Addendum은 **파생 요약의 30일 초과 보관 금지**와 **연결 해제 후 보관 금지**를 건다 → Gmail·Drive에서 파생한 기억을 '학습된 지식'처럼 무기한 쌓으면 안 된다.
- 파인튜닝은 **삭제가 어렵다**(가중치에 스며든 정보는 개별 삭제가 사실상 불가). 기억 파일은 **줄을 지우면 끝**이다. 규정 대응력이 다르다.

### 5) 제작자 관점도 같은 구분을 쓴다

pstack의 Lauren Tan: *"They don't remember what you tell them, and **they never really learn anything new.** But we can equip them with rules, skills, tools, and long term memory which can approximate that."* → 하네스·스킬·기억은 **학습의 대체물(approximation)** 이지 학습이 아니다.

## 에이전트 적용 방안

**A. '학습'을 금지어로 두고 네 단어로 쪼갠다.**

| 쓰는 말 | 뜻 | 어디에 쓰나 |
|---|---|---|
| **프롬프트** | 이번 요청에만 유효 | 일회성 지시·형식 |
| **검색(RAG)** | 원본에서 찾아 넣기 | 자주 바뀌는 사실·문서 |
| **기억 파일** | 세션 밖에 남는 상태 | 취향·결정·진행 상황 |
| **파인튜닝** | 가중치 변경 | 톤·형식·지연 최적화(지식 아님) |

회의·문서에서 "AI한테 학습시켰어요"가 나오면 **"그게 세션 바뀌면 남나요?"** 를 묻는다. 안 남으면 프롬프트다.

**B. 새 사실을 알려줄 때는 '파일 + 확인일'로.**

```markdown
## 취향/규칙 (2026-12-02 확인)
- 발행 보고는 표 3줄 + 링크만 (선호)
- 출처: 2026-12-02 대화
- 재확인: 2027-03-02 (변동 가능)
```

→ 대화에만 넣은 규칙은 **다음 세션·모델 교체에서 사라진다**(위 표).

**C. 기억 파일에 TTL·출처 필드를 강제한다.** `USER.md`·`topics/` 항목마다 `출처:` `확인일:` `폐기조건:` 3줄. 외부 SaaS에서 파생한 항목은 `TTL: 30d`(Google Addendum 기준).

**D. 파인튜닝은 마지막 수단.** 우리 작업(리서치·발행·자동화)은 지식이 계속 바뀌므로 **파일+RAG**가 기본이고, 파인튜닝은 "출력 형식이 아무리 프롬프트해도 안 잡힐 때"만 검토한다.

**E. 팀·문서에 남길 한 줄**: *"모델은 학습하지 않는다. 우리가 파일을 고친다."* — 이 한 줄이 기억 계층 문서(SSOT)의 운영 원칙과 같다.

**주의점**

- **"메모리도 학습"이라는 확장 정의는 실무에서 위험하다.** 규정(보관·삭제)·비용(토큰)·수명(세션)이 완전히 다르다. @wissenferme의 구분("학습된 것과 같은 효과" ≠ "학습한다")을 기본으로 두는 게 안전하다.
- **in-context learning의 성능은 컨텍스트 품질·위치에 좌우된다.** 많이 넣는다고 좋아지지 않고, 압축되면 숫자가 먼저 사라진다(기억 계층 문서의 문제와 동일).
- **파인튜닝으로 지식을 넣으면 '스타일'만 배울 수 있다**(Slack 사례). 최신 정보는 RAG.
- 이 스레드는 **논쟁 자체가 목적**이라 실행안이 없다. 실행 규칙은 우리가 위 A~E로 정해야 한다.
- 답글 56개 중 **9개 내외만 열람**했다.

## 참고 링크

**Threads 원문**
- @miniminim71 「왜 다들 학습시킨다 하나」 (2026-11-27경) — https://www.threads.com/@miniminim71/post/DgPDulomKyF

**1차 문헌·가이드**
- Brown et al., Language Models are Few-Shot Learners (GPT-3, 2020) — https://arxiv.org/abs/2005.14165
- Stanford CS224u, In-context learning (2023) — https://web.stanford.edu/class/cs224u/slides/cs224u-incontextlearning-2023-handout.pdf
- OpenAI 파인튜닝 베스트프랙티스(Steven Heidel) 정리 — https://parlance-labs.com/education/fine_tuning/steven.html
- Google Workspace AI Tools Addendum(30일 보관·연결 해제) — https://workspace.google.com/terms/ai-tools/

**이 아카이브의 연결 문서**
- 기억 계층(SSOT): [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md)
- 기억 선별 기준: [`agent-memory-salience`](2026-12-02-agent-memory-salience.md)
- 공용 기억 MCP: [`basic-memory-mcp`](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.9): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](2026-12-02-agent-memory-ssot.md) — '어디에 저장하나' 전에 '무엇이 세션 밖에 남나'를 정하는 층위 구분
- 🤝 함께 쓰기 (0.8): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](2026-12-02-agent-memory-salience.md) — 층위(이 문서)와 선별 기준(저 문서)은 한 세트 — 남는 것 중 무엇을 남길지
- 🛡️ 안전장치 (0.7): [Google Workspace MCP·CLI GA와 AI Tools Addendum — 2027-02-01부터 에이전트는 MCP로](2026-12-02-google-workspace-mcp-addendum.md) — Gmail·Drive 파생 지식의 30일 보관·연결 해제 규칙 — 기억 파일에 TTL이 필요한 근거
- ↔️ 비교/대안 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — 파일 기반 기억 vs 공용 MCP — 같은 '기억 파일' 층의 두 구현

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](2026-12-02-agent-memory-salience.md) — 지식의 층위(수명)와 선별 기준은 한 세트

<!-- GRAPH_LINKS_END -->
