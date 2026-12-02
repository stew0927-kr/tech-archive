# 기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰

<!-- relations
relations:
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.7
    note: '기억은 한 곳(SSOT)' vs '마크다운 폴더를 공용 기억으로' — 메모리 토폴로지 양쪽 안
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md
    weight: 0.7
    note: 컨텍스트 예산을 아끼는 압축 계층 — 이 문서는 '무엇을 남길지'의 상위 규칙
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md
    weight: 0.7
    note: 서브에이전트 요약·오케스트레이터 패턴의 기억 처리 부분
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md
    weight: 0.7
    note: 실행 상태를 한 곳에 직렬화해 넘기는 실제 저장소(agent-inbox)
-->

**날짜** 2026-12-02 · **태그** `#agent` `#기억계층` `#SSOT` `#메모리` `#컴팩션` `#서브에이전트` `#컨텍스트엔지니어링` `#NOTES.md` `#Threads` `#옵시디언`

**한 줄** 역할별로 기억을 나누면 사람이 라우팅하는 미들웨어가 되고 요약이 숫자를 빼먹는다 → **쓰기(SSOT)는 한 곳, 읽기는 작업에 필요한 슬라이스(뷰)**, 그리고 서브에이전트 반환값에 `주장/근거/출처/확신도/미확인` 필드를 스키마로 고정한다 · **읽을 때** 에이전트를 역할별로 쪼갤지, 장기 작업에서 컨텍스트가 넘칠 때

## 원본 질문 & 캡처

2026-12-02 Threads 리서치(비로그인·읽기 전용) 중 **에이전트 아키텍처 4계층** 파트의 ② 기억 계층. 화면 캡처 없음.

**원문 스레드**

- `@kingezv` — 멀티에이전트 방 분리 반대 (2026-11-28경 · 태그 `옵시디언` · 좋아요 9) — **원문 게시글 링크 미확인** (`@martinjang_1983` 글의 '관련 스레드'에서 본문만 확인)
  - 인용: "AI를 회사 조직도처럼 재무 봇, 기획 봇, 일정 봇으로 쪼개고 매니저 봇을 두라는 글, 솔직히 직접 해보고 하는 얘긴지 모르겠다. 프로젝트든 에이전트든 역할별로 방을 갈라놓으면 내 손만 두 배로 바빠진다. … 중간에 매니저 봇을 끼우면 요약 전달하다 중요한 숫자부터 빼먹는다. … 내가 정착한 방식은 반대다. **내 맥락과 숫자는 옵시디언 한 곳에 모아두고** 계약 검토나 글쓰기 같은 매뉴얼만 파일로 나눠 그때그때 읽힌다. **기억하는 곳은 반드시 하나여야 한다. (SSOT)**"
- `@drk.park` — 직무별 페르소나 (2026-11-26경 · 좋아요 7) — https://www.threads.com/@drk.park/post/DgMJOmpiEhg
  - 인용: "기획·광고·상세페이지·고객 응대처럼 사람 팀에 있던 직무를 에이전트 하나에 하나씩 맡긴다. 직무마다 페르소나를 적는다. **어떤 경력의 누구인지, 무엇에 책임지는지, 무엇은 하지 않는지.** 에이전트 하나에 여러 직무를 몰아주지 않는다."
- `@yonghanjung`의 `.agent` 폴더(지시 계층 문서 참조) — 기억을 **에이전트 폴더 안**에 두는 방식. 반대로 `@kingezv`는 **에이전트 밖 한 곳**에 둔다. 두 안은 정면으로 충돌한다.

**대조 해석** — "방을 나누자"는 주장의 실제 내용은 **페르소나(책임·금지)를 나누자**는 것이고, 이는 **기억 저장소**를 나누자는 것과 다르다. `@kingezv`의 반론은 **기억 저장소**를 나누는 것에 대한 반론으로 한정해 읽어야 한다(그래서 이 문서는 저장소 쪽만 다룬다).

## 기술 핵심 요약

### 1) 컨텍스트는 유한 자원 — 장기 작업의 세 가지 처방

Anthropic은 컨텍스트 한계를 넘는 장기 작업에 대해 다음을 든다. — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

