# 3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md
    weight: 0.7
    note: "`AGENTS.md` 공용화와 34,686B→21,416B 압축의 근거 — Codex의 32KB 뒤 잘림 상한과 함께 읽는다"
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-instruction-layer.md
    weight: 0.6
    note: 어느 에이전트가 들어와도 같은 규칙 파일에서 시작하는 지시 계층의 실제 구현
  - type: synergy
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.7
    note: "`BrainAdapter`·3단 라우팅은 이 글의 '교대 가능한 본부장·한도 자동 폴백'을 이미 일부 구현한 조각"
  - type: synergy
    target: 2026-11-29-async-agent-inbox-protocol.md
    weight: 0.7
    note: "`agent-inbox` 폴더 이동 선점 락 ↔ 이 글의 `backlog.json`·`REPORT_TO_HQ.md`·3초 순찰"
  - type: guards
    target: 2026-12-01-antigravity-terms-update.md
    weight: 0.8
    note: "`agy`(Neon)를 래퍼·워커로 불러도 되는지 — 2026-12-01 약관 개정 6조를 먼저 확인"
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md
    weight: 0.7
    note: 한도 소진 시 다른 모델·도구로 넘기는 두 방식 — StopFailure 훅/keep going vs 예약 실행기 폴백
  - type: synergy
    target: ../00-threads-automation-inbox/2026-12-05-git-worktree-parallel-agents.md
    weight: 0.7
    note: 워커를 별도 worktree에서만 수정하게 해 같은 파일 덮어쓰기 충돌을 막는 근거
  - type: synergy
    target: ../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md
    weight: 0.7
    note: 예약 17건 이관과 첫날 한도 문구 패턴 누락 — 이관 직후 첫 실행을 확인해야 하는 이유
  - type: synergy
    target: ../00-threads-automation-inbox/2026-12-05-unattended-run-recovery.md
    weight: 0.6
    note: 무인 예약 실행기·권한 프로파일 잠금·한도 문구 패턴 감지가 멈추지 않게 하는 장치
  - type: alternative
    target: ../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md
    weight: 0.3
    note: ECC는 통째로 깔는 하네스 팩, 이 글은 한 사람이 직접 굴리며 개편한 범용 하네스 사례
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-solo-business-rule-files.md
    weight: 0.6
    note: 규칙·기억·상태를 폴더마다 파일로 두는 7종 표준 파일과 같은 계열
  - type: synergy
    target: ../00-threads-automation-inbox/2026-12-04-done-line-rollback.md
    weight: 0.6
    note: 규칙을 덮어쓰기 전에 한 줄 원복 스크립트·13개 파일 왕복 시험으로 되돌릴 수 있게 한 절차
  - type: alternative
    target: 2026-11-29-herdr-and-orca-strategy.md
    weight: 0.3
    note: Herdr·Orca는 사람이 여러 CLI 세션을 관제, 이 글은 본부장이 CLI로 회사를 굴리고 교대하는 쪽
  - type: synergy
    target: 2026-11-30-agent-architecture-roadmap.md
    weight: 0.6
    note: 통합 로드맵 Phase 2~4의 "도구 하나에 묶이지 않는 두뇌" 목표에 붙는 운영 사례
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-verification-layer.md
    weight: 0.6
    note: 같은 모델이 짜고 채점하지 않게 Codex Plus를 교차 검증 전담으로 둔 분리
  - type: synergy
    target: ../00-threads-automation-inbox/2026-12-14-hindsight-gbrain-learning-memory.md
    weight: 0.5
    note: "`LESSONS.md`·`HANDOFF.md`로 세션·모델이 바뀌어도 배운 것을 이어받는 발상"
-->

**날짜** 2026-12-23 · **태그** `#Threads` `#하네스` `#AGENTS.md` `#멀티에이전트` `#Orchestration` `#Antigravity` `#agy` `#Neon` `#Codex` `#ClaudeCode` `#GitWorktree` `#fallback` `#quota` `#노력도` `#구독` `#예약작업` `#control-room`

