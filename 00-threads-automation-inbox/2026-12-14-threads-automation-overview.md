# 쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-10-unhobbling-agent-harnesses.md
    weight: 0.8
    note: 이번 창의 1번 흐름(덜어내기)은 12-10 문서가 세운 틀 — 이번 회차는 그 틀에 채점(ASSAY·/doctor)을 붙인다
  - type: synergy
    target: 2026-12-05-threads-automation-overview.md
    weight: 0.7
    note: 12-05 인덱스의 토큰·기억·무인 운영 갈래가 12-14에 각각 "수명주기·손실신고·사건 깨우기"로 성숙한 경로
  - type: synergy
    target: 2026-12-14-memory-lifecycle-tombstone-half-life.md
    weight: 0.7
    note: 이번 회차 메모리 갈래의 정본 — 툼스톤·반감기·주입 게이트
  - type: synergy
    target: 2026-12-14-long-run-wake-mcp-events-swarm.md
    weight: 0.7
    note: 이번 회차 장기 실행 갈래의 정본 — SEP-3415·재개·스웜·Codex 0.175.0
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.6
    note: 5문서를 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4에 걸쳐 있다
-->

**날짜** 2026-12-14 · **태그** `#Threads` `#자동화` `#리서치` `#인덱스` `#에이전트메모리` `#eval` `#컨텍스트비용` `#장기실행` `#개인비서` `#검증`

**한 줄** 2026-12-10 ~ 12-14 게시글 **67건**(상세 42 + 표 25)을 정리했고, 이번 창을 꿰는 흐름은 ① 하네스는 **더하기에서 덜어내기·비용 계량**으로 ② **eval이 독립 주제로 부상** ③ 메모리는 **저장에서 수명주기(폐기·감쇠·학습)** 로 ④ **도구 출력을 컨텍스트 밖으로**(손실을 신고하며) ⑤ **장기 실행·깨우기가 표준으로**(SEP-3415 Final·워크플로 재개) ⑥ 개인 비서 대중화(결제·본인인증 벽) — 이 중 신규성·재사용성이 높은 **5건만** 4섹션 문서로 편입했고, 같은 주제의 중복 3건·판매 콘텐츠 6계정·1차 미확인 12건은 **인덱스에만** 남겼다 · **읽을 때** 다음에 붙일 자동화를 고르기 전에 이번 2주가 어디로 움직였는지 한 장으로 볼 때, 편입 문서 5개 중 무엇부터 읽을지 정할 때

## 원본 질문 & 캡처

사용자 요청(2026-12-14): 2026-12-10 이후 Threads에서 AI 에이전트·하네스 사례를 다시 훑어 아카이브에 편입. 이 문서는 **이번 회차의 인덱스**다.

| 항목 | 내용 |
|---|---|
| 조사 시점 | 2026-12-14 03:10 ~ 04:0x KST |
| 수집 | ① `web_search` `site:threads.com` 한국어·영어·중국어·인도네시아어 **12회** ② 브라우저(로그인 `@junghyuck_09.27`) Threads 검색 `filter=recent` **3회**(최근 1~9시간) ③ 게시글이 가리킨 **1차 출처 직접 열람**(GitHub 저장소·공식 릴리스 노트·arXiv·공식 블로그) |
| 읽기 전용 | 좋아요·댓글·답글·리포스트·팔로우·북마크·글쓰기 **0건**. 브라우저는 조회만 하고 `browser_close`로 닫음 |
| 결과 | 고유 게시글 **67건**(상세 42 + 말미 표 25). 언어는 한국어 약 절반·영어 약 절반 + 중국어 2·인도네시아어 1 |
| 검증 | 1차 출처로 사실 확인 **21개 항목**, 게시글 주장만 있는 **12개 항목**, 게시글과 1차 출처가 **어긋난 3건** |
| 원자료 | `downloads/threads-agent-search-2026-12-14.md`(저장소 밖 작업 폴더) |

