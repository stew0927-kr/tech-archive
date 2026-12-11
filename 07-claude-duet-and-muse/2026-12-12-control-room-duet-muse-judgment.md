# 듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-12-duet-vs-muse-architecture.md
    weight: 1.0
    note: 두 제품의 API·로컬 접근·요금 사실을 먼저 확인해야 대체 판정이 성립한다
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 1.0
    note: Phase 0~4 계획과 현재 단계가 전제 — 이 문서는 그 계획을 접을지 말지를 다룬다
  - type: guards
    target: ../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md
    weight: 0.8
    note: 예약 작업을 옮길 때 '끈 것만 있고 켠 게 없다'가 되지 않으려면 첫 실행 확인이 필요하다
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md
    weight: 0.7
    note: headless(`claude -p`)가 우리가 실제로 부를 수 있는 유일한 실행 표면이다
  - type: alternative
    target: 2026-12-12-claude-duet-setup-and-context.md
    weight: 0.5
    note: 대체가 아니라 창구로 쓸 때의 세팅 — 판단이 '흡수'로 기울 때만 연다
-->

**날짜** 2026-12-12 · **태그** `#control-room` `#agent-toolkit` `#판단` `#대체불가` `#프로그래머블표면` `#증거게이트` `#RemoteControl` `#예약작업` `#무료제약` `#사설망` `#과제`

**한 줄** 듀엣·뮤즈는 **사람 앞에 서는 창구**이고 control-room은 **일의 원장과 게이트**, agent-toolkit은 **그 게이트의 부품** — 두 제품 모두 ① 프로그램이 부를 API가 없고 ② 로컬 저장소·훅에 닿지 못하며 ③ "끝났다"의 증거를 남기지 않고 ④ 듀엣은 무료 플랜이 없으며 ⑤ 기말 과제 제출물이 될 수 없고 ⑥ 공인 HTTPS 노출을 전제하므로, **자체 환경을 접을 이유가 되지 않는다** — 무인 실행이 필요하면 **Claude Code Remote Control(창구) → 클라우드 예약 작업 `/fire`(실행기)** 2단계로 흡수 · **읽을 때** "듀엣/뮤즈 나왔는데 우리 거 접을까"를 판단할 때, 무인 실행을 어디에 둘지 고를 때, 툴킷 도구가 제품에 흡수되는지 확인할 때

## 원본 질문 & 캡처

D팀에 맡긴 질문은 네 가지였다. ① 듀엣·뮤즈로 `control-room`·`agent-toolkit`을 **대체**할 수 있나 ② 백그라운드/무인 실행이 되나 ③ 로컬 파일·GitHub·외부 API와 어떻게 붙나 ④ 무료 구독 최소화 제약에서 현실적인가. 답은 2026-12-12 03시 기준 공식 문서(Anthropic·Meta)와 Threads 실사용, 2차 분석으로 만들었다. 화면 캡처 없음.

## 기술 핵심 요약

### 1) 개발자가 실제로 부를 수 있는 표면 — 여기가 결론의 갈림길

| 표면 | 무엇 | 확인된 사실 |
|---|---|---|
| **Claude Code headless** | `claude -p "..." --allowedTools ... --output-format json` | 종료 코드로 성공/실패 분기, JSON에 **`total_cost_usd`** → 작업별 비용 계측 가능. Python/TypeScript **Agent SDK** |
| **Claude Code 클라우드 예약 작업**(옛 routines) | 프롬프트+저장소+커넥터를 묶어 스케줄·**API**·**GitHub 이벤트**로 실행 | Pro 이상, 작업마다 전용 엔드포인트+베어러 토큰, `POST /v1/claude_code/routines/{id}/fire` → 세션 ID·URL. **작업당 시간 30회·계정당 시간 100회** 제한, 구독 사용량 차감, **research preview** |
| **Claude Code Remote Control** | PC의 로컬 세션을 웹·폰에서 조종 | Pro 이상, **API 키 불가**(claude.ai 로그인), PC가 켜져 있어야 함, **로컬 파일·MCP·훅 그대로 적용** |
| **Muse Code** | 메타의 터미널 코딩 에이전트 | macOS·Linux·**Windows**, `muse exec` headless, MCP 서버 설정, SDK 개발자 프리뷰, 구독 $5/$15/$50/$200 또는 종량 |
| **Claude Duet / Meta Muse(소비자 앱)** | 사람이 쓰는 에이전트 | **공개 API·SDK 없음**(2026-12-11 기준). 인바운드 API·웹훅 없음. 방향은 항상 "사람이 말을 걸거나, 제품이 자기 주기로 확인" |