**한 줄** 맥미니 한 대에서 Claude Code·Codex·Antigravity(`agy`) 3종을 "본부장이 교대해도 그대로 도는 AI 회사"로 뜯어고친 개편기 — `AGENTS.md` 공용화(34,686B→21,416B, 규칙 75개 빠짐 0건)와 7종 표준 파일·Git worktree 격리, 앱 예약 17건을 맥미니 자체 실행기로 옮기고 `agy Neon → agy Opus → Codex Sol → Claude` 순 자동 폴백, 같은 Neon도 `high/mid/low` 노력도로 나누고 Claude Max x5를 Pro로 내려 Google AI Ultra를 주력으로 재편 · **읽을 때** 여러 AI CLI에 일을 나눠 굴리다 한도·앱 종속 예약·규칙 중복 관리로 막혔을 때, `AGENTS.md` 공용화·한도 문구 패턴 폴백·노력도 분리를 내 환경에 가져올지 판단할 때

## 원본 질문 & 캡처

2026-12-20 저녁 Threads 공유 링크로 받은 글을 같은 날 브라우저로 5편짜리 스레드와 끝에 걸린 블로그 상세글까지 읽어 정리해 두었고, 2026-12-23 "일단 이거 기록해줘"로 tech-archive 편입을 맡았다. 화면 캡처는 없다.

- Threads: `@tuigunhu_macmini` 5편 — https://www.threads.com/@tuigunhu_macmini/post/DhKxZcIEhPH (2026-12-20 조회 기준 2일 전)
  > "클로드 코드, 코덱스, 안티그래비티 중에 뭘 쓸지 고민하는 글이 자주 보여 나는 못 골라서 맥미니 한 대에 셋을 다 앉혀 뒀는데, 네온(Neon)에 영상편집 한 번 맡겼다가 AI 회사 구조를 통째로 갈아엎었다. 클로드 Max 주간 한도가 95%까지 차서 저녁 작업을 접던 날이 잦았거든. 이왕 뜯어고치는 김에 셋 중 누구를 메인으로 세워도 그대로 돌아가는 범용 하네스로 바꿔 버림"
- 블로그: 「네온(Neon)에 영상편집 맡겼다가 AI 회사 구조를 통째로 바꿨습니다｜구글 Ultra·코덱스·클로드 3종 하네스 개편기」 — https://tuigunhu.com/48 (퇴근 후 맥미니, 2026-12-16 19:10)
- 원문이 밝힌 수치 출처: 맥미니 실행 기록(12/1~12/7 일꾼·Codex 호출, 12/7~12/10 예약 이관·테스트·라우팅 설정 v99). 보안상 세부 권한 목록과 개인 경로는 원문에서 제외했다.

## 기술 핵심 요약

### 1) 개편 전 구조와 계기

- **개편 전**: Claude Code 하나가 중심. 프로젝트 폴더마다 클로드 코드 세션("파트장")을 두고, 회사 전체를 총괄하는 "본부장" 세션이 결재 정리·현황판 갱신·파트 순찰을 맡겼다.
- **Codex(반대 검토)**: 10월부터 GPT-6 Astra를 반대 검토 담당으로 붙였다. 같은 회사 모델이 짜고 채점하면 눈이 같아지지 않게 일부러 다른 회사 모델에게 버그·빈틈을 찾게 한 것. 10월 1일~12월 첫 주 Codex 호출 **547번 중 반대 검토가 432번**.
- **Antigravity(실무 일꾼)**: 12월 1일 `agy`(Antigravity CLI)를 들였다. 클로드 코드가 지시서를 쓰면 래퍼 스크립트가 안티그래비티를 호출하고, 결과를 변경분(patch)으로 받아 파트장이 검토·반영.
- **하네스**란: 모델 자체의 똑똑함이 아니라 모델을 감싸 일을 나누고, 실행 결과를 검증하고, 한도가 찼을 때 넘기고, 위험한 작업을 막는 규칙·도구·운영 틀 전체.

**왜 통째로 바꿨나 (5가지)**