**한계(그대로 남긴다)** — ① Threads 검색은 질의당 5~8건으로 얇고 오래된 글이 섞인다 ② 조회·좋아요 수는 비로그인·`web_fetch` 페이지에서 보이지 않아 **대부분 미확인** ③ 일부 글은 프로필에서만 확인돼 permalink가 프로필 URL ④ 답글은 접혀 전부 읽지 못한 경우가 있다 ⑤ 게시글 본문 일부는 검색 결과 스니펫만 봤다(본문 표시가 있는 곳은 인용했다).

## 기술 핵심 요약

### 1) 이번 창의 흐름 6가지

1. **하네스는 "더하기"에서 "덜어내기"로** — Anthropic 「Unhobbling Agent Harnesses」(12-08)가 12/09~12/14 사이 4개 계정으로 번역·재해석되며 확산. 실무자의 질문이 "무엇을 넣을까"에서 "**무엇이 비용인가**"로 바뀌었다.
2. **eval이 새 주제로 부상** — ASSAY(하네스 편집을 실패 지점에서 페어 테스트), "verification loop", "measurable autonomy", Evals 책 요약. **하네스를 고치는 행위 자체를 측정 대상**으로 삼는 글이 12/10 하루에 몰렸다.
3. **메모리는 "저장"에서 "수명주기 관리"로** — PostgreSQL 툼스톤·반감기 감쇠(post-graph-rag), 세션에서 배우는 메모리(Hindsight), Hermes 전용 7계층(memory-os), 크로스툴 마크다운 공유(GBrain). "무엇을 기억하나"보다 **"무엇을 폐기·감쇠시키나"** 가 논점.
4. **도구 출력을 컨텍스트 밖으로** — Context Mode(샌드박스 + SQLite FTS5, 중앙값 99.4% 감소), Pithio(로컬 압축 + handle 복구). 11월의 headroom·LLMLingua 계열이 **플러그인 제품**으로 성숙.
5. **장기 실행·깨우기(events) 표준화** — MCP Events(SEP-3415, Final)와 브리지 Wakeshift, Claude Code 워크플로 재개(v2.1.345), Hermes 1.0 subagent auto_resume. "**멈춘 작업을 다시 시작**"이 제품 기능으로 들어왔다.
6. **개인 비서의 대중화** — Claude Duet 정식 출시(12/10, 주 $500 크레딧), Gemini agent 전 세계 롤아웃(12/09), 메타 뮤즈 한국 상륙(12/10). 한국어 후기는 대체로 "**결제·본인인증에서 막힌다**"는 같은 벽을 보고한다.

### 2) 편입 문서 5건 + 이 인덱스

