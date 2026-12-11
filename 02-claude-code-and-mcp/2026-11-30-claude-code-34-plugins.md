# 클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)

<!-- relations
relations:
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-30-earshot-sfx-guide.md
    weight: 0.7
    note: 이 목록의 '영상·이미지·소리' 칸에 있는 Earshot을 단독 문서로 확장한 것
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-30-claude-shorts-reels-guide.md
    weight: 0.7
    note: HyperFrames·Remotion·whisper를 같은 클로드 코드 폴더 셋 위에서 쓰는 실제 작업 순서
  - type: synergy
    target: 2026-11-15-skills-install-paths.md
    weight: 0.6
    note: 플러그인 vs 스킬 폴더 vs MCP 등록 — 설치 위치가 갈리는 지점
  - type: alternative
    target: 2026-11-27-claude-code-mods-4.md
    weight: 0.4
    note: 같은 '클로드 코드에 붙이는 도구'를 Mod/마켓플레이스 쪽에서 고른 목록
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md
    weight: 0.5
    note: Claude-Mem·Graphify와 Basic Memory가 겹치는 '세션 간 기억' 자리를 어디에 둘지
-->

**날짜** 2026-11-30 (원문 게시 2026-11-29) · **태그** `#ClaudeCode` `#플러그인` `#스킬` `#MCP` `#설치가이드` `#라이선스` `#토큰절약` `#shorts-pipeline` `#campo`

**한 줄** 클로드 코드에 붙일 수 있는 플러그인·스킬·MCP 34개를 설치 명령·별 수·라이선스까지 한 표로 정리한 글(33개 무료, Higgsfield MCP만 사용량 과금) — 그중 지금 우리 환경에 실제로 값이 나오는 것은 5~6개뿐이고, 나머지는 라이선스 표기가 없거나 이미 있는 도구와 겹친다 · **읽을 때** 클로드 코드에 도구를 더 붙일지 고를 때, 또는 `shorts-pipeline`·캠포·`control-room` 중 어디에 무엇을 붙일지 정할 때

## 원본 질문 & 캡처

`https://learn.bizni.us/learnus-claude-code-plugins-34` — BIZNIUS LEARN:US 「클로드 코드에 더할 수 있는 플러그인 34가지, 설치 명령과 저장소 주소까지 한 번에」(2026-11-29 게시, 카테고리 `클로드 코드 · 플러그인 · 설치 가이드`). 무료 로그인 세션으로 전문을 열람했고, 본문이 복사 방지 워터마크 레이어로 덮여 있어 문서 DOM(`#learn-article`)에서 본문·표·설치 명령·출처 표를 그대로 옮겼다. 캡처 이미지는 없음.

원문이 세운 구성: **가장 많이 묻는 5개는 설치 명령까지 자세히, 나머지 29개는 쓰임새별 표로.**

## 기술 핵심 요약

### 원문이 먼저 단 세 가지 전제
1. 클로드 코드를 쓰려면 계정이 필요하다 — 유료 구독(Pro 등) 또는 Anthropic Console(API 사용량 과금).
2. 설치 명령은 **2026-11-29 저장소 안내문**에서 옮긴 것. 안내가 바뀌었으면 저장소 최신 안내가 맞다.
3. 다른 사람의 서비스·앱은 허락된 범위에서만. 웹 수집·리버스 엔지니어링·앱 복제 도구는 각 서비스 약관·저작권·상표권 범위 안에서.

### 1) 자세히 다룬 5개

