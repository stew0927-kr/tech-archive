# 자동화를 갈아탄 첫날 — "끈 것만 있고 켠 게 없었다"

<!-- relations
relations:
  - type: alternative
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.7
    note: 저 문서는 '돌았는데 0건', 여기는 '스케줄 자체가 없음' — 감시자는 감시 대상의 등록 여부를 모른다
  - type: synergy
    target: 2026-12-04-threads-automation-overview.md
    weight: 0.7
    note: 16건 관통 결론 중 '실패는 없음에서 온다'의 두 번째 층(등록)을 맡는 문서
  - type: depends_on
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.6
    note: Phase 2 게이트에 '스케줄 존재·enabled 확인'을 넣는 근거
  - type: guards
    target: 2026-12-04-sqlite-durable-workflow-state.md
    weight: 0.6
    note: job registry(last_success_at·first_run_at)를 파일이 아닌 표로 두면 이관 누락이 조회로 잡힌다
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#이관` `#스케줄` `#n8n` `#무음실패` `#Healthchecks` `#운영`

**한 줄** 자동화 이관의 실패는 "돌다가 멈춤"이 아니라 **"아무것도 시작되지 않음"** — 끄기 전에 "내일 새벽엔 누가 하지?"를 적고, 새 작업의 **첫 실행 시각을 사람이 확인**해야 한다. 실패 알림은 실행이 있어야 울리므로 등록 여부는 그 앞의 별도 층이다 · **읽을 때** 예약 작업·크론을 새 도구로 옮기거나 끄기 직전, 첫 실행이 아직 확인되지 않았을 때

## 원본 질문 & 캡처

- **원문**: @40sailife · 2026-12-03경("9시간 전", 12/2 기록) · https://www.threads.com/@40sailife/post/DgeiwU0jpde
- **참여(관찰 시점 값)**: 조회 114 · 좋아요 9 · 답글 17
- **본문 요지**

> 부업 블로그를 AI가 알아서 올리게 해 뒀다. 예전 프로그램의 새벽 자동 작업이 글을 쓰고 예약까지 했다. 그걸 끄고 OpenBot(AI 비서를 여러 명 두는 프로그램)의 새 비서에게 일을 넘겼는데, **"매일 새벽에 돌아라"는 정기 작업 설정을 만들지 않았다.** 다음 날 새벽: **예약 0건, 공개 0건.** 오후에 확인하고서야 알았다. 바로 5건을 예약 걸고 매일 00:30에 돌게 했다. 교훈: **"끄기 전에 '내일 새벽엔 누가 하지?' 한 줄만 적었어도 안 겪을 일."**