> 이 표가 답의 절반이다. "듀엣/뮤즈를 개발에 활용"은 **① 소비자 앱을 사람이 쓰는 것**과 **② 같은 회사의 개발자 표면(Claude Code/Muse Code)을 쓰는 것**을 구분해야 하고, 대체 판단에서 문제가 되는 것은 ①이다. ②는 이미 Claude Code로 하고 있는 일이다.

### 2) 대체 불가 근거 6가지

| # | 근거 | 내용 | 반증되면 |
|---|---|---|---|
| **①** | **프로그래머블 표면 부재** | 작업을 넣고 결과를 받는 API가 없다. control-room이 이들을 "워커"로 부를 방법이 없고, 이들이 control-room을 "도구"로 부르려면 사설망 원칙을 깨야 한다. 커뮤니티가 `claude-duet-bridge` 같은 MCP 브리지를 직접 만드는 이유가 이 공백이다(Cloudflare Worker + 로컬 러너 + `duet-code` 채널을 스스로 세워야 한다) | 듀엣 전용 API/SDK가 나오면 "워커로 흡수"가 가능해져 판정 일부 변경 |
| **②** | **로컬 실행 환경 부재** | 개발은 Windows PC. **듀엣은 Windows 앱이 없고**(iOS·Android·Mac·웹), 로컬 파일은 **Remote Control 세션 경유**로만 닿는다. 뮤즈는 **VM 내부만** — 로컬 PC 접근은 공식 문서에 없다 | 듀엣 Windows 앱 + 로컬 폴더 권한이 생기면 2단 구성이 단순해진다 |
| **③** | **증거 게이트 부재** | control-room의 존재 이유는 "모델이 끝났다고 말하는 것"과 "끝났다는 증거"를 분리하는 것. 듀엣·뮤즈는 **승인**은 잘하지만 **증거 검증**은 하지 않는다 — 승인 카드가 있어도 "파일을 만들었는지"는 확인하지 않는다 | 제품이 결과물 해시·실행 로그를 **API로** 내주면 게이트를 밖에서 붙일 수 있다 |
| **④** | **무료 제약** | 듀엣은 **무료 플랜 불가**(Pro 웹 $22 VAT 포함 ≈ ₩29,400, 앱 ₩33,000, 연 $220). 뮤즈는 무료지만 **개발 도구가 아니다**(주 1억 토큰 보도, 소진 시 정지). 0원 원칙에서 듀엣 도입은 "새 구독"이고, 그 돈으로 **Claude Code 한도를 나눠 쓰게** 된다 | 사용자가 Pro를 이미 쓰게 되면 듀엣의 한계비용은 0 — 판단이 "창구로 흡수"로 기운다 |
| **⑤** | **과제 목적** | `control-room`은 AI 수업 기말 제출물이다. 상용 앱 구독은 제출물이 아니고, "개인 AI 에이전트를 만들라"는 요구를 충족하지 않는다 | 과제가 끝나면 이 근거만 사라진다(나머지 5개는 남는다) |
| **⑥** | **사설망·다중 엔진** | 듀엣·뮤즈가 control-room에 닿으려면 **공인 HTTPS 엔드포인트**가 필요 — "공인 IP에 포트를 열지 않는다" 원칙과 정면 충돌. 또 듀엣은 **Claude 계열만**, 뮤즈는 **자기 VM만** 지휘한다(Hermes·agy·Pickle 혼용 불가) | Tailscale Funnel 같은 사설 터널을 제품이 지원하면 충돌이 줄어든다 |