1. 토큰이 너무 빨리 닳았다 — 11월 말부터 2주치 기록에서 전체 가중 토큰 약 **9억 7천만(972.6M)**, 본부 토큰의 **67%가 순찰 깨움 뒤**에 빠졌다. 파트장(Claude Opus)이 파일 수정·테스트까지 직접 잡으니 Claude Max 주간 한도가 **95%**까지 차 저녁 작업을 접는 날이 잦았다.
2. 영상편집 파트에 Gemini 4 Neon을 먼저 맡겨 봤다(Google AI Pro → Ultra).
3. 결과가 기대 이상 — 12월 1일~7일 오후 첫 주에 `agy` 일꾼이 **70건**(Neon 67건 중 성공 40건, `agy Opus` 3건), 그중 영상편집이 42건(30건 성공). 같은 기간 클로드 코드와 합친 전체 출력 토큰의 **21%**(가중치 6.8%)를 받아냈다.
4. 옮기려니 기존 하네스가 클로드 코드 전용 세션, **클로드 앱 안의 예약 작업**, 코덱스 전용 스크립트에 꽉 묶여 있었다. 클로드 한도가 끝나면 예약 작업까지 같이 멈췄다.
5. 그래서 목표를 키웠다 — "**클로드든 안티그래비티든 코덱스든 어떤 에이전트를 본부장으로 앉혀도 똑같은 규칙과 도구로 그대로 돌아가는 범용 하네스**".

**초기 일꾼 투입 첫 주의 사고 3건** — 모두 AI 실력이 아니라 일을 넘기고 받는 길(하네스)이 엉성해서 생긴 사고로 분류한다.

- 터미널에서 `nohup … &`로 띄운 작업이 끝난 줄도 모르고 한 시간 가까이 기다림
- 래퍼가 시작 단계에서 거부했는데 파트장은 "돌고 있어요"라고 보고
- 아직 커밋하지 않은 파일을 일꾼 작업 공간에서 못 봄

### 2) 새 4단 구조

| 층 | 내용 |
|---|---|
| 1. 지휘 | 사람(대표)은 AI 사무실 앱·결재함으로 지시·승인만. 교대 가능한 본부장이 `patrol`·`decisions`·`workers`·`board` CLI로 회사를 조율 |
| 2. 일감·한도 | 주력 Google AI Ultra · 교차 검증 Codex Plus · 핵심 안전망 Claude Pro. 한도가 닳으면 옆 칸으로 자동 전환 |
| 3. 작업 루프 (개편의 심장) | `requirements.md` 정의 → `backlog CLI` 등록 → `Git worktree` 격리 실행 → `LESSONS.md`·`HANDOFF.md` 노하우 축적 → `REPORT_TO_HQ.md` 보고·3초 순찰 → 결재·완료 반영 (6단계 피드백 루프) |
| 4. 바닥 | 외부 비서(피클·뮤즈), 무료 로컬 LLM(Ollama), 독립 예약 실행기, 안전장치 |

### 3) 실제로 바꾼 여섯 가지

**① 교대 가능한 본부장 + `AGENTS.md` 공용 규칙**

- 모든 에이전트가 공통으로 읽는 `AGENTS.md`에 규칙을 모으고, 클로드 전용 `CLAUDE.md`는 **첫 줄에서 `AGENTS.md`를 그대로 불러오는** 참조로 바꿔 규칙 중복 관리를 없앴다.
- 본부 규칙 문서를 **34,686바이트 → 21,416바이트**로 압축(규칙 75개 빠짐 0건) — 다른 에이전트가 앞부분만 읽다 잘리지 않게.
- 12월 4일 "파트장은 판단·지시·검토만, 파일 수정·구현·테스트는 크기와 무관하게 워커에게" 워커 우선 규칙 적용. 규칙만 덮어쓰지 않고 **한 줄로 원복하는 되돌리기 스크립트**를 먼저 만들어 13개 파일 왕복 시험을 통과한 뒤 반영.
- 실전 교대: 클로드 한도가 바닥나기 직전에 안티그래비티 본부장으로 자리를 넘겼더니 순찰 확인·결재 정리·블로그 배포 지시·웹운영 요청이 같은 CLI로 끊기지 않고 그대로 돌았다.

**② 흩어졌던 파트 폴더를 팀별로 대이사**

