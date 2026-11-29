# 오라클 오사카 A1(2 OCPU·12GB) 잡기 — 자동 재시도 스크립트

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