### 3) 기능 단위로 본 대체 가능성

| control-room 요소 | 대체 | 근거 |
|---|---|---|
| **지금(현황) 화면** | 부분 | 듀엣 아침 브리핑은 "내 하루" 요약이지 "에이전트 실행 현황"이 아니다. 실행 상태·재시도·고착은 못 본다 |
| **결정(승인) 카드** | **아니오(구조)·예(UX)** | 승인 카드는 좋은 선례이지만, 우리 승인은 `approvals` 1회용 해시·2시간 만료·외부 발신 게이트와 연결돼야 한다 |
| **작업(큐)** | 아니오 | `inbox_task`/`inbox_attempt` 원장, claimed→running→verifying 상태기계, `lease_token` 펜싱에 대응 개념이 없다 |
| **일정·할 일** | **예** | 캘린더·리마인더는 제품이 더 잘한다 → control-room의 일정 화면은 우선순위 하향 |
| **채팅(에이전트 대화)** | **예** | 듀엣 채널이 이미 더 잘한다. 단 대화가 **실행 원장과 분리**된다 |
| **완료 게이트**(acceptance 9종·mtime/sha256 신선도·run 소유·tier2 부정 검사) | 아니오 | 제품은 "끝났다"를 자기 판단으로 말한다 — 증거 없는 done 문제를 대신 막아주지 않는다 |
| **스킬 게이트**(해시 대조·자동 복원) | 아니오 | 듀엣은 계정 스킬을 물려받지만 무결성 대조·복원이 없다 |
| **외부 발신 게이트**(1회용 해시·2시간 만료) | 아니오 | "규칙+승인 카드"로 근사할 뿐, 발신 1건 단위 해시·만료·감사가 없다 |
| **다중 엔진 오케스트레이션** | 아니오 | Claude 계열/자기 VM만 |
| **LMS** | 아니오 | 학교 시스템 수집은 별개. 듀엣 브라우저로 가능하지만 증거·구조화가 없다 |

### 4) 방법론 카탈로그 — 4종 (J01~J04)

| ID | 방법 | 실행 | 주의 |
|---|---|---|---|
| **J01** | **대체 판정 5문항 체크** | 새 제품이 나올 때마다 ① API/SDK가 있나 ② 로컬 저장소·훅에 닿나 ③ 결과의 증거(해시·로그·종료 코드)를 밖에서 받나 ④ 무료/현재 구독 안에서 되나 ⑤ 내 목적(과제·원장)을 충족하나 — **5개 중 3개 이상 '아니오'면 대체 불가, '창구'로만** | ①③이 핵심. 둘 다 '예'인 제품은 실제로 흡수 후보가 된다 |
| **J02** | **1단계 흡수 — 창구(Remote Control)** | PC에서 `claude remote-control` 세션을 띄우고(로컬 파일·훅 유지) 사람이 폰에서 그 세션에 메시지를 넣어 "어디까지 됐는지" 확인. control-room '지금' 화면에 **세션 URL 카드**로 붙인다 | 듀엣 없이도 같은 효과의 절반을 검증할 수 있다. Remote Control은 **API 키로는 안 되고** PC가 켜져 있어야 한다 |
| **J03** | **2단계 흡수 — 실행기(예약 작업 `/fire`)** | control-room의 작업 하나를 **Claude Code 클라우드 예약 작업**으로 옮겨 `POST /v1/claude_code/routines/{id}/fire` → `session_url`을 `evidence`에 첨부. 비용은 headless JSON의 `total_cost_usd`로 원장에 | Pro 필요·**research preview**·시간당 30/100회 제한·저장소는 GitHub 전제. `docs/BACKLOG.md`에 제약을 명시 |
| **J04** | **금지 목록(하지 말 것)** | ① 결제·예약·발송의 **무인 위임** ② SNS에 제품이 쓰게 두기(읽기 전용 원칙) ③ control-room을 **공인 HTTPS MCP**로 열기 ④ Muse Code **Contributor 모드**로 팀·과제 코드 넣기 ⑤ 듀엣이 시작한 **클라우드** Claude Code 세션에 훅이 있다고 가정 | ③이 필요하면 읽기 전용 4개 도구·별도 토큰·`docs/known-issues.md` 기록 후에만 |