| 문서 | 담은 것 | 검증 상태 | 읽는 순서 |
|---|---|---|---|
| [기억 수명주기 — 툼스톤·반감기·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) | post-graph-rag(arXiv 2612.14093): 삭제 대신 UPDATE 툼스톤, 반감기 trust 90/salience 14/relevance 30일, pre-top_k 2.64배, **하드 억제 100%→28.6%**, 97.44% = 76/78 vs baseline 96.2% · memory-os: 주입 게이트·비밀 마스킹·README-코드 대조 | 논문 ✅·memory-os README ✅·**독립 재현 없음** | 1 |
| [Hindsight·GBrain — 학습하는 기억](2026-12-14-hindsight-gbrain-learning-memory.md) | 세션 시드·reflect 주입·자동 retain·per-repo 뱅크(72,497★, MIT, 설치 `@` 스코프 정본) · gstack/GBrain: 평문 마크다운 공유, PGLite 기본, **레포별 신뢰 3단** | 저장소 ✅·설치 명령 **게시글 오류 교정**·LongMemEval SOTA **주장** | 2 |
| [Pithio·Context Mode — 손실 자기신고](2026-12-14-pithio-context-mode-loss-disclosure.md) | 3레벨(`lossless`/`repeats only`/`focused`)+handle 헤더, `more`/`grep`/`q`, `audit`, 7일·500MB·비밀값 미저장 · FTS5·Code Mode·99.4%·**ELv2**·Node 24.15+ | 저장소 ✅·6하네스 지원 **미확인** | 3 |
| [ASSAY — 하네스 편집 채점](2026-12-14-assay-harness-eval-verification-loop.md) | 페어 ON/OFF 2회·rescue/regression/no-change·게이트(P≥0.9·이득>0·상태≥4·홀드아웃 P≥0.9)·4벤치 평균 +5.6 · `/doctor` 실측(미사용 스킬 16개 ≈ 2k 토큰/세션, 미로그인 커넥터 17개, 승인 전 무변경) · measurable autonomy 5문 | arXiv ✅·공식 문서 ✅ | 4 |
| [시간이 아니라 사건으로 — MCP Events·재개·스웜](2026-12-14-long-run-wake-mcp-events-swarm.md) | SEP-3415(3모드·cursor·truncated·at-least-once·**Tasks와의 구분**)·Wakeshift(위장 금지) · CC v2.1.345 `p` 재개·Hermes 48h/32개/360분/2회·모호한 호출 금지 · herdr-swarm-kit **2h24m/136 posts**·보드 버전 쓰기 · **Codex 0.175.0 제거** | 스펙·릴리스·README ✅ | 5 |
| **이 문서** | 67건 지도·교차 결론·미확인·다음 순서 | — | 0 |

### 3) 게시글과 1차 출처가 어긋난 3건 — 그대로 믿으면 안 되는 것

| # | 게시글 | 1차 출처 | 처리 |
|---|---|---|---|
| 1 | Context Mode "무료"(MIT로 읽힘) | README는 **ELv2(source-available)** — free forever지만 오픈소스 아님 | 문서 §2-3에 경고로 넣음 |
| 2 | `npx vectorize-io/hindsight-coding-agents install all` | 정본 **`npx @vectorize-io/hindsight-coding-agents install all`**(스코프 누락), 저장소도 `vectorize-io` → `hindsightai`로 이전 | 문서에 정본 표기 |
| 3 | post-graph-rag "97.44%" | 정확한 수치이나 **baseline 96.2%(75/78) 대비 +1.3점**. 진짜 결론은 **하드 억제가 역사 질문을 100→28.6%로 붕괴** | 문서에 비교·붕괴 수치 함께 |

### 4) 편입하지 않은 것과 이유

| 대상 | 이유 |
|---|---|
| @geumverse_ai·@sdusteric·@its_sarvagyaaa의 Unhobbling 정리(A-1·A-2) | 기존 [2026-12-10-unhobbling-agent-harnesses](2026-12-10-unhobbling-agent-harnesses.md)가 44티켓 한계까지 더 정밀 |
| @aaron_place_h 한국어 재정리(A-3) | tistory 2차 정리(원문 미열람)·새 기술 내용 없음 — **확산 지표**로만 기록 |
| @ariacodez ECC 320K(F-1) | 기존 [2026-12-12-everything-claude-code-ecc](../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md)가 더 깊다 |
| Duet $500 크레딧·Gemini agent·뮤즈 후기(G-2·G-3) | [07-claude-duet-and-muse](../07-claude-duet-and-muse/2026-12-12-duet-vs-muse-architecture.md) 계열이 12/10 이후 정황까지 이미 다룸 |
| 판매·유도 콘텐츠(@miki__7018 세팅팩·@n9.lab 42스킬·@leadgenman·@jakeflavin·@she_explores_data·@ai.tool.log) | 설치 명령 형식만 참고, **문서화하지 않음** |
| 1차 미확인 제품(@everydev.ai lpm·Mira·mcpmount, @opcodey Agent Hub, @ivanusto Mitosis, @choi.openai Solvai, @beinginvested 저장소 20개 등) | §5에 "미확인 후보"로만 남김 — 필요해지면 한 문서로 묶는다 |

