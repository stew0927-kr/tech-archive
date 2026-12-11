# 클로드 듀엣 vs 메타 뮤즈 — 실체·출시·요금·한도, 그리고 헷갈리는 8가지

<!-- relations
relations:
  - type: replaces
    target: ../02-claude-code-and-mcp/2026-11-29-claude-duet.md
    weight: 1.0
    note: 대기 명단은 2026-12-10 폐지 — 11-29의 초대 조건 서술은 무효이고 이 문서의 정식 출시·요금이 현재 값이다
  - type: synergy
    target: 2026-12-12-claude-duet-setup-and-context.md
    weight: 0.8
    note: 제품 사실(플랜·한도·한국 제약)을 확인한 다음에 하는 것이 Duet 세팅 — 이 문서가 전제다
  - type: synergy
    target: 2026-12-12-meta-muse-setup-and-spaces.md
    weight: 0.8
    note: 실체 규명표(같은 이름 다른 제품)를 먼저 보고 뮤즈 설치·설정으로 간다
  - type: synergy
    target: 2026-12-12-claude-duet-execution-and-cost.md
    weight: 0.7
    note: 한도·크레딧 구조(주간만 차감·이월 없음)는 실행 문서의 비용 계산 전제
  - type: alternative
    target: 2026-12-12-control-room-duet-muse-judgment.md
    weight: 0.5
    note: 이 문서는 '제품이 무엇인가', 저 문서는 '내 환경에 쓸 것인가' — 판단 재료와 판단을 분리
-->

**날짜** 2026-12-12 · **태그** `#ClaudeDuet` `#MetaMuse` `#실체규명` `#오해교정` `#요금` `#한도` `#한국제약` `#커넥터` `#숨은기능` `#Opus5.5` `#MuseSpark` `#출시타임라인`

**한 줄** 클로드 뮤즈는 존재하지 않는다 — 뮤즈는 **메타(Meta)**의 생활 에이전트(2026-09-08 미국 → **12-10 한국**, 무료+월 $20/$100), 듀엣은 **앤트로픽**의 업무 에이전트(2026-10-21 프리뷰 → **2026-12-10 대기 명단 폐지·153개국**, **Opus 5.5 기본**, **Pro 이상 필수·무료 불가**, 클로드·클로드 코드와 **주간 한도 공유**)이고, 두 제품 사이 공식 연동은 없다 · **읽을 때** "클로드 뮤즈가 뭐냐"·"듀엣 무료로 되냐"·"한국에서 뭐가 안 되냐"를 확인할 때, 두 제품 중 무엇을 켤지 고를 때, 게시글에서 본 숫자(6,000 vs 15,000 커넥터, $500 크레딧)를 검증할 때

## 원본 질문 & 캡처

"클로드 듀엣과 뮤즈"를 한 주제로 조사하라는 지시에서 출발했다. 네 팀(A 한국어 Threads·한국어 웹, B 영어권 Threads·심화 워크플로, C 뮤즈 한·영, D 자체 에이전트 환경 비교)이 2026-12-12 03시(KST) 기준으로 각각 958·388·358·447줄 보고서를 냈고, 이 문서는 그중 **제품 사실과 검증**만 뽑아 한 장으로 만든 것이다. 화면 캡처 없음(전부 공개 문서·게시글 텍스트).

**표기 규칙** — 조사팀이 원문을 직접 열어 확인한 1차 문서는 `[공식]`, 언론·블로그·가이드 사이트는 `[보도]`/`[2차]`, Threads 게시글은 URL까지 열어 본 경우 `[직접확인]`, 검색 색인 스니펫만 본 경우 `[색인]`, 확인하지 못한 것은 `[미확인]`이다. 요금·한도·커넥터 수는 **2026-12-11~12 시점 값**이며, 이 아카이브의 원칙대로 실행 전 `## 참고 링크`의 원본에서 다시 확인해야 한다.

## 기술 핵심 요약

### 1) 한 표로 끝내는 실체

