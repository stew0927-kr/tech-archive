# 하네스는 사서 쓴다 — pstack의 실체와 '검증 스킬만 먼저 이식' 규칙

<!-- relations
relations:
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.8
    note: 직접 깎기 vs 사서 쓰기 — 남길 것은 프롬프트가 아니라 강제 계층이라는 공통 결론
  - type: synergy
    target: 2026-12-02-harness-anatomy-recommendations.md
    weight: 0.8
    note: 7개 하위시스템 지도 위에 얹는 '완제품' — 어디를 사고 어디를 직접 만드는지
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: 도입 시점을 로드맵 Phase와 맞추는 순서표
  - type: guards
    target: 2026-12-02-agent-verification-layer.md
    weight: 0.7
    note: 이식 전에 eval로 '순정보다 나은지'를 재야 한다 — 효과 주장의 안전장치
-->

**날짜** 2026-12-02 · **태그** `#Threads` `#로그인리서치` `#하네스` `#pstack` `#플러그인` `#검증스킬` `#eval` `#ClaudeCode`

**한 줄** "하네스를 매일 깎을 사람이 아니면 잘 만든 것을 사서 쓰라"는 주장의 실체는 **pstack**(Cursor 플러그인 → Claude Code·Codex 포팅, MIT)이고, 핵심은 22개 플레이북 목록이 아니라 **반복된 교정을 에이전트가 스스로 돌리는 체크로 바꾸는 원칙**이다 → 우리에게는 **검증 스킬 1~2개만 먼저 이식하고, `eval`로 순정 대비 효과를 잰 뒤 늘린다** · **읽을 때** 하네스를 또 직접 만들기 전, 또는 플러그인·스킬을 대량으로 깔기 전

## 원본 질문 & 캡처

2026-12-02 **로그인 상태** Threads 리서치(읽기 전용) 중 `에이전트 하네스` 검색에서 나온 글. 저장소는 GitHub에서 직접 확인했다(2026-12-02). 화면 캡처 없음.

**@imivan.hl** (아이반 · "AI 그록봇 실전 세팅 매일 올림", 팔로워 41) · 2026-10-25~26 · 좋아요 34 · 답글 5 · 리포스트 2 · 공유 18 · 조회 3.1천
https://www.threads.com/@imivan.hl/post/De8MU-Ck7cf

> "올해 상반기에 하네스가 떠오르면서 많은 분들이 각자 자기만의 하네스를 구축하고 **최근에는 모델이 좋아지면서 걷어내는 추세**가 되었슴다. 그럼에도 아직 이전에 만든 하네스를 냅두신 형님들이 계신데 일단 **걷어내는 걸 추천**드림다. … **서브 에이전트를 줄이자는 얘기까지 나오는데 우린 서브 에이전트 많이 쓰고 있쥬.** 그래서 추천하는거는 그냥 **잘 만들어진 하네스를 가져다 쓰는 게** 편한 것 같슴다. 저는 SpaceXAI 엔지니어 **Lauren 형님이 만드신 pstack**을 추천드림다. cursor, claude에서 사용할 수 있고 codex도 어떤 형님이 포팅하신 것도 있더라구여. … **하네스를 매일 깎으실 형님 아니면 그냥 가져다 쓰는 것이 좋아보여유.**"

**읽은 답글 (5개 중 3개)**
- "이거 진짜 맛집임" / "ㅇㅈ합니다" — 내용 없는 동의.
- **@sungmin_03**: *"이 하네스에서도 포니테일이나 그래피파이 같은 플러그인 사용 가능한가요? 그냥 순정 클로드 코드에 비해서 실제 장점이 뭔지 궁금해요"* → **답 없음.**
- "일부 추가 답글은 확인할 수 없습니다."

## 기술 핵심 요약

### 1) pstack은 실재하고, 규모가 있다

- **원본**: `cursor/plugins` 저장소 안의 `pstack` (저장소 ★20,948 · 포크 2,490). 제작자 **Lauren Tan(poteto)** — React Compiler 코어 팀, 전 Meta·Netflix, 현 **SpaceX Super Intelligence(Grok Bot)**. LinkedIn(2026-05-27): *"My Cursor skills were used 10,000 times last week by our eng team. So I'm open sourcing them."* → pstack은 **Cursor에서 만들어 2026년 5월 Cursor 공식 플러그인 컬렉션에 공개**됐고, 제작자의 현 소속은 SpaceXSI다. (Threads 글의 "SpaceXAI 엔지니어"는 현 소속으로는 맞고, pstack 제작 시점 소속으로는 Cursor다.)
- **포팅**: `michael-denyer/pstack-claude` — **MIT 라이선스 · ★5,123 · 포크 489 · 2026-05-26 생성 · 열린 이슈 13**, Antigravity·Claude Code·Codex·Copilot·Gemini·Pi·OpenCode·Muse 등으로 이식.

