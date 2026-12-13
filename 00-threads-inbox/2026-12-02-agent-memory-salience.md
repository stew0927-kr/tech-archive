# 기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개

<!-- relations
relations:
  - type: synergy
    target: 2026-12-02-agent-memory-ssot.md
    weight: 0.9
    note: 저장 위치(SSOT)의 다음 질문 — 그 한 곳에 무엇을 남길 것인가
  - type: synergy
    target: 2026-12-02-knowledge-layers-learning-word.md
    weight: 0.8
    note: 지식의 층위(수명)와 선별 기준은 한 세트
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.5
    note: 저장 위치의 다른 구현 — 이 문서는 위치가 아니라 '선별·유지보수' 규칙
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md
    weight: 0.7
    note: 위키 밀도·상호 링크가 검색 비용을 줄인다 — 토픽 인덱스 운영과 같은 원리
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.6
    note: 질문당 토큰 절감(위키+검색)은 입력 압축과 다른 절단면
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#영어권` `#Anthropic` `#기억` `#선별` `#dreaming` `#위키` `#드리프트` `#topics` `#USER.md`

**한 줄** Anthropic의 포켓몬 실험에서 **노트 413개를 쓴 에이전트는 배지 1개, 9개(+`global.md`)를 쓴 에이전트는 4개**를 땄다 — 차이는 양이 아니라 **선별**이다: 화면에서 매 턴 다시 읽을 수 있는 것은 기억이 아니고, **전략·계획·검증된 규칙·함정**만 남긴다 → 우리 `USER.md`·`topics/`에는 **① 다시 읽을 수 있으면 저장하지 않기 ② 추론해서 만든 것만 ③ 틀리면 루프가 생기는 것에는 출처·검증일** · **읽을 때** 기억 파일이 비대해질 때, 주간 재검증(꿈질) 루틴을 만들 때

## 원본 질문 & 캡처

2026-12-02 Threads **비로그인** 리서치(읽기 전용) 중 영어권 실전 사례 4건의 세 번째. 원문은 Anthropic 공식 글과 대조했다. 화면 캡처 없음. 게시글 본문은 비로그인 상태에서 중간에 잘려 표시됐다("…maintaining it inst").

**@andrewdariuscom** · 2026-11-08 · 좋아요 1 · 답글 1
https://www.threads.com/@andrewdariuscom/post/DfcnWaZlcpW

> "How should you design an AI agent's memory? Your agent writes down what it sees and calls it memory. Anthropic measured that habit, and one rule made it worse. One of their agents wrote 413 notes. Another wrote ten. The one with ten earned four badges, and the one with 413 earned one. Both played Pokemon Red, and the difference is what each one thought was worth remembering. The big folder stored what the screen already says every turn, so it spent turns maintaining it inst…"

**@amargupta.tech** (2026-11-08, 같은 스레드 답글):

> "A note only earns its keep if it holds something you can't just re-read next turn. The big folder logged the current screen, which is free to look up, so every turn it paid upkeep on a copy of state it already had. The ten-note agent won because each note it kept carried something the screen didn't, not because fewer notes is a rule worth chasing on its own."

원문은 "2개 폴더에 9개 파일 + 최상위 `global.md` 1개"인데, 게시글은 이를 합쳐 "ten"으로 썼다.

## 기술 핵심 요약

**원문** Anthropic, *The components of agent memory*, **2026-11-06** — https://www.anthropic.com/research/components-of-agent-memory

### 1) 정의 — 무엇을 "기억"이라 부르나

- **기억(agent memory)**: 경험(사용자 상호작용·맡은 과제)에서 얻어 **세션 사이에 유지**되어 나중에 읽을 수 있는 지식.
- **제외**: 가중치 변경, 단일 대화 내 in-context 학습, **컴팩션**(오래된 턴을 요약으로 대체하는 것).
- 즉 "대화를 요약해 계속 가는 것"은 기억이 아니다. **다음 세션이 읽을 수 있는 곳에 남긴 것**만 기억이다.

### 2) 포켓몬 실험 — 양이 아니라 선별

| 모델 | 노트 | 배지 |
|---|---|---|
| Claude Sonnet 3.7 | **413개 파일 / 225개 폴더** (전투·아이템·NPC마다 파일) | **1개** |
| Claude Fable 5 | **9개 파일 / 2개 폴더 + `global.md` 1개** | **4개** |

