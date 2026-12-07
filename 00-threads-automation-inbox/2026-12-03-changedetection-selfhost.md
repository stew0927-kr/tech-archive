# 셀프호스트 웹 변경 감지 — changedetection.io

<!-- relations
relations:
  - type: depends_on
    target: ../05-infra-and-device/2026-11-27-linux-server-docker-trina.md
    weight: 0.8
    note: 도커가 이미 도는 서버(오라클 A1)에 컨테이너 하나로 얹는다
  - type: alternative
    target: 2026-12-03-apps-script-price-watch.md
    weight: 0.3
    note: 직접 파싱 vs 전용 변경 감지 — 유지보수 부담이 다르다
  - type: guards
    target: ../06-tools-and-ui/2026-11-13-toss-automation-policy.md
    weight: 0.8
    note: 크롤러인 이상 차단·약관 경계가 적용된다 — 대상 사이트 정책 확인
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#changedetection` `#Docker` `#셀프호스트` `#모니터링` `#MCP` `#LLM`

**한 줄** 페이지의 **diff·재입고·가격 변동·PDF 변경**을 감시하는 셀프호스트 도구로, 도커 한 줄이면 뜨고 **무료**(SaaS는 $8.99/월)이며 AI 요약·MCP는 **LLM 키를 넣어야** 동작한다 — 감시 대상이 많아지면 노이즈가 곧 실패이므로 `Trigger on text`로 원하는 문장만 잡아야 유지된다 · **읽을 때** 경쟁사 요금·공지·정책 페이지가 바뀌는지 매일 확인하고 싶을 때, 가격 추적 스크립트를 직접 유지보수하기 싫을 때

## 원본 질문 & 캡처

- **@open.source.tools**, 2026-11-10 · https://www.threads.com/@open.source.tools/post/DflSPjnjqiH
- 확인값: 조회·좋아요 **미확인**(본문만 확인)
- 보조 원문: **@allenhsu3**, 2024-11-28 · https://www.threads.com/@allenhsu3/post/DC7721bT-Fp

**원문 요지(인용)**

