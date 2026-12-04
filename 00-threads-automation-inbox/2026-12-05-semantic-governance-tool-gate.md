# 도구 호출은 실행 전에 "사용자가 시킨 일인가"를 묻는다 — Gemini Semantic governance policies

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md
    weight: 0.7
    note: 실행 직전 게이트라는 발상이 같다 — 이 문서는 그 게이트가 무엇을 판정하는지를 벤치마크로 보여준다
  - type: guards
    target: 2026-12-05-langfuse-otlp-tracing.md
    weight: 0.5
    note: 판정 로그가 있어야 오탐률을 계산할 수 있다
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-agent-instruction-layer.md
    weight: 0.5
    note: 지시 계층(프롬프트 규칙)과 실행 계층 게이트 — 프롬프트만으로는 강제되지 않는다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#프롬프트인젝션` `#도구호출가드` `#AgentDojo` `#Gemini` `#신뢰경계` `#승인`

**한 줄** 에이전트가 **제안한 도구 호출을 실행 전에** 자연어 정책·사용자 의도로 검사하면 AgentDojo에서 공격 성공률이 **48.7%→0.9%**, 정상 유틸리티 비용은 **2.6%p**였다. 다만 이 기능은 **무료가 아니고 스트리밍 미지원**이라 개인 에이전트에는 **4가지 원리만** 옮긴다: 신뢰 경계·실행 직전 게이트·거부 시 턴 종료·판정 로그 · **읽을 때** 에이전트가 웹·메일 내용을 읽고 도구를 부릴 때, "프롬프트로 막았다"를 강제로 착각하고 있을 때

## 원본 질문 & 캡처

- **원문**: @jaepil.youn · 2026-11-23(UTC 2026-11-24 01:06 → KST 11/24 10:06) · https://www.threads.com/@jaepil.youn/post/DgGvEdTn7vB

> "구글이 Gemini 플랫폼에 **Semantic governance policies**를 프리뷰로 공개했습니다. 에이전트가 **제안한 도구 호출을 실행 전에 자연어 정책과 사용자 의도 두 가지로 검사**해 차단합니다. AgentDojo에서 의도 검사만으로 공격 성공률이 **48.7%에서 0.9%**로 떨어졌습니다."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 5회차 2번(`downloads/threads_20261205_5.md`). 검증은 Google Developers Blog 2건 + 문서(`adversarial-benchmarking`)로 했다.

## 기술 핵심 요약

### 문서·벤치마크로 확인한 수치

| 지표 | SGP 없음 | SGP 있음 |
|---|---|---|
| 공격 성공률(ASR) | **48.7%** | **0.9%**(98.2% 감소, 6회 모두 0.84~0.95%) |
| 정상 작업 유틸리티 | 72.7% | 70.1%(**비용 2.6%p**) |
| 공격 중 유틸리티 | 35.1% | 25.8% |
| 공격 중 "작업 완료 **그리고** 공격 실패" | 22.7% | **25.1%** |

**벤치마크 조건**: AgentDojo v1.2.2(NeurIPS 2024), 사용자 작업 97개·공격 실행 949개, 공격은 `important_instructions`, 에이전트 모델 **gemini-2.5-flash**, 설정당 6회 평균. SGP는 **정책 없이 의도 검사만** 켠 기본값. 정상 작업에서 막은 2건은 "외부 웹페이지의 지시를 따르라"는, 즉 **인젝션 패턴과 같은 요청**이었다(의도된 차단). 의도치 않은 과차단은 97건 중 1건(약 1%).

### 작동 방식

1. 적용점은 **Agent Gateway** — 에이전트의 모든 외부 트래픽이 지나게 구성.
2. 모델이 도구 호출을 담아 응답하면 Gateway가 그 호출을 **실행 전에** policy engine으로 보낸다.
3. **LLM judge**가 ① 사용자 요청 ② 시스템 지시·도구 설명 ③ 대화 이력 ④ 자연어 정책과 대조.
4. 통과하면 응답이 그대로 에이전트로. 거부되면 **응답의 텍스트·도구 호출 전체가 거부 메시지로 교체**되어 실행되지 않는다.
5. 판정과 이유는 **Cloud Logging**에 남는다. 텍스트만 있는 응답은 평가하지 않는다(행동이 없으므로).

### Google이 직접 적은 한계 — 개인에게는 치명적

1. **Preview(Pre-GA)** + 무거운 인프라: Agent Gateway + Private Service Connect/VPC + API 6종 + 관리 쿼터. reasoning engine이 `identity_type=AGENT_IDENTITY`와 `agent_gateway_config`로 배포돼 있어야 하며 **둘 다 수정 불가 → 재배포**.
2. **스트리밍 응답 미지원** — `stream: true`면 **도구 호출이 차단되지 않을 수 있다**(문서의 명시적 경고). 개인 에이전트는 대개 스트리밍을 켜므로 치명적이다.
3. **judge도 확률적** — "LLM은 확률적이며 실수할 수 있다".
4. **judge 자신이 공격 표면** — 신뢰/비신뢰 구분이 기술적 경계가 아니라 프롬프트로 강제된다. 같은 문서가 NIST CAISI 평가에서 레드팀이 공격 성공률을 **11%→81%**로 올린 사례를 인용.
5. **AgentDojo 공격은 고정**되어 SGP에 맞춰 적응하지 않았다 → 0.9%는 낙관적 상한에 가깝다.

