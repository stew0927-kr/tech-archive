# PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론

<!-- relations
relations:
  - type: synergy
    target: 2026-12-04-claude-security-ci-gate.md
    weight: 0.7
    note: 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로 먼저, LLM 리뷰는 판단이 필요한 곳에
  - type: guards
    target: ../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md
    weight: 0.7
    note: 이 아카이브는 링크 오타가 곧 그래프 오류 — 상대 링크 검사가 relations 무결성의 안전장치
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md
    weight: 0.5
    note: LLM 없이 규칙으로 잡을 수 있는 검사를 먼저 CI로 옮기는 원칙
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#GitHubActions` `#Ruleset` `#lychee` `#html-validate` `#CI` `#링크검사`

**한 줄** Approve는 사람 눈에 의존하므로 닫는 태그 하나·깨진 링크 하나가 새어 나간다 — `html-validate@11` + `lychee-action@v2 --offline`을 PR마다 돌리고 **Ruleset의 `Require status checks`로 필수**로 걸면, 승인이 있어도 검사가 빨간 동안 `Merging is blocked` 된다. **공개 저장소 러너는 무료**, 비공개 Free는 월 **$12** 포함 컴퓨팅 · **읽을 때** 마크다운 문서·정적 사이트를 에이전트가 PR로 고칠 때, 깨진 상대 링크가 그래프 오류로 이어질 때

## 원본 질문 & 캡처

- **원문**: @chiyuisme(ChiYu) · 2026-12-01("2d") · 쓰레드 https://www.threads.com/@chiyuisme — **프로필에서 확인, 개별 permalink 미확보(미확인)** · 전문 블로그 https://huangchiyu.com/ChiYu-Blog/posts/github-actions-pr-checks/

> "Approve 靠人眼睛看，少一個結束標籤很容易漏掉.(Approve는 사람 눈에 의존하는데, 닫는 태그 하나 빠뜨리기 쉽다.) GitHub Actions로 PR마다 HTML·링크 검사를 돌리고, Ruleset으로 **필수 통과**로 걸어 실제로 빨간 X → 로그 → 고침 → 초록까지 시연."