### 5) 비용 비교 — 0원 원칙에서 무엇이 가능한가

| 안 | 월 비용 | 얻는 것 | 잃는 것·위험 |
|---|---|---|---|
| **A. 현행 유지** | **0원** | control-room·toolkit 그대로, 전부 사설망, 감사 가능 | 사람이 붙어야 하는 잡무는 Pickle·직접 처리 |
| **B. 듀엣 추가(Pro)** | 웹 **$22 VAT 포함 ≈ ₩29,400**(앱 ₩33,000, 연 $220) | 아침 브리핑, 메일·일정·Slack 훑기, 클라우드 브라우저 잡무, Claude Code 세션 원격 지시 | **Claude Code와 한도 경쟁**. Pro는 모델 고정(Opus 5.5)이라 잡무에도 비쌈. 1/9 이후 리스크 |
| **C. 뮤즈 무료** | **0원** | 생활·서류·예약 탐색, Meta 앱 연동, VM 브라우저 | 개발 워커 불가, 한도 소진 시 정지, 결제 실패, 학습 기본값 ON |
| **D. Muse Code** | **$5**부터 | Windows 코딩 에이전트, headless, MCP | Contributor 기본(학습), Wonder 한국 미제공, 다른 생태계 |
| **E. Claude Code 예약 작업** | Pro 필요(B와 동일 구독) | API·GitHub 트리거 무인 실행, 세션 URL, 비용 JSON | preview, 시간당 제한, GitHub 전제 |

> **해석** — 0원을 지키면 **C만** 가능하고 C는 개발에 쓸 수 없다. B는 "개발 도구 구독"이 아니라 **생활·업무 비서 구독을 새로 사는 것**이고, 그 돈으로 Claude Code 한도를 나눠 쓴다.

### 6) 툴킷 16개 도구는 어떻게 되나 — 상보재다

| 도구 | 제품이 대신하나 | 판단 |
|---|---|---|
| `agent-hooks` | 아니오(Remote Control 세션엔 그대로 적용, 듀엣 클라우드 세션은 미확인) | 유지·강화 |
| `merge-gate` | 아니오(diff·시크릿·범위 판정 없음) | 유지, "듀엣이 만든 변경" 검사로 확장 |
| `output-guard` | 아니오(자유 서술) | 유지 |
| `py-codegraph` | 아니오(VM에서 로컬 코드 불가) | 유지 |
| `exec-critic` | 아니오(동결 개념 없음) | 유지 |
| `circuit-guard` | 아니오(재시도 블랙박스) | 유지 |
| `run-journal` | 아니오(이중 발신 차단 없음) | 유지 |
| `stream-guard` | 아니오 | 유지 |
| `budgetctl` | 아니오(작업 단위 비용 노출 없음) | 유지·**확장**(`total_cost_usd` 수집) |
| `prefix-guard` | 아니오 | 유지 |
| `bridge-mem` | 아니오(제품 메모리는 자기 것) | 유지, "제품 간 기억 이관"이 새 과제 |
| `hobble-audit` | 아니오(제품 하네스 감사 불가) | 유지 — "감사할 수 없다"가 자체 하네스 근거 |
| `compaction-gate` | 아니오 | 유지 |
| `fetch-sentry` | 아니오(브라우저가 판정자) | 유지 |
| `mem-intake` | 아니오 | 유지 |
| `cron-guard` | **부분**(routines·반복의 "돌다 멈춤"을 밖에서 못 봄) | 유지·확장(감시 대상 추가) |

> 호스티드 에이전트가 좋아질수록 **"제품 밖에서 검증·감사·계측하는 도구"의 수요는 줄지 않고 늘어난다.** 제품 안에는 사용자가 게이트를 끼울 자리가 없다.

