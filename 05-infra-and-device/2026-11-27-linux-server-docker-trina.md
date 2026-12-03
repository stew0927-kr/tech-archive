# Trina AX · 리눅스 서버 · 도커 — 지금 필요한가?

<!-- relations
relations:
  - type: alternative
    target: 2026-11-28-mac-mini.md
    weight: 0.3
    note: 상시 구동 장비를 새로 살지 vs 있는 서버·도커로 돌릴지
-->

**날짜** 2026-11-27 · **태그** `#인프라` `#도커` `#서버` `#Trina`

**한 줄** Trina AX는 팀 채팅+Claude Code/Codex를 한 서버에 묶은 AGPL 워크스페이스(모델 비용 별도), 도커는 실행 환경을 통째로 포장한 상자 · **읽을 때** 서버·도커·팀 워크스페이스 도입을 판단할 때

## 원본 질문 & 캡처

"`https://ax.trina.app/` 이게 뭔지 설명해줘", 이어 "리눅스 서버나 도커가 뭐야? 지금 내 프로젝트에서 쓰기 좋겠네? 무료로 띄울 수도 있어?", "도커는 뭐야? 뭘 해야 해?"라고 물었다.

## 기술 핵심 요약

- **Trina AX**: 팀 채팅방과 **Claude Code/Codex를 한 서버에 결합한 팀 공용 AI 워크스페이스**. AGPL-3.0 오픈소스라 직접 설치하면 소프트웨어는 무료지만 **AI 모델 비용(API 키 등)은 별도**.
- **리눅스 서버**: 24시간 켜 두는 원격 임대 컴퓨터(비유: "내가 안 쓰는 동안에도 일하는 사무실").
- **도커**: 실행 환경을 통째로 포장한 **밀키트 상자** — 같은 이미지를 어디서든 동일하게 실행. 여러 서비스를 격리·재현 가능하게 띄운다.
- **무료로 띄우기**: 오라클 클라우드 Always Free(ARM 2 OCPU·12GB)로 충분.
- **솔직한 판단**: 당시 캠포는 이미 Supabase·Cloudflare가 있고 Claude Pro 구독 팀 공유는 약관 위반 → **새 서버 세팅보다 앱 완성 우선**. 서버는 쇼츠·에이전트 같은 24시간 작업이 생겼을 때가 적기.

## 에이전트 적용 방안

- **오라클 서버 구성(권장 순서)**:
  1. Ubuntu 24.04 LTS + SSH 키
  2. Docker + docker compose
  3. `hermes-agent` 컨테이너 + `traefik`(리버스 프록시·HTTPS)
  4. Cloudflare Tunnel(공인 IP 숨김, 과금·DDoS 회피)
- **Trina AX**: 조원 여럿이 같은 코드베이스에서 AI를 쓰는 팀 작업이 커지면 검토. 개인 자동화에는 Hermes가 더 가볍다.
- **비용**: 소프트웨어는 무료, 모델 API만 사용량 과금 — 구독 공유는 약관 위반이므로 피한다.

## 참고 링크

- https://ax.trina.app/
- https://docs.docker.com/get-started/

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.3): [맥미니는 무엇이고, 지금 필요한가](2026-11-28-mac-mini.md) — 상시 구동 장비를 새로 살지 vs 있는 서버·도커로 돌릴지

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [셀프호스트 웹 변경 감지 — changedetection.io](../00-threads-automation-inbox/2026-12-03-changedetection-selfhost.md) — 도커가 이미 도는 서버(오라클 A1)에 컨테이너 하나로 얹는다
- 🔗 이 문서를 선행 조건으로 참조함 (0.8): [n8n 워크플로를 Claude Code로 만들고 고치기 — n8n MCP](../00-threads-automation-inbox/2026-12-03-n8n-mcp-claude-code.md) — 인스턴스 레벨 MCP를 켜려면 도커로 도는 n8n 인스턴스가 먼저 있다
- 🤝 이 문서와 함께 쓰기 (0.7): [서버·도커·디스크 감시를 2개 컨테이너로 — Beszel](../00-threads-automation-inbox/2026-12-04-beszel-server-monitoring.md) — 서버에 도커를 올린 뒤 바로 붙이는 감시 계층
- ↔️ 비교/대안으로 참조함 (0.4): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](../00-threads-automation-inbox/2026-12-04-remote-mcp-gpu-queue.md) — 정식 스케줄러(Slurm)와 대화형 원격 MCP 중 무엇을 쓸지 — 공정성·회계가 필요하면 Slurm
- ↔️ 비교/대안으로 참조함 (0.3): [Cloudflare Pages Direct Upload — 관리자 웹 배포 경로](2026-11-26-cloudflare-pages-upload.md) — 정적 호스팅 vs 서버·도커 — 배포 경로 두 갈래

<!-- GRAPH_LINKS_END -->