| 질문 | 답 | 근거 |
|---|---|---|
| "클로드 뮤즈(Claude Muse)"가 있나 | **없다.** 앤트로픽 제품 목록(Claude·Code·Cowork·Duet·Tag·Science·Security)과 모델 목록(Fable 5.2·Opus 5.5·Sonnet 5.5·Haiku 5.5·Mythos 5.2)에 Muse가 없다. 메타도 Claude를 발표한 적이 없다 | `[공식]` Anthropic 제품·모델 페이지, `[2차]` "Claude Muse is not a thing" 분석 |
| 뮤즈는 누구 것인가 | **메타.** 개인 AI 에이전트 앱(muse.ai·iOS·안드로이드·웹·WhatsApp), 모델 **Muse Spark** | `[공식]` meta 뉴스룸(2026-09-08)·muse.ai·Meta 고객센터(ko) |
| 듀엣은 누구 것인가 | **앤트로픽.** 업무용 상시 에이전트, 기본 모델 **Opus 5.5** | `[공식]` claude.com/product/claude-duet·체인지로그·도움말 |
| "듀엣 뮤즈" 결합 제품이 있나 | **없다.** 공식 연동 0건. 사용자들이 하는 것은 목적을 나눠 맡기는 **병행** | `[공식]` 양사 문서에 상호 연동 언급 없음 / `[직접확인]` Threads 병행 후기 다수 |
| 같은 이름의 다른 것 | ① 메타 **Muse Code**(터미널 코딩 에이전트) ② 메타 모델군 **Muse Spark/Wonder/Ember/Image** ③ Interaxon **Muse** EEG 헤드밴드 ④ **MuseScore/Muse Hub** 악보 SW | `[공식]` dev.meta.ai·choosemuse.com·musescore.org |
| 한국어 Threads의 "뮤즈 코드" | 대부분 **초대 코드**다. 영어권 Muse Code와 철자만 같다 | `[직접확인]` 초대코드 품앗이 게시글 다수 |

> **왜 오검색이 되는가** — 앤트로픽은 제품명에 `Claude`를 붙이고(Claude Code·Claude Duet), 메타는 짧은 단어 브랜드를 쓴다(Muse·Dots). 두 습관이 겹쳐 "claude muse"가 자연스러운 검색어가 됐고, 2026-10-23 Google Trends에서 "claude muse"가 "muse"보다 높게 잡혔다(`[2차]`). 게다가 두 제품이 **같은 날(12-10) 한국에 들어와** 비교 기사·게시글이 한 문장에 두 이름을 나란히 쓴다.

### 2) 타임라인 — 같은 주에 두 제품이 열렸다

| 날짜 | 듀엣(Anthropic) | 뮤즈(Meta) |
|---|---|---|
| 2026-09-08 | — | 미국 출시(`[공식]` 뉴스룸) |
| 2026-10-21 | 리서치 프리뷰, 미국 Pro·Max·Ultra 대기 명단(`[공식]`) | — |
| 2026-11-06 | — | **스페이스(Spaces)** 전체 공개(`[공식]` metanewsroom·@zuck) |
| 2026-12-07 | — | EU 27개국(`[보도]`) |
| 2026-12-10(미국 시간) | **프리뷰 종료·대기 명단 폐지·153개국**·iOS/Android/**Mac**/웹, Team은 12-17 자동 활성, Enterprise 비공개 베타(`[공식]` 체인지로그) | **한국 정식 출시**, 제휴 9곳, 첫날 27만 명(`[보도]` 뉴스1) |
| 2026-12-10~2027-01-08 | 프로모션 크레딧 **주 $500**(2차 다수, 공식 프로모션 문구 미확인) | — |
| 2026-12-11 | 한국 보도("한국 포함 150여 개국") | 한국 사용기·요금 보도(29,000/149,000원) |

### 3) 요금·한도 — 구조가 다르다

| 항목 | 클로드 듀엣 | 메타 뮤즈 |
|---|---|---|
| 포함 플랜 | **Pro $20 / Max $100 / Ultra $200 / Team** — **Free 불가**, Enterprise 비공개 베타 | **무료** + Power **$20**(한국 보도 29,000원) / Maximum **$100**(149,000원) |
| 모델 | 기본 **Opus 5.5**. Pro·Team Standard는 **모델 선택 불가**(effort 자동). Max·Ultra·Team Premium은 **Fable 5.2 + effort 조절**(한도 더 빨리 소모) | **Muse Spark**(앱 내 버전 표기 없음). API는 `muse-spark-1.3` |
| 한도 | 클로드·**클로드 코드와 같은 5시간/주간 한도 공유**. **아침 브리프·체크인은 주간 한도만 차감(5시간 세션 미차감)**. 소진 시 브리프·체크인 중단, **루틴은 사용 크레딧을 켠 경우만** 지속 | 주 단위 토큰. 무료 수치는 메타 미공개(보도 **주 1억 토큰**). Power 주 5억·통화 10회/일, Maximum 주 30억·20회/일 |
| 결제·선물 | Link·Shop Pay는 **미국 Pro·Max·Ultra만** — 한국은 대신 결제 불가 | Stripe Link 원타임 카드(미국). 한국은 결제수단 추가 실패 체험기 `[보도]` |
| 프로모션 | 12-10~1/8 **주 $500**, **이월 없음**, 계정에 따라 **24시간 $75 상한**, **Duet이 시작한 Claude Code 세션·Cowork·Fast Mode·일부 장문 컨텍스트는 제외**(2차) | 초대코드: 가입 48시간 내 코드 입력 시 본인·코드 주인 각 10억 토큰(앱 안내문 기준, 공식 도움말엔 없음) |