### 5) 1차 확인 실패 — 인용하면 안 되는 값 12개

Cloudflare "7,245 bugs / 145 repos"(README 미발견) · Gemini agent "Knowledge Catalog 정확도 4배·토큰 75% 절감" · Claude Duet "확인 질문 1/3 감소" · Hermes "프롬프트 캐싱 비용 최적화"(릴리스 노트는 "cache warm only while that saves you money") · Codex `/dot`·Primary Dots · Claude Desktop 맥 베타 "채팅+코드 통합"(공식 발표 없음) · Solvai(4h30m·371문제·6차례) · 셋톡(5일 2,000명) · Vooy 기능 · 쌀먹 시스템 수치(6,466원·29건) · Mitosis 2.8.1 · Superpowers 335K. **공통점**: 제품 자체 소개 글의 수치이거나 2차 인용이다.

### 6) 교차 결론 — 67건을 꿰는 6문장

1. **값은 "덜어낸 것"에서 나오지만, 덜어낼지 정하는 것은 측정이다.** `/doctor`(미사용 스킬 16개 ≈ 2k 토큰/세션)와 ASSAY(δ on/off 페어)가 같은 주에 나왔다. 감사는 문장(정적)과 비용(실측) **양쪽**에서 해야 한다.
2. **"토큰을 아낀다"는 여전히 네 가지 다른 일이다** — 캐시 재사용·아예 안 보냄·압축·도구 출력의 외부화. 이번 회차의 새 축은 **압축이 손실을 신고하는 계약**(Pithio)이다. 신고 없는 압축은 조용한 손실이다.
3. **기억에서 중요한 것은 저장이 아니라 폐기·감쇠·학습이다.** 툼스톤(지우지 않고 표시), 반감기(신호별), 게이트(내용어 없으면 주입 금지), 학습 루프(Hindsight)가 각각 다른 층을 맡는다. **덮어쓰기는 역사 질문을 죽인다**(100→28.6%).
4. **"끝났다"를 아는 두 방법** — 시간(폴링·크론)과 사건(Events). 표준(SEP-3415)은 Final이지만 클라이언트가 없어 **브리지 비용**을 함께 계산해야 한다. 내가 시킨 일은 Events가 아니라 Tasks·저널로 판정한다.
5. **병렬화·스웜은 공짜가 아니다.** herdr 실행 증거는 "된다"를 보여줬지만, LOrE(오케스트레이터 훈련)와 병렬화의 멱법칙 주장은 "조율된 단일 에이전트가 대개 더 연산 효율적"이라 말하고, FDE 사례는 "**중요한 결정은 내가**"로 끝난다. 우리 `ask_hard_to_undo`와 같은 결론이다.
6. **스타 수·벤치마크·모델 세대는 근거가 아니다.** 이번 창에만 Opus 5.5·Sonnet 5.5·Fable 5.2·Gemini 4 Neon/Argon/Hydrogen·GPT-6.1 Sol이 등장했다. "**하네스 설정은 모델별 산출물**"이 더 중요해졌다.

## 에이전트 적용 방안

### A. 이번 회차 산출과 인박스 상태

- `00-threads-automation-inbox/` **67문서** = 2026-12-03 16 + 2026-12-04 17 + 2026-12-05 27 + 2026-12-10 1 + **2026-12-14 6**. 이번 회차는 12-14 5문서와 이 인덱스를 더했다.
- 편입 원칙: **00번 폴더 안에서만** 작업한다(사용자 지시 2026-12-06). `01-` 이상 문서 본문은 건드리지 않고 관계만 그래프로 잇는다.

### B. 다음 순서 (0원 → 작은 실험 → 설계 검토 → 원칙)