### 7) 진짜 경쟁 상대는 control-room이 아니라 Pickle이다

듀엣·뮤즈가 잘하는 층(아침 브리핑, 메일·일정 확인, 잡무 대행, 이동 중 지시)은 이 사용자에게 이미 **Pickle**이 차지하고 있다. 무료 플랜, GitHub·Drive·Gmail 연결, 한국어, 파일 생성·스케줄 작업까지 된다. 듀엣을 새로 사면 control-room과 경쟁하는 것이 아니라 **Pickle과 같은 자리에 돈을 더 내는** 셈이다.

| 갈래 | 지금 | 도입 시 |
|---|---|---|
| 사람 앞 창구 | Pickle(무료) | Pickle + 듀엣(유료) 또는 뮤즈(무료) — 중복 |
| 무인 실행·검증 | control-room + Claude Code | 그대로(대체 불가) |
| 생활 잡무 | Pickle 브라우저 | 뮤즈가 더 나을 수 있음(제휴·VM 브라우저) |

## 에이전트 적용 방안

### 1) 결론 세 줄

1. **자체 환경 개발을 접지 않는다.** 근거는 기술 3(API 없음·로컬 접근 없음·증거 없음) + 제약 2(무료 운영·사설망) + 목적 1(기말 제출물).
2. **듀엣·뮤즈는 "창구"로만 곁에 둔다.** 사람이 앉아 있을 때의 브리핑·잡무·초안. 워커로 삼지 않는다.
3. **무인 실행이 필요하면 듀엣이 아니라 Claude Code 예약 작업(`/fire`) 또는 Muse Code.** 이 둘만이 프로그램에서 부를 수 있고 결과를 받는다.

### 2) 실행 순서 — 비용 0원부터

**1단계(지금, 0원·1~2일)**
- 뮤즈 무료 설치, 학습 토글 끄기(U05), Threads·IG는 **읽기만**. 일주일간 "무엇을 맡길 수 있는지" 기록.
- 듀엣은 설치하지 않는다(무료 플랜 불가). 필요하면 7일 게스트 패스로 관찰하고 **자동 결제 전 해지**.
- control-room·toolkit 현행 유지.

**2단계(흡수 실험, 0원~소액·1주)** — J02 → J03
- **J02 창구**: `claude remote-control` 세션을 띄우고 폰에서 메시지 → control-room '지금' 화면에 세션 URL 카드.
- **J03 실행기**: 작업 1개를 예약 작업으로 옮겨 `/fire` → `session_url`을 `evidence`에. 제약을 BACKLOG에.
- **C 게이트 확장**: `agent-hooks`에 "Remote Control 세션에서도 적용되는 훅" 설정 예시를 문서화, `cron-guard` 감시 대상에 외부 예약 작업 추가 검토.
- **D 설계·리뷰 보조(사람이 앉아 있을 때)**: 플랜 문서를 첨부하고 "결함·누락·모순을 적대적으로 지적하라"는 **리뷰어 역할만**. 산출물은 체크리스트로 받아 BACKLOG에 옮기고, 수용 여부는 `merge-gate`·`exec-critic`의 기계 판정으로 재검증. **제품이 만든 코드를 검증 없이 저장소에 넣지 않는다.**

**3단계(조건부 — Pro를 쓰게 될 때만)**
- 듀엣은 개발 자동화가 아니라 ① 아침 브리핑 ② 메일·일정 훑기 ③ Claude Code 세션 감시로 한정.
- 듀엣이 시작한 **클라우드** 세션은 훅·로컬 MCP가 없다고 가정, 훅이 필요한 작업은 **Remote Control** 경로로.
- `budgetctl`에 "Claude Code `total_cost_usd` 수집"을 추가해 같은 원장에서 본다.

### 3) 이 판단을 뒤집는 조건(미리 적어 둔다)