> "@open.source.tools" — changedetection.io는 콘텐츠·가격·재고가 바뀌면 알려주는 셀프호스트 웹페이지 모니터. Python, GitHub 스타 약 35.7k, Apache-2.0, v0.70.3, **AI 변경 요약**, **MCP 지원**. 가격·재입고 알림에 최적.
>
> "@allenhsu3" — 실시간 모니터링 오픈소스(당시 19.9k star). 가격·재고·상장 공지에 쓸 만하다. 다만 **본질은 크롤러라 차단 위험이 있고 계속 최적화해야 한다**.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 7번(원자료 `downloads/threads_auto_1.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 기능 구성

| 기능 | 내용 |
|---|---|
| **Watch(URL) 단위** | 확인 주기·셀렉터·필터 설정 |
| **Diff 엔진** | 단어/줄/문자 단위 비교. `Trigger on text`, `Remove text by selector`, `Ignore text`, 정규식 필터 |
| **Visual Selector** | 페이지에서 원하는 부분만 지정(Playwright 연동 시) |
| **Browser Steps** | 로그인·쿠키 수락·장바구니 담기 같은 사전 동작을 스크립트로 |
| **가격·재입고 감지** | 메타데이터에서 가격을 뽑아 상·하한·변동률 알림, 그래프 |
| **알림** | Discord·Email·Slack·Telegram·웹훅 등. **MCP**로 Claude/ChatGPT에 대시보드를 리소스로 연결 |
| **PDF 감시** | PDF 텍스트 변경·파일 크기·체크섬 감시 |

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 저장소 | stars **36,190**, forks 2,297, **Apache-2.0**, v0.70.3 계열, 2021-01 생성(2026-12-03 확인) | github.com/dgtlmoon/changedetection.io |
| 셀프호스트 | 무료(Docker). SaaS **$8.99/월**(Chrome 포함·프록시·호스팅) | 저장소 README |
| AI 기능 | LLM(OpenAI·Gemini·Anthropic·**Ollama** 등) 연결로 "가격이 $50 아래로 떨어질 때만 알림" 같은 **평문 규칙** 평가, 변경 요약. LiteLLM 경유 100+ 제공자 | 위 문서 |
| MCP | 공식 지원 — 변경 이력을 AI가 질의 | 위 문서 |
| 한계 | "본질은 크롤러" — 차단·구조 변경 위험, 프록시가 필요할 수 있음 | @allenhsu3 + README(프록시 옵션) |

### 원문과 문서가 다른 점 / 주의

1. **"MCP included"에는 조건이 있다** — LLM 키를 넣어야 AI 요약·의도 기반 필터가 동작한다. 키가 없으면 순수 diff 알림만 된다.
2. **JS 렌더링 페이지는 Playwright 페처가 필요** — SaaS 구독 또는 셀프호스트에 Playwright 컨테이너를 붙여야 한다. 없으면 빈 화면만 본다.
3. **감시 대상이 많아지면 노이즈가 실패** — `Trigger on text`로 진짜 원하는 문장만 잡고, AI 요약으로 "무의미한 변경"을 걸러야 유지된다.
4. **약관·차단** — 로그인 뒤 페이지나 자동 조회를 금지한 사이트는 대상에서 뺀다. 프록시·스텔스를 쓰기 시작하면 그건 "운영"이 아니라 군비경쟁이다.

## 에이전트 적용 방안

**적용 지점** — ① 경쟁 자동화 툴의 **요금 페이지** ② `shorts-pipeline`이 의존하는 외부 API의 **공지·약관 페이지** ③ 국내 정부·공공 **정책 페이지**. 알림은 웹훅으로 `control-room`에 꽂으면 대시보드에 "바뀐 것"만 뜬다.

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | 감시 목록 3개(공개·비로그인) | 약관 확인 |
| 1 | `docker run` + 볼륨(설정·이력 보존) | 재시작 후 유지 확인 |
| 2 | Watch별 `Trigger on text` 지정, 첫 주는 매일 diff 확인 | 노이즈 측정 |
| 3 | 웹훅 → `control-room`/Slack, 알림은 1일 1회 묶음 | 알림 피로 방지 |
| 4 | 필요하면 LLM 키로 "의미 있는 변경만" 필터 | 비용 상한 |
| 5 | 3개월 뒤 "잡은 변경 중 실제로 행동한 것" 비율로 대상 정리 | 판단 기록 |

- **난이도 ★☆☆** — `docker run` 한 줄 + Watch 3개. 30분(셀렉터·프록시 튜닝은 별도).
- **비용** — 셀프호스트 0원. 오라클 A1(2 OCPU·12GB)에 이미 도커가 있으므로 **추가 서버 불필요**.
- **주의** — 볼륨을 안 잡으면 컨테이너 재생성 시 Watch·이력이 사라진다. 백업 대상에 포함.
- **하지 말 것** — 로그인·캡차 페이지 감시, 사이트 전체 diff(노이즈), 프록시로 차단 우회를 기본값으로 두기.

## 참고 링크

- 원문 — https://www.threads.com/@open.source.tools/post/DflSPjnjqiH
- 보조 원문(크롤러 한계) — https://www.threads.com/@allenhsu3/post/DC7721bT-Fp
- changedetection.io 저장소 — https://github.com/dgtlmoon/changedetection.io
- 이 아카이브의 연결 문서 — [도커 서버](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) · [자동화 정책 경계](../06-tools-and-ui/2026-11-13-toss-automation-policy.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) — 도커가 이미 도는 서버(오라클 A1)에 컨테이너 하나로 얹는다
- 🛡️ 안전장치 (0.8): [토스 "0원 뽑기" 자동화는 왜 안 되나 — 구조적 불가 + 정책 리스크](../06-tools-and-ui/2026-11-13-toss-automation-policy.md) — 크롤러인 이상 차단·약관 경계가 적용된다 — 대상 사이트 정책 확인
- ↔️ 비교/대안 (0.3): [구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일](2026-12-03-apps-script-price-watch.md) — 직접 파싱 vs 전용 변경 감지 — 유지보수 부담이 다르다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 콘텐츠·발행·수집 8건 + AI·브라우저·업무 8건 (2026-12-03)](2026-12-03-threads-automation-overview.md) — 수집·모니터링 갈래의 정본
- ↔️ 비교/대안으로 참조함 (0.7): [Scrapling — 사이트가 바뀌어도 요소를 다시 찾는다, 다만 "복구"만 가져온다](2026-12-05-scrapling-adaptive-selectors.md) — 변경을 '알려주는' 도구 vs 바뀐 페이지에서 값을 '다시 찾는' 도구 — 경쟁이 아니라 보완
- ↔️ 비교/대안으로 참조함 (0.3): [구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일](2026-12-03-apps-script-price-watch.md) — 가격만 필요하면 시트+스크립트, 페이지의 무엇이든 바뀌면 변경 감지 도구
- ↔️ 비교/대안으로 참조함 (0.3): [쓰레드 글을 매일 아침 메일로 — RSS.app + n8n 6노드](2026-12-03-threads-rss-mail-digest.md) — RSS가 없는 페이지는 변경 감지 도구가 대안

<!-- GRAPH_LINKS_END -->