- Sonnet 3.7의 문제는 "많이 써서"가 아니라 **게임 상태가 매 턴 바뀌어 기록이 계속 낡은 것**이다. 10,000스텝 부근에서 17스텝 동안 파일 6개 생성·9개 삭제만 하고 **게임 행동을 하나도 하지 않았다**.
- Fable 5의 `global.md`는 **대시보드** 역할 — 현재 목표, 체육관 공략 계획, **자기 기억 사용 규칙**. `locations/`엔 경로별 계획, `gameplay/`엔 학습한 전략.
- 기억에 남긴 것의 성격: 화면에서 매 턴 읽을 수 있는 것(소지금·현재 위치)은 **중복**이라 저장 가치가 없다. **전략·계획·검증된 규칙**은 Claude가 스스로 만들어 쓰지 않으면 사라진다.
- 실제 노트 예: Magikarp에 몬스터볼 7개 연속 실패 후 — *"If 3+ balls fail in a row, VARY the timing (insert extra 'wait' presses between menu steps) - the catch landed right after doing this."*
- Opus 5.5도 작은 폴더로 목표·다음 단계를 계속 고쳐 쓰며 게임을 **클리어**했다.

### 3) 어떻게 시켜야 하나 — "무엇에 쓰는지"만 말하고 "어떻게"는 맡긴다

- CL-Bench 1.0: 기억 폴더가 있다는 **일반 안내만**으로도 Opus 4.7·Opus 5가 눈에 띄는 향상을 얻었다.
- **규칙을 주면 나빠진 사례**: "실패만 기록하라(record only failures)"는 규칙에서 **Opus 5와 Opus 4.7 모두 기억으로 얻던 향상의 상당 부분을 잃었다.** 강한 모델일수록 고정 규칙보다 **중요도 판단의 자유**가 효과적이다.
- 약한 모델엔 반대로 **구체적 절차**가 효과적: Sonnet 4.6에 "답하기 전에 기억 파일을 읽고, 가설을 명시적으로 검증하라"고 하자 점수가 **거의 2배**. Sonnet 5는 시키지 않아도 10번 중 9번 기억을 먼저 읽었다(4.6은 절반 미만).

### 4) 꿈질(dreaming) — 틀린 노트를 원본 기록과 대조해 고친다

- 기억은 **미래에 대한 예측**이다. 틀린 채로 쓰이거나 환경이 바뀌면 **드리프트**하고, 다음 세션이 그걸 믿는다.
- 사례(포켓몬 Mt. Moon): 포켓센터가 동쪽에 있다고 **잘못 적은 노트** 때문에 절벽으로 떨어져 되돌아오기를 3번 반복, 결국 "계속 반복하느니 멈추겠다"고까지 갔다. **꿈질로 세션 트랜스크립트와 대조해 노트를 고치자** 동굴로 되돌아가 다음 도시에 도착.
- **위키(wiki) 표현**: 꿈질로 주제별 페이지를 만들고 서로 링크해 **기억 지도**를 만든다.
  - Stainless 사내 문서 **약 350,000개 파일 ≈ 420M 토큰**, 질문 25개.
  - 꿈질 세션 2회 → 128회로 늘리자 성적 **13% → 48%**(채점 기준 충족률).
  - **검색 + 위키** 조합은 위키가 자라는 동안 54% → **61%**(검색만 쓸 때 53%). 위키만 쓸 때 최고 48%.
  - 검색+위키는 질문당 **약 20,000 토큰**을 절약.
- **비용 주의(원문)**: 꿈질은 컴퓨트를 쓴다. 모든 기억을 계속 검사하는 건 비현실적일 수 있으니 **바뀔 가능성이 큰 정보에 집중**하거나 **접근 빈도에 따라 주기를 조절**하라.

### 5) 한계

Anthropic이 **자기 모델**로 돌린 평가다(타사 모델 없음). 포켓몬은 장기 과제의 실패 기제를 보여주는 장난감이며, 결과를 일반화할 근거가 아니다. "기억이 좋다"는 결론보다 **"무엇을 남기면 낡고, 무엇이 루프를 만드는가"** 를 읽는 게 맞다.

## 에이전트 적용 방안

**A. 우리 기억 구조에 그대로 대응시킨다.**

| Anthropic | 우리 것 | 규칙 |
|---|---|---|
| `global.md` 대시보드 | `USER.md` + 현재 진행 작업 한 줄 | 목표·다음 단계·기억 사용 규칙만. 길어지면 대시보드가 아니라 창고가 된다 |
| `locations/`·`gameplay/` | `topics/*/TOPIC.md` | 전략·검증된 규칙·함정. **출처·검증일**을 페이지마다 |
| 세션 트랜스크립트 | `memory/history/`·`episodes/` | 꿈질의 **정답 원본**. 여기와 대조해 노트를 고친다 |
| 꿈질 | 주 1회 재검증 루틴 | 낡을 가능성 큰 주제(요금·API·일정)부터, 접근 빈도 높은 것 우선 |

