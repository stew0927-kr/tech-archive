# 서버·도커·디스크 감시를 2개 컨테이너로 — Beszel

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 관측은 두 층 — Beszel은 '자원', dead man's switch는 '작업 생존'. 둘 다 있어야 '서버는 멀쩡한데 큐가 빈' 상태를 잡는다
  - type: synergy
    target: ../05-infra-and-device/2026-11-27-linux-server-docker-trina.md
    weight: 0.7
    note: 서버에 도커를 올린 뒤 바로 붙이는 감시 계층
  - type: depends_on
    target: ../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md
    weight: 0.6
    note: 오라클 A1(arm64)에 올릴 때 필요한 이미지 아키텍처 확인이 선행
  - type: guards
    target: ../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md
    weight: 0.6
    note: 무료 티어에서 '모르고 용량이 차는' 사고를 알림으로 막는 안전장치
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#모니터링` `#Beszel` `#Docker` `#디스크` `#Shoutrrr` `#오픈소스`

**한 줄** 디스크는 **소리 없이 차다가 서버를 먹통으로 만든다** — Beszel은 hub + agent 2개 컨테이너(MIT, agent 이미지 arm64 4.03MB)로 CPU·메모리·디스크·도커 컨테이너·S.M.A.R.T.를 보고 **Shoutrrr URL 한 줄로 20여 종 알림**을 붙인다. S.M.A.R.T.는 `:alpine` 이미지, 호스트 네트워크 통계는 host 모드가 전제 · **읽을 때** 오라클 A1·PC에 올린 서비스가 언제 멈출지 모를 때, 자원 임계값 알림을 최소 비용으로 붙일 때

## 원본 질문 & 캡처

- **원문**: @goodtek.xyz · 2026-07-19 · https://www.threads.com/@goodtek.xyz/post/Da_htMtkx4c

> "바이브코딩으로 만든 앱을 자체 서버에 올렸다면 디스크 알림은 꼭 먼저 걸어두세요. CPU와 메모리는 느려지는 티라도 나지만, **디스크는 정말 소리 없이 차다가** 어느 순간 서버를 먹통으로 만듭니다. … 가볍게 시작하려면 **Beszel**이 편합니다. CPU·메모리·디스크·네트워크를 한눈에 보고 **디스코드 웹훅 알림**도 붙이기 쉽습니다. … 최소한 이것만 설정하세요. CPU 90%, 10분 이상 / 메모리 85%, 10분 이상 / 디스크 여유 10% 이하 / 서버 다운"