- **캡처 없음**(본문·답글 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건 중 3번(원자료 `downloads/threads_auto_20261204_1.md`).

## 기술 핵심 요약

### 답글에서 나온 것(확인 4명 + 작성자)

| 작성자 | 말 | 우리가 가져올 것 |
|---|---|---|
| @pa.pre9 → 작성자 | "정기 작업은 수동으로 켜야 하나?" → "아니다. **이전은 했는데 활성화를 까먹었다**" | '이관'과 '활성화'는 다른 단계다 |
| @appa.of.three | "봇이 조용하면 더 불안해서 아침에 결과만 받아본다. 나도 **끈 것만 있고 켠 게 없어서 하루 날렸다.** 자동화는 만드는 것보다 **안 돌았을 때 알려주는 게** 진짜" | 조용함을 실패로 만드는 계측 |
| @my_lavl | "**끄는 작업만 정확히 성공한 게 뼈아픔.** 알림 흐름을 바꾸면 다음 타임에 진짜 한 통 오는지 열어봐야 한다" | 이관 후 **알림 1회 수신 확인** |
| @kangchanho | "결국 **'돌았는지 알려주는 알림' 하나** 붙이고 나서야 마음이 놓였다" | 최소 장치는 성공 핑 1개 |
| 작성자 | 봇 상태·막힌 곳을 **30분 간격 현황판**으로 최신화해 읽는 중 | 대시보드의 '예약 작업' 카드 |

### 검증 결과

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 스케줄을 안 만들면 아무 일도 안 일어난다 | n8n의 Error Workflow는 **워크플로 실행이 실패했을 때만** 돈다. 스케줄이 아예 없으면 실행 자체가 없어 오류도 알림도 없다 | [n8n: Handle errors gracefully](https://docs.n8n.io/build/flow-logic/handle-errors-gracefully) |
| 실패 알림을 붙이면 잡힌다 | Error Trigger는 실패 상세(워크플로·노드·메시지)를 넘기지만, **트리거 노드 자체가 실패**하면 `execution` 정보가 거의 없다 | [n8n: Error Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.errortrigger) |
| 알림이 조용하면 불안하다 | 무음 실패는 "마지막 성공 시각 ping"으로 잡는다(Healthchecks 패턴) | [Healthchecks docs](https://healthchecks.io/docs/) |
| 이관 후 첫 실행을 봐야 한다 | 실행 이력·Error Workflow를 켜고 **첫 자동 실행**을 확인해야 한다(수동 실행은 Error Trigger가 안 돈다) | n8n 문서 |

### 이 사건은 기존 "무음 실패" 문서와 다른 층이다

| 구분 | 기존 [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) | 이 사건 |
|---|---|---|
| 실패 모양 | 파이프라인이 **돌았는데 결과가 빈** 경우(0건 수집·빈 큐) | 파이프라인이 **아예 등록되지 않은** 경우 |
| 잡는 방법 | 입구/출구 건수 대조·산출물 1건 열람·마지막 성공 ping | **스케줄 존재·`enabled`·첫 실행 시각** 확인 |
| 핵심 문장 | "감시자는 감시 대상이 **비었는지**는 안다" | "감시자는 감시 대상이 **등록됐는지** 모른다" |

### 한계·미확인

1. **OpenBot**의 실제 동작(활성화 방식, 다중 구독 지원)은 **게시글 주장** — 공식 문서를 찾지 못했다.
2. "30분 간격 현황판"은 작성자가 **만들고 있는 중간 단계**이며 완성·운영 결과는 미확인.
3. 답글 일부는 "답글 보기"로 접혀 있어 전부 읽지 못했다.
4. "예약 0건"이 **플랫폼 예약함 기준인지 블로그 공개 기준인지**는 글에 명시되지 않았다(추정 금지).

## 에이전트 적용 방안

**control-room — 이관 체크리스트를 데이터로 만든다.**

- `inbox_task`와 별도로 **job registry** 표를 둔다: `job_id`, `schedule(cron)`, `enabled`, `last_success_at`, `grace`, `owner`, `first_run_at`, `verified_by`.
- 이관 4줄: ① 끄는 시각 ② 새 작업 이름 ③ 첫 실행 예정 시각 ④ **첫 실행을 누가 확인하는가**.
- 대시보드 "지금" 화면에 **예약 작업 카드**: 마지막 성공 시각 + 다음 예정 + `enabled` 여부. 작성자의 30분 현황판과 같은 발상이다.
- Phase 2 게이트: 스케줄이 `enabled`가 아니면 `queued`로도 안 들어가게 한다.

**morning-radar — 지금이 가장 위험한 순간이다.**

- 현재 워크스페이스 예약 작업은 `explore-offer-review`, `heartbeat`, `my-day-preparation` 3개이고 **morning-radar는 아직 등록 전**이다. 등록할 때:
  1. `check.sh`/스케줄을 먼저 만들고 **`enabled` 상태**를 확인
  2. 첫 실행을 사람이 본다(첫날)
  3. 다음 날 "어제 돌았나"를 `my-day-preparation` 아침 브리핑에 한 줄 넣는다
- morning-radar 자체의 4계층 하네스(수집 0건 exit 20, UA 차단 exit 10, 산출물 열람 exit 30, Healthchecks ping)는 **돌기 시작한 뒤**를 감시한다. "등록됐는가"는 그 앞의 별도 층이다.

**shorts-pipeline — 현재 수동 실행이라 해당 없음.** 다만 GitHub Actions 야간 작업을 붙인다면 같은 4줄을 쓴다(Actions는 워크플로 파일이 없으면 조용히 아무 일도 안 한다 — 실패 알림도 없다).

## 참고 링크

- 원문 — https://www.threads.com/@40sailife/post/DgeiwU0jpde
- n8n 오류 처리 — https://docs.n8n.io/build/flow-logic/handle-errors-gracefully
- n8n Error Trigger — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.errortrigger
- Healthchecks.io — https://healthchecks.io/docs/
- 이 아카이브의 연결 문서 — [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) · [SQLite 내구성 상태](2026-12-04-sqlite-durable-workflow-state.md) · [통합 로드맵](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 16건 관통 결론 중 '실패는 없음에서 온다'의 두 번째 층(등록)을 맡는 문서
- ↔️ 비교/대안 (0.7): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 저 문서는 '돌았는데 0건', 여기는 '스케줄 자체가 없음' — 감시자는 감시 대상의 등록 여부를 모른다
- 🔗 필수 선행 (0.6): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 2 게이트에 '스케줄 존재·enabled 확인'을 넣는 근거
- 🛡️ 안전장치 (0.6): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — job registry(last_success_at·first_run_at)를 파일이 아닌 표로 두면 이관 누락이 조회로 잡힌다

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [듀엣·뮤즈는 control-room을 대체하지 않는다 — 근거 6가지와 2단계 흡수안](../07-claude-duet-and-muse/2026-12-12-control-room-duet-muse-judgment.md) — 예약 작업을 옮길 때 '끈 것만 있고 켠 게 없다'가 되지 않으려면 첫 실행 확인이 필요하다
- 🤝 이 문서와 함께 쓰기 (0.7): [자동화 상태를 SQLite 한 파일로 — WAL·Litestream 백업·내구성 워크플로](2026-12-04-sqlite-durable-workflow-state.md) — job registry(last_success_at·first_run_at)를 표로 두면 이관 누락·첫 실행 확인이 SQL 한 줄이 된다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 운영 실패 갈래의 정본 — '등록되지 않음'을 소리 내게 만들기
- 🤝 이 문서와 함께 쓰기 (0.7): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 예약 17건 이관과 첫날 한도 문구 패턴 누락 — 이관 직후 첫 실행을 확인해야 하는 이유
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 스케줄이 등록됐다는 전제 위에서, 이 문서는 조건 대기·재시작에서 깨지는 실패를 다룬다

<!-- GRAPH_LINKS_END -->
