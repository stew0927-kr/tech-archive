# 오라클 오사카 A1(2 OCPU·12GB) 잡기 — 자동 재시도 스크립트

<!-- relations
relations:
  - type: depends_on
    target: 2026-11-28-oracle-signup-card.md
    weight: 1.0
    note: 가입·카드·MFA를 통과해야 인스턴스를 만들 수 있다
-->

**날짜** 2026-11-29 · **태그** `#OracleCloud` `#A1Flex` `#용량부족` `#자동화`

**한 줄** A1 무료 한도는 월 1,500 OCPU시간·9,000GB시간 = 상시 2 OCPU·12GB, OS는 Ubuntu 24.04 LTS — 용량 부족은 사양을 낮추지 말고 빈자리 재시도로 잡는다 · **읽을 때** A1 용량 부족으로 인스턴스 생성이 안 될 때

## 원본 질문 & 캡처

"오라클 서버를 파고 싶어 이제 어떻게 해야 해?", "지금 시점 기준 몇으로 설정할 수 있는지 알아봐 봐 26년 11월", "사양을 낮추고 싶진 않은데", "95초로 바꾸고 싶어 알려줘", "오라클 서버 생성 시도하는 동안 창 닫아도 되나"라고 물었다.

## 기술 핵심 요약

- **무료 한도(2026-11 공식 문서 확인)**: `VM.Standard.A1.Flex` = 월 **1,500 OCPU시간 / 9,000 GB시간** → 상시 실행 기준 **2 OCPU · 12GB RAM**.
- **OS 선택**: `Ubuntu 24.04 LTS`(일반, Minimal 아님) — 도커·자동화 툴 호환성이 가장 검증됨(26.04는 시기상 이르다).
- **용량 부족 대응**: `Out of capacity for shape VM.Standard.A1.Flex in AD-1` — 오사카 리전 인기 AD는 재고가 자주 없다. 사양을 낮추지 않고 **빈자리를 잡는 자동 재시도**를 돌린다.
- **준비물**:
  - VCN Wizard로 `my-vcn` + `public subnet-my-vcn` 생성
  - `Tokens and keys`에서 **API 키** 발급 → `.oci/config`
  - `pip install oci`
- **스크립트 동작**: AD(`fhSs:AP-OSAKA-1-AD-1`)와 `Canonical Ubuntu 24.04 aarch64` 최신 이미지를 자동 조회 → `launch_instance` 시도 → 성공 시 공인 IP 할당·SSH 키 등록 후 종료.
- **실전 함정 2개**:
  - 메모장이 붙여준 **`.txt` 확장자**(`ConfigFileNotFound`) → 확장자 제거.
  - `SUBNET_ID` 자리에 엉뚱한 ID → `404 Authorization failed`.
- **재시도 간격**: 60초에서는 홀수 회차 `500`·짝수 회차 `429`가 번갈아 발생 → **95초**로 조정해 안정화.
- **주의**: 스크립트가 도는 **PowerShell 창을 닫으면 종료**된다(최소화만). PC 절전도 꺼 둘 것. 오라클 웹 콘솔 창은 닫아도 된다.

## 에이전트 적용 방안

- **자동화 범위**: 인스턴스 생성·공인 IP·SSH 키 등록·`break`까지 자동, **내부 세팅(Docker·Hermes·보안)은 사람이 확인 후** 진행.
- **Hermes**: 생성 성공 이벤트를 감지하면 텔레그램으로 "서버 잡힘 + 접속 정보"를 보내고, 이어 초기 보안 세팅(방화벽·fail2ban·자동 업데이트·유휴 방지)을 순서대로 실행하는 오퍼를 띄운다.
- **장기 실행**: 재시도 스크립트는 PC가 아니라 **오라클 Cloud Shell**이나 다른 서버에서 돌리면 PC 상태와 무관해진다.

## 참고 링크

- https://www.oracle.com/cloud/free/
- https://docs.oracle.com/en-us/iaas/Content/API/Concepts/sdkconfig.htm

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [오라클 클라우드 가입 — 체크카드 거절(CyberSource)과 MFA 통과기](2026-11-28-oracle-signup-card.md) — 가입·카드·MFA를 통과해야 인스턴스를 만들 수 있다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](../02-claude-code-and-mcp/2026-12-01-playwright-vs-playwriter.md) — Hermes 무인 배치의 전제 — A1 2 OCPU·12GB, Ubuntu 24.04 arm64
- 🔗 이 문서를 선행 조건으로 참조함 (0.9): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 0 기반 인스턴스 확보 절차
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [오라클 무료 티어의 함정 — 무통보 정지와 요금 폭탄은 사실일까](2026-11-29-oracle-free-tier-risks.md) — 무통보 정지·유휴 회수 함정 — A1을 상시 서비스로 쓰기 전 안전장치
- 🤝 이 문서와 함께 쓰기 (0.8): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](2026-12-01-gcp-300-credit-and-oracle-arm64.md) — A1이 잡힐 때까지 24시간 서버를 대신 세우는 임시 인프라 — 잡히면 이 경로로 이사
- ↔️ 비교/대안으로 참조함 (0.3): [Hostinger — 오라클 대신 유료 VPS를 살 필요가 있나](2026-11-29-hostinger-vps.md) — 오라클 무료 A1을 잡을지 vs 유료 VPS를 살지

<!-- GRAPH_LINKS_END -->
