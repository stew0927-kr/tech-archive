# 퇴근 일지 자동 작성 — 메일·일정·커밋을 하루 한 장으로

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-threads-rss-mail-digest.md
    weight: 0.7
    note: 같은 n8n 6~8노드 패턴 — 소스만 메일·일정·커밋으로 바뀐다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-12-01-n8n-nod.md
    weight: 0.7
    note: n8n을 개인 기록·비서 계층의 실행 엔진으로 쓰는 관점
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 매일 도는 작업이 조용히 멈추지 않게 마지막 성공 시각을 감시
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: 에이전트가 무엇을 했는지 남기는 계측 — Phase 0의 실행 증거
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#n8n` `#Gmail` `#GoogleCalendar` `#GitHub` `#GoogleSheets` `#LLM`

**한 줄** 매일 19시에 **Gmail(보낸 메일) · Calendar(확정 일정) · GitHub(지정 저장소 커밋)** 를 Merge로 합쳐 항목당 120자 요약을 만들고 시트에 `Date | Source | Summary`로 쌓는 7노드 구성 — "설치 15분"은 **자격증명이 이미 있는 사람 기준**이고, 실제 함정은 **Merge 입력 개수·시트 생성 로직·n8n 실행 시간 상한**이다 · **읽을 때** 하루를 기록으로 남기고 싶은데 손으로 쓰는 습관이 안 붙을 때, 에이전트 작업 로그를 자동 요약하려 할 때

## 원본 질문 & 캡처

- **@leadgenman**(Manthan Patel), 2025-10-31 · https://www.threads.com/@leadgenman/post/DQfBBmRDHrY
- 확인값(2026-12-03 화면): 조회 793 · 좋아요 8 · 답글 2

**원문 요지(인용)**

> "매일 19시에 하루를 일기로 남기는 자동화" — Cron → Gmail(중요 발신 메일) → Google Calendar(그날 확정 일정) → GitHub(선택 저장소의 커밋·PR) → Merge(타임라인 통합) → OpenAI(각 항목 120자 이내 요약) → Google Sheets(월 시트 존재 확인·없으면 생성 후 `Date | Source | Summary` 추가).

작성자 주장 **"설치 15분"** 은 검증 대상이 아니라 작성자의 조건부 경험이다(아래 참조).

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 3번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 노드별 설계 포인트

| 노드 | 설정 | 왜 중요한가 |
|---|---|---|
| **Cron Trigger** | 1일 1회(19시) | 테스트는 `Execute Workflow` 수동으로 |
| **Gmail** | 검색 쿼리 `is:sent newer_than:1d` 등 | "중요 발신"만 — 받은편지함 전체를 넣으면 노이즈 |
| **Google Calendar** | 그날 `confirmed` 이벤트만 | 취소·미확정 일정 제외 |
| **GitHub** | 저장소를 **명시적으로 좁힌다**(scope) | 전체 계정 커밋은 노이즈. PAT 또는 OAuth |
| **Merge(Append)** | 입력 개수 지정 | **모든 입력이 도착할 때까지 기다린 뒤** 순서대로 이어 붙인다 |
| **OpenAI** | 항목별 120자 요약 | 최저가 모델로 충분. 개인정보 마스킹 먼저 |
| **Google Sheets** | 월 시트 확인 → 없으면 생성 → append | `Append or Update`만으로는 "없으면 생성"이 안 된다 |

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| Merge Append 동작 | "데이터 스트림을 합치되 **모든 스트림이 준비될 때까지 기다린다**", Number of Inputs로 개수 지정 | docs.n8n.io Merge |
| Merge 함정 | 입력 개수가 다르면 **Input 1 개수 기준**으로 처리되고 남는 항목은 버려진다 | 위 문서 |
| Merge 3입력 | **n8n 1.49.0 이상**에서 지원(그 이전은 2개까지) | n8n 릴리스 노트·문서 |
| Sheets "시트 존재 확인" | `Append or Update`만으로는 불가 — **Get Many(스프레드시트 목록) → If → Create** 조합 필요 | n8n Sheets 노드 문서 |
| Gmail API 한도 | 프로젝트 분당 1,200,000 유닛, **사용자·프로젝트 분당 6,000 유닛**. 초과 시 `403 User rate limit exceeded` → 지수 백오프 | developers.google.com/workspace/gmail/api/reference/quota |
| 실행 시간 | n8n Cloud Starter **최대 실행 5분**, Pro 40분. 7노드·수십 항목이면 문제 없음 | n8n.io/pricing |
| GitHub API | 노드 인증 PAT/OAuth, 인증 기준 시간당 5,000회 — 일 1회 작업엔 무관 | GitHub REST 문서(일반 한도) |