- 루트에 나란히 쌓인 프로젝트 폴더 19개를 팀별 폴더로 옮겨 루트 폴더를 11개로 줄였다.
- 개발실 `dev/` 6개 · 마케팅팀 `marketing/` 4개 · 전략팀 `strategy/` 4개 · 비서실 `secretary/` 2개(뮤즈, 피클). 단일 프로젝트 팀(웹운영·영상·백업 등)과 본부 `company/`만 루트에 남김.
- 미리보기·되돌리기·**예약 겹침 시간대 차단 가드**가 들어간 전용 이사 도구로 처리하고, 옛 경로를 바라보는 스크립트가 깨지지 않게 바로가기 호환을 남겼다.

**③ Git worktree 격리 + 폴더마다 7종 표준 파일**

- 각 파트 폴더를 독립 저장소로 정리하고, 실제 코드·문서를 고치는 워커는 반드시 **별도 Git worktree**에서 작업. 끝나면 본부·검토자가 diff만 따로 보고 한 줄 명령으로 안전하게 반영.
- 모든 파트 폴더에 같은 기본 파일 7종을 두어, 모델·채팅 세션이 바뀌어도 노하우가 폴더 안에 남게 했다.

| 기본 파일 | 역할 |
|---|---|
| `AGENTS.md` | 클로드·안티그래비티·코덱스 등 어떤 AI가 투입되든 공통으로 지켜야 할 파트 규칙과 작업 원칙 |
| `CLAUDE.md` | 클로드 전용 추가 설정 — 첫 줄에서 `AGENTS.md`를 그대로 불러와 규칙 중복 없이 관리 |
| `requirements.md` | 이 파트가 무엇을 만들고 무엇은 하지 않을지, 완료 기준을 적은 명세서(요구사항이 바뀌면 함께 갱신) |
| `backlog.json` + 백로그 CLI | 작업 상태(`todo`·`doing`·`blocked`·`done`)와 결과물 파일 위치를 적는 유일한 원본. 파일 직접 편집을 막고 전용 CLI로만 관리 |
| `HANDOFF.md` | 세션이 끝나거나 에이전트가 바뀔 때 현재 진행 상황과 다음 차례를 넘기는 인수인계서 |
| `LESSONS.md` | 실수·대표 피드백·재발 방지책을 쌓아 다음 세션에서 같은 실수를 반복하지 않게 하는 노하우 저장소 |
| `REPORT_TO_HQ.md` | 최종 완료(`[완료]`)·결재 요청(`[결재]`)·막힘(`[막힘]`) 세 가지만 본부에 올리는 공식 보고 통로(순찰이 3초마다 감시) |

- 파트 성격에 따라 정기 예약 정의(`schedules/`), 긴 절차서(`playbooks/`), 웹운영 처리 결과(`WEB_RESULTS.md`)를 같은 폴더 아래에 더 둔다.

**④ 예약 작업 독립 — 특정 앱 예약에서 기기 자체 예약 실행기로**

- 이전에는 아침 글감 정리, 주간 짤 후보 수집, 네이버·블로그 정시 게시가 클로드 앱 안의 예약 기능에 묶여 있어 한도가 떨어지면 예약까지 통째로 쉬었다.
- 원칙: "에이전트별로 예외를 두지 말고, 예약은 모두 같은 방법으로 돌리자".
- 12월 7일 밤 설계·구현(예상 9~11시간 → 1차 구현·검토 약 1.3시간). 본부 테스트 **442개**·웹운영 테스트 **860개**·실행기 재시험 **11건** 통과 후, 12월 8일 오전에 총 **17개 예약**(운영·웹운영 10 + 모델 작업 7)을 맥미니 자체 예약 실행기로 이관. 켜져 있던 옛 앱 예약 0개, 예약 켬·끔 반영 시간 11초 이내.
- 실행기 안에서 한도가 걸리면 **`agy Neon → agy Opus → Codex Sol → Claude`** 순서로 자동 전환.
- 첫날 저녁 쓰레드 답글 예약이 클로드 세션 한도에 걸렸는데, 실행기에 **그 한도 문구 패턴이 없어** 한도로 못 알아보고 멈추는 사고가 났다. 바로 패턴을 추가하고 시험 7개를 덧붙였다.