1. **compaction** — 대화를 요약해 새 컨텍스트로 재시작. Claude Code는 아키텍처 결정·미해결 버그·구현 세부는 보존하고 중복 도구 출력은 버린다.
2. **structured note-taking** — `NOTES.md` 같은 파일에 진행 상황을 밖으로 적어 두고 나중에 다시 불러온다("agentic memory").
3. **sub-agent architectures** — 서브에이전트는 수만 토큰을 탐색해도 **1,000~2,000토큰의 압축 요약만** 반환한다.

→ "무엇을 어디에 기억시키나"는 취향이 아니라 **토큰 예산 문제**다. 전부 한 컨텍스트에 넣으면 context rot, 전부 요약하면 숫자가 사라진다(`@kingezv`가 지적한 "매니저 봇이 숫자를 빼먹는" 현상이 정확히 이것).

### 2) "own your context"는 형식까지 내가 정하라는 뜻

표준 메시지 배열 대신 **XML/커스텀 객체로 압축해 한 메시지에 넣는 것**이 가능하고, 이렇게 하면 정보 밀도·오류 복구·민감정보 필터·토큰 효율을 동시에 잡을 수 있다. 또 **실행 상태(현재 단계·대기·재시도)와 업무 상태(무슨 일이 있었나)를 통합**해 직렬화하라고 권한다(Factor 5). — https://www.humanlayer.com/blog/12-factor-agents

→ SSOT 논쟁의 기술적 해법은 "방 하나"가 아니라 **"상태를 한 곳에 직렬화하고, 각 에이전트에는 그 상태의 뷰만 준다"**이다.

### 3) 서브에이전트 요약은 정보 손실이 설계된 기능이다

Anthropic의 멀티에이전트 리서치 시스템은 서브에이전트가 깊게 탐색하고 **요약만** 반환하는 구조로 단일 에이전트보다 큰 성능 향상을 봤다고 보고한다. 대신 **원본 숫자·인용·ID는 요약에서 빠질 수 있으므로**, 요약에 반드시 포함할 필드를 스키마로 고정해야 한다.

**요약 스키마(권장)**

| 필드 | 내용 |
|---|---|
| `claim` | 확인한 주장 한 줄 |
| `evidence` | 근거(문장·수치) — **숫자는 요약하지 말고 원문 값 그대로** |
| `source` | 링크·문서 ID |
| `confidence` | 확인 / 작성자 주장 / 추정 |
| `unknowns` | 확인하지 못한 것 |

### 4) 진단 — 같은 작업을 새 세션에서 다시

결과가 매번 다르면 기억이 파일에 없다는 신호다(지시 계층 문서의 `@haru_shorts` 테스트와 같은 원리). 기억 진단과 지시 진단은 같은 테스트를 공유한다.

## 에이전트 적용 방안

**결론: "기억은 한 곳, 읽는 창은 여러 개."**

- **쓰기(SSOT)는 한 곳**: `control-room`의 상태 저장소 + `memory/`(또는 옵시디언 볼트) 한 곳. 에이전트별로 기억을 따로 쓰게 하지 않는다.
- **읽기는 뷰로**: Neon/herdr 워커에는 전체 기억이 아니라 **작업에 필요한 슬라이스**(이번 주 결정, 해당 프로젝트 숫자, 금지 목록)만 주입. 이게 "역할방"의 장점(집중)만 가져오는 방법이다.
- **요약 스키마 고정**: 서브에이전트 반환값에 위 5필드를 강제(검증 계층의 평가셋과 같은 형식). 숫자는 요약하지 말고 **원문 참조 ID**로 넘긴다.

**바로 붙이는 순서(30분)**

1. **`AGENT.md`에 반환 스키마 블록을 박는다.** 서브에이전트를 띄우는 모든 스킬·훅이 같은 형식을 받게 하려면 지시문이 아니라 파일에 있어야 한다.

   ```yaml
   # AGENT.md > ## 서브에이전트 반환 계약
   반환은 아래 5필드 YAML 한 덩어리만. 필드가 비면 "미확인"으로 적는다.
   claim:      한 줄 주장
   evidence:   근거 문장·수치 (숫자는 원문 값 그대로, 반올림·요약 금지)
   source:     URL 또는 문서 ID (+ 확인 시각)
   confidence: 확인 | 작성자 주장 | 추정
   unknowns:   확인하지 못한 것 (없으면 [])
   ```

