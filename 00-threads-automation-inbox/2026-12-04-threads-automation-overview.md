# 쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-03-threads-automation-overview.md
    weight: 0.8
    note: 전 회차 16건 인덱스 — 소스·발행·수집 쪽은 그대로 유효하고, 이번 회차는 검증·운영 층을 더한다
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-threads-research-overview.md
    weight: 0.7
    note: 에이전트 구조(4계층) 리서치 — 이번 회차의 '검증자 격리·완료 기준'은 그 3계층의 실행판
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: 16건을 로드맵 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
  - type: synergy
    target: 2026-12-04-eval-context-isolation.md
    weight: 0.7
    note: 검증 계층 갈래의 정본 — 심판의 context를 끊는 실행 플래그
  - type: synergy
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.7
    note: 채점 기준 갈래의 정본 — solved/merge-ready/trustworthy
  - type: synergy
    target: 2026-12-04-done-line-rollback.md
    weight: 0.7
    note: 위임 계약 갈래의 정본 — 완료 한 줄 + 롤백 지점
  - type: synergy
    target: 2026-12-04-migration-schedule-gap.md
    weight: 0.7
    note: 운영 실패 갈래의 정본 — '등록되지 않음'을 소리 내게 만들기
  - type: synergy
    target: 2026-12-04-overwrite-guard-read-diff.md
    weight: 0.6
    note: 코드 생성 안전 갈래 — 읽기·diff·파일 분할·UTF-8
  - type: synergy
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.6
    note: 모델 선택 갈래 — 모델보다 하네스 먼저
  - type: synergy
    target: 2026-12-04-remote-mcp-gpu-queue.md
    weight: 0.5
    note: 실행 위임 갈래 — 원격 MCP로 작업기계 큐
  - type: synergy
    target: 2026-12-04-skills-over-mcp-n8n.md
    weight: 0.5
    note: 배포 갈래 — 스킬 원본을 한곳에
  - type: synergy
    target: 2026-12-04-claude-security-ci-gate.md
    weight: 0.7
    note: CI 게이트 갈래 ① — LLM 보안 스캔을 필수 검사로
  - type: synergy
    target: 2026-12-04-pr-link-html-ci-gate.md
    weight: 0.6
    note: CI 게이트 갈래 ② — 결정론적 링크·태그 검사
  - type: synergy
    target: 2026-12-04-claude-code-hooks-selective.md
    weight: 0.7
    note: 가드레일 갈래 — 훅 34개 중 값어치 있는 것
  - type: synergy
    target: 2026-12-04-beszel-server-monitoring.md
    weight: 0.7
    note: 관측 갈래 ① — 자원(디스크·컨테이너)
  - type: synergy
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.7
    note: 관측 갈래 ② — 작업 상태와 백업
  - type: synergy
    target: 2026-12-04-pdf-parsing-opendataloader-docling.md
    weight: 0.6
    note: 입력 갈래 — PDF 구조 파싱
  - type: synergy
    target: 2026-12-04-visual-regression-playwright.md
    weight: 0.6
    note: 출력 검증 갈래 — 화면 회귀
  - type: synergy
    target: 2026-12-04-webapp-mcp-server-stateless.md
    weight: 0.6
    note: 무료 원격 접근 갈래 — 웹앱에 MCP 얹기
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#리서치` `#인덱스` `#검증` `#CI` `#모니터링` `#MCP` `#무료한도`

**한 줄** 쓰레드에서 새로 나온 자동화 **16건**을 4섹션 문서로 편입했다 — 관통 결론은 **"자동화의 값은 '무엇을 자동화했나'가 아니라 '어디서 멈추게 했나'에서 나온다"**: AI 리뷰는 머지를 막는 상태 검사로, 문서 파싱은 구조를 지키는 파서로, 서버 감시는 디스크가 차기 전 알림으로, 자동화 상태는 SQLite 한 파일로, 화면 검증은 같은 환경의 기준 스크린샷으로, 에이전트는 훅으로, 웹앱은 MCP로 · **읽을 때** 다음에 붙일 자동화를 고르기 전에 "그 자동화가 어디서 멈추는가"를 먼저 정하고 싶을 때

## 원본 질문 & 캡처

사용자 요청(2026-12-04): 같은 날 두 회차의 쓰레드 자동화 리서치를 **한 폴더의 개별 문서 16개 + 이 인덱스**로 편입했다.

