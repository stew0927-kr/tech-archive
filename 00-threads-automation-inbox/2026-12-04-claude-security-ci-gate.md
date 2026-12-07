# PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사

<!-- relations
relations:
  - type: synergy
    target: 2026-12-04-pr-link-html-ci-gate.md
    weight: 0.7
    note: 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로, 취약점 의미 판단은 LLM으로 나눈다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-agent-code-review-capacity.md
    weight: 0.7
    note: 사람이 다 읽지 못하는 PR을 막는 두 번째 그물 — 리뷰 용량 문제의 자동화된 하한선
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md
    weight: 0.5
    note: LLM 스캔 대신 SQL·rm 같은 위험 명령을 규칙으로 막는 결정론적 게이트와 역할이 다르다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#GitHubActions` `#ClaudeSecurity` `#보안` `#Ruleset` `#PR게이트` `#비용`

**한 줄** Claude Code 보안 플러그인을 **GitHub Actions 잡**으로 돌려 PR 변경분을 스캔하고 `fail_on` 기준을 넘으면 잡을 실패시켜 머지를 막는다 — 머지를 실제로 막으려면 **Ruleset 필수 상태 검사** 등록이 따로 필요하고, **유료 플랜 또는 API 키가 전제**이며, **공개 저장소에서는 리뷰가 취약점을 공개**할 수 있다 · **읽을 때** 에이전트가 만든 PR이 많아 사람이 다 읽지 못할 때, 비공개 저장소에 보안 하한선을 걸 때

## 원본 질문 & 캡처

- **원문**: @yoonkwon_ai(윤권, AI 설계자) · 2026-12-03 무렵 · https://www.threads.com/@yoonkwon_ai — **프로필에서 확인, 개별 permalink 미확보(미확인)**
- **글 요지(원문 인용)**

> "Anthropic이 Claude Security 플러그인을 GitHub Action으로 돌릴 수 있게 공개함. PR을 열면 Claude가 바뀐 부분을 검사해서 리뷰 코멘트를 달고, 커밋할 수 있는 수정안은 리뷰로 따로 올려 줌. 이 검사를 필수 상태 검사로 걸어 두면 심각한 취약점이 나온 PR은 머지가 안 됨. 어느 심각도부터 막을지는 fail_on 값 한 줄로 정함. … 수정안은 AI가 쓴 거라 커밋 전에 사람이 봐야 하고, 리뷰가 깨끗해도 결함이 없다는 증명은 아니라고 문서에 적혀 있음."