### 2) 안에 든 것 — '프롬프트 묶음'이 아니라 '플레이북 라우터'

- 진입점 `/poteto-mode` 하나가 작업을 읽고 **22개 플레이북** 중 하나를 골라 단계별 스킬을 호출한다. 플레이북: investigation, bug fix, perf, hillclimb, runtime forensics, trace forensics, feature, refactoring, prototype, visual parity, skill 작성, eval, babysit, shipping, autonomous run, autopilot-full, autopilot-stack, session pickup, pause safely, multi-phase plan, worktree cleanup, opening a PR.
- 스킬: `interrogate`(**적대적 멀티모델 리뷰**), `arena`(N개 병렬 시도 후 최선 조합), `architect`, `tdd`, `unslop`, `reflect`, `show-me-your-work`(자율 실행 중 판단 흔적 남기기), `create-formal-verification-skill`(TLA+·Lean·Kani).
- 서브에이전트: `poteto-agent`(위임 래퍼), `comment-sicko`(읽기 전용 주석 리뷰).
- **기본 모델 라우팅**(README): 코드·산문·판단은 **Opus 5.5 xhigh**, 어떤 역할도 xhigh를 넘지 않음, **Fable 5.2는 리뷰 패널 밖에서는 이름을 부르거나 Opus 5.5가 같은 브리프로 2번 실패한 뒤에만** 사용. 기본 리뷰 패널은 **Fable 5.2 / Opus 5.5 / Gemini 4 Neon**.

### 3) 모델 분업 글과 독립적으로 같은 결론에 도달했다

- @ddg.kang: Fable(설계·검증) + Opus(구현) + 서브워커(조사).
- pstack 기본값: Opus 5.5(구현), Fable 5.2(리뷰 패널·실패 후 재시도), Gemini 4 Neon(교차 검증).
→ **"비싼 모델은 판단에, 싼 모델은 실행에, 다른 벤더는 반증에"** 라는 같은 배치가 서로 다른 사람에게서 나왔다.

### 4) 제작자의 문제의식이 이 아카이브의 공통 전제와 같다

Lauren Tan: *"Agents are like new hires in a constant state of amnesia and idiocy. They don't remember what you tell them, and **they never really learn anything new.** But we can equip them with rules, skills, tools, and long term memory which can approximate that."* → '학습'이라는 단어 문서와 정확히 같은 구분이다.

### 5) 설치 경로(2026-12-02 기준 README)

```bash
# Claude Code (원본)
/plugin marketplace add cursor/plugins
/plugin install pstack@cursor-plugins

# Codex 포팅을 포함해 여러 하네스에 한 번에
npx open-pstack

# Claude Code (포팅, MIT)
/plugin marketplace add michael-denyer/pstack-claude
/plugin install pstack@pstack-claude
```

- Claude Code는 서드파티 마켓플레이스의 **자동 업데이트를 꺼 둔다** → `/plugin` → marketplaces → `Enable auto-update` 또는 `claude plugin update`.
- 설정은 `/setup-pstack`에서 추론 예산과 모델을 고르고, Claude Code에서는 `~/.claude/rules/pstack-models.md`에 기록된다.

## 에이전트 적용 방안

**A. 한 번에 다 넣지 않고 '검증 스킬'만 먼저 이식한다.**
pstack의 핵심은 22개 플레이북 목록이 아니라 **"반복된 교정을 에이전트가 스스로 돌릴 수 있는 체크로 바꾼다"** 는 원칙이다(제작자의 Dune 사례: 디렉터리 경계를 넘는 import를 의존성 검사로 거부). 우리 `shorts-pipeline`에 그대로 옮기면:

| 반복해서 지적하던 것 | 체크로 바꿀 것 |
|---|---|
| 자막 오타·금지어 | `verify.sh`에서 금지어 사전 grep → 비정상 종료 |
| 무음 구간 | ffmpeg silencedetect → 길이 리포트 |
| 썸네일 규격 | 이미지 크기·텍스트 영역 검사 |
| 발행 메타 누락 | 스키마 검사(필수 필드) |