| 회차 | 범위 | 원자료(저장소 밖) | 이 폴더 문서 |
|---|---|---|---|
| 1 | 에이전트 운영·검증 — 격리, 덮어쓰기, 이관 누락, merge-ready 평가, 모델 라우팅, 원격 MCP, Skills over MCP, 완료 기준 | `downloads/threads_auto_20261204_1.md` (8건) | 1~8번 |
| 2 | 개발자 쪽 자동화 — CI 보안 게이트, PDF 파싱, 서버 감시, SQLite 상태, 시각 회귀, 훅, 링크·HTML 게이트, 웹앱 MCP | `downloads/threads_auto_20261204_2.md` (8건) | 9~16번 |

**수집·검증 원칙(두 회차 공통)**

1. 회차 1은 **로그인된 Threads 세션에서 읽기 전용** 열람(좋아요·팔로우·저장·리포스트·글쓰기 0건. 답글 작성 창이 열린 1회는 **입력 없이 즉시 취소**). 회차 2는 로그인 없이 `web_search`·`web_fetch`로 공개 페이지만 읽었다.
2. 게시글 = **작성자의 경험·주장**, 기능·요금·API·정책 = **1차 문서·저장소·요금 페이지**로 대체 확인. 확인 못 한 값은 **"미확인"**.
3. 원문과 문서가 다르면 **문서를 따르고 차이를 기록**했다(예: "27개 훅" → 현재 34개, "무료 플랜 + PR 체크" → PR 체크는 유료 항목).
4. **홍보·리드 마그넷** 글은 사례로 쓰지 않거나 메커니즘만 검증했다(`@yoonkwon_ai`의 "가이드북 9쪽", `@catlovessubakba`의 자사 OCR 요금).

**한계(그대로 남긴다)** — ① 조회·좋아요 수는 관찰 시점 값이며 회차 2는 `web_fetch`로 보이지 않아 **대부분 미확인** ② 회차 2의 일부 글은 프로필에서만 확인돼 **permalink가 프로필 URL** ③ 회차 1은 한국어 검색의 인기글 편중, 회차 2는 질의당 5~8건 ④ 답글 일부는 "답글 보기"로 접혀 **전부 읽지 못함**.

## 기술 핵심 요약

### 16건 한눈에