**B. 저장 판단 3문**: ① 이걸 다음 턴에 도구로 다시 읽을 수 있나? → 그렇다면 저장하지 않는다(캘린더 오늘 일정, 택배 상태, inbox 개수). ② 내가(에이전트가) 추론해서 만든 것인가? → 규칙·계획·함정·선호만 저장. ③ 이 노트가 틀리면 어떤 루프가 생기나? → 생기면 **출처와 검증일을 반드시** 붙인다.

**C. "실패만 기록" 같은 규칙을 만들지 말 것.** Anthropic 실험에서 그 규칙이 향상을 깎았다. 대신 "무엇에 쓰는 기억인지"만 알려주고 선별은 판단에 맡긴다 — `MEMORY.md`류 지침에도 같은 원칙을 적용할 수 있다.

**D. 틀린 노트 = 루프.** Mt. Moon 사례는 우리 `topics/`에도 그대로 해당한다. 낡은 토픽 하나가 이후 모든 판단을 오염시킨다. 토픽 상단에 `검증일`을 두고, 꿈질 루틴에서 `history/` 원문과 대조해 **틀린 줄을 지우는 것**을 정식 단계로 넣어라.

**E. 위키 밀도가 검색 비용을 줄인다**: 질문당 20,000토큰 절감 사례는 "토픽 인덱스 + 상호 링크"를 유지할 이유다. 새 토픽을 쓸 때 **관련 토픽 2~3개를 링크**하고, 고아 토픽을 만들지 않는다.

**주의점**

- 벤더 자기 평가다. 수치(413/9, 13%→48%)를 우리 성능 기대치로 쓰지 말 것.
- 꿈질은 공짜가 아니다 — 매일 돌리면 비용이 리뷰 시간을 잡아먹는다.
- 기억을 "많이" 남기는 것이 안전해 보이는 유혹이 가장 위험하다(413개가 1배지).

## 참고 링크

**Threads 원문**
- @andrewdariuscom 기억 설계 (2026-11-08) — https://www.threads.com/@andrewdariuscom/post/DfcnWaZlcpW

**1차**
- Anthropic, The components of agent memory (2026-11-06) — https://www.anthropic.com/research/components-of-agent-memory
- 꿈질(Managed Agents) — https://platform.claude.com/docs/en/managed-agents/dreams
- 기억 도구 — https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- 컴팩션 — https://platform.claude.com/docs/en/build-with-claude/compaction
- CL-Bench — https://continual-learning-bench.com/news/cl-bench-1-0/
- 3자 재현·비판 — https://dev.to/frankchu/413-files-1-badge-i-re-ran-anthropics-memory-test-3epg (2026-11-07)

**이 아카이브의 연결 문서**
- 기억 계층(SSOT): [`agent-memory-ssot`](2026-12-02-agent-memory-ssot.md)
- 지식의 층위: [`knowledge-layers-learning-word`](2026-12-02-knowledge-layers-learning-word.md)
- 지식 그래프: [`knowledge-graph-relations`](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.9): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](2026-12-02-agent-memory-ssot.md) — 저장 위치(SSOT)의 다음 질문 — 그 한 곳에 무엇을 남길 것인가
- 🤝 함께 쓰기 (0.8): [지식의 네 층 — '학습'이라는 단어가 감추는 수명 차이](2026-12-02-knowledge-layers-learning-word.md) — 지식의 층위(수명)와 선별 기준은 한 세트
- 🤝 함께 쓰기 (0.7): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md) — 위키 밀도·상호 링크가 검색 비용을 줄인다 — 토픽 인덱스 운영과 같은 원리
- 🤝 함께 쓰기 (0.6): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 질문당 토큰 절감(위키+검색)은 입력 압축과 다른 절단면
- ↔️ 비교/대안 (0.5): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — 저장 위치의 다른 구현 — 이 문서는 위치가 아니라 '선별·유지보수' 규칙

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [지식의 네 층 — '학습'이라는 단어가 감추는 수명 차이](2026-12-02-knowledge-layers-learning-word.md) — 층위(이 문서)와 선별 기준(저 문서)은 한 세트 — 남는 것 중 무엇을 남길지
- 🤝 이 문서와 함께 쓰기 (0.6): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](../00-threads-automation-inbox/2026-12-14-hindsight-gbrain-learning-memory.md) — 413개 노트 1배지 vs 9개 4배지 — 학습 루프가 늘리기만 하면 선별이 무너진다는 기존 결론의 보강
- 🛡️ 이 문서를 안전장치로 참조함 (0.4): [Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25](../00-threads-automation-inbox/2026-12-05-contextual-retrieval-chunking.md) — 무엇을 기억할지 고르는 규칙과 무엇을 색인할지 고르는 규칙은 다르다

<!-- GRAPH_LINKS_END -->