### 4) 한국 제약 — "설치된다"와 "일이 끝난다"는 다르다

| 영역 | 듀엣 | 뮤즈 |
|---|---|---|
| 전화·문자 | **승인해도 불가** | 미국 비즈니스 번호 발신만, **한국어 통화 미지원**(Meta 답변 `[보도]`) |
| 결제 | 대신 결제 불가(Link/Shop Pay 미국만) | 제휴몰 단계적, 결제 페이지 진입 실패 사례(코레일 KTX `[보도]`) |
| 한국 서비스 커넥터 | 공식 커넥터에서 확인된 곳이 **카카오 PlayMCP·멜론·페이북 쇼핑 리워드 정도**로 매우 적다 | 제휴 9~10곳: 11번가·G마켓·무신사·29CM·마이리얼트립·쏘카·요기요·지니뮤직·CJ온스타일·올리브영 |
| 막는 곳 | 쿠팡(자체 브라우저도 차단, 12-04부터 AI 에이전트 차단), 네이버·코레일 로그인/예약 실패 사례 | 쿠팡 Access Denied, 네이버 쇼핑 로그인 차단, 캐치테이블·코레일 실패 |
| 업무 도구 | Gmail·캘린더·Drive·Slack·QuickBooks·HubSpot·Docusign·Calendly 등 | Meta 앱(IG·FB·Threads) 1차 연동이 강점, 업무 도구는 약함 |
| 없는 것 | 전화·문자, **Microsoft 365 커넥터**, Personal Finance, 컴퓨터 전체 파일, 증권 거래·계좌 이체·타인 계정(승인해도 불가), 티켓 예매 같은 생활 심부름(공식 "업무 중심이라 약함") | 개발 워커 용도, 로컬 PC 접근, 결제 완주 |

### 5) 공식 근거가 있는 "숨은 기능" 13개

| # | 기능 | 실무 의미 |
|---|---|---|
| 1 | **Google 커넥터 다중 계정**(개인+업무 Gmail/캘린더 동시) | 기존 Claude는 1개만 — 브리핑 시야가 계정 수만큼 넓어진다(단 노이즈 2배) |
| 2 | **모델·effort 선택**(Max·Ultra·Team Premium: Fable 5.2) | 잡무엔 낮게, 큰 작업엔 높게 — 한도 관리의 손잡이 |
| 3 | **Pause all scheduled tasks** | 체크인·모닝브리프·루틴 **일괄 정지** — 킬 스위치 |
| 4 | **Settings > Rules** | "한 번 정해두면 안 묻는 단계" 관리 |
| 5 | **Change Claude's access** | 프로젝트/Claude Code/Cowork에서 읽고 행동할 범위 지정 |
| 6 | **클라우드 브라우저 인계** | 내가 조작하는 동안 AI는 화면을 안 보고, 돌려주면 쿠키·로그인·장바구니까지 이어받는다 |
| 7 | **Tasks 재오픈** | 너무 일찍 닫힌 태스크 복구 |
| 8 | **Make 탭** | 리서치 브리프·재무모델·슬라이드·대시보드 **완성 파일 보관** |
| 9 | **음성 메시지** | 이동 중 큰 작업 위임 |
| 10 | **Mac 앱 허용 폴더 읽기** | Team/Enterprise는 오너가 먼저 켜야 함 |
| 11 | **결제는 Stripe Link/Shop Pay 경유** | 카드번호를 에이전트에 직접 주지 않는다(미국만 해당) |
| 12 | **비밀번호 별도 폼** | 기기에서 브라우저로 직접 전달, 채팅·메모리에 남지 않음 |
| 13 | **1Password for Agents 연동** | 에이전트가 로그인 요청 → 사용자 승인 → 에이전트는 값을 못 봄 |