| # | 사례 | 출처(쓰레드) | 핵심 기술 | 난이도 | 실제 비용(확인값) | 검증 상태 | 문서 |
|---|---|---|---|---|---|---|---|
| 1 | 테스트 전 4겹 격리 | `@_dev_mon` | `CLAUDE_CONFIG_DIR`·`--bare`·`--tools`·`--restricted` | ★★☆ | 0원 | 플래그 확인(수치 ⚠️ 게시글 주장) | [eval-context-isolation](2026-12-04-eval-context-isolation.md) |
| 2 | 코드 덮어쓰기 방지 | `@offtheticker.kr` | 작업 전 커밋·diff 규칙·파일 분할·UTF-8 | ★☆☆ | 0원 | 문서 확인(버그 3건 ⚠️) | [overwrite-guard](2026-12-04-overwrite-guard-read-diff.md) |
| 3 | 이관 후 스케줄 누락 | `@40sailife` | 이관 4줄·job registry·첫 실행 확인 | ★☆☆ | 0원 | n8n 문서 확인(OpenBot ❌) | [migration-gap](2026-12-04-migration-schedule-gap.md) |
| 4 | 테스트 통과 ≠ 머지 가능 | `@ai.firstpick` | 동결 평가셋·merge-ready/trustworthy | ★★★ | 0원 | **논문과 수치 일치** | [merge-ready](2026-12-04-merge-ready-eval-set.md) |
| 5 | 소형 vs 대형, 모델보다 하네스 | `@namong.ai` | 2단 라우팅·계측(분모=전체 질의) | ★★☆ | 0원 | 논문 방향 확인(수치 ❌) | [small-model](2026-12-04-small-model-harness-first.md) |
| 6 | 원격 MCP GPU 큐(CQ) | `@play_idealab` | `run`/`run_wait`·OAuth·destructiveHint | ★★☆ | 0원(호스팅) | README 확인(라이선스 없음·★0) | [remote-mcp-gpu](2026-12-04-remote-mcp-gpu-queue.md) |
| 7 | Skills over MCP(n8n) | `@builder.moonz` | SEP-2640·`search_n8n_skills`/`get_skill` | ★★☆ | n8n 플랜 | 공식 발표 확인(**프리뷰**) | [skills-over-mcp](2026-12-04-skills-over-mcp-n8n.md) |
| 8 | "이러면 끝" 한 줄 + 롤백 | `@byte.toast` | `done_line`·Stop hook·체크포인트 한계 | ★☆☆ | 0원 | 공식 문서 확인 | [done-line](2026-12-04-done-line-rollback.md) |
| 9 | Claude Security PR 게이트 | `@yoonkwon_ai` | Actions + `fail_on` + Ruleset 필수 검사 | ★★☆ | **유료 플랜/API 키** | CI.md·문서 확인 | [claude-security](2026-12-04-claude-security-ci-gate.md) |
| 10 | PDF → 마크다운/JSON | `@catlovessubakba` 외 | OpenDataLoader PDF·Docling 하이브리드 | ★★☆ | 0원(Apache-2.0) | 저장소·벤치 확인(HWP ✗) | [pdf-parsing](2026-12-04-pdf-parsing-opendataloader-docling.md) |
| 11 | 서버·도커·디스크 감시 | `@goodtek.xyz` | Beszel hub+agent·Shoutrrr 알림 | ★☆☆ | 0원(MIT) | 저장소·문서 확인 | [beszel](2026-12-04-beszel-server-monitoring.md) |
| 12 | 자동화 상태를 SQLite로 | `@hnews50` 외 | WAL·Litestream·트랜잭셔널 아웃박스 | ★★☆ | 0원(+오브젝트 스토리지) | 블로그·README 확인(Honker 알파) | [sqlite-state](2026-12-04-sqlite-durable-workflow-state.md) |
| 13 | 시각 회귀 테스트 | `@everydev.ai` | `toHaveScreenshot`·환경 고정·SmartUI | ★★☆ | 0원 / $199·월 | Playwright·요금표 확인 | [visual-regression](2026-12-04-visual-regression-playwright.md) |
| 14 | 훅 34개 중 고르기 | `@codeaholicguy` | `PreToolUse` deny·async 로깅 | ★★☆ | 0원 | 공식 hooks 문서 확인 | [hooks](2026-12-04-claude-code-hooks-selective.md) |
| 15 | PR 링크·HTML 필수 검사 | `@chiyuisme` | html-validate·lychee `--offline`·Ruleset | ★☆☆ | 공개 repo 0원 | 블로그·요금 문서 확인 | [pr-link-html](2026-12-04-pr-link-html-ci-gate.md) |
| 16 | 웹앱에 MCP 서버 얹기 | `@gasket_love` | `StreamableHTTPServerTransport` stateless·Bearer | ★★★ | 0원(Free 커넥터 1개) | SDK·고객센터 확인 | [webapp-mcp](2026-12-04-webapp-mcp-server-stateless.md) |

### 교차 결론 — 16건을 꿰는 6문장

1. **자동화의 값은 "무엇을 자동화했나"가 아니라 "어디서 멈추게 했나"에서 나온다.** 9번은 머지를, 14번은 도구 호출을, 15번은 링크를, 11번은 디스크를 멈춤 지점으로 삼는다.
2. **결정론적으로 잡을 수 있는 것은 LLM에게 맡기지 않는다.** 링크·태그(15), 표 구조(10), 스크린샷(13)은 규칙으로 잡고, LLM은 "판단이 필요한 곳"(취약점 의미·요약)에만 쓴다.
3. **AI 리뷰는 "통과 증명"이 아니다.** 9번 문서 스스로 "리뷰가 깨끗해도 결함이 없다는 증명은 아니다, 심각도는 실행마다 달라진다"고 말한다. 필수 검사는 **하한선**이지 상한선이 아니다.
4. **자동화 상태는 파일이 아니라 트랜잭션에 둔다.** 12번(SQLite+WAL+Litestream)은 재시도·중복 방지·마지막 성공 시각을 SQL로 답한다. 고가용성이 필요해지면 그때 Postgres다.
5. **관측은 두 층이다.** 11번(Beszel)은 **자원**, dead man's switch는 **작업 생존**을 본다. 그리고 그 앞에 **"작업이 등록됐는가"**(3번)가 또 있다. 셋 중 하나만 있으면 조용한 실패가 남는다.
6. **모델·도구보다 context와 경계.** 1번(격리)·4번(설명서 한 장으로 23→49%)·5번(1.43%p)·14번(훅으로 차단)이 같은 방향이다 — 무료 한도 안에서 효과가 큰 순서다.