| 순위 | 무엇 | 비용 | 되돌리기 | 근거 문서 |
|---|---|---|---|---|
| 1 | `claude update` 후 **`/doctor`** 1회 → 미사용 스킬·커넥터 비용 기록 | 0원 | 쉬움(아무것도 안 바꿈) | ASSAY |
| 2 | `grep -rn "codex cloud" scripts/ .github/workflows/` + `grep -rn "codex apply" …` 로 노출 확인 후 CLI 핀 | 0원 | 쉬움 | 장기 실행 §5 |
| 3 | **`output-guard` 헤더에 손실 레벨·handle 1줄**(부품 1개 + 픽스처) | 0원 | 쉬움 | Pithio |
| 4 | **메모리 원칙 2줄** — ① 덮어쓰지 말고 표시·감쇠 ② 내용어 없는 기억은 주입하지 않음 | 0원 | 쉬움 | 기억 수명주기 |
| 5 | **ASSAY 축소 실험 1건** — 실패 하나·δ 하나·on/off 2회·원장 기록 | 0원 | 쉬움 | ASSAY |
| 6 | **사건 트리거 검토** — `scheduled-actions` 폴링 주기 vs Wakeshift 브리지 비용 비교 | 상시 프로세스 | 보통 | 장기 실행 |

### C. 지금 단계에서 하지 말 것

1. post-graph-rag를 그대로 도입(PostgreSQL 18·단일 저자·독립 재현 없음) — **원칙만**.
2. Context Mode 설치(ELv2·Node 24.15+·샌드박스 중복) — **Code Mode 발상만**.
3. MCP Events를 "지원된다"고 가정해 붙이기 — 클라이언트 미지원.
4. 스타 수(72K·38K·322K·335K)를 품질 근거로 인용.
5. 게시글의 설치 명령·수치를 1차 출처 확인 없이 복사.
6. 판매용 세팅팩·미확인 제품 6종을 문서로 승격.

### D. 남은 미확인 목록

① Cloudflare "145 repos 7,245 bugs"의 원 출처(별도 블로그로 보임) ② Gemini agent "Knowledge Catalog 4배/75%" ③ Duet "1/3 감소"의 측정 근거 ④ Hermes 프롬프트 캐싱 절감폭 ⑤ Codex `/dot` ⑥ Claude Desktop 맥 베타 통합(공식 발표) ⑦ @omarsar0의 "병렬화 멱법칙" 논문 원문 ⑧ Pithio 6하네스 지원 문장 ⑨ Hindsight LongMemEval SOTA 독립 재현 ⑩ herdr 모델명(Opus 5.5·Sonnet 5.5·Haiku 5.5·GPT-6.1 Sol·Gemini 4 Neon)의 실제 접근 경로 ⑪ 셋톡·Vooy·쌀먹 수치 ⑫ 이번 창 신모델 명칭(Fable 5.2·gpt-6-luna)의 공식 출처.

## 참고 링크

**원자료(저장소 밖)** — `downloads/threads-agent-search-2026-12-14.md` (67건 상세·검증 기록)

**이번 회차 편입 문서**
- [기억 수명주기 — 툼스톤·반감기·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md)
- [Hindsight·GBrain — 학습하는 기억](2026-12-14-hindsight-gbrain-learning-memory.md)
- [Pithio·Context Mode — 손실 자기신고](2026-12-14-pithio-context-mode-loss-disclosure.md)
- [ASSAY — 하네스 편집 채점](2026-12-14-assay-harness-eval-verification-loop.md)
- [시간이 아니라 사건으로 — MCP Events·재개·스웜](2026-12-14-long-run-wake-mcp-events-swarm.md)