**⑤ 3종 구독 재편과 노력도(high / mid / low) 배치**

| 구독 | 역할 | 모델·노력도 배치 |
|---|---|---|
| Google AI Ultra (주력 · 독립 버킷 2개) | 실무 주력·설계·정기예약·도식 생성 1순위 | Neon(high): 개발실 6개 파트·영상편집·본부 코드 · Neon(mid): 마케팅 4개·전략팀·정기예약·QA · Neon(low): 파일 탐색·단순 추출 · agy Opus(mid): 설계·계획 1순위 및 2순위 대체 |
| Codex Plus (교차 검증) | 배타적 리뷰·외부 조사·그림 2순위 | Astra 6.2(mid): 반대 검토·외부 조사 1순위 · Sol 6.2(mid): 비밀 파일 없는 작업·그림 생성 2순위 |
| Claude Pro (Max x5에서 다운그레이드) | 핵심 안전망·로그인 웹운영·백업 | Aside 웹운영: 블로그·네이버·SNS 게시 전담 · 백업팀 1순위 및 최후 비상 설계·서브에이전트 |

- **핵심 1**: Claude Max x5를 Claude Pro로 내리고 Google AI Ultra를 주력으로 세웠다. Ultra 안에서도 Gemini 계열(Neon)과 서드파티 계열(`agy Opus`)이 **독립 한도 버킷**으로 돌아 한쪽이 닳아도 다른 쪽이 이어받는다.
- **핵심 2**: 같은 Neon이라도 모든 일에 최고 노력도를 쓰지 않고 `high`(코드 작성·영상편집) / `mid`(글·전략·예약) / `low`(파일 찾기·단순 추출) 세 단계로 나눠 품질을 지키면서 토큰 소모를 낮췄다.
- AI 사무실 앱(Mac용)에 **워커 배치 설정창**을 만들어, 5시간·주간 한도와 리셋 시각을 보면서 파트별 주 워커·대체 순서, 상황별(조사·검토·계획 등) 에이전트 순서, 칸별 모델·노력도를 위아래 버튼으로 바꾸게 했다. 민감한 설정은 결재 잠금으로 보호.

**⑥ 외부 비서·로컬 LLM과 안전장치**

- 일상 비서·일반 그림 생성 1순위는 피클, 기록·브리핑·주간 글감은 뮤즈. 단순 문서 항목 뽑기·정시 보고서 비상 대체는 맥미니 로컬 LLM(Ollama, 추가 비용 0원).
- **비밀 폴더 자동 제외**: 인증 파일·민감 기록이 있는 파트는 Codex 호출 대상에서 시스템이 자동으로 뺀다.
- **실행기 권한 프로파일 잠금**: 무인 예약 실행기가 쓰는 모델·실행 권한은 **승인 해시**로 잠겨 있어 몰래 설정을 바꾸면 실행 전에 멈춘다.
- **순찰 감시 + 사람 결재선**: 순찰 스크립트가 파트장 직접 수정 횟수·미반영 웹 결과·실행기 알림을 살피고, 결제·계정·영구 삭제·외부 게시는 결재함에서 대표가 직접 승인해야 넘어간다.

### 4) 한계·주의점 (원문이 꼽은 것)

- **하나부터 시작하라** — 도구를 셋으로 나누고 범용 하네스를 세우면 규칙·래퍼·한도 문구·권한 잠금까지 챙길 일이 같이 늘어난다. 한도 때문에 일이 멈추는 날이 잦아지거나 같은 AI가 자기 코드를 검사하는 게 불안해지는 시점에 한 명씩 늘리는 편이 덜 피곤하다.
- **AI가 빠른 만큼 사람이 기다리는 시간은 그대로** — 10시간쯤 잡았던 실행기 뼈대가 1시간 반 만에 나왔지만, 결재·한도 리셋 대기·게시 보호 시간을 피하는 "기다리는 시간"은 줄지 않았다. 그래서 작업 계획을 **에이전트 작업 시간 / 기계 처리 시간 / 사람 확인 대기** 세 칸으로 나눠 적는다.
- **남은 숙제**: 클로드 본부장은 순찰 감시가 깨워 주면 알아서 반응하지만, 안티그래비티·코덱스 본부장은 스스로 깨우는 기능이 약해 바깥에서 깨워 주는 도구를 계속 다듬는 중.
- 수치는 그 사람의 맥미니 기록 값이라 일반화할 수 없다. 특히 972.6M·70건·442/860 테스트 같은 숫자는 이 환경의 값으로만 읽는다.

