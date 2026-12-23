# 에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성

<!-- relations
relations:
  - type: depends_on
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 1.0
    note: Phase 2 두뇌·라우팅 설계의 원문
  - type: depends_on
    target: 2026-11-29-herdr-and-orca-strategy.md
    weight: 1.0
    note: Phase 1 작업대(herdr) 선택의 근거
  - type: depends_on
    target: 2026-11-29-async-agent-inbox-protocol.md
    weight: 0.9
    note: Phase 3 협업 창구 규약
  - type: depends_on
    target: ../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md
    weight: 0.9
    note: Phase 0 기반 인스턴스 확보 절차
  - type: depends_on
    target: 2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.8
    note: Phase 3 경계 자율성 설계
  - type: depends_on
    target: 2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: Phase 3 강제 계층(훅)의 원문
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md
    weight: 0.7
    note: Phase 3 선택 항목 — 한도 소진 폴백 스위치
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: Phase 4에서 MCP로 연결할 실무 파이프라인
-->

**날짜** 2026-11-30 · **태그** `#로드맵` `#phase` `#agent` `#Hermes` `#herdr` `#control-room` `#agy` `#Neon` `#agent-inbox` `#Dryforge` `#shorts-pipeline` `#OracleCloud` `#MCP`

**한 줄** 오라클 서버(Phase 0) → herdr·Hermes·control-room 24시간 작업대(1) → `BrainAdapter`+Groq 라우터+`agy` Neon(2) → agent-inbox·훅·Dryforge 안전망(3) → shorts-pipeline MCP(4) 순으로 붙이고, **Phase 2는 PC만으로 Phase 1보다 먼저 할 수 있다** · **읽을 때** 클로드·에이전트가 "지금 무엇을 어떤 순서로 붙일지" 정할 때, 계획서에 단계를 넣을 때