### 원자료가 서로 다른 말을 하는 지점(그대로 남긴다)

| 주제 | 한쪽 | 다른 쪽 | 판정 |
|---|---|---|---|
| Slurm vs 원격 MCP(6) | "slurm이나 쓰셈" (@asvgewdfsdfb) | "slurm 너무 복잡해여" (@play_idealab) | **조건부** — 공용 클러스터면 Slurm, 개인 1~2대면 CQ류 |
| 디스크 알림(11) | "여유 10% 이하면 알림" (@goodtek.xyz) | "급증하는 경우가 많다"(Docker 이미지·로그) | 임계값만으로는 늦다 → **I/O·재시작도 본다** |
| 무료 플랜(13) | "free plan + PR checks" (@everydev.ai) | 요금표상 PR 체크는 유료 항목 | **요금표 우선** — 무료 계정 화면 확인 필요 |
| 훅 개수(14) | "27개" (2026-06 글) | 공식 문서 34개 | **문서 우선** — 숫자를 외우지 말 것 |
| 모델 교체(5) | "증류·기법에 집중하려 했다" | "하네스 최적화가 우선" | 작성자 본인이 **결론을 바꾼** 사례 |

## 에이전트 적용 방안

### 4주 적용 순서 (비용 최소·되돌리기 쉬운 순)

| 주 | 무엇 | 근거 | 산출물 | 비용 |
|---|---|---|---|---|
| 1주 | **CI 게이트**: `tech-archive`에 lychee(오프라인)+markdownlint, Ruleset 필수 통과 | 15 | 워크플로 1개, 깨진 링크 0 | 0원(공개 repo) |
| 2주 | **서버 감시**: 오라클 A1에 Beszel hub+agent, ntfy/webhook 알림 | 11 | 대시보드 1개, 임계값 4개 | 0원 |
| 3주 | **자동화 상태**: `scheduled-actions` 상태를 SQLite로, Litestream 백업 | 12 | `state.db` + 복원 리허설 1회 | 0원(+오브젝트 스토리지) |
| 4주 | **문서 파이프라인**: OpenDataLoader로 PDF→MD/JSON, 근거 첨부 | 10 | 파서 스크립트 1개, 변환 문서 3개 | 0원 |

**그다음(선택)** — 13번 시각 회귀(campo 3화면), 14번 훅 2개(위험 명령 차단·감사 로그), 16번 control-room 읽기 전용 MCP, 9번 Claude Security(**비공개 repo에만**), 1·4·8번 검증 하네스(평가셋 v0).

**지금 단계에서 하지 말 것** — ① 공개 repo에 Claude Security(취약점 공개 위험) ② SmartUI 무료 2,000장을 전체 뷰포트에 쓰기 ③ Honker 알파를 운영 큐로 ④ 모든 Bash에 동기 훅 ⑤ MCP에 쓰기 도구 노출 ⑥ CQ를 신뢰 검토 없이 운영 투입.

### 프로젝트에 붙이는 지점

- **control-room** — 1·4·8번이 `verifying` 단계와 `inbox_task`에 직접 붙는다(격리 런북 → `done_line`·`scope`·`rollback`·`escalation` → 평가셋 v0). 3·12번은 예약 작업 registry와 상태 저장.
- **shorts-pipeline** — 2번(읽기·diff·UTF-8), 13번(편집 화면 회귀), 14번(위험 명령 차단·감사 로그).
- **morning-radar** — 3번(등록·첫 실행 확인), 10번(PDF 표 추출), 12번(실행 이력).
- **tech-archive** — 15번(링크 게이트), 10번(논문 PDF bbox 인용), 7번(스킬 원본 한곳 원칙).
- **campo** — 13번(campo 웹 UI 시각 회귀).

### 이 폴더의 상태

`00-threads-automation-inbox/`는 **검수 대기**다(2026-12-04 기준 **34문서** = 2026-12-03 17 + 2026-12-04 17). `01-`~`06-`와 같은 형식(4섹션 + `relations` + 2줄 메타데이터)을 따르고 `build_graph.py` 검증도 통과하지만, 아직 카테고리로 옮기지 않았다. 옮길 때는 ① 상단 `relations`의 `target` 경로 ② 본문 상대 링크를 새 위치 기준으로 고치고 ③ `python3 scripts/build_graph.py`를 다시 실행한다.