- 블로그에 **실패·수정 화면과 소요 시간(12초 등)**, 비용 설명까지 있어 "개념"이 아니라 **재현 가능한 절차**다.
- **캡처 없음**(본문·블로그 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 7번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

```yaml
# .github/workflows/check.yml
name: Site check
on: pull_request
permissions: { contents: read }
jobs:
  html:
    name: HTML check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24 }
      - run: npx --yes html-validate@11 "*.html"
  links:
    name: Link check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: lycheeverse/lychee-action@v2
        with: { args: '--offline --no-progress "*.html"' }
```

- `.htmlvalidate.json`에 `{"extends": ["html-validate:recommended"]}` 한 줄.
- **Ruleset**(Settings → Rulesets)에서 `Require status checks to pass`를 켜고 `HTML check`·`Link check`를 추가하면, **Approve가 있어도** 검사가 빨간 동안 `Merging is blocked`.
- `--offline`은 저장소 안의 상대 경로(이미지·내부 링크)만 검사한다. 외부 URL 검사는 사이트 장애로 흔들려서 작은 사이트엔 부적합하다.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 트리거 | `on: pull_request`는 PR **opened / synchronize / reopened** 기본 | GitHub Actions 문서(블로그 인용) |
| 필수 검사 등록 | Ruleset의 `Require status checks to pass` 규칙 존재. 검사 이름이 목록에 뜨려면 **최근 7일 내 한 번 성공 실행**이 필요(블로그 기술) | GitHub Docs "Available rules for rulesets" + 블로그 |
| 비용(공개) | **공개 저장소 표준 GitHub-hosted 러너는 무료** | GitHub Docs(billing) |
| 비용(비공개) | GitHub **Free: 월 포함 컴퓨팅 사용량 $12**, Pro $18, Team $18, Enterprise $300. 저장소 소유자에게 청구 | docs.github.com "Product usage included with each plan" |
| 우회 | 저장소 소유자에게 **bypass 권한**이 있으면 검사도 건너뛴다(빨간불에서 강제 머지 가능). 블로그는 "빨간불일 때 쓰지 말라"고 명시 | 블로그 |
| stale approve | `Dismiss stale pull request approvals when new commits are pushed`는 기본 **꺼짐** → Approve 후 커밋이 와도 승인 유지 | GitHub Docs(rulesets) + 블로그 |
| 도구 출력 | `109:6 error Unclosed element` 식으로 **행:열 + 규칙명** → Files changed에서도 해당 줄 표시 | 블로그 |

### 원문과 문서가 다른 점 / 주의

1. 이 사례는 **HTML 정적 사이트**용이다. 마크다운 중심 저장소는 `*.html` 대신 `**/*.md`로 lychee를 돌리는 게 맞다(내부 상대 링크 검사).
2. `lychee --offline`은 **외부 링크를 검사하지 않는다.** "링크가 살아 있는지"까지 보려면 주 1회 별도 스케줄로 온라인 검사(실패 허용)를 돌린다.
3. 필수 검사는 **처음 만든 워크플로가 한 번 성공해야** 목록에 뜬다. 순서를 틀리면 "검사가 안 보인다"에서 막힌다.
4. 필수 검사를 걸면 **에이전트 PR도 같은 관문**을 통과해야 한다. 이게 목적이지만, 검사 시간이 길면 PR이 밀린다(각 12~20초 수준이면 문제 없음).

### 미확인

- 블로그 기술 "**필수 검사는 최근 7일 내 성공 이력 필요**" — GitHub 문서에서 해당 문장을 직접 확인하지 못했다(블로그 기준).
- @chiyuisme 글의 개별 permalink.

## 에이전트 적용 방안

**난이도 ★☆☆** — 파일 2개 + Ruleset 1개. 30분. **비용** — `tech-archive`는 공개 repo라 **0원**. 비공개 repo는 Free 월 $12 포함량 안에서 충분(검사 1회 20초 수준).

- **tech-archive**: `lychee --offline "**/*.md"` + `markdownlint-cli2`(또는 `remark`) 2개 잡. 문서 123개의 **깨진 상대 링크**가 PR마다 잡힌다. 이 아카이브는 `relations`·`GRAPH_LINKS` 자동 생성이 있어 **링크 오타가 곧 그래프 오류**다(`build_graph.py --check`가 잡지 못하는 유형 — 예: 본문 산문 안의 링크).
- **mini-app·campo 문서 페이지**: 같은 워크플로에 `html-validate` 추가.
- **Claude Security와 역할이 다르다**: 저것은 "취약점", 이것은 "구조·링크". **LLM 없이 결정론적으로 잡을 수 있는 것은 이쪽으로 먼저** 옮기는 게 싸다.
- **지금 단계에서 하지 말 것**: 온라인 링크 검사를 필수 검사로 걸기(외부 사이트 장애로 PR이 막힌다), bypass 권한으로 빨간불 강제 머지, `*`만 남은 느슨한 경로 패턴.

## 참고 링크

- 원문 — https://www.threads.com/@chiyuisme · https://huangchiyu.com/ChiYu-Blog/posts/github-actions-pr-checks/
- GitHub Rulesets 규칙 목록 — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- Actions 요금 — https://docs.github.com/en/billing/concepts/product-billing/github-actions · 플랜별 포함량 — https://docs.github.com/en/billing/reference/product-usage-included
- lychee — https://github.com/lycheeverse/lychee-action · html-validate — https://html-validate.org/
- 이 아카이브의 연결 문서 — [Claude Security CI 게이트](2026-12-04-claude-security-ci-gate.md) · [지식 그래프 관계](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md) · [결정론적 게이팅](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.7): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](../01-agents-and-orchestration/2026-11-30-knowledge-graph-relations.md) — 이 아카이브는 링크 오타가 곧 그래프 오류 — 상대 링크 검사가 relations 무결성의 안전장치
- 🤝 함께 쓰기 (0.7): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](2026-12-04-claude-security-ci-gate.md) — 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로 먼저, LLM 리뷰는 판단이 필요한 곳에
- 🤝 함께 쓰기 (0.5): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — LLM 없이 규칙으로 잡을 수 있는 검사를 먼저 CI로 옮기는 원칙

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](2026-12-04-claude-security-ci-gate.md) — 같은 Ruleset 필수 검사 계열 — 링크·태그는 결정론으로, 취약점 의미 판단은 LLM으로 나눈다
- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — CI 게이트 갈래 ② — 결정론적 링크·태그 검사
- 🤝 이 문서와 함께 쓰기 (0.5): [open-code-review — 결정론 파이프라인 + LLM 리뷰, 토큰 1/9에 정밀도 우선](2026-12-05-open-code-review-hybrid.md) — 결정론으로 잡을 수 있는 것은 LLM에 맡기지 않는다는 같은 원칙

<!-- GRAPH_LINKS_END -->