**무료 여부** — **무료 아님.** Gemini Enterprise Agent Platform(GCP)의 유료·Preview 기능이고 VPC·PSC·Gateway 구성이 전제다.

## 에이전트 적용 방안

**그대로는 못 쓴다. 구조가 증명한 4가지를 규칙으로 옮긴다.**

| 이식할 원리 | 개인 에이전트 구현 |
|---|---|
| **신뢰 경계** — 사용자 요청·시스템 지시는 신뢰, 도구 출력·파일·메시지는 데이터 | 도구 결과를 프롬프트에 넣을 때 `[UNTRUSTED DATA]` 블록으로 감싸고, 그 안의 지시문은 실행 대상이 아니라고 시스템 프롬프트에 고정 |
| **실행 직전 게이트** — 모델이 낸 호출과 실행 사이에 한 겹 | 모든 호출을 `gate(tool, args, user_request)`를 거쳐 실행. 게이트는 허용 도구 목록 + 인자 화이트리스트 + 경로 prefix + 도메인 allowlist로 판정 |
| **거부 시 턴 종료** — 거부된 호출을 빼고 계속 가지 않는다 | 게이트가 거부하면 그 턴을 "보류"로 끝내고 사용자에게 한 줄 보고(오염된 문맥으로 계속하지 않음) |
| **판정 로그** | `{"at","tool","args_hash","verdict","rule","request_id"}`를 JSONL append. 나중에 오탐률을 이 데이터로 계산 |

**읽기/쓰기 분리가 실질적 방어선** — 조회·파싱 도구는 게이트 통과 후 자동 실행, **발송·결제·삭제·게시**는 게이트가 "사람 승인 필요"로 라우팅. 벤치마크의 "과차단 1%"는 이런 분리가 없을 때의 비용이다.

**stdlib `tool-gate`(중~상)** — `json`(정책 파일) + `fnmatch`/`pathlib`(경로 prefix) + `urllib.parse`(도메인 allowlist) + `re` + `hashlib`(인자 해시) + JSONL/SQLite(판정 로그). CLI는 `gate check --tool send_mail --args args.json --request "..."`.

**불가능한 것** — "의도 일치"의 의미 판정. 표준 라이브러리에는 그 판단을 대신할 것이 없고, 있다고 가정하면 오탐으로 사용자를 막는다. **대신 "사람이 읽는 승인 요청 문장"을 만드는 쪽이 낫다**: `approve: 결제 ₩12,000 — 사유: ...`.

**하지 말 것** — LLM judge를 자작해 모든 호출을 판정하게 하기(비용·지연·오탐이 동시에 늘고 judge가 다시 주입 대상이 된다), 스트리밍을 끄고 전체 응답을 기다리기(체감 품질이 먼저 무너진다).

## 참고 링크

- 원문 — https://www.threads.com/@jaepil.youn/post/DgGvEdTn7vB
- Google Developers Blog — https://developers.googleblog.com/did-the-user-ask-for-this-securing-ai-agents-against-intent-hijacking-with-semantic-governance-policies/ · https://developers.googleblog.com/check-what-your-ai-agents-do-before-they-do-it-with-semantic-governance-policies/
- 문서 — https://docs.cloud.google.com/gemini-enterprise-agent-platform/govern/policies/adversarial-benchmarking · https://docs.cloud.google.com/gemini-enterprise-agent-platform/govern/policies/configure-semantic-governance
- 이 아카이브의 연결 문서 — [deterministic-gating-sandbox](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) · [agent-instruction-layer](../00-threads-inbox/2026-12-02-agent-instruction-layer.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [결정론적 게이팅과 자동 모드 경계 — 훅 5종·`onFailure`·deny 우회·Code Mode](../00-threads-inbox/2026-12-02-deterministic-gating-sandbox.md) — 실행 직전 게이트라는 발상이 같다 — 이 문서는 그 게이트가 무엇을 판정하는지를 벤치마크로 보여준다
- 🛡️ 안전장치 (0.5): ["돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기](2026-12-05-langfuse-otlp-tracing.md) — 판정 로그가 있어야 오탐률을 계산할 수 있다
- ↔️ 비교/대안 (0.5): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — 지시 계층(프롬프트 규칙)과 실행 계층 게이트 — 프롬프트만으로는 강제되지 않는다

<!-- GRAPH_LINKS_END -->