뮤즈 쪽 숨은 기능은 성격이 다르다: **스페이스로 미니앱·대시보드 제작**, **인스타 DM에서 뮤즈에게 질문**, **커스텀 커넥터를 스스로 코드로 작성해 스킬로 저장**, **Tailscale로 집 PC 연결**(사용자 사례), **Sentinel이 모든 외부 통신을 승인**(기본값).

### 6) 오해 교정 8건 — 게시글에서 본 것을 그대로 믿지 말 것

| 주장(출처) | 실제 | 판정 |
|---|---|---|
| "결제·삭제 같은 **고위험 단계만** 승인받는다" (@yj.2791·@designermyo 계열) | 승인 대상은 **메일 발송·결제·문서 서명·삭제**. 반대로 이메일 초안 저장·게스트 없는 일정 추가는 묻지 않고, **예약 루틴은 먼저 묻지 않을 수 있다** | ⚠️ 과도한 단순화 — 루틴에 쓰기 단계를 넣을 때 사고가 난다 |
| "커넥터 **6,000개**" (@story_spoon, 10월 발표 인용) | 10월 공식 6,000+ / 12월 제품 페이지·보도 **15,000+**. 집계 기준(커넥터 vs 커넥터+플러그인+마켓 도구)은 미확인 | ⚠️ 구수치 |
| "**153개국**" vs "**150여 개국**" | 도움말 153, 제품 페이지 "more than 150" — **둘 다 공식** | ✅ 같은 사실의 다른 표기 |
| "듀엣은 **전용 토큰**이 따로 지급" (@yeon8079) | 공식은 "플랜 사용 한도를 함께 쓴다". 프로모션 크레딧이 **먼저** 차감되는 구조를 전용 토큰으로 오해한 것 | ⚠️ 표현 부정확 |
| "클로드 코드는 크레딧 제외" (@professional_jung) | 정밀하게는 "**Duet이 시작한** Claude Code 세션"이 제외. Duet 자체 작업용 코딩은 포함 | ⚠️ 조건 누락 |
| "**VPS 환경**을 쓸 수 있다" (@tilnote) | 공식 용어는 "클라우드의 자체 컴퓨터". VPS처럼 쓴다는 것은 **사용자 해석** | ⚠️ 해석 |
| "프리뷰 추가 요금 없음, 자동 작업도 기존 한도" (@jeong_seonguk2024) | 정식판도 동일(한도 공유). 단 프로모션 크레딧이 먼저 적용 | ✅ 대체로 맞음 |
| "티켓 예매 같은 생활 심부름이 약하다" | 공식 리서치 프리뷰 문서에 같은 취지 문구가 있다 | ✅ 맞음 |

### 7) 두 제품의 자리 — 경쟁이 아니라 담당 데이터가 다르다

| 축 | 메타 뮤즈 | 클로드 듀엣 | (참고) 피클 |
|---|---|---|---|
| 성격 | 생활 전반의 개인 에이전트 | 업무용 상사 보좌(chief of staff) | 한국 생활 특화(전화·국내 사이트) |
| 강점 데이터 | 인스타·스레드·페북·메신저·마켓플레이스, 국내 쇼핑·배달·여행 제휴 | 메일·일정·슬랙·문서·QuickBooks/HubSpot, 15,000+ 커넥터, Make 산출물 | 사람처럼 화면을 보고 누름, 전화 |
| 실행 환경 | Meta **Secure VM**(격리 리눅스+브라우저), **Sentinel** 통제 | Anthropic 클라우드 컴퓨터+브라우저, Mac 앱 허용 폴더 | 폰/PC 화면 조작 |
| 승인 | 발송·구매 전 승인, 전체 감사 추적 | 발송·결제·서명·삭제 전 승인(결제는 규칙과 무관하게 항상), 예약 루틴 예외 | 결제·본인인증 사용자 |
| 무료 여부 | **무료로 시작** | **무료 불가** | 무료(일일 한도) |

> 한국 사용자 게시글의 공통 결론은 "**이미 클로드 유료 구독 중이면 듀엣을 먼저 켜고**(추가 비용 0·메모리·스킬 승계), 전화·국내 사이트는 피클, 인스타 저장·국내 쇼핑·무료 입문은 뮤즈, 코딩·로컬 파일은 Claude Code"다(`[직접확인]` 다수). 다만 **듀엣이 클로드 코드 한도를 먹는다**는 불만이 가장 강하고, 프로모션 크레딧이 끝나는 **2027-01-09 이후의 비용은 아무도 측정하지 못했다**.

