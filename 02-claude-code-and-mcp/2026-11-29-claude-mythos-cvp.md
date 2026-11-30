# Claude Mythos / CVP — 신청, 심사 단계, 그리고 통과 가능성

**날짜** 2026-11-26 ~ 2026-11-29 · **태그** `#Claude` `#Mythos` `#CVP` `#버그바운티`

**한 줄** CVP는 portal.anthropic.com/programs에서 상태를 조회 — 추수감사절 연휴로 표준 2일보다 지연된 것이지 거절은 아니다 · **읽을 때** CVP 신청 단계와 지연 이유를 확인할 때

## 원본 질문 & 캡처

- 11-26: `portal.anthropic.com` Defense Access 신청 화면과 Threads 캡처를 보내며 "영문 2문장 이상 적어줘"라고 요청.
- 11-29: "나 클로드 미토스 신청한 거 현황 보고 싶은데 리젝된 건지 아직 심사 중인지 알 수 있을까", "인증은 뭐야? 지금 어느 정도 된 거야? 가능성 있을까?", "내가 지금 증빙할 만한 게 있을까?"

![신청 화면](../assets/2026-11-26/1000052114-61db17bed3da472fb52d52fd52c7d4c6.jpg)
![Threads 안내](../assets/2026-11-26/1000052113-ced0407c030a4544ac05934f1d7d1a1a.jpg)
![심사 화면](../assets/2026-11-29/1000052286-834cdfe6500c459dabebd660c289bc52.jpg)

## 기술 핵심 요약

- **정체**: Anthropic **Cyber Verification Program(CVP)** — 보안 연구·방어 목적 사용자를 위한 인증 프로그램. 상태 조회는 `https://portal.anthropic.com/programs` → `Cyber Verification Program`.
- **단계(11-29 기준)**:
  1. 신원 확인(KYC) — **2026-11-26 통과**
  2. 담당자·시스템 심사
  3. `Defense Access 결정` — **검토 중**
  - 미국 추수감사절 연휴(11-26)와 주말이 겹쳐 표준 2일보다 지연된 것일 뿐, 거절은 아님.
- **신청서 문구 요령**: "개인 소유 웹·모바일 앱과 셀프 호스팅 서버의 **방어적 보안 점검·취약점 분석**만 수행하며, 고용주·타사·클라이언트를 대신한 작업이 아니다"를 명시.
- **통과 가능성(솔직한 평가)**: 개인 `Defense Access`는 **공개 보안 이력**이 핵심. 당시 계정에는 공개 저장소 `campo`·`campo-legal` 외 보안 리포트·버그바운티 실적이 없었다 → 보수적으로 볼 필요. 거절 시 **7일 뒤 재신청** 가능.
- **증빙으로 쓸 수 있는 것**: 버그바운티 실적(KISA·HackerOne·Bugcrowd), CTF 라이트업, 보안 블로그/공개 리포트.
- **성능**: 거절되어도 일반 코딩·개발 성능은 `Claude Fable 5.2`와 동일 — Mythos는 보안 특화 접근권일 뿐.

## 에이전트 적용 방안

- **보안 이력 쌓기**: `control-room`·`campo`에서 발견한 취약점을 **비식별 공개 라이트업**(재현 절차·수정 전후)으로 GitHub에 올리면 다음 재신청 때 그대로 증빙이 된다.
- **자동 점검**: `security-audit` 스킬을 배포 직전 파이프라인에 넣어 "지속적으로 점검하는 개발자" 이력을 만든다.
- **Hermes**: 포털 상태 변화는 메일 알림이 오므로, 하트비트에서 `anthropic` 메일을 감시 항목으로 두면 놓치지 않는다.

## 참고 링크

- https://portal.anthropic.com/programs
- https://www.hackerone.com · https://bugcrowd.com (실적 증빙)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.3): [Claude Duet 대기신청 — 입력 항목과 조건](2026-11-29-claude-duet.md) — 둘 다 Anthropic의 신청·대기 프로그램 — 조건과 심사가 다르다

<!-- GRAPH_LINKS_END -->