**1차 출처(공통)**
- Anthropic/Lance Martin, Unhobbling agent harnesses — https://claude.dev/blog/unhobbling-agent-harnesses/
- MCP Events SEP-3415 — https://modelcontextprotocol.io/seps/3415-events-extension · Wakeshift — https://wakeshift.ai/mcp-events
- Claude Code v2.1.345 — https://github.com/anthropics/claude-code/releases/tag/v2.1.345 · `/doctor` — https://code.claude.com/docs/en/skills
- post-graph-rag — https://arxiv.org/abs/2612.14093 · ASSAY — https://arxiv.org/abs/2612.17171 · LOrE — https://arxiv.org/abs/2612.13552 · EffiMem — https://arxiv.org/abs/2612.08451
- Hindsight — https://github.com/hindsightai/hindsight · memory-os — https://github.com/ClaudioDrews/memory-os · Context Mode — https://github.com/mksglu/context-mode · Pithio — https://github.com/allenjoseph05/pithio
- herdr-swarm-kit — https://github.com/MomoChenisMe/herdr-swarm-kit · ooz — https://github.com/jb41/ooz · Hermes v1.0 — https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0
- Codex CLI 0.175.0 — https://github.com/openai/codex/releases/tag/rust-v0.175.0 · gstack/gbrain — https://github.com/garrytan/gstack · https://github.com/garrytan/gbrain

**이 아카이브의 연결 문서**
- 전 회차 인덱스 — [threads-automation-overview (2026-12-05)](2026-12-05-threads-automation-overview.md) · [2026-12-04](2026-12-04-threads-automation-overview.md) · [2026-12-03](2026-12-03-threads-automation-overview.md)
- 앞선 리서치 인덱스 — [threads-research-overview](../00-threads-inbox/2026-12-02-threads-research-overview.md)
- 적용 순서 — [agent-architecture-roadmap](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [하네스는 덜어낼 때 빨라진다 — Anthropic 안티패턴 9종·감사 명령 2개, 그리고 44티켓 벤치마크의 한계](2026-12-10-unhobbling-agent-harnesses.md) — 이번 창의 1번 흐름(덜어내기)은 12-10 문서가 세운 틀 — 이번 회차는 그 틀에 채점(ASSAY·/doctor)을 붙인다
- 🤝 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 12-05 인덱스의 토큰·기억·무인 운영 갈래가 12-14에 각각 "수명주기·손실신고·사건 깨우기"로 성숙한 경로
- 🤝 함께 쓰기 (0.7): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](2026-12-14-long-run-wake-mcp-events-swarm.md) — 이번 회차 장기 실행 갈래의 정본 — SEP-3415·재개·스웜·Codex 0.175.0
- 🤝 함께 쓰기 (0.7): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — 이번 회차 메모리 갈래의 정본 — 툼스톤·반감기·주입 게이트
- 🤝 함께 쓰기 (0.6): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 5문서를 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4에 걸쳐 있다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — 2026-12-14 조사 67건 오버뷰의 평가(eval) 갈래
- 🤝 이 문서와 함께 쓰기 (0.6): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](2026-12-14-hindsight-gbrain-learning-memory.md) — 2026-12-14 조사 67건 오버뷰의 메모리 갈래
- 🤝 이 문서와 함께 쓰기 (0.6): [시간이 아니라 사건으로 깨우고, 멈춘 작업은 이어서 — MCP Events(SEP-3415)·재개 기능, 스웜 실행 증거, Codex 0.175.0 파괴적 변경](2026-12-14-long-run-wake-mcp-events-swarm.md) — 2026-12-14 조사 67건 오버뷰의 장기 실행·오케스트레이션 갈래
- 🤝 이 문서와 함께 쓰기 (0.6): [기억은 지우지 말고 표시하고 감쇠시킨다 — PostgreSQL 툼스톤·반감기 신호·주입 게이트](2026-12-14-memory-lifecycle-tombstone-half-life.md) — 2026-12-14 조사 67건 오버뷰의 메모리 갈래
- 🤝 이 문서와 함께 쓰기 (0.6): [압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)](2026-12-14-pithio-context-mode-loss-disclosure.md) — 2026-12-14 조사 67건 오버뷰의 컨텍스트·토큰 갈래

<!-- GRAPH_LINKS_END -->