### 8) 전체 방법론 색인 — 6문서 · 69종(카탈로그 63 + 병행 패턴 6)

이 카테고리의 방법론은 문서별 접두어로 부른다. 표의 개수는 각 문서 `## 기술 핵심 요약`의 카탈로그와 1:1로 맞춘다.

| 접두어 | 문서 | 성격 | 개수 |
|---|---|---|---|
| **S** | [claude-duet-setup-and-context](2026-12-12-claude-duet-setup-and-context.md) | 세팅·메모리·채널·규칙·스킬 이관 | 19 |
| **X** | [claude-duet-execution-and-cost](2026-12-12-claude-duet-execution-and-cost.md) | 실행·검증·Claude Code 연계·비용·안티패턴 | 22 |
| **U** | [meta-muse-setup-and-spaces](2026-12-12-meta-muse-setup-and-spaces.md) | 뮤즈 세팅·프라이버시·사이드채팅·스페이스 | 18 |
| **N** | [meta-muse-ops-and-duet-combo](2026-12-12-meta-muse-ops-and-duet-combo.md) | SNS·숏폼·생활 대행·확장·병행 패턴 | 20 |
| **J** | [control-room-duet-muse-judgment](2026-12-12-control-room-duet-muse-judgment.md) | 우리 환경에 흡수할지·대체할지 판단 | 4 |
| **P** | [meta-muse-ops-and-duet-combo](2026-12-12-meta-muse-ops-and-duet-combo.md) §3 | 듀엣·뮤즈·피클·Claude Code 병행 패턴(카탈로그 밖) | 6 |
| 합계 | — | A/B/C 보고서의 80여 개를 중복 통합 | **69** |

## 에이전트 적용 방안

### 1) 이 문서를 언제 먼저 여는가

- **"뮤즈가 클로드 뮤즈냐"** 류의 질문 — 1) 표만 보고 답한다. 같은 이름 4개(뮤즈·Muse Code·Muse EEG·MuseScore)를 구분하지 않으면 이후 조사가 전부 어긋난다.
- **요금·한도 계산** — 3) 표의 "주간만 차감"과 "Duet이 시작한 CC 세션은 크레딧 제외" 두 줄이 비용 계산의 전제다. 4) 표의 한국 제약은 "되는데 안 끝난다"를 판정하는 기준이다.
- **게시글 숫자 검증** — 6) 표의 8건은 2026-12 Threads에서 실제로 도는 오해다. 브리핑·보고에 인용하기 전에 이 표를 통과시킨다.

### 2) 우리 환경에 바로 쓰는 세 문장

1. **듀엣은 "무료로 실험"이 불가능하다** — Free 플랜이 없어 Pro 이상이 필요하다. 이 사용자의 운영 원칙(유료 구독 최소화)에서는 **설치 전에 결정**해야 하는 유일한 항목이다.
2. **뮤즈는 0원 실험은 되지만 개발 도구가 아니다** — 생활·서류·예약 탐색까지만. 설치 직후 **AI 학습 옵트아웃을 앱·데스크톱 각각** 끄는 것이 첫 단계다.
3. **두 제품 모두 "창구"다** — 프로그램이 부를 API가 없어 워커로 쓸 수 없다. 이 판단의 전체 근거와 흡수 순서는 [판단 문서](2026-12-12-control-room-duet-muse-judgment.md)에 있다.

### 3) 이 문서를 갱신해야 하는 신호

- 커넥터 수·한도·플랜이 바뀔 때(특히 **2027-01-09 프로모션 종료**)
- 듀엣 **전용 API/SDK**가 나올 때(나오면 "창구" 판정이 바뀐다)
- 뮤즈 **한국어 통화**·결제 완주가 열릴 때
- Team 요금제 **12-17 자동 활성** 이후 조직 정책 사례가 나올 때

## 참고 링크

**Anthropic 1차**
- 제품: https://claude.com/product/claude-duet
- 정식 출시 체인지로그(2026-12-10): https://claude.com/changelog/claude-duet-out-of-research-preview
- 도움말(한): https://support.claude.com/ko/articles/17631495-claude-duet-시작하기
- Academy: https://academy.claude.com/ko/tutorials/use-claude-duet
- 안전·개인정보: https://claude.com/ko/resources/articles/claude-duet-safety-privacy-and-security
- 마켓플레이스: https://claude.com/marketplace/connectors-plugins
- 하네스 안티패턴(2026-12-08): https://claude.dev/blog/unhobbling-agent-harnesses/