**남은 미확인 목록** — ① `@yoonkwon_ai`·`@chiyuisme` 글의 개별 permalink ② 회차 2의 조회·좋아요 수 ③ Ruleset 필수 검사의 "최근 7일 성공 이력" 조건(블로그 기준) ④ MCP 2026-07-28 개정의 세션 제거(SDK 릴리스 노트 재확인) ⑤ SmartUI 무료 플랜의 PR 체크 ⑥ OpenBot의 실제 동작 ⑦ CQ 워커의 권한 범위 ⑧ MergeReady-Bench의 "5가지 채점 지표".

## 참고 링크

**원자료 (저장소 밖 작업 폴더)**

- `downloads/threads_auto_20261204_1.md` — 에이전트 운영·검증 8건(로그인 세션 읽기 전용)
- `downloads/threads_auto_20261204_2.md` — 개발자 자동화 8건(공개 페이지만)

**원문 (Threads)**

- https://www.threads.com/@_dev_mon/post/Dge7idsE_x8 · https://www.threads.com/@offtheticker.kr/post/Dgd5m5pE5Bu · https://www.threads.com/@40sailife/post/DgeiwU0jpde · https://www.threads.com/@ai.firstpick/post/Dgd_naeEi7l · https://www.threads.com/@namong.ai/post/DgUX8jXkqWl · https://www.threads.com/@play_idealab/post/DgdlRlxE9VD · https://www.threads.com/@builder.moonz/post/DgdtE-DErYt · https://www.threads.com/@byte.toast/post/DgRWi7ikwTb
- https://www.threads.com/@yoonkwon_ai · https://www.threads.com/@johnsavage.ai/post/DgYMLlEDfuR · https://www.threads.com/@catlovessubakba/post/DWTmHR3EkJr · https://www.threads.com/@curisus.cpai · https://www.threads.com/@meta.ai/post/DeAwRRCEg0x · https://www.threads.com/@choi.openai/post/DB_AvfgJ6WA · https://www.threads.com/@goodtek.xyz/post/Da_htMtkx4c · https://www.threads.com/@hnews50/post/DY7vAbqDR3K · https://www.threads.com/@thechrisshort/post/DYN1tjbCcIH · https://www.threads.com/@sergeinboca/post/Dbs_al2DGsi · https://www.threads.com/@everydev.ai/post/Dft8V8Fm05A · https://www.threads.com/@codeaholicguy/post/DZr555tjai0 · https://www.threads.com/@aromanarguello/post/Del7k1eFquW · https://www.threads.com/@boris_cherny/post/DT8obEVkiRI · https://www.threads.com/@chiyuisme · https://huangchiyu.com/ChiYu-Blog/posts/github-actions-pr-checks/ · https://www.threads.com/@gasket_love/post/DYg2M_ogRB9

**1차 문서(공통)**

- Claude Code Settings / CLI / Memory / Headless — https://code.claude.com/docs/en/settings · https://code.claude.com/docs/en/cli-reference · https://code.claude.com/docs/en/memory · https://code.claude.com/docs/en/headless
- Claude Code hooks — https://code.claude.com/docs/en/hooks
- Claude Security — https://code.claude.com/docs/en/claude-security
- MergeReady-Bench — https://arxiv.org/abs/2612.02506
- n8n Skills over MCP — https://blog.n8n.io/skills-over-mcp-support-in-n8n/ · https://docs.n8n.io/build/agentic-context-management/skills/
- OpenDataLoader PDF — https://github.com/opendataloader-project/opendataloader-pdf
- Beszel — https://github.com/henrygd/beszel · https://beszel.dev/guide/getting-started
- Litestream — https://github.com/benbjohnson/litestream
- Playwright 스냅샷 — https://playwright.dev/docs/test-snapshots
- GitHub Rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- MCP TypeScript SDK — https://ts.sdk.modelcontextprotocol.io/v2/api/@modelcontextprotocol/server/server/streamableHttp.html
- Claude 커스텀 커넥터 — https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp

**이 아카이브의 연결 문서**