2. **compaction에 보존 목록을 명시한다.** 압축 프롬프트에 `"보존: 결정·미해결 오류·숫자·출처 ID / 버림: 중복 도구 출력"` 한 줄을 넣는다(Anthropic의 Claude Code compaction 기본 동작과 같은 방향). 숫자가 사라지는 사고는 대부분 이 한 줄이 없어서 난다.
3. **읽기 뷰를 호출 머리말로 제한한다.** 워커·서브에이전트를 부를 때 전체 기억을 붙이지 말고 `이번 작업에 필요한 결정 3개 + 해당 프로젝트 숫자 + 금지 목록`만 프롬프트에 넣는다. 뷰를 만들 때 SSOT에서 **복사**하지 말고 **참조 ID**로 가리킨다(사본이 생기면 그 순간 SSOT가 둘이 된다).

| 기억 종류 | 어디에 | 누가 읽나 | 주의 |
|---|---|---|---|
| 정체성·금지·출력 계약 | `AGENT.md`/`AUTONOMY.md` | 모든 실행 | 짧게. 비밀값 금지 |
| 결정·숫자·용어 정의 | SSOT 한 곳(상태 저장소/볼트) | 필요한 뷰만 | **숫자는 요약 금지** |
| 작업 진행 상황 | `NOTES.md`/`결정` 탭 | 해당 작업 | compaction 시 보존 대상 |
| 탐색 결과 | 서브에이전트 반환 | 메인만 | 1~2k 토큰 + 출처 필드 |

**주의점**

- **"한 곳"이 곧 "한 파일"은 아니다.** SSOT는 **쓰기 권한이 하나**라는 뜻이고, 파일은 목적별로 나눠도 된다(계약 매뉴얼·글쓰기 매뉴얼).
- **compaction은 조용히 숫자를 잃는다.** 압축 프롬프트에서 "보존할 것"을 명시하지 않으면 정확도가 떨어진다. Anthropic도 "recall을 최대화한 뒤 precision을 조인다"고 권한다.
- **역할별 방을 만들었는데 사람이 라우팅하고 있다면**, 그건 멀티에이전트가 아니라 **사람이 미들웨어**인 상태다(`@kingezv`의 지적). 라우팅은 코드(3단 라우팅)가 해야 한다.
- 외부 SaaS(Gmail·Drive 등)에서 파생한 요약을 이 SSOT에 무기한 쌓는 설계는 별도 규정 검토가 필요하다 — `2026-12-02-google-workspace-mcp-addendum.md`의 30일 보관·연결 해제 조항 참조.

## 참고 링크

**Threads 원문**
- `@drk.park` 직무별 페르소나 (2026-11-26경) — https://www.threads.com/@drk.park/post/DgMJOmpiEhg
- `@kingezv` SSOT 반론 (2026-11-28경) — **원문 링크 미확인**(관련 스레드에서 본문만 확인)

**공식 문서·글**
- Anthropic, Effective context engineering for AI agents — https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- HumanLayer, 12-Factor Agents (Factor 3·5·8) — https://www.humanlayer.com/blog/12-factor-agents

**이 아카이브의 연결 문서**
- 공용 기억 MCP: [`basic-memory-mcp`](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md)
- 입력 토큰 압축: [`headroom-token-compression`](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md)
- 비동기 상태 창구: [`async-agent-inbox-protocol`](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](../01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) — 실행 상태를 한 곳에 직렬화해 넘기는 실제 저장소(agent-inbox)
- 🤝 함께 쓰기 (0.7): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 서브에이전트 요약·오케스트레이터 패턴의 기억 처리 부분
- 🤝 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 컨텍스트 예산을 아끼는 압축 계층 — 이 문서는 '무엇을 남길지'의 상위 규칙
- ↔️ 비교/대안 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — '기억은 한 곳(SSOT)' vs '마크다운 폴더를 공용 기억으로' — 메모리 토폴로지 양쪽 안

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 3갈래 리서치 — 에이전트 4계층·MCP 도구·실무 자동화 (2026-12-02)](2026-12-02-threads-research-overview.md) — ② 기억 계층 상세

<!-- GRAPH_LINKS_END -->