- 작성자는 자체 서버 운영 팁을 정리하는 계정. **제품 판매·제휴 표시는 확인되지 않았다**(미확인).
- **캡처 없음**(본문 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 3번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 구성

| 부품 | 역할 |
|---|---|
| **hub** | PocketBase 기반 웹 대시보드(포트 8090). 시스템 목록·알림 규칙·사용자 관리 |
| **agent** | 감시 대상마다 1개. WebSocket 또는 SSH로 hub에 연결. CPU·메모리·디스크·네트워크·온도·GPU·배터리·S.M.A.R.T.·ZFS 수집 |

- **알림**: Shoutrrr URL 스킴 — Discord, Slack, Telegram, ntfy, Gotify, Mattermost, Google Chat, Teams, Pushover, OpsGenie, MQTT, generic webhook 등.
- **부가**: 다중 사용자·OAuth/OIDC, 자동 백업(디스크 또는 S3 호환), API.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 라이선스·규모 | **MIT**, henrygd/beszel | github.com/henrygd/beszel |
| 이미지 크기 | agent **linux/arm64 4.03MB**, hub는 scratch 기반 | Docker Hub 태그 매니페스트 |
| ARM64 | hub·agent·agent:alpine 모두 **amd64/arm64/armv7** 빌드 제공 | Docker Hub·문서 |
| S.M.A.R.T. | 기본 `scratch` 이미지에는 `smartctl`이 없어 **불가**. `:alpine` 변형을 써야 한다 | 문서(이미지 변형표) |
| 네트워크 통계 | agent를 **host 네트워크 모드**로 띄워야 호스트 인터페이스 통계를 읽는다 | 문서 |
| rootless | rootless 컨테이너는 온도·팬·S.M.A.R.T.·ZFS 등이 제한됨 → 필요하면 바이너리+systemd | 문서 |
| 연결 보안 | SSH 모드는 hub가 ED25519 키로만 접속(셸 없음), WebSocket 모드는 토큰+지문 상호 인증 | 문서(security) |
| 요금 | 셀프호스트 **0원**. 관리형 SaaS는 없다(README에 없음) | 저장소·beszel.dev |

### 원문과 문서가 다른 점 / 주의

1. 원문은 "디스코드 웹훅"만 언급했지만 알림 채널은 **Shoutrrr URL 한 줄로 20여 종**이다(Discord는 `discord://token@id` 형식).
2. **디스크 여유 10% 알림만으로는 늦을 수 있다.** Docker 이미지·로그가 급증하는 경우가 많으니 `디스크 I/O`와 `컨테이너 재시작`도 같이 본다.
3. agent를 host 네트워크로 띄우면 **agent 포트가 그대로 노출된다** — 방화벽에서 hub 외 접근을 막는 것이 전제다(포트 번호는 미확인).

### 미확인

- 원문의 임계값이 실제로 어떤 알림을 몇 번 울렸는지(운영 결과)는 **게시글 주장**으로만 남는다.
- "24시간 내 소진 예상" 같은 추세 기반 규칙의 지원 여부는 문서에서 문장으로 확인하지 못했다(그래프로 판단하는 방식).

## 에이전트 적용 방안

**난이도 ★☆☆** — `docker compose up -d` 두 번 + 시스템 추가 + 알림 URL 1개. 20~30분. **비용** — 0원. 이미지가 4MB대라 오라클 A1의 여유 자원을 거의 쓰지 않는다.

- 오라클 A1에 **hub와 agent를 같이** 올리고(같은 서버), 추가로 Windows PC·노트북에는 agent만 붙인다(문서에 WinGet/Scoop 패키지 있음).
- 알림은 **ntfy 또는 Telegram** 하나 + **generic webhook → control-room** 하나, 이렇게 2개(한 채널 장애 대비).
- [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md)의 "마지막 성공 시각" 감시와 **역할이 다르다**: Beszel은 **자원**, dead man's switch는 **작업 생존**. 하나만 있으면 "서버는 멀쩡한데 큐가 빈" 상태를 놓친다.
- 임계값은 원문 값을 그대로 쓰되, **디스크는 "여유 10%"보다 "24시간 내 소진 예상"** 이 더 유용하다(Beszel 추세 그래프로 판단).
- **지금 단계에서 하지 말 것**: host 네트워크로 띄우고 방화벽을 열어 두기, rootless로 올리고 S.M.A.R.T.가 안 된다고 고생하기, 알림 채널 하나만 두기.

## 참고 링크

- 원문 — https://www.threads.com/@goodtek.xyz/post/Da_htMtkx4c
- Beszel — https://github.com/henrygd/beszel · 설치 https://beszel.dev/guide/getting-started · 알림 https://beszel.dev/guide/notifications · 보안 https://beszel.dev/guide/security
- 이 아카이브의 연결 문서 — [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) · [서버·도커](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) · [오라클 무료 티어 리스크](../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 관측은 두 층 — Beszel은 '자원', dead man's switch는 '작업 생존'. 둘 다 있어야 '서버는 멀쩡한데 큐가 빈' 상태를 잡는다
- 🤝 함께 쓰기 (0.7): [Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?](../05-infra-and-device/2026-11-27-linux-server-docker-trina.md) — 서버에 도커를 올린 뒤 바로 붙이는 감시 계층
- 🔗 필수 선행 (0.6): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — 오라클 A1(arm64)에 올릴 때 필요한 이미지 아키텍처 확인이 선행
- 🛡️ 안전장치 (0.6): [오라클 무료 티어의 함정 — 무통보 정지와 요금 폭탄은 사실일까](../05-infra-and-device/2026-11-29-oracle-free-tier-risks.md) — 무료 티어에서 '모르고 용량이 차는' 사고를 알림으로 막는 안전장치

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 관측 갈래 ① — 자원(디스크·컨테이너)
- 🤝 이 문서와 함께 쓰기 (0.7): ["돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기](2026-12-05-langfuse-otlp-tracing.md) — Beszel은 호스트 자원, 이 문서는 에이전트 실행 내부(프롬프트·도구·비용) — 관측 대상이 다르다

<!-- GRAPH_LINKS_END -->