| # | 이름 | 하는 일 | 저장소·별·라이선스 | 설치 |
|---|---|---|---|---|
| 01 | **포니테일**(Ponytail) | 코드를 쓰기 전에 **이미 있는 코드·기본 기능으로 해결되는지 먼저 확인**하게 함. 새로 쓰는 건 필요한 만큼만, 입력값 검사·오류 처리·보안은 줄이지 않음. 저장소 주장: 같은 작업 39개 비교에서 코드 53%·토큰 45% 감소 | `DietrichGebert/ponytail` · 약 20.1만 · MIT | `/plugin marketplace add DietrichGebert/ponytail`<br>`/plugin install ponytail@ponytail` (한 줄씩) |
| 02 | **언슬롭**(Unslop) | AI가 만든 티 나는 화면(보라 그라데이션·번쩍이는 효과·이모지 라벨·고르지 않은 여백)을 찾아 제품 방향을 정하고 **디자이너가 검토하듯 한 단계씩** 고침. Next.js·React·Tailwind·일반 HTML 모두 | `heydamir/unslop` · 약 2.3만 · CC-BY-4.0 | `claude plugin install unslop --marketplace heydamir/unslop` (터미널, 설치 후 클로드 코드 재시작) |
| 03 | **엘리펀트 골드피시**(Elephant Goldfish Model) | 「코끼리」가 프로젝트 맥락을 기억하며 설계 문서 초안을 쓰고, 「금붕어」 검토자들이 **앞선 대화 없이** 초안과 초안이 가리키는 자료만 새로 읽어 빠진 가정을 찾음. 설계는 내가 승인한 뒤 구현 | `google/elephant-goldfish-model` · 약 2.4만 · Apache-2.0 (구글 공식 지원 제품 아님) | `claude plugin marketplace add google/elephant-goldfish-model`<br>`claude plugin install egm@egm` |
| 04 | **에이전트 리치**(Agent Reach) | 명령 하나로 레딧·유튜브·깃허브 글·자막 읽기·검색 도구 설치. 링크드인은 채용 공고만, X·인스타는 「실험」 단계. 읽기·검색은 별도 API 요금 없음, 음성→글은 Groq/OpenAI 키 | `Panniantong/Agent-Reach` · 약 11.6만 · MIT | 클로드 코드에 문장으로: `Agent Reach를 설치해 줘: https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md` |
| 05 | **클로드 코드 셋업**(Claude Code Setup) | 프로젝트 구조·라이브러리를 보고 **MCP·스킬·훅·서브에이전트·슬래시 명령 다섯 분야**에서 가장 도움 될 것 1~2개씩 추천. **읽기 전용** | `claude.com/plugins/claude-code-setup` (공식 `claude-plugins-official`) | `claude plugin install claude-code-setup@claude-plugins-official` |

- 포니테일 주의: 저장소는 GitHub `DietrichGebert/ponytail` 또는 npm `@dietrichgebert/ponytail` **에서만** 받으라고 안내.
- 언슬롭 라이선스: CC BY 4.0 — 스킬 자체를 고치거나 다시 공유할 때 제작자 표시. **내가 고친 화면에 붙는 조건은 아님.**
- 에이전트 리치 주의: 로그인이 필요한 곳은 **내 크롬 로그인 정보(쿠키)를 복사**해 씀 → 링크드인처럼 쿠키 복사·자동 수집을 약관으로 금지하는 곳에서는 쓰지 말 것. 주 계정 대신 보조 계정 권고.

### 2) 나머지 29개 (별 수는 2026-11-29 GitHub 확인값)