## 에이전트 적용 방안 (내 구성에 가져갈 포인트)

**먼저 대응표** — 이미 가진 조각과 이 글이 바꾼 것의 차이.

| 이 글의 장치 | 이미 가진 대응 조각 | 차이(빠진 것) |
|---|---|---|
| 교대 가능한 본부장 + `AGENTS.md` 공통 규칙 | 레포별 `CLAUDE.md` + `docs/ROADMAP.md` 루프, `agent-toolkit` | 규칙이 클로드 전용 파일에만 있어 다른 에이전트(`agy`·Codex)가 들어오면 같은 규칙을 못 읽는다 |
| 3종 자동 전환·한도 폴백 | `control-room`의 `BrainAdapter` + 3단 라우팅(코드 하드룰 → Groq 라벨 → 자동 에스컬레이션) | 라우팅은 있지만 **한도 문구 패턴을 감지해 다른 모델·도구로 넘기는 폴백**은 없다 |
| `backlog.json`·`REPORT_TO_HQ.md`·3초 순찰 | `agent-inbox` 폴더 이동 선점 락·하트비트 | 선점 락은 있으나 작업 상태(`todo/doing/blocked/done`)·보고 전용 CLI가 없다 |
| 같은 모델 안 `high/mid/low` 노력도 | 난이도별 모델 분배 | 모델을 가르는 데는 익숙하지만 같은 모델의 노력도를 3단으로 나눠 토큰을 줄이는 층은 아직 |
| 워커는 worktree에서만 수정 → diff 한 줄 반영 | 브랜치·PR로 올려 사람이 검토한 뒤 병합 | 워커별 worktree 자동 격리·CLI 한 줄 반영은 없다 |
| 앱 예약 대신 자체 예약 실행기 | 정기 액션·스케줄러 체계 | 특정 앱 예약에 묶인 작업이 그 앱 한도에 함께 멈추는 문제는 남아 있다 |
| 비밀 폴더 Codex 호출 제외·승인 해시 잠금 | 승인 게이트(`ask_hard_to_undo`)·훅 하네스 | 다른 회사 모델(Codex)에 보내기 전 민감 폴더 자동 제외·실행 권한 해시 잠금은 없는 층 |

### 바로 가져갈 포인트 3개