> **2026-12-01 약관 개정 반영**: 구글이 Antigravity 6조를 고쳐 수정하지 않은 `agy`를 헤드리스·ACP·다른 하네스의 하위 에이전트로 부르는 것이 허용됐다. 이 로드맵의 `BrainAdapter → agy`, Groq 라우터 → Neon, herdr-mcp로 `agy` pane 지휘, 서버 `agy` 상시 가동은 모두 허용 범위다. 금지는 Hermes 모델 공급자를 `agy`로 교체, 우리 코드가 `agy`를 원본 모델 프록시로 돌리기, 자격 증명 복사, 구독 공유. 기준: [`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md).

## 원본 질문 & 맥락

"지금 내가 개발하는 에이전트 환경에 붙일 기술들을 몇 개 의논했는데 당장에 계획에 넣어서 순서를 알아야 하니까, 이것들을 나중에 클로드한테 전달했을 때 쉽게 파악할 수 있도록 해줘"(2026-11-30 10:40).

이 문서는 2026-11-27 ~ 11-30에 나눈 설계를 **한 장의 순서표**로 합친 것이다. 각 항목은 근거 문서를 달았고, 상태는 2026-11-30에 저장소·대화로 확인한 값이다. **이 문서 하나만 읽고 착수할 수 있게** 쓰되, 세부 구현 규칙은 링크된 원문을 따른다.

## 1) 한 장 요약

```
[폰: 피클 앱 / 텔레그램]                         ← 지시·승인은 사람이
        │
        ▼
[Phase 2 두뇌] control-room 백엔드 (PC, FastAPI)
   ├─ 앞단: 무료 Groq 라우터 (3단: 코드 하드룰 → Groq 라벨 → 자동 에스컬레이션)
   ├─ BrainAdapter ── LocalSessionAdapter ── agy -p / stream-json  (Gemini 4 Neon, PC 로컬 세션)
   └─ /mcp · /mcp-agenda  (LMS·일정·작업·결정 도구)
        │
        ├── Delta: Phase 3 안전망 ── agent-inbox/ (inbox/{hodu,hermes,any}, git mv+push 선점)
        │                            ├─ 하트비트 15~30분(로컬 DB) → 1시간 무소식 = blocked
        │                            └─ 3시간+ 생존 = 결정 탭 판단 카드
        ▼
[Phase 1 작업대] herdr TUI (PC·오라클 동일 버전) ── pane: claude CLI(구독) · agy · codex
        │                                            herdr-mcp: prompt_agent / wait_agent / read_pane
        ▼
[Phase 1 24h 워커] 오라클 Ubuntu (systemd 자동 기동): Hermes(텔레그램) + control-room 백엔드·DB
        │
        ▼
[Phase 4 실무] shorts-pipeline MCP 6종 (create_project·update_scene·hook_chips·tts_sync·render_video·get_status)
```

| Phase | 목표 | 선행 | 끝났다고 판정하는 증거 | 상태(2026-11-30) |
|---|---|---|---|---|
| **0 기반** | 오라클 무료 A1 + Windows PC + 이 아카이브 | — | 공인 IP로 SSH 접속 성공 · `systemctl` 동작 | 🔴 **A1 미확보(미확인)** / PC·아카이브 ✅ |
| **1 작업대·24h** | herdr 통일, Hermes·control-room 상시 가동 | 0(서버 부분) | 재부팅 후 자동 복귀 로그 · SSH 끊김에도 pane 유지 | 🟡 PC 쪽 착수 가능, 서버 대기 |
| **2 두뇌·라우팅** | `BrainAdapter` + Groq 3단 라우터 + `agy` Neon | **PC만 있으면 됨** | 원문 패스스루 로그 · 3단 라우팅·에스컬레이션 로그 · 한도 소진 폴백 로그 · 어댑터 계약 테스트 4종 통과 | 🟡 설계 확정, 코드 미착수 |
| **3 협업·안전망** | agent-inbox + 훅 + Dryforge | 1(herdr) + 2(두뇌) | 동시 claim 1건만 성공 · 승인 없는 PR 생성 차단 로그 · 결정 카드 3버튼 | ⚪ 설계 확정, 미착수 |
| **4 실무 연결** | shorts-pipeline MCP 6종 | 2(MCP 도구 노출) · 3(승인 창구, 선택) | 대시보드→MCP→`story.json` 생성·렌더 `done`+mp4 경로 | ⚪ 도구·문서 준비됨(`cb779c0`), 연결 미착수 |

## 2) Phase 0 — 기반

- [x] **오라클 무료 계정·MFA**: 2026-11-28 KB `노리2` VISA로 가입, 11-29 Google Authenticator OTP(`JUNHYUCK's Phone-2`) 등록. 홈 리전 `Japan Central (Osaka)`. → [`oracle-signup-card`](../05-infra-and-device/2026-11-28-oracle-signup-card.md)
- [ ] **A1 인스턴스 확보(2 OCPU·12GB, Ubuntu 24.04 LTS, 50GB 부트)**: `Out of capacity`(AD-1) 때문에 `C:\Users\PC\retry_oci.py`가 95초 간격으로 재시도. **2026-11-29 19:26까지 성공 미확인**, 11-30 09:08 바탕화면 바로가기(`오라클 서버 잡기.lnk`)까지 안내. → [`oracle-a1-retry-script`](../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md)
  - 완료 증거: 스크립트가 `break` 후 공인 IP·SSH 키를 출력하고, `ssh ubuntu@<IP>`가 붙는다.
  - **주의**: PC가 잠들거나 PowerShell 창을 닫으면 재시도가 끝난다. 서버가 급하면 오라클 **Cloud Shell**에서 돌리는 편이 PC 상태와 무관하다(원문 '장기 실행' 항목).
- [x] **Windows PC 환경**: `DESKTOP-VSUS8FH` — Hermes(텔레그램) + `control-room`(`127.0.0.1:8000`) + Hermes API 서버(`127.0.0.1:8642`, `resume.py`).
- [x] **이 아카이브 연동**: `stew0927-kr/tech-archive` 48문서·6카테고리·문서 관계 55개. 클로드가 읽는 진입점은 `CLAUDE.md` → `README.md` §상황별 인덱스, 문서끼리의 선행·대체·안전장치 관계는 각 문서 `relations`/`GRAPH_LINKS`와 루트 `GRAPH.json`. → [`knowledge-graph-relations`](2026-11-30-knowledge-graph-relations.md)
- [ ] **서버 초기 보안·유휴 방지 세팅**(서버 확보 후): 방화벽·fail2ban·자동 업데이트, 유휴 회수 회피(메모리 20% 이상 상시 점유 또는 매일 1시간 반 CPU 25%), Cloudflare Tunnel/Tailscale로 공인 IP 숨김. → [`oracle-free-tier-risks`](../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md)

**의존성**: Phase 1의 '오라클 쪽' 항목 전부가 이 Phase의 A1 확보에 걸린다. **A1이 안 잡히면 Phase 1은 PC 항목만** 진행한다.

## 3) Phase 1 — 작업대 & 24시간 워커

- [ ] **herdr 도입**: **`Herdr TUI`**(`herdr.dev/tui`, `herdrdev/herdr`)로 통일. **PC와 오라클에 같은 버전**을 깐다. 데스크톱 앱 `herdr-app`은 `herdr-core` 기반 별도 프로그램으로 **TUI와 세션을 공유하지 않으므로** 이 단계에서 쓰지 않는다. Orca는 1차에서 제외(필요해지면 재검토).
- [ ] **Hermes 통합**: `herdr integration install hermes` → Hermes 홈에 `herdr-agent-state` 플러그인 설치 + `config.yaml`의 `plugins.enabled` 등록 → Hermes 재시작. 세션 ID 보고가 되면 서버 재시작 뒤 `hermes --resume <id>`로 같은 세션에 다시 붙는다.
- [ ] **자동 기동(`systemd`)**: Herdr TUI·Hermes·control-room 백엔드를 유닛으로 등록. **재부팅·`herdr-core` 정지 뒤에는 Herdr이 에이전트를 자동 재시작·작업 재개하지 않으므로**(pane은 같은 폴더의 셸로 돌아옴) 이 유닛이 유일한 복구 장치다.
- [ ] **control-room 24시간 가동**: 백엔드+DB(로컬 SQLite) 상시. 로컬 하트비트 파일은 그 서버에서만 보이므로 **판정 스크립트도 같은 기기**에 둔다.
- [ ] **원격 접속**: 폰에서 쓰려면 Tailscale(사설) 또는 Cloudflare Tunnel. 공인 IP 노출 금지.
- 완료 증거: `systemctl status`로 3개 유닛 active, 재부팅 1회 후 자동 복귀 로그, SSH를 끊어도 `herdr` pane의 `claude` 세션이 살아 있음.

**의존성**: 서버 항목은 Phase 0의 A1. **PC 쪽 herdr 설치·버전 통일·Hermes 통합은 서버 없이 지금 가능**하다.

## 4) Phase 2 — 두뇌 & 라우팅 (`BrainAdapter`)

- [ ] **`agy` 준비**: Google AI Pro(학생 할인 월 7,300원) 결제 후 **`agy`(Antigravity CLI)** 설치·**대화형 1회 로그인**(헤드리스는 이 캐시 자격증명을 쓴다). `gemini` CLI는 2026-06-18부로 Pro/Ultra·무료 로그인 지원이 끝나 **쓰지 않는다**. **체험(trial) 구독이면 Neon이 안 보일 수 있으니 유료(paid) 상태인지 먼저 확인**한다.
- [ ] **모델·강도 고정**: 기본 `--model gemini-4-neon --effort medium`. `high/xhigh`는 한도 소진이 빨라 **오케스트레이션 판단에는 쓰지 않는다**. 모델명은 설정값으로 두고 하드코딩하지 않는다(2026-11-30부로 Argon·3.8 Flash·GPT-OSS-120b·Claude 4.6 은퇴).
- [ ] **`/mcp` 연결**: `agy mcp add --type http …`(또는 stdio)로 `control-room`의 `/mcp`·`/mcp-agenda`를 등록. `control-room`은 **Bearer 토큰 필수**이므로 `--header "Authorization: Bearer …"`가 필요하고, **그 토큰이 `mcp_config.json`에 평문으로 남는다** → 저장소 밖 경로·좁은 파일 권한·재발급 가능한 토큰.
- [ ] **`BrainAdapter` 인터페이스**: `ask/stream/close` 3개만 노출하고 `agy`의 명령·플래그·출력 파싱은 `LocalSessionAdapter` 안에 가둔다. **UI·DB·`/mcp`·라우터는 어댑터를 모른다.**
- [ ] **`LocalSessionAdapter`**: `agy --input-format stream-json --output-format stream-json` **프로세스 하나를 유지**하며 턴을 밀어 넣는다(매 턴 `-p` 재기동보다 빠르고 "한 세션 한 작업" 제약을 지킨다). `conversation_id`를 `session_id`로 저장.
- [ ] **앞단 Groq 라우터**: `{"route":"groq|hydrogen|neon","reason":"…"}` **한 줄 JSON**만 뽑는다(토큰·지연 최소). 잡무는 Groq(`gpt-oss-120b`·`qwen3.8-27b`, 모델당 하루 1,000회) 또는 `gemini-4-hydrogen` 무료 티어가 직접 답한다. 3단 구조에서는 분류기에 **`simple`/`neon` 두 값만** 묻고, 어느 무료 모델이 답할지는 백엔드가 정한다(아래 항목).
- [ ] **3단 라우팅·에스컬레이션(2026-11-30 확정)**: 프롬프트 제약만으로는 Groq이 원문을 요약·왜곡하거나 임의로 처리할 수 있으므로, **원문 전달·문단속은 Python 코드, 유연한 예외 판단만 Groq**에 맡기는 3단으로 짠다. 근거·계약: [`gemini-neon-dashboard-orchestrator`](2026-11-29-gemini-neon-dashboard-orchestrator.md)의 「2026-11-30 보강 ②」 절.
  - **1차 · Python 하드 룰(무조건 직행)**: `/neon` 접두어, 코드 수정·파일 쓰기·일정 쓰기·삭제·결제·발송 키워드, **바로 직전 턴이 Neon**인 경우 → Groq을 거치지 않고 원문 그대로 `agy`로.
  - **2차 · Groq 문맥 분류(라벨만)**: 1차에 안 걸린 자연어만 읽고 `{"route":"simple"|"neon"}` 한 줄만 반환. Groq에 재작성·전달 권한을 주지 않고, `neon`이면 백엔드가 보관한 **원본 입력 그대로** 패스스루.
  - **3차 · 자동 에스컬레이션 + UI 버튼**: `simple`로 처리하다 도구 부족·예외가 나면 추측·생성을 멈추고 `escalate: true`만 반환 → Python이 보관 원문을 Neon으로 재전송. 응답 하단에 **`[Neon으로 다시 묻기]`** 버튼(1클릭 재질의).
  - **주의**: 쓰기 도구가 이미 실행된 턴의 재전송은 중복 실행 위험이 있으니 쓰기는 1차 하드룰로 보내고, 재전송에는 `retry_of`/`input_id`를 붙인다.
- [ ] **패스스루 규칙(위반 금지)**: 사용자 입력을 **한 글자도 바꾸지 않고** 넘기고, Neon의 `response`도 재작성 없이 반환한다. **전달 계층에 LLM을 프록시로 끼우지 않는다.**
- [ ] **폴백**: 한도 소진·인증 실패는 **구조화된 오류**로 올리고 라우터가 무료 모델로 내린다. 조용히 다른 모델이 답하지 않는다. 인증 만료는 `결정` 탭 카드("재로그인 필요").
- [ ] **`OfficialNeonAdapter` 자리**: 구글이 공식 구독 OAuth/연동 API를 열면 **구현체만** 추가. 1단계에서 계약 테스트 4종(패스스루·오류 승격·세션 없이 동작·스트리밍 순서)을 먼저 만든다.
- [ ] **기억 연결**: 매 턴 요약 1줄을 `control-room` DB에 저장하고, `agy`가 `/mcp` 읽기 도구로 최근 요약을 읽게 한다(시스템 프롬프트 주입은 하지 않음 — 2026-12-01 약관 기준).
- 완료 증거: 대시보드 입력과 Neon `response`의 대응 로그, 한도 소진 시 폴백 로그, 어댑터 계약 테스트 통과, `usage` 토큰이 작업 카드에 남음, **라우팅 로그에 `by`(하드룰·Groq·직전 턴)와 `escalate` 사유가 남고 `[Neon으로 다시 묻기]`가 1클릭으로 동작**함.

**의존성**: **Phase 0의 PC만 필요** — `agy`는 로컬 세션이라 오라클 서버가 없어도 된다. 다만 Phase 3의 'herdr-mcp로 워커 지휘'는 Phase 1의 herdr가 있어야 한다.
**근거**: [`gemini-neon-dashboard-orchestrator`](2026-11-29-gemini-neon-dashboard-orchestrator.md) (2026-11-30 보강 ①에 진입 경로·한도·헤드리스 명령·`BrainAdapter` 설계, 보강 ②에 3단 라우팅·에스컬레이션).

## 5) Phase 3 — 다중 에이전트 협업 & 안전망

- [ ] **중앙 창구 `agent-inbox/`**(`control-room` 안 한 곳):
  `inbox/{hodu,hermes,any}` → `in_progress/{agent}` → `blocked` / `done`, `state/`(로컬 전용·gitignore).
  지정 폴더는 경쟁이 없고 **`any`만** 선점 경쟁. 작업 카드 머리에 `repo:`·`target:`·`timeout_hours:`.
- [ ] **선점(claim) = `git mv` + `push`**: Git이 먼저 온 1명만 통과시키고 늦은 쪽은 `non-fast-forward`로 거절 → **"push 성공=착수, 실패=손 떼기"**. 락 서버(Redis·DB) 불필요. 이슈 댓글 1등 확인 방식은 쓰지 않는다(에이전트마다 재확인 로직 필요·API 지연).
- [ ] **하트비트·타임아웃**: 15~30분마다 **로컬 DB/JSON**의 `updated_at`만 갱신(커밋 금지). ① 즉시 `blocked`(한도·로그인·테스트 실패·승인 대기, `blocked_reason` 필수) ② **1시간 무소식 = 죽음** 판정 → `blocked`/복귀 ③ **3시간 초과+생존 = `결정` 탭 판단 카드**(경과·마지막 생존·최근 로그 10줄·`git diff --stat` + `계속(+3h)`/`blocked`/`재할당`).
- [ ] **`herdr-mcp`로 워커 지휘**: Neon이 `prompt_agent`로 Claude Code 창에 작업을 넣고 `wait_agent`(idle/working/blocked/done)로 기다린 뒤 `read_pane`으로 결과를 회수. **`herdr-mcp`는 인증·샌드박스 없는 로컬 stdio 전용** → 신뢰하는 클라이언트에만 물린다.
- [ ] **경계 자율성(훅 + Dryforge)**: 설계는 Dryforge `/ready`(질문→`.dryforge/` 3-doc)→**사용자 승인**→`/go`(승인 범위만 구현·검증), 강제는 **코드 훅**. 승인 기록이 없으면 **코드 수정·PR 생성 도구 호출을 차단**한다. Dryforge는 훅이 아니라 마크다운 스킬이라 그 자체로는 확률적이므로, 훅은 Hermes `pre_gateway_dispatch`(또는 계획서 `H0~H3`) 계열에 둔다. **둘을 따로 만들지 말고 하나의 승인 구조로 합친다.**
- [ ] **한도 소진 폴백 스위치(선택)**: Claude 한도가 바닥나면 `claude-code-local`의 `StopFailure`(matcher `rate_limit`) 훅 또는 `exit`→`keep going`으로 같은 대화를 로컬·무료 모델에 잇는다. **기본은 꺼 두고**, 결과물에는 '로컬 초안' 표시를 붙이며 병합 검토를 생략하지 않는다. → [`claude-code-local-limit-switch`](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md)
- 완료 증거: 두 에이전트 동시 claim → 1건만 성공(로그), 승인 없는 PR 생성이 차단된 로그, 결정 카드 3버튼 동작, 1시간 무소식 작업이 `blocked`로 이동.

**의존성**: Phase 1(herdr 없으면 `herdr-mcp` 없음) + Phase 2(지휘할 두뇌). **inbox 스키마·판정 스크립트는 control-room만 있으면 부분 선행 가능.**

## 6) Phase 4 — 실무 파이프라인 연결

- [ ] **shorts-pipeline MCP 6종 등록**(`src/mcp_bridge/tools.py` 확인): `shorts_create_project` · `shorts_update_scene` · `shorts_hook_chips` · `shorts_tts_sync` · `shorts_render_video` · `shorts_get_status`.
- [ ] **연결 방식**: 로컬 저장소 직접 또는 `SHORTS_API_BASE_URL`로 HTTP 백엔드(`python -m src.mcp_bridge` stdio 브릿지). 상세 절차는 저장소 `docs/control-room-integration.md`(§1 실행 → §2 데이터 규격 → §3 MCP 등록 → §4 사이드바 `🎬 쇼츠` → §5 `결정` 탭 컨펌).
- [ ] **대시보드**: 사이드바 `🎬 쇼츠`, 렌더 잡 상태는 `작업` 탭, 승인은 `결정` 탭.
- [ ] **렌더 위치**: FFmpeg 렌더는 CPU를 오래 쓰므로 **오라클 야간 배치(저해상도 프리뷰 → 최종 렌더 2단계)**. 서버에 GPU 생성은 불가. 외부 영상·이미지 API 키는 **사용자가 PC에 직접** 넣는다(키 필요한 연결은 빼고 개발).
- 완료 증거: 대시보드에서 프로젝트 생성→장면 수정→렌더 잡 `done`→`output_ko.mp4` 경로 회수, `story.json`이 단일 진실 공급원으로 유지.

**의존성**: Phase 2(MCP 도구를 물릴 두뇌). 승인 흐름을 쓰려면 Phase 3. **MCP 단독 스모크 테스트는 로컬에서 지금 가능.**

## 7) 의존성 지도

| 항목 | 선행 | 없으면 무엇이 막히나 |
|---|---|---|
| A1 인스턴스 | — | 서버의 systemd·Hermes·control-room 24h, Cloudflare/Tailscale |
| herdr TUI(PC) | — | Phase 3의 `herdr-mcp` 워커 지휘, pane 상태 감지 |
| herdr TUI(서버)+systemd | A1 | 재부팅 후 무인 복귀 |
| `BrainAdapter`/`agy` | **PC만** | Phase 2 전체, Phase 3의 '판단' 주체 |
| `control-room` `/mcp` | 기존 코드(있음) | Neon이 LMS·일정·작업·결정를 읽는 통로 |
| `agent-inbox` | control-room | 여러 에이전트의 중복 실행 방지 |
| 훅(승인 차단) | agent-inbox의 승인 기록 | Dryforge가 '말뿐인 규약'으로 남음 |
| shorts MCP | Phase 2 | 쇼츠 제작을 대시보드에서 지시 |

## 8) 지금 다음 3개 (제안 — 확정 아님)

1. **A1 확보 확인**(`retry_oci.py` 결과 확인 → 붙으면 SSH·`systemd`·보안 세팅). 서버가 나와야 Phase 1의 절반이 열린다.
2. **`agy` + `BrainAdapter` 뼈대**(PC만): 결제 후 `agy` 로그인 → `ask()` 하나로 `-p --output-format json` 호출 → 패스스루 로그 남기기. **한도·지연이 가장 큰 미지수**라 제일 먼저 재 본다.
3. **`agent-inbox` 스키마·판정 스크립트**(herdr 없이): 폴더 구조와 `blocked_reason`·하트비트 판정만 먼저 만들면, 이후 herdr·Neon을 붙일 때 그대로 얹힌다.

## 9) 클로드 세션 계획서(『개인 에이전트 관제실 — 진행 계획과 할 일』)와의 연결

| 계획서 코드 | 이 로드맵에서 | 비고 |
|---|---|---|
| `S0~S3`(서버 이전) | Phase 0의 A1 + Phase 1의 systemd·상시 가동 | 서버가 잡혀야 시작 |
| `H0~H3`(Hermes `pre_tool_call` 훅, '오후' 지어 붙이기 차단) | Phase 3의 **경계 자율성 훅** | Dryforge 승인 규칙은 이 훅 위에 얹는다(별도 구현 금지) |
| `C5-1~4` | (계획서 정의를 확인하지 못함 — **미확인**) | 계획서 원문에서 확인 후 이 표에 채운다 |
| `일정 탭`·`사용량 카드` | Phase 2의 부산물(모델·한도 표시) | `BrainAdapter`가 `usage`를 돌려주므로 카드가 자연스럽게 붙는다 |
| `Orca` | Phase 1에서 **제외**(herdr만) | 필요해지면 재검토 |

**일정 참고**: 12월 초중순에 기말고사(확통 12/11)·T&AI 발표(12/13)가 있다. 학사 일정 때문에 **단계 순서를 자르지 않는다.** 순서는 의존성으로만 정하고(Phase 0 A1 → Phase 1의 서버 항목), 각 단계는 "끝났다고 판정하는 증거"를 남겼을 때만 다음으로 간다. 지금 바로 착수할 수 있는 것은 서버와 무관한 셋이다 — ② `agy`+`BrainAdapter` 뼈대(PC만), ③ `agent-inbox` 스키마·판정 스크립트, ① `herdr` PC 설치·버전 통일. 이 셋을 먼저 끝내 두면 A1이 잡히는 대로 Phase 1의 서버 항목에 그대로 얹힌다.

## 10) 경계 — 어떤 Phase에서도 하지 않는 것

- **`main` 자동 병합 금지**: 코드 수정은 브랜치·PR로 올리고 사용자 검토 후 병합.
- **결제·예약·외부 발송·계정 변경**: 실행 전 사용자 승인. 한도 초과 과금(`AI Credit Overages`)은 `Never`.
- **OAuth 토큰 추출·프록시 서버 경유·`agy`를 원본 모델 프록시로 쓰기 금지**: `agy`는 공식 로그인한 세션(PC 또는 서버, SSH URL 로그인)만 호출하고, 일은 `agy`가 자기 루프·MCP 도구로 끝내게 둔다. Hermes 모델 공급자를 `agy`로 바꾸지 않는다(Hermes는 도구로 `agy -p`에 위임만). 구독을 다른 사람과 나눠 쓰지 않는다. 근거: [`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md).
- **`herdr-mcp`는 로컬 stdio 전용**: 인증이 없으므로 외부에 열지 않는다.
- **비밀값 저장 금지**: 이 아카이브·로그·`mcp_config.json`에 토큰·카드·주소 원문을 남기지 않는다(경로·절차만).
- **폴백 결과를 조용히 섞지 않는다**: 로컬·무료 모델이 답한 작업은 카드와 PR에 표시한다.

## 참고 링크

- 두뇌·라우팅: [`Gemini 4 Neon 대시보드 오케스트레이터`](2026-11-29-gemini-neon-dashboard-orchestrator.md) · [`Gemini 4 Neon / Hydrogen`](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) · [`무료 LLM 3종 비교`](../03-models-and-apis/2026-11-29-free-llm-compare.md)
- 작업대: [`herdr · Orca 비교와 1차 전략`](2026-11-29-herdr-and-orca-strategy.md) · [`Orca`](2026-11-29-orca.md)
- 협업·안전망: [`비동기 agent-inbox 프로토콜`](2026-11-29-async-agent-inbox-protocol.md) · [`Hermes 훅 하네스`](2026-11-29-hermes-hook-harness.md) · [`Dryforge(bounded autonomy)`](2026-11-29-dryforge-bounded-autonomy.md)
- 구독 한도 폴백: [`Claude Code 한도 소진 시 갈아타기`](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) · [`Hermes에 Claude Code를 OAuth로`](2026-11-28-hermes-claude-code-oauth.md)
- 인프라: [`오라클 A1 자동 재시도`](../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md) · [`오라클 무료 티어의 함정`](../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md)
- 실무 파이프라인: [`papercraft 쇼츠 파이프라인`](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) · 저장소 `stew0927-kr/shorts-pipeline`의 `docs/control-room-integration.md`
- 저장소: https://github.com/stew0927-kr/control-room (`a54b42f`) · https://github.com/stew0927-kr/shorts-pipeline (`cb779c0`) · https://github.com/stew0927-kr/tech-archive

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — Phase 2 두뇌·라우팅 설계의 원문
- 🔗 필수 선행 (1.0): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](2026-11-29-herdr-and-orca-strategy.md) — Phase 1 작업대(herdr) 선택의 근거
- 🔗 필수 선행 (0.9): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — Phase 3 협업 창구 규약
- 🔗 필수 선행 (0.9): [오라클 오사카 A1(2 OCPU·12GB) 잡기 — 자동 재시도 스크립트](../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md) — Phase 0 기반 인스턴스 확보 절차
- 🔗 필수 선행 (0.8): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](2026-11-29-dryforge-bounded-autonomy.md) — Phase 3 경계 자율성 설계
- 🔗 필수 선행 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](2026-11-29-hermes-hook-harness.md) — Phase 3 강제 계층(훅)의 원문
- 🤝 함께 쓰기 (0.7): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) — Phase 3 선택 항목 — 한도 소진 폴백 스위치
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — Phase 4에서 MCP로 연결할 실무 파이프라인

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안](../07-claude-duet-and-muse/2026-12-12-control-room-duet-muse-judgment.md) — Phase 0~4 계획과 현재 단계가 전제 — 이 문서는 그 계획을 접을지 말지를 다룬다
- 🔗 이 문서를 선행 조건으로 참조함 (0.9): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — 4계층 중 ① 지시 계층 — 로드맵 Phase 0에서 정의 파일을 먼저 만드는 순서
- 🔗 이 문서를 선행 조건으로 참조함 (0.9): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — 6개 항목을 Phase 2~4 중 어디에 붙이는지 정하는 순서표
- 🔗 이 문서를 선행 조건으로 참조함 (0.9): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 7패턴을 Phase 0~4 중 어디에 붙이는지 정하는 순서표
- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [듀오링고식 SRS 퀴즈·리마인드 패턴 — 542강 AI 과외 커리큘럼에서 '내고·채점하고·다시 꺼내는' 부분만 뽑아 매일 1~2문항 봇으로](2026-11-30-srs-quiz-reminder-pattern.md) — 이 봇은 Phase 3(협업 창구) 뒤에 붙는 '연습 루프' — 오라클 인스턴스·텔레그램·control-room이 전제
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지](2026-12-01-antigravity-terms-update.md) — Phase 1~3에서 agy를 서버·Hermes·herdr로 부릴 때의 허용선
- 🤝 이 문서와 함께 쓰기 (0.8): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](../00-threads-automation-inbox/2026-12-03-threads-automation-overview.md) — 16건을 로드맵 Phase 중 어디에 붙이는지 정하는 순서표
- 🤝 이 문서와 함께 쓰기 (0.8): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](../00-threads-automation-inbox/2026-12-04-threads-automation-overview.md) — 16건을 로드맵 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
- 🤝 이 문서와 함께 쓰기 (0.8): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) — 4계층 중 ④ 실행 계층 — 로드맵 Phase와 붙이는 위치
- 🤝 이 문서와 함께 쓰기 (0.8): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](../00-threads-inbox/2026-12-02-harness-anatomy-recommendations.md) — 로드맵 Phase 위에 '부품 목록'을 얹는 지도 — 감사 체크리스트
- 🤝 이 문서와 함께 쓰기 (0.8): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](../00-threads-inbox/2026-12-02-threads-research-overview.md) — 4계층을 로드맵 Phase 0~4 중 어디에 붙이는지 정하는 순서표
- 🤝 이 문서와 함께 쓰기 (0.7): [퇴근 일지 자동 작성 — 메일·일정·커밋을 하루 한 장으로](../00-threads-automation-inbox/2026-12-03-worklog-mail-calendar-commit.md) — 에이전트가 무엇을 했는지 남기는 계측 — Phase 0의 실행 증거
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](../00-threads-automation-inbox/2026-12-05-threads-automation-overview.md) — 26건을 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
- 🤝 이 문서와 함께 쓰기 (0.7): [하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙](../00-threads-inbox/2026-12-02-harness-adoption-pstack.md) — 도입 시점을 로드맵 Phase와 맞추는 순서표
- 🤝 이 문서와 함께 쓰기 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](2026-11-30-basic-memory-mcp.md) — Phase 2~3에서 모델을 갈아탈 때 세션 맥락을 넘기는 자리에 이 MCP를 놓을 수 있는지
- 🤝 이 문서와 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](2026-11-30-headroom-token-compression.md) — Phase 2(control-room 라우터)에서 압축 단계를 끼우는 위치
- 🤝 이 문서와 함께 쓰기 (0.7): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — Phase 0(오라클 A1 미확보)의 임시 서버로 Compute Engine을 쓰는 선택지
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md) — Phase 2 게이트에 '스케줄 존재·enabled 확인'을 넣는 근거
- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 메모리 수명·컨텍스트 손실신고·하네스 채점·사건 깨우기 5문서 (2026-12-14)](../00-threads-automation-inbox/2026-12-14-threads-automation-overview.md) — 5문서를 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4에 걸쳐 있다
- 🤝 이 문서와 함께 쓰기 (0.6): [ServerBench — 에이전트가 만든 것을 어떻게 채점할 것인가 (33회 중 22회만 검증 통과)](../00-threads-inbox/2026-12-02-serverbench-agent-eval.md) — 평가 하네스는 Phase 2 이후 '측정' 단계의 도구
- 🤝 이 문서와 함께 쓰기 (0.6): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](2026-12-23-three-ai-universal-harness.md) — 통합 로드맵 Phase 2~4의 "도구 하나에 묶이지 않는 두뇌" 목표에 붙는 운영 사례
- 🔗 이 문서를 선행 조건으로 참조함 (0.3): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](../00-threads-automation-inbox/2026-12-04-small-model-harness-first.md) — Phase 3(라우팅·비용)의 순서를 '계측 → 라우팅'으로 유지하는 근거
- ↔️ 비교/대안으로 참조함 (0.3): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](2026-11-30-knowledge-graph-relations.md) — 로드맵이 '적용 순서'라면 이 문서는 '문서 탐색 순서'

<!-- GRAPH_LINKS_END -->