**B. 시도 순서(2주).**
1. **1주차**: 개인 프로젝트 하나에 `/poteto-mode`만 설치해 `investigation`·`bug fix` 두 플레이북만 사용. 22개를 다 쓰지 않는다.
2. **2주차**: `create-verification-skill`로 우리 repo용 검증 스킬을 만들고, 그 스킬이 만든 체크가 **실제로 실패를 잡는지** 일부러 깨뜨려 확인.
3. **3주차 이후**: `eval` 스킬로 "pstack 있음/없음"을 같은 과제 5개에 블라인드 비교. 좋아진 게 아니면 **걷어낸다**(작성자의 조언대로).

**C. 충돌 지점 점검.** 포팅은 **SessionStart 훅**으로 작업을 `poteto-mode`로 라우팅하고, **테스트 파일 수정 금지 훅**을 넣는다. 우리 Hermes의 `H0~H3` 훅과 순서·우선순위가 겹칠 수 있으니, 설치 전에 `settings.json`의 훅 목록을 비교하고 **한쪽만 활성**한다.

**D. 라이선스 확인.** 포팅은 MIT로 명시돼 있으나 **원본 `cursor/plugins`의 라이선스는 문서에서 확인하지 못했다**. 사내 재배포·상업적 사용 전에 원본 저장소 라이선스를 직접 확인한다.

**주의점**

- **"걷어내라"는 조언은 '하네스 = 프롬프트 묶음'일 때만 맞다.** 캐시·한도·검증·권한처럼 **모델 밖의 문제**는 모델이 좋아져도 남는다(모델 라우팅·캐시 경계 문서). 즉 프롬프트성 하네스는 걷고, 실행 기반은 남긴다.
- **22개 플레이북은 코드 저장소를 전제**한다(GitHub PR, worktree, CI, iOS 시뮬레이터 정리). shorts·control-room에 그대로 맞지 않는다 → **검증·조사·리뷰 계열만** 골라 쓴다.
- **표면적이 크다.** 스킬·서브에이전트·훅이 한꺼번에 들어오면 컨텍스트 비용과 충돌 가능성이 커진다. 설치 후 `/usage`로 컨텍스트·캐시 영향을 본다.
- **한국 커뮤니티의 추천은 개인 경험**이다. 이 글에는 **왜 순정보다 나은지에 대한 답이 없다**(@sungmin_03 질문 미답변). 효과는 `eval`로 직접 재야 한다.
- pstack은 **Cursor 생태계에 최적화**돼 있고, Claude Code에서는 이름 매핑·일부 기능 스킵이 일어난다(README: cursor 전용 기능은 한 줄 메모와 함께 건너뜀).

## 참고 링크

**Threads 원문**
- @imivan.hl 「하네스는 걷어내라·pstack」 (2026-10-25) — https://www.threads.com/@imivan.hl/post/De8MU-Ck7cf

**저장소·1차**
- pstack 원본 README — https://github.com/cursor/plugins/blob/main/pstack/README.md
- pstack-claude 포팅 (MIT) — https://github.com/michael-denyer/pstack-claude
- Lauren Tan(poteto) 소개 — https://ai.engineer/speakers/lauren-tan
- Lauren Tan, pstack 공개 글 (2026-05-27) — https://www.linkedin.com/posts/laurenelizabethtan_cursor-pstack-the-skills-behind-10000-activity-7465439429042737152-ADbv

**이 아카이브의 연결 문서**
- 훅 하네스: [`hermes-hook-harness`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)
- 검증 계층: [`agent-verification-layer`](2026-12-02-agent-verification-layer.md)
- 하네스 지도: [`harness-anatomy-recommendations`](2026-12-02-harness-anatomy-recommendations.md)
- 모델 배분: [`model-routing-cache-boundary`](2026-12-02-model-routing-cache-boundary.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](2026-12-02-harness-anatomy-recommendations.md) — 7개 하위시스템 지도 위에 얹는 '완제품' — 어디를 사고 어디를 직접 만드는지
- ↔️ 비교/대안 (0.8): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 직접 깎기 vs 사서 쓰기 — 남길 것은 프롬프트가 아니라 강제 계층이라는 공통 결론
- 🛡️ 안전장치 (0.7): [검증 계층 — 만든 자와 검사한 자를 나누고, 루프는 훅으로 닫는다](2026-12-02-agent-verification-layer.md) — 이식 전에 eval로 '순정보다 나은지'를 재야 한다 — 효과 주장의 안전장치
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 도입 시점을 로드맵 Phase와 맞추는 순서표

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [하네스 해부학 — 7개 하위시스템·18개 권고, 그리고 멈춤의 설계](2026-12-02-harness-anatomy-recommendations.md) — 이 지도 위에서 '직접 만들 부품'과 '사서 쓸 완제품'을 가른다

<!-- GRAPH_LINKS_END -->