- 전 회차 인덱스 — [threads-automation-overview (2026-12-03)](2026-12-03-threads-automation-overview.md)
- 앞선 리서치 인덱스 — [threads-research-overview](../00-threads-inbox/2026-12-02-threads-research-overview.md)
- 적용 순서 — [agent-architecture-roadmap](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 전 회차 16건 인덱스 — 소스·발행·수집 쪽은 그대로 유효하고, 이번 회차는 검증·운영 층을 더한다
- 🤝 함께 쓰기 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 16건을 로드맵 Phase에 붙이는 순서표 — 이번 회차는 Phase 1~4 전반에 걸친다
- 🤝 함께 쓰기 (0.7): [서버·도커·디스크 감시를 2개 컨테이너로 — Beszel](2026-12-04-beszel-server-monitoring.md) — 관측 갈래 ① — 자원(디스크·컨테이너)
- 🤝 함께 쓰기 (0.7): [Claude Code 훅 34개 중 값어치 있는 것만 — PreToolUse 차단·async 로깅](2026-12-04-claude-code-hooks-selective.md) — 가드레일 갈래 — 훅 34개 중 값어치 있는 것
- 🤝 함께 쓰기 (0.7): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](2026-12-04-claude-security-ci-gate.md) — CI 게이트 갈래 ① — LLM 보안 스캔을 필수 검사로
- 🤝 함께 쓰기 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — 위임 계약 갈래의 정본 — 완료 한 줄 + 롤백 지점
- 🤝 함께 쓰기 (0.7): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](2026-12-04-eval-context-isolation.md) — 검증 계층 갈래의 정본 — 심판의 context를 끊는 실행 플래그
- 🤝 함께 쓰기 (0.7): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 채점 기준 갈래의 정본 — solved/merge-ready/trustworthy
- 🤝 함께 쓰기 (0.7): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — 운영 실패 갈래의 정본 — '등록되지 않음'을 소리 내게 만들기
- 🤝 함께 쓰기 (0.7): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — 관측 갈래 ② — 작업 상태와 백업
- 🤝 함께 쓰기 (0.7): [쓰레드 리서치 인덱스 — 3갈래 13문서 + 추가 4갈래 12문서 (2026-12-02)](../00-threads-inbox/2026-12-02-threads-research-overview.md) — 에이전트 구조(4계층) 리서치 — 이번 회차의 '검증자 격리·완료 기준'은 그 3계층의 실행판
- 🤝 함께 쓰기 (0.6): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](2026-12-04-overwrite-guard-read-diff.md) — 코드 생성 안전 갈래 — 읽기·diff·파일 분할·UTF-8
- 🤝 함께 쓰기 (0.6): [PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling](2026-12-04-pdf-parsing-opendataloader-docling.md) — 입력 갈래 — PDF 구조 파싱
- 🤝 함께 쓰기 (0.6): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](2026-12-04-pr-link-html-ci-gate.md) — CI 게이트 갈래 ② — 결정론적 링크·태그 검사
- 🤝 함께 쓰기 (0.6): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 모델 선택 갈래 — 모델보다 하네스 먼저
- 🤝 함께 쓰기 (0.6): [시각 회귀 테스트 — 화면이 깨졌는지 기계가 본다 (Playwright 기준 스크린샷)](2026-12-04-visual-regression-playwright.md) — 출력 검증 갈래 — 화면 회귀
- 🤝 함께 쓰기 (0.6): [기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정](2026-12-04-webapp-mcp-server-stateless.md) — 무료 원격 접근 갈래 — 웹앱에 MCP 얹기
- 🤝 함께 쓰기 (0.5): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — 실행 위임 갈래 — 원격 MCP로 작업기계 큐
- 🤝 함께 쓰기 (0.5): [Skills over MCP — 스킬 원본을 n8n 한곳에 두기](2026-12-04-skills-over-mcp-n8n.md) — 배포 갈래 — 스킬 원본을 한곳에

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 12-04의 '어디서 멈추게 했나'(검증·CI·관측)를 전제로, 이번 회차는 토큰·기억·수집·무인 복구 층을 더한다
- 🤝 이 문서와 함께 쓰기 (0.7): [자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"](2026-12-04-migration-schedule-gap.md) — 16건 관통 결론 중 '실패는 없음에서 온다'의 두 번째 층(등록)을 맡는 문서

<!-- GRAPH_LINKS_END -->