**코드를 덜, 더 바르게**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [Karpathy Skills](https://github.com/multica-ai/andrej-karpathy-skills) | 카파시가 짚은 AI 코딩의 흔한 실수를 바탕으로 작업 방식을 다듬는 CLAUDE.md 하나 | 약 23.7만 | 표기 없음 |
| [Superpowers](https://github.com/obra/superpowers) | 쓰기 전에 계획·시험·확인하게 하는 작업 방식 모음 | 약 32.9만 | MIT |
| [Matt Pocock Skills](https://github.com/mattpocock/skills) | 현업 엔지니어가 자기 작업에 쓰는 코딩 스킬 모음 | 약 33.5만 | MIT |
| [Everything Claude Code](https://github.com/affaan-m/ECC) | 스킬·기억·보안·조사 우선 개발까지 담은 큰 설정 모음 | 약 31.3만 | MIT |
| [Caveman](https://github.com/JuliusBrussee/caveman) | 답과 도구 출력을 짧게 줄여 토큰 절약 | 약 12.4만 | Apache-2.0 |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | 지난 세션 작업을 기억해 다음 세션에 다시 설명하지 않게 함 | 약 12.1만 | Apache-2.0 |
| [Graphify](https://github.com/Graphify-Labs/graphify) | 코드베이스·문서를 지식 그래프로 만들어 필요한 곳을 빨리 찾음 | 약 15.5만 | Apache-2.0 |
| [Agency Agents](https://github.com/msitarzewski/agency-agents) | 프런트엔드부터 마케팅까지 분야별 전문 에이전트 모음 | 약 17.1만 | MIT |

**검사와 보안**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | 마이크로소프트 브라우저 도구. 사이트를 직접 눌러 보고 양식을 채워 보며 화면 동작 점검 | 약 4만 | Apache-2.0 |
| [Security Audit (Cloudflare)](https://github.com/cloudflare/security-audit-skill) | 코드 보안 약점을 단계별로 찾고, 찾은 것을 따로 다시 확인 | 약 8만 | MIT |

**영상·이미지·소리**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [Higgsfield MCP](https://higgsfield.ai/mcp) | 여러 AI 모델로 이미지·영상 생성하는 공식 MCP. **사용 비용은 요금제에 따름** | 공식 서비스 | 서비스 약관 |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML 코드로 영상 만들고 편집해 MP4로 내보냄(HeyGen) | 약 9.2만 | Apache-2.0 |
| [Remotion Skills](https://github.com/remotion-dev/skills) | React·Remotion으로 영상 만드는 법을 알려 주는 스킬 | 약 8,300 | 표기 없음 |
| [Lemo Opuscar](https://github.com/lemomo-ai/lemo-opuscar) | 코드만으로 만드는 영상 스타일 99가지 | 약 2.3만 | 판정 없음 |
| [Reanimate](https://github.com/NiazMorshed2007/reanimate) | 애니메이션을 한 장면씩 분석해 똑같이 움직이는지 확인하며 다시 만듦 | 약 2,800 | MIT |
| [Earshot](https://github.com/Leonxlnx/earshot) | 말로 설명하면 효과음을 코드로 만들어 주는 도구 | 약 6,000 | MIT |
| [Blender MCP](https://github.com/ahujasid/mcp-for-blender) | 말로 지시해 블렌더에서 3D 장면을 만들고 고침(블렌더 재단 공식 아님) | 약 3.6만 | GPL-3.0 |

**조사·마케팅**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [Last 30 Days](https://github.com/mvanhorn/last30days-skill) | 레딧·X·유튜브·웹의 최근 한 달 이야기를 모아 요약 | 약 7.7만 | MIT |
| [Claude SEO](https://github.com/AgriciDaniel/claude-seo) | 기술 SEO·스키마·백링크·지역 검색 점검 | 약 3.3만 | MIT |
| [Instagram Agent Skill](https://github.com/Jakeschincariol/instagram-agent-skill) | 릴스 훅·캡션 점검 등 인스타 계정 운영 스킬 13개 | 약 1만 | MIT |

**여러 AI 모델 연결**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [OmniRoute](https://github.com/cheaper-inference/OmniRoute) | 주소 하나로 클로드 코드를 여러 모델 제공처에 연결하는 게이트웨이 | 약 9.1만 | MIT |
| [Free LLM API](https://github.com/tashfeenahmed/freellmapi) | 무료 모델 제공처를 주소 하나로 묶음. 저장소가 「개인 실험용」이라고 밝힘 | 약 6만 | MIT |

**소프트웨어 분석·만들기**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [REA](https://github.com/morluto/rea) | 앱 동작부터 실행 파일까지 분석하는 리버스 엔지니어링 도구 | 약 48.3만 | MIT |
| [Craft Anything](https://github.com/storytold/craft-anything) | 소프트웨어 동작 원리를 이해하고 나만의 버전을 만드는 스킬 | 약 4.5만 | Apache-2.0 |
| [Replica](https://github.com/Jakeschincariol/replica-skill) | 앱을 분석해 다시 만들고, 버그를 시험하고, 사용자 불만을 고치는 스킬 11개 | 약 1.1만 | MIT |
| [CLI-Anything](https://github.com/HKUDS/CLI-Anything) | 어떤 소프트웨어든 클로드가 다룰 수 있는 명령줄 도구로 바꿈 | 약 6.8만 | Apache-2.0 |

**데이터베이스 / 사업·커리어**

| 이름 | 하는 일 | 별 | 라이선스 |
|---|---|---|---|
| [Supabase MCP](https://github.com/supabase/mcp) | 클로드를 내 Supabase DB에 연결해 조회·관리 | 약 3,000 | Apache-2.0 |
| [Founder Skill](https://github.com/Jakeschincariol/founder-skill) | 출시 전에 가상 이사회·CFO·구매자 100명에게 아이디어를 시험 | 약 5,400 | MIT |
| [Career Ops](https://github.com/career-ops-hq/career-ops) | 채용 공고를 찾아 이력서와 맞춰 점수 매기고 공고마다 이력서 맞춤 | 약 8.5만 | MIT |

원문 주의: REA·Replica·Craft Anything은 **내가 권리를 가진 앱이나 허락받은 범위**에서만. 다른 회사 이름·로고·디자인·코드를 그대로 가져다 공개하면 상표권·저작권 문제.

### 3) 플러그인·스킬·MCP 차이 (원문 07)
- **스킬** = 클로드에게 일하는 방법을 알려 주는 안내서 묶음
- **MCP 서버** = 클로드를 브라우저·DB·영상 생성 서비스 같은 바깥 도구에 연결하는 통로
- **플러그인** = 스킬·서브에이전트·훅·MCP 서버를 한데 묶어 명령 한 줄로 설치하게 만든 꾸러미
→ 그래서 34개 중에는 플러그인으로 설치하는 것, 스킬 폴더에 넣는 것, MCP로 연결하는 것이 섞여 있다.

### 원문이 밝힌 출처
포니테일·언슬롭·엘리펀트 골드피시·에이전트 리치 저장소, Claude Code Setup 공식 페이지, Higgsfield MCP 공식 페이지, X 서비스 약관(`x.com/en/tos`), 링크드인 사용자 약관, 레딧 사용자 약관, 인스타그램 이용약관, 나머지 29개 저장소 표의 각 링크. "2026년 11월 29일 기준으로 작성".

## 에이전트 적용 방안

### 지금 우리 환경에 실제로 값이 나오는 것 (2026-11-30 기준 판단)

| 순위 | 도구 | 어디에 | 왜 지금 | 걸리는 점 |
|---|---|---|---|---|
| 1 | **Caveman** | 클로드 코드 전체(특히 `campo` 구현 세션) | 준혁님의 최대 제약이 **구독 한도**다. 답·도구 출력을 줄이는 것은 한도 소진을 늦추는 가장 싼 개입이고, 코드를 바꾸지 않는다 | Apache-2.0이지만 출력이 짧아지는 만큼 설명 밀도가 떨어질 수 있음 — 어려운 설계 대화에는 끄기 |
| 2 | **Ponytail** | `shorts-pipeline` 직접 코딩, 캠포 신규 기능 | "이미 있는 코드로 되는지 먼저 확인"은 우리 규칙(`src/models.py` 계약·어댑터 분리)과 같은 방향. 39개 작업 비교(코드 −53%, 토큰 −45%)는 **저장소 주장**이지 우리 측정이 아님 | 저장소가 `ponytail` 원본만 받으라고 못 박음(동명 사본 주의) |
| 3 | **Unslop** | 캠포 앱 화면, `shorts-pipeline` 스튜디오 UI | 캠포 2차 피드백이 계속 **UI 디자인**이었다(디자인 스킬 5종·`impeccable`·`ui-ux-pro-max` 계열). Unslop은 그 스킬들과 역할이 겹치지 않고 **AI 티 나는 패턴 제거**에 특화 | CC BY 4.0 — 스킬을 고쳐 재배포할 때만 출처 표시. 화면에는 조건 없음 |
| 4 | **Playwright MCP** | 캠포 웹 관리자·`control-room` 대시보드 검수 | 브라우저 MCP는 우리가 이미 쓰는 브라우저 자동화와 같은 일을 **클로드 코드 안에서** 하게 해 준다. "화면이 제대로 동작하는지"를 렌더링 비교 시안 대신 실제 클릭으로 확인 | 클로드 코드에 붙이면 그 세션이 브라우저를 잡으므로, 호두의 원격 브라우저 세션과 동시에 쓰면 충돌 |
| 5 | **Claude Code Setup** | `tech-archive`, `campo`, `shorts-pipeline` 각각 1회 | **읽기 전용** 추천이라 파일을 고치지 않는다. "이 저장소에 뭐가 없나"를 점검하는 감사 도구로 안전 | 추천만 하고 적용은 따로 — 추천을 그대로 따르지 말고 우리 규칙(브랜치·PR)으로 |
| 6 | **Earshot** | `shorts-pipeline` 효과음 레이어 | 영상·소리 칸에서 유일하게 **결정적 산출물**(효과음)을 만든다. 단독 문서로 정리: [earshot-sfx-guide](../04-video-and-content-ai/2026-11-30-earshot-sfx-guide.md) | uv·ffmpeg·모델 1.1GB 전제 |

### 일부러 지금은 안 붙이는 것
- **Claude-Mem / Graphify** — '세션 간 기억'과 '문서 지식 그래프'는 이미 우리가 다른 방식으로 갖고 있다(`memory/`·이 저장소의 `relations`/`GRAPH.json`, 그리고 [Basic Memory](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) 후보). 셋을 동시에 붙이면 **기억이 세 곳으로 갈라진다.** 하나를 고른 뒤 나머지를 비교하는 순서가 맞다.
- **OmniRoute / Free LLM API** — 한도 폴백은 이미 `CLAUDE.md`→`agy`(Neon)·OpenRouter 경로가 문서로 정해져 있다([claude-code-local-limit-switch](2026-11-30-claude-code-local-limit-switch.md)). 게이트웨이를 하나 더 두면 장애 지점만 늘어남. Free LLM API는 저장소 스스로 「개인 실험용」.
- **Karpathy Skills / Remotion Skills / Lemo Opuscar** — 라이선스 **표기 없음/판정 없음**. 준혁님은 남의 스킬을 그대로 쓰기보다 조건을 확인하고 쓰는 쪽이므로, 쓰려면 저장소 `LICENSE`부터 확인.
- **Blender MCP** — GPL-3.0. 우리 파이프라인(FFmpeg·papercraft)에 3D를 넣을 계획이 없고, GPL 코드를 섞으면 배포 시 조건이 따라온다.
- **REA / Replica / Craft Anything / CLI-Anything** — 앱 복제 계열. 캠포는 이미 우리 앱이고, 남의 앱 분석은 약관·상표권 경계가 가장 좁다.
- **Founder Skill / Career Ops / Agency Agents** — 지금 하는 일(학업·캠포·쇼츠)에 직접 붙는 자리가 없음.

### 붙이는 순서 (권장)
1. **Caveman**만 먼저 — 한도 효과를 체감하고, 어려운 대화에서 끄는 습관을 들인다.
2. 캠포 UI 작업 주간에 **Unslop** — 기존 디자인 스킬 5종과 **같은 세션에 동시에 걸지 않는다**(지시가 서로 덮어쓴다).
3. `shorts-pipeline` 리팩토링 때 **Ponytail** — 단, 준혁님 규칙대로 쇼츠 코드는 클로드에 넘기지 않고 직접 쓰는 중이므로, 이 스킬은 **직접 쓸 때의 보조**로만.
4. 검수 단계에서 **Playwright MCP** 또는 **Claude Code Setup**(읽기 전용) 중 하나.

> 설치 자체는 준혁님 계정·PC에서 일어나는 일이라 여기서 대신 실행하지 않았다. 위 명령은 원문 그대로이며, 실행 전 `## 참고 링크`의 저장소에서 현재 안내를 확인한다.

## 참고 링크

- 원문: https://learn.bizni.us/learnus-claude-code-plugins-34
- 포니테일: https://github.com/DietrichGebert/ponytail
- 언슬롭: https://github.com/heydamir/unslop
- 엘리펀트 골드피시: https://github.com/google/elephant-goldfish-model
- 에이전트 리치: https://github.com/Panniantong/Agent-Reach
- Claude Code Setup(공식): https://claude.com/plugins/claude-code-setup
- Higgsfield MCP: https://higgsfield.ai/mcp
- 나머지 29개 저장소: 위 표의 각 링크
- 약관: X https://x.com/en/tos · 링크드인 https://www.linkedin.com/legal/user-agreement · 레딧 https://redditinc.com/policies/user-agreement · 인스타그램 https://help.instagram.com/581066165581870

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](../04-video-and-content-ai/2026-11-30-claude-shorts-reels-guide.md) — HyperFrames·Remotion·whisper를 같은 클로드 코드 폴더 셋 위에서 쓰는 실제 작업 순서
- 🤝 함께 쓰기 (0.7): [이어샷(Earshot) — 클로드에게 '귀'를 달아 효과음을 코드로 고르고 만들기 (learn.bizni.us 원문 수록)](../04-video-and-content-ai/2026-11-30-earshot-sfx-guide.md) — 이 목록의 '영상·이미지·소리' 칸에 있는 Earshot을 단독 문서로 확장한 것
- 🤝 함께 쓰기 (0.6): [클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점](2026-11-15-skills-install-paths.md) — 플러그인 vs 스킬 폴더 vs MCP 등록 — 설치 위치가 갈리는 지점
- 🤝 함께 쓰기 (0.5): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](../01-agents-and-orchestration/2026-11-30-basic-memory-mcp.md) — Claude-Mem·Graphify와 Basic Memory가 겹치는 '세션 간 기억' 자리를 어디에 둘지
- ↔️ 비교/대안 (0.4): ["Orca가 필요 없어지는" Claude Code Mod 4종 조사](2026-11-27-claude-code-mods-4.md) — 같은 '클로드 코드에 붙이는 도구'를 Mod/마켓플레이스 쪽에서 고른 목록

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](../01-agents-and-orchestration/2026-11-30-headroom-token-compression.md) — 포니테일은 '덜 쓰기'(출력·코드량), headroom은 '덜 보내기'(입력) — 같은 한도·비용 문제의 양쪽
- 🤝 이 문서와 함께 쓰기 (0.7): [Chrome DevTools MCP `--autoConnect` — 평소 로그인된 내 크롬에 클로드 코드를 붙이는 공식 서버, 어디까지 맡겨도 되나](2026-12-01-chrome-devtools-mcp-autoconnect.md) — 34개 목록에서 4순위였던 'Playwright MCP' 자리를 대신 채울 수 있는 공식 대안 — 플러그인 설치 명령이 여기 있다
- 🤝 이 문서와 함께 쓰기 (0.7): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](2026-12-01-playwright-vs-playwriter.md) — 이 문서 4순위였던 'Playwright MCP'를 CLI+skill로 바꿀지 판단하는 근거가 여기 있다
- 🤝 이 문서와 함께 쓰기 (0.7): [이어샷(Earshot) — 클로드에게 '귀'를 달아 효과음을 코드로 고르고 만들기 (learn.bizni.us 원문 수록)](../04-video-and-content-ai/2026-11-30-earshot-sfx-guide.md) — 플러그인 34개 목록의 '영상·이미지·소리' 칸에 있던 항목을 단독으로 확장
- 🤝 이 문서와 함께 쓰기 (0.6): [Spotted in Prod — 에이전트 기반 프로덕션 UI·모션 레퍼런스 수집](../06-tools-and-ui/2026-12-01-spottedinprod-agent-workflow.md) — 수집한 레퍼런스를 Impeccable·UI 디자인 스킬과 함께 시안 개선에 활용
- 🤝 이 문서와 함께 쓰기 (0.5): [클로드 트레이더 스킬(Trader Skill) — SEC 공시·실적·의원 거래를 공개 자료로 직접 읽기 (learn.bizni.us 원문 수록)](2026-11-30-claude-trader-skill-sec.md) — 같은 '링크 한 줄로 스킬 묶음 설치' 패턴 — 34개 목록 밖의 스킬 사례
- ↔️ 비교/대안으로 참조함 (0.5): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](2026-12-12-everything-claude-code-ecc.md) — 같은 '클로드 코드에 무엇을 붙일까'를 34개 목록에서 골라 하나씩 붙이는 방식 vs ECC 한 팩을 통째로(또는 스킬만 발췌해) 붙이는 방식

<!-- GRAPH_LINKS_END -->