**Meta 1차**
- 제품: https://muse.ai/
- 고객센터(ko) 시작하기: https://www.meta.com/ko-kr/help/superintelligence/1331373868832401/
- 고객센터(ko) 구독: https://www.meta.com/ko-kr/help/subscriptions/1021145227643680/
- Muse Code: https://dev.meta.ai/products/muse-code · 가격: https://dev.meta.ai/docs/pricing-rate-limits

**보도·2차(교차 확인용)**
- 연합뉴스(듀엣 한국): https://www.yna.co.kr/view/AKR20261211025700017
- ZDNet Korea: https://zdnet.co.kr/view/?no=20261211115141
- 전자신문(뮤즈 한국): https://www.etnews.com/20261210000079
- 코리아타임스(뮤즈 한국·전화 미지원): https://www.koreatimes.co.kr/business/tech-science/20261210/metas-muse-enters-korea-as-ai-agent-race-heats-up
- 뉴스1(무료 주 1억 토큰·첫날 27만): https://www.news1.kr/it-science/internet-platform/6382294
- "Claude Muse is not a thing": https://www.orcarouter.ai/blog/claude-muse-is-not-a-thing-meta-muse-explained
- develog 3자 비교(피클·뮤즈·듀엣): https://develog.develrocket.com/@wnqudgus1234/pickle-muse-claude
- OKKY 개발자 비교: https://okky.kr/articles/1568711

**같은 카테고리**
- [Duet 세팅·컨텍스트](2026-12-12-claude-duet-setup-and-context.md) · [Duet 실행·비용](2026-12-12-claude-duet-execution-and-cost.md) · [Muse 세팅·스페이스](2026-12-12-meta-muse-setup-and-spaces.md) · [Muse 운영·병행](2026-12-12-meta-muse-ops-and-duet-combo.md) · [우리 환경 판단](2026-12-12-control-room-duet-muse-judgment.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ⛔ 대체함 (1.0): [Claude Duet 대기신청 — 입력 항목과 조건](../02-claude-code-and-mcp/2026-11-29-claude-duet.md) — 이 문서의 방식은 그 문서를 대체합니다(그 문서는 더 이상 최신이 아님) — 대기 명단은 2026-12-10 폐지 — 11-29의 초대 조건 서술은 무효이고 이 문서의 정식 출시·요금이 현재 값이다
- 🤝 함께 쓰기 (0.8): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](2026-12-12-claude-duet-setup-and-context.md) — 제품 사실(플랜·한도·한국 제약)을 확인한 다음에 하는 것이 Duet 세팅 — 이 문서가 전제다
- 🤝 함께 쓰기 (0.8): [Meta Muse 세팅 — Secure VM·Sentinel·프라이버시 3설정과 스페이스 18종](2026-12-12-meta-muse-setup-and-spaces.md) — 실체 규명표(같은 이름 다른 제품)를 먼저 보고 뮤즈 설치·설정으로 간다
- 🤝 함께 쓰기 (0.7): [Claude Duet 실행·검증·비용 — 22종과 안티패턴 10종](2026-12-12-claude-duet-execution-and-cost.md) — 한도·크레딧 구조(주간만 차감·이월 없음)는 실행 문서의 비용 계산 전제
- ↔️ 비교/대안 (0.5): [듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안](2026-12-12-control-room-duet-muse-judgment.md) — 이 문서는 '제품이 무엇인가', 저 문서는 '내 환경에 쓸 것인가' — 판단 재료와 판단을 분리

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](2026-12-12-claude-duet-setup-and-context.md) — 플랜·한도·한국 제약을 확인해야 세팅 순서를 정할 수 있다(무료 플랜 불가)
- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안](2026-12-12-control-room-duet-muse-judgment.md) — 두 제품의 API·로컬 접근·요금 사실을 먼저 확인해야 대체 판정이 성립한다
- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [Meta Muse 세팅 — Secure VM·Sentinel·프라이버시 3설정과 스페이스 18종](2026-12-12-meta-muse-setup-and-spaces.md) — 뮤즈가 메타 제품이라는 실체와 요금·한국 제약을 먼저 확인해야 설정 순서가 맞는다

<!-- GRAPH_LINKS_END -->