| 조건 | 바뀌는 것 |
|---|---|
| 듀엣 전용 API/SDK 등장 | J01 ①이 '예' → 워커 흡수 검토 |
| 루틴에서 커스텀 MCP 도달이 공식 지원 | control-room을 MCP로 노출하는 안의 매력 상승(단 사설망 충돌은 남음) |
| 듀엣 클라우드 세션에 훅 적용 | `agent-hooks` 가치가 클라우드까지 확장 |
| 과제 종료 | 근거 ⑤만 소멸, 나머지는 유지 |
| Pro 구독을 이미 쓰게 됨 | J02·J03의 한계비용 0 → 창구 흡수 즉시 실행 |

## 참고 링크

**Anthropic 공식**
- Duet 제품: https://claude.com/product/claude-duet
- Duet 도움말(한): https://support.claude.com/ko/articles/17631495-claude-duet-시작하기
- Claude Code headless: https://code.claude.com/docs/en/headless
- Claude Code 예약 작업: https://code.claude.com/docs/en/routines
- routines fire API: https://platform.claude.com/docs/en/api/claude-code/routines-fire
- Remote Control: https://code.claude.com/docs/en/remote-control
- 요금(한): https://claude.com/ko/pricing

**Meta 공식**
- Muse: https://muse.ai/
- Muse Code: https://dev.meta.ai/products/muse-code
- Model API 가격: https://dev.meta.ai/docs/pricing-rate-limits

**2차(교차 확인)**
- vanja.io(듀엣·Claude Code 접점): https://vanja.io/claude-duet/
- newruntime("consumer agent with no developer API"): https://newruntime.ai
- parallel.ai(Muse 커스텀 통합): https://parallel.ai/articles/meta-muse-custom-integrations
- `calebgrimes/claude-duet-bridge`: https://github.com/calebgrimes/claude-duet-bridge
- @toninotion_("먼저 시스템을 만들어라"): https://www.threads.com/@toninotion_/post/DfKAwNhEcnD
- @realamrutpatil(클라우드 routine의 로컬 한계): https://www.threads.com/@realamrutpatil/post/DXxt-PVkpsa
- @kaiyen.dev(듀엣=사람 앞 창구): https://www.threads.com/@kaiyen.dev

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 0~4 계획과 현재 단계가 전제 — 이 문서는 그 계획을 접을지 말지를 다룬다
- 🔗 필수 선행 (1.0): [클로드 듀엣 vs 메타 뮤즈 — 실체·출시·요금·한도, 그리고 헷갈리는 8가지](2026-12-12-duet-vs-muse-architecture.md) — 두 제품의 API·로컬 접근·요금 사실을 먼저 확인해야 대체 판정이 성립한다
- 🛡️ 안전장치 (0.8): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md) — 예약 작업을 옮길 때 '끈 것만 있고 켠 게 없다'가 되지 않으려면 첫 실행 확인이 필요하다
- 🤝 함께 쓰기 (0.7): [클로드 CLI를 서버에 설치하기 — 비대화형(`claude -p`) 모드](../02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md) — headless(`claude -p`)가 우리가 실제로 부를 수 있는 유일한 실행 표면이다
- ↔️ 비교/대안 (0.5): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](2026-12-12-claude-duet-setup-and-context.md) — 대체가 아니라 창구로 쓸 때의 세팅 — 판단이 '흡수'로 기울 때만 연다

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.5): [클로드 듀엣 vs 메타 뮤즈 — 실체·출시·요금·한도, 그리고 헷갈리는 8가지](2026-12-12-duet-vs-muse-architecture.md) — 이 문서는 '제품이 무엇인가', 저 문서는 '내 환경에 쓸 것인가' — 판단 재료와 판단을 분리
- ↔️ 비교/대안으로 참조함 (0.5): [Meta Muse 운영 — SNS·숏폼·생활 대행 20종과 듀엣·피클·Claude Code 병행 패턴](2026-12-12-meta-muse-ops-and-duet-combo.md) — 같은 일을 자체 파이프라인으로 할지 뮤즈에 맡길지 — 판단 문서와 함께 읽는다

<!-- GRAPH_LINKS_END -->