### 원문과 문서가 다른 점 / 주의

1. **"설치 15분"은 조건부** — 이미 n8n·Gmail OAuth·GitHub 자격증명이 준비된 사람 기준이다. 처음이면 OAuth 설정에만 30분~1시간.
2. **시트 자동 생성은 실패 지점이 많다** — 시트를 **미리 만들어 두고** `Append or Update`로 쓰는 편이 안정적이다. 월 전환에서 템플릿 헤더가 빠지는 사고도 이때 막는다.
3. **개인정보** — 메일 본문을 LLM에 넣기 전에 `Edit Fields`에서 잘라낸다. 요약 프롬프트에 "고유명사·금액·주소는 요약하지 말고 원문 유지" 같은 규칙을 둔다(반대로 마스킹이 필요하면 마스킹).
4. **빈 날** — 메일·커밋이 0건인 날은 입력이 비어 Merge가 아무것도 내보내지 않는다. "0건"도 한 줄 남기는 것이 기록의 목적에 맞다.

## 에이전트 적용 방안

**가장 자연스러운 응용은 사람의 하루가 아니라 에이전트의 하루다.** 소스를 Gmail/Calendar/GitHub 대신 `handoffs/*/log.md`·`scheduled-actions/*/runs`·커밋으로 바꾸면, 에이전트가 무엇을 했는지 매일 한 장으로 남는다. 지금은 대화 기록을 사람이 읽어야 하는데, 이 자동화가 "요약된 하루"를 만든다.

| 단계 | 할 일 | 산출물 |
|---|---|---|
| 0 | 소스 확정: 사람 기록용(메일·일정·커밋) vs 에이전트 기록용(로그·런·커밋) | 소스 표 |
| 1 | 소스별 1일치를 수동으로 뽑아 "무엇이 노이즈인가" 확인 | 샘플 1장 |
| 2 | Merge → 요약 → 시트 배선, 월 시트는 미리 생성 | 워크플로 1개 |
| 3 | 요약 스키마 고정: `날짜 | 출처 | 한 줄(120자) | 원문 링크` | 스키마 |
| 4 | 0건 알림·실행 실패 알림 추가 | 감시 |
| 5 | 3주 뒤 "읽었는가"로 유지 판단 — 안 읽으면 표를 버리고 알림만 남긴다 | 판단 기록 |

- **난이도 ★★☆** — 노드 7개, 자격증명 3~4개. 1~2시간.
- **비용** — n8n Community 셀프호스트 0원 + LLM 토큰(하루 1회 수십 항목이면 몇 원).
- **응용** — `control-room`의 '일일 작업 로그' 위젯으로 그대로 붙는다. 시트 대신 Notion DB에 쓰면 검색이 편하다.
- **하지 말 것** — 메일 원문 전체를 LLM에 넣기, 시트 자동 생성에 의존하기, 요약만 남기고 원문 링크를 빼기(나중에 확인할 수 없다).

## 참고 링크

- 원문 — https://www.threads.com/@leadgenman/post/DQfBBmRDHrY
- n8n Merge — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.merge/
- n8n Google Sheets 노드 — https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlesheets/
- Gmail API 쿼터 — https://developers.google.com/workspace/gmail/api/reference/quota
- n8n 요금(실행 시간 상한) — https://n8n.io/pricing/
- 이 아카이브의 연결 문서 — [RSS 메일 다이제스트](2026-12-03-threads-rss-mail-digest.md) · [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 매일 도는 작업이 조용히 멈추지 않게 마지막 성공 시각을 감시
- 🤝 함께 쓰기 (0.7): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — 같은 n8n 6~8노드 패턴 — 소스만 메일·일정·커밋으로 바뀐다
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — 에이전트가 무엇을 했는지 남기는 계측 — Phase 0의 실행 증거
- 🤝 함께 쓰기 (0.7): [n8n Nod — 내 컴퓨터에 자기 컴퓨터와 브라우저를 들고 있는 오픈소스 개인 비서](../01-agents-and-orchestration/2026-12-01-n8n-nod.md) — n8n을 개인 기록·비서 계층의 실행 엔진으로 쓰는 관점

<!-- GRAPH_LINKS_END -->