- **이해관계 표시**: "가이드북 9쪽 무료로 드림 — 팔로우하고 댓글에 「검사」" = **리드 마그넷**. 기술 설명은 문서와 일치하지만 숫자·효과 주장은 인용하지 않았다.
- **교차 원문**: @johnsavage.ai · 2026-11-30 · https://www.threads.com/@johnsavage.ai/post/DgYMLlEDfuR
- **캡처 없음**(본문·문서 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 1번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 무엇인가

PR의 변경분을 스캔해 ① 리뷰 코멘트를 달고 ② 고칠 수 있는 지적은 **별도 리뷰로 수정안(patch)** 을 올리고 ③ `fail_on` 기준을 넘으면 **잡을 실패시킨다.** 저장소 전체를 정해진 시간에 도는 예약 스캔도 같은 액션으로 돌린다.

```yaml
name: Claude Security plugin
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review, edited]
permissions:
  actions: read
  contents: read
  pull-requests: write
jobs:
  claude-security:
    runs-on: ubuntu-24.04          # GitHub-hosted Linux만 지원
    timeout-minutes: 240
    steps:
      - uses: actions/checkout@v5
        with: { ref: "${{ github.event.pull_request.head.sha }}", fetch-depth: 0, persist-credentials: false }
      - id: claude-security
        uses: anthropics/claude-plugins-official/plugins/claude-security
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          suggest_patches: later   # 두 번째 잡에서 수정안 리뷰
          # fail_on: medium       # 기본값 high
```

- 액션 자체는 **리뷰 코멘트만** 남기고 approve/request-changes를 하지 않는다. **머지를 막으려면 Ruleset의 required status check로 등록**해야 한다.
- **2단 구조**: 1번 잡 스캔·리뷰, 2번 잡 같은 결과로 수정안 리뷰. 문서 기준 작은 PR에서 수정안 리뷰는 첫 리뷰 **약 9~13분 뒤**.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 액션 실체 | `anthropics/claude-plugins-official` 저장소의 `plugins/claude-security`(composite action, `action.yml` 존재) | github.com/anthropics/claude-plugins-official |
| 차단 기준 | `fail_on`: `confident-high` / `high`(기본) / `medium` / `any` / `never`. 예약·수동 실행은 `scheduled_fail_on`이 따로 있고 비우면 `fail_on`을 따른다 | CI.md, action.yml |
| 결과물 | 스캔마다 **리뷰 코멘트 1개**(승인 아님) + `$RUNNER_TEMP/claude-security-verdict`(`verdict`, `critical/high/medium/low` 개수) + 영수증 아티팩트 | CI.md |
| 실행 위치 | **GitHub-hosted Linux 러너만**. GHE.com(데이터 레지던시)·GitHub Enterprise Server 미지원. merge queue·push 이벤트 스캔 미지원 | CI.md |
| 포크 PR | 기본값은 **잡 실패**(포크 브랜치가 코드를 실행하고 모델 자격증명을 쓸 수 있어서). `dangerously_scan_external_branches: true`로만 허용 | CI.md |
| 공개 저장소 | 리뷰·잡 요약이 **실제 취약점을 공개**할 수 있음 → 우려되면 CI 대신 로컬 스캔 | CI.md |
| 판정의 한계 | 심각도·확신도는 **AI가 매기고 실행마다 달라질 수 있음**. "리뷰가 깨끗함 ≠ 결함 없음". 수정안은 AI 작성이므로 **커밋 전 사람 검토** | CI.md, claude-security 문서 |
| 비용·자격 | **유료 플랜·Anthropic API 접근·서드파티 제공자(Bedrock/Vertex/Foundry) 중 하나** 필요. Actions 스캔은 **모델 자격증명 소유 계정의 사용량**으로 계상 | code.claude.com/docs/en/claude-security |
| 신뢰 경계 | "push 권한이 있는 사람을 신뢰하는 저장소에서만" — PR 텍스트가 스캔을 조종할 수 있고, 스캔은 PR 코드를 실행한다 | CI.md, SECURITY.md |
| 엔터프라이즈 제품과 구분 | 저장소 상시 모니터링·Mythos 스캔은 **Claude Security 제품(Enterprise)**. 여기 액션은 플러그인 | claude-security 문서 |

### 원문과 문서가 다른 점 / 주의

1. 원문은 "공개함"이라고만 했지만 실제로는 **유료 플랜 또는 API 키가 전제**다 — 무료 플랜으로는 이 액션을 돌릴 수 없다.
2. `fail_on`을 낮추면(`medium`) 더 많이 막고, 높이면(`confident-high`) 확신 높은 CRITICAL/HIGH만 막는다. **오탐 1건이 머지를 세우는 비용**을 먼저 생각해야 한다.
3. 공개 저장소(`stew0927-kr/tech-archive`는 public)에서는 **리뷰가 취약점을 공개**할 수 있다. 문서가 "그럴 땐 로컬 스캔"이라고 명시한다.
4. 필수 상태 검사로 걸어도 **우회 경로**가 있다(수동 재실행, 같은 head의 다른 PR, base 변경). 문서는 "예약·수동 실행은 별도 워크플로로 분리하고, base 변경 뒤 옛 실행을 재실행하지 말 것"을 권한다.

### 미확인

- @yoonkwon_ai 글의 **개별 permalink**(프로필에서만 확인).
- 게시글의 조회·좋아요 수(확인 수단 없음).

## 에이전트 적용 방안

**난이도 ★★☆** — 워크플로 1개 + API 키(별도 워크스페이스·월 상한 권장) + Ruleset 1개. 1~2시간. **비용** — 액션은 무료지만 모델 호출은 과금. 문서 권장은 "이 잡 전용 워크스페이스에 월 지출 한도를 건 API 키".

- **tech-archive 같은 공개 저장소에는 그대로 걸지 않는다.** 대신 `control-room`·`shorts-pipeline`의 **비공개** 저장소 PR에만 걸고, 공개 repo는 로컬 `claude-security`(셸)로 주 1회 스캔.
- **대안(무료)**: 공개 repo는 **CodeQL(공개 repo 무료) + gitleaks**로 결정론적 검사를 하고, Claude 리뷰는 "비공개 repo의 고위험 변경"에만 남긴다.
- 에이전트 산출물 PR이 많다면 **`fail_on: high` + 필수 검사**가 "사람이 다 읽지 못하는 PR"을 막는 두 번째 그물이 된다([리뷰 용량](../00-threads-inbox/2026-12-02-agent-code-review-capacity.md)과 같은 자리).
- **지금 단계에서 하지 말 것**: 공개 repo에 그대로 걸기, 무료 플랜으로 시도, 수정안 자동 커밋.

## 참고 링크

- 원문 — https://www.threads.com/@yoonkwon_ai · https://www.threads.com/@johnsavage.ai/post/DgYMLlEDfuR
- 액션 CI 문서 — https://github.com/anthropics/claude-plugins-official/blob/main/plugins/claude-security/CI.md
- Claude Security 문서 — https://code.claude.com/docs/en/claude-security
- 이 아카이브의 연결 문서 — [PR 링크·HTML 검사 게이트](2026-12-04-pr-link-html-ci-gate.md) · [리뷰 용량](../00-threads-inbox/2026-12-02-agent-code-review-capacity.md) · [결정론적 게이팅](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](2026-12-04-pr-link-html-ci-gate.md) — 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로, 취약점 의미 판단은 LLM으로 나눈다
- 🤝 함께 쓰기 (0.7): [리뷰 용량 — 에이전트 산출량을 사람이 읽을 수 있는 양으로 제한한다](../00-threads-inbox/2026-12-02-agent-code-review-capacity.md) — 사람이 다 읽지 못하는 PR을 막는 두 번째 그물 — 리뷰 용량 문제의 자동화된 하한선
- ↔️ 비교/대안 (0.5): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — LLM 스캔 대신 SQL·rm 같은 위험 명령을 규칙으로 막는 결정론적 게이트와 역할이 다르다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](2026-12-04-pr-link-html-ci-gate.md) — 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로 먼저, LLM 리뷰는 판단이 필요한 곳에
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — CI 게이트 갈래 ① — LLM 보안 스캔을 필수 검사로
- ↔️ 비교/대안으로 참조함 (0.7): [open-code-review — 결정론 파이프라인 + LLM 리뷰, 토큰 1/9에 정밀도 우선](2026-12-05-open-code-review-hybrid.md) — 보안 단일 게이트 vs 범용 리뷰 엔진 — 이쪽은 재현율을 일부러 버렸다

<!-- GRAPH_LINKS_END -->