1. **`AGENTS.md` 공용화 — 가장 값싸고 바로 된다.** `CLAUDE.md` 첫 줄을 `AGENTS.md` 참조 한 줄로 두고 실제 규칙은 `AGENTS.md`로 옮겨 규칙 중복 관리를 없앤다. 다만 Codex의 `AGENTS.md`는 기본 **32KB 상한**에서 뒤가 잘리므로([`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md)), 이 글이 34,686B→21,416B로 줄이면서 "규칙 75개 빠짐 0건"을 확인한 것처럼 **규칙 항목 체크리스트로 누락 0건을 대조**한 뒤 옮긴다. 대상은 `control-room`·`agent-toolkit`·`shorts-pipeline`처럼 규칙이 길어진 레포.
2. **한도 자동 폴백 + `high/mid/low` 노력도 분리 — 핵심은 "한도 문구 패턴 감지".** 폴백 순서(`agy Neon → agy Opus → Codex Sol → Claude`)는 지금의 Claude Pro + Google AI Pro 조합으로도 `agy` Neon·`agy Opus` → Claude 3단으로 축소해 쓸 수 있다. 다만 이 글도 첫날 **한도 문구 패턴 하나가 빠져** 멈추는 사고를 겪고 패턴을 추가하며 시험 7개를 붙였다 — 모델·제공자별 한도 문구 패턴 표와 "패턴이 안 맞으면 폴백 대신 멈추고 알린다"를 먼저 둔다. 노력도는 코드·영상편집은 `high`, 글·전략·정기작업은 `mid`, 파일 탐색·단순 추출은 `low`를 기본값으로 둔다. `agy`를 래퍼·워커로 부르기 전에는 [`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md)(헤드리스·하위 에이전트 허용, 원본 모델 프록시 금지)을 다시 확인한다.
3. **구독 유지 전략 — Ultra·Codex Plus·Claude Pro 3종을 흉내 낼 필요는 없다.** 이 글의 결과는 Google AI Ultra + Codex Plus + Claude Pro(다운그레이드) 3종이 만들었지만, 핵심 구조(교대 가능한 본부장, `AGENTS.md` 공용화, 한도 문구 감지 폴백, 노력도 분리)는 **Claude Pro + Google AI Pro(학생 할인 월 7,300원) 조합**에서 `agy` Neon·`agy Opus`를 주력으로, Claude를 안전망으로 두는 축소판으로도 충분히 따라갈 수 있다. 남는 차이는 Codex Plus의 교차 검증인데, 그 자리는 같은 회사 모델을 반대 검증에 쓰지 않는다는 원칙([`agent-verification-layer`](../00-threads-inbox/2026-12-02-agent-verification-layer.md))만 남기고 로컬 Ollama·다른 무료 모델로 임시 대체할 수 있다.

### 붙일 때 지킬 것

- **되돌리기 먼저**: 규칙 파일을 갈아엎기 전에 한 줄 원복 스크립트를 만들고 왕복 시험(이 글은 13개 파일)을 통과시킨다([`done-line-rollback`](../00-threads-automation-inbox/2026-12-04-done-line-rollback.md)).
- **워커는 격리 공간에서만 수정**: worktree·브랜치로 떼어 낸 공간에서 작업하고 diff를 확인한 뒤 반영한다([`git-worktree-parallel-agents`](../00-threads-automation-inbox/2026-12-05-git-worktree-parallel-agents.md)).
- **다른 회사 모델에 보내기 전 비밀 폴더 자동 제외**: Codex 같은 외부 모델 호출 대상에서 인증 파일·민감 기록 폴더를 뺀다. 무인 실행기의 모델·권한은 해시·승인으로 잠근다.
- **이관 직후 첫 실행 확인**: 예약을 새 실행기로 옮긴 뒤 "옛 예약 0개·새 예약 전건 등록"을 세고 첫 실행을 본다([`migration-schedule-gap`](../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md)).
- **하지 말 것**: 도구·구독을 한꺼번에 늘리기(원문도 "하나부터"라고 권한다) · 한도 문구 패턴 시험 없이 "알아서 넘어간다"고 믿기 · `AGENTS.md` 압축에서 규칙 누락 확인 생략 · 결제·계정·영구 삭제·외부 게시를 사람 결재선 밖에 두기.

## 참고 링크

- Threads 원문(5편): https://www.threads.com/@tuigunhu_macmini/post/DhKxZcIEhPH
- 블로그 상세글(2026-12-16): https://tuigunhu.com/48
- 원문이 참고로 건 이전 글 3편: https://www.tuigunhu.com/28 · https://www.tuigunhu.com/10 · https://www.tuigunhu.com/26 (제목 대응은 미확인)
- 이 아카이브의 연결 문서 — [`agent-instruction-file-limits`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) · [`gemini-neon-dashboard-orchestrator`](2026-11-29-gemini-neon-dashboard-orchestrator.md) · [`async-agent-inbox-protocol`](2026-11-29-async-agent-inbox-protocol.md) · [`antigravity-terms-update`](2026-12-01-antigravity-terms-update.md) · [`claude-code-local-limit-switch`](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) · [`git-worktree-parallel-agents`](../00-threads-automation-inbox/2026-12-05-git-worktree-parallel-agents.md) · [`migration-schedule-gap`](../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지](2026-12-01-antigravity-terms-update.md) — `agy`(Neon)를 래퍼·워커로 불러도 되는지 — 2026-12-01 약관 개정 6조를 먼저 확인
- 🤝 함께 쓰기 (0.7): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](../00-threads-automation-inbox/2026-12-04-migration-schedule-gap.md) — 예약 17건 이관과 첫날 한도 문구 패턴 누락 — 이관 직후 첫 실행을 확인해야 하는 이유
- 🤝 함께 쓰기 (0.7): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](../00-threads-automation-inbox/2026-12-05-git-worktree-parallel-agents.md) — 워커를 별도 worktree에서만 수정하게 해 같은 파일 덮어쓰기 충돌을 막는 근거
- 🤝 함께 쓰기 (0.7): [피클·대시보드 비동기 공유 창구와 다중 에이전트 선점(inbox) 프로토콜](2026-11-29-async-agent-inbox-protocol.md) — `agent-inbox` 폴더 이동 선점 락 ↔ 이 글의 `backlog.json`·`REPORT_TO_HQ.md`·3초 순찰
- 🤝 함께 쓰기 (0.7): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — `BrainAdapter`·3단 라우팅은 이 글의 '교대 가능한 본부장·한도 자동 폴백'을 이미 일부 구현한 조각
- 🤝 함께 쓰기 (0.7): [에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) — `AGENTS.md` 공용화와 34,686B→21,416B 압축의 근거 — Codex의 32KB 뒤 잘림 상한과 함께 읽는다
- 🤝 함께 쓰기 (0.7): [Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅](../02-claude-code-and-mcp/2026-11-30-claude-code-local-limit-switch.md) — 한도 소진 시 다른 모델·도구로 넘기는 두 방식 — StopFailure 훅/keep going vs 예약 실행기 폴백
- 🤝 함께 쓰기 (0.6): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](../00-threads-automation-inbox/2026-12-04-done-line-rollback.md) — 규칙을 덮어쓰기 전에 한 줄 원복 스크립트·13개 파일 왕복 시험으로 되돌릴 수 있게 한 절차
- 🤝 함께 쓰기 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](../00-threads-automation-inbox/2026-12-05-unattended-run-recovery.md) — 무인 예약 실행기·권한 프로파일 잠금·한도 문구 패턴 감지가 멈추지 않게 하는 장치
- 🤝 함께 쓰기 (0.6): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — 어느 에이전트가 들어와도 같은 규칙 파일에서 시작하는 지시 계층의 실제 구현
- 🤝 함께 쓰기 (0.6): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](../00-threads-inbox/2026-12-02-agent-verification-layer.md) — 같은 모델이 짜고 채점하지 않게 Codex Plus를 교차 검증 전담으로 둔 분리
- 🤝 함께 쓰기 (0.6): [1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다](../00-threads-inbox/2026-12-02-solo-business-rule-files.md) — 규칙·기억·상태를 폴더마다 파일로 두는 7종 표준 파일과 같은 계열
- 🤝 함께 쓰기 (0.6): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — 통합 로드맵 Phase 2~4의 "도구 하나에 묶이지 않는 두뇌" 목표에 붙는 운영 사례
- 🤝 함께 쓰기 (0.5): [기억은 저장이 아니라 학습 루프 — Hindsight(세션에서 배우는 메모리)·GBrain(도구 사이 평문 공유)](../00-threads-automation-inbox/2026-12-14-hindsight-gbrain-learning-memory.md) — `LESSONS.md`·`HANDOFF.md`로 세션·모델이 바뀌어도 배운 것을 이어받는 발상
- ↔️ 비교/대안 (0.3): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](2026-11-29-herdr-and-orca-strategy.md) — Herdr·Orca는 사람이 여러 CLI 세션을 관제, 이 글은 본부장이 CLI로 회사를 굴리고 교대하는 쪽
- ↔️ 비교/대안 (0.3): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](../02-claude-code-and-mcp/2026-12-12-everything-claude-code-ecc.md) — ECC는 통째로 깔는 하네스 팩, 이 글은 한 사람이 직접 굴리며 개편한 범용 하네스 사례

<!-- GRAPH_LINKS_END -->
