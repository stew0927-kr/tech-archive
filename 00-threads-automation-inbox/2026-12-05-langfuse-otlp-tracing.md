# "돌았나"가 아니라 "무엇을 했나" — Langfuse v4를 OTLP로 받아 에이전트 트레이스 남기기

<!-- relations
relations:
  - type: synergy
    target: 2026-12-04-beszel-server-monitoring.md
    weight: 0.7
    note: Beszel은 호스트 자원, 이 문서는 에이전트 실행 내부(프롬프트·도구·비용) — 관측 대상이 다르다
  - type: depends_on
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.6
    note: 저널이 '어디까지 했나'를, 트레이스가 '무엇을 했나'를 남긴다
  - type: synergy
    target: 2026-12-05-litellm-budget-gate.md
    weight: 0.5
    note: 비용은 장부에서 막고, 트레이스에서 설명한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#관측성` `#Langfuse` `#OTLP` `#트레이스` `#프롬프트로깅` `#ClickHouse`

**한 줄** "돌았나"만 보면 조용한 실패가 남는다 — 남겨야 하는 것은 **프롬프트·도구 호출·비용·지연의 트레이스**다. Langfuse v4는 **OTLP/JSON(HTTP, gRPC 미지원)** 으로 받으므로 전송은 표준 라이브러리로 되지만, 서버는 **Postgres+ClickHouse+Redis+S3**가 한 세트라 소형 VM에는 무겁다 · **읽을 때** 에이전트가 왜 그렇게 했는지 사후에 설명해야 할 때, 트레이스 도구 도입 여부를 판단할 때

## 원본 질문 & 캡처

- **원문**: @sergebevzenko · 2026-01-17 · https://www.threads.com/@sergebevzenko/post/DTn5ptMjNyg

> "Langfuse fills that gap. Tracks every prompt and response. Shows agent call chains when your AI calls other AIs. Monitors quality, cost per token, latency. Basically — it lets you see how your AI actually thinks. **Not just whether it's running.**"

- **후속 글**(같은 작성자, 2026-01-17): "Langfuse stays open-source under MIT license. Competitors like Langsmith, Arize, Weights & Biases now face a **$15B company with deep database integration.**" — "$15B 회사"는 **게시글 주장으로 미확인**. 다만 LICENSE 저작권자가 `ClickHouse, Inc.`로 바뀐 것은 파일로 확인.
- **최신 버전 언급**: @selfhost.directory · 2026-11-17 · https://www.threads.com/@selfhost.directory/post/Df2Wq8IDS7V — "Langfuse **v4.82.0** — Added developer API keys and normalized provider costs"
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 5회차(관측성·인젝션 방어·서킷·예산·무인 복구 5건) 중 1번. 원자료 `downloads/threads_20261205_5.md`.

## 기술 핵심 요약

### 라이선스·규모(저장소 파일 확인)

| 항목 | 확인 내용 |
|---|---|
| 라이선스 | `ee/`, `web/src/ee/`, `worker/src/ee/`, `packages/shared/src/server/ee/` 아래는 별도, **그 밖은 MIT Expat**. 저작권자 `2023-2026 ClickHouse, Inc.` |
| 저장소 | `langfuse/langfuse` **38,215★**(2026-12-05 조회) |
| 부가 기능 | "Some add-on features require a license key" — 코어 무료, 일부 유료 |

### 구성 — 필수 저장소가 4개

| 부품 | 역할 |
|---|---|
| `langfuse/langfuse`(web) | UI·API |
| `langfuse/worker` | 이벤트 비동기 처리 |
| PostgreSQL | 트랜잭션 데이터 |
| Redis / Valkey | 캐시·작업 큐 |
| **ClickHouse** | 트레이스·관측 데이터 |
| S3 / Blob | 원본 이벤트·멀티모달 첨부 |

Docker Compose는 "단일 VM, **HA·스케일링·백업 없음**"으로 문서에 명시된 **테스트·로컬용**이고, 운영은 Kubernetes(Helm) 권장.

### 수집 경로 — stdlib 관점의 핵심

- OTLP 엔드포인트 `/api/public/otel`(로컬 배포는 v3.22.0+).
- **HTTP/JSON과 HTTP/protobuf 지원, gRPC 미지원**. 트레이스 전용 `/api/public/otel/v1/traces`.
- 인증은 **Basic Auth**: `base64("pk-lf-...:sk-lf-...")`.
- v4 데이터 모델에서 **실시간 반영**을 원하면 `x-langfuse-ingestion-version: 4` 헤더 필요 — 없으면 직접 주입한 OTel 데이터가 **최대 10분 지연**.
- 구 `/api/public/ingestion`은 폐기.

### 문서가 인정한 한계

1. **서버가 무겁다** — 오라클 A1이나 소형 VM에 올리면 관측 도구가 관측 대상 자원을 잡아먹는다.
2. **GenAI 시맨틱 컨벤션이 진화 중** — OTel 트레이스를 자사 모델로 매핑할 때 속성이 어긋날 수 있다.
3. **trace 수준 속성(`userId`·`sessionId`·`tags`·`version`)은 모든 span에 전파**해야 필터·집계가 된다. 루트 span에만 넣으면 화면에서 못 찾는다.
4. **프롬프트·응답 원문을 저장**한다 → 개인정보·비밀키가 트레이스에 섞이지 않게 **data masking을 먼저** 정해야 한다.

## 에이전트 적용 방안

**(A) 서버 없이 지금 할 수 있는 것 — 로컬 JSONL 트레이스.** 스팬 이름을 세 종류로 고정한다.

| span | 남길 것 |
|---|---|
| `agent.turn`(루트) | 사용자 요청 원문, 최종 답 |
| `llm.call` | 모델명, 입력/출력 토큰, 비용, 지연 |
| `tool.exec` | 도구명, 인자 요약(해시), 성공/실패, 소요 시간 |

이 형식이면 나중에 Langfuse로 그대로 밀어 넣을 수 있다.

**(B) OTLP/JSON 전송(표준 라이브러리)** — `urllib.request` + `json` + `base64` + `time.time_ns()`로 끝난다. span 최소 필드: `traceId`(32자 hex), `spanId`(16자 hex), `name`, `kind`, `startTimeUnixNano`, `endTimeUnixNano`, `attributes`, `status.code`.

```python
import base64, json, os, urllib.request

def ship(spans, service="control-room"):
    body = {"resourceSpans": [{
        "resource": {"attributes": [{"key": "service.name", "value": {"stringValue": service}}]},
        "scopeSpans": [{"scope": {"name": "agent"}, "spans": spans}]}]}
    auth = base64.b64encode(os.environ["LF_KEYS"].encode()).decode()
    req = urllib.request.Request(
        os.environ["OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"],
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": f"Basic {auth}",
                 "x-langfuse-ingestion-version": "4"},
        method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status
```

**주의: 위 코드는 형식 예시이며 실제 인스턴스에 보내 검증하지 않았다.** 2026-12-05 기준 이 환경에는 Langfuse 인스턴스·키가 없다. 첫 전송 후 UI Traces에 뜨는지, 안 뜨면 `/api/public/otel` 응답 코드를 먼저 확인한다.

**(C) 운영 순서** — ① 스팬 3종만 남기는 로컬 JSONL ② **실패한 턴만** 골라 보는 CLI(파이썬 `json`) ③ 트레이스가 하루 100건을 넘어가면 Langfuse 도입 판단 ④ 도입 시 **data masking을 먼저 켜고** API 키·전화번호 패턴을 마스킹.

**control-room** — `inbox_task` 실행 로그에 이미 명령·출력이 남는다. 여기에 `llm.call`·`tool.exec` 두 종류만 표준 필드로 추가하면 트레이스의 뼈대가 된다. **서버 없이 시작하고, 필요해지면 OTLP 전송만 붙인다.**

**morning-radar** — 브리핑 1회가 곧 하나의 `agent.turn`이다. 실패한 날의 트레이스만 남겨도 "왜 0건이었나"를 표로 답할 수 있다.

**하지 말 것** — 오라클 A1에 Langfuse 4저장소를 올려 관측 대상과 자원을 다투기, 마스킹 없이 프롬프트 원문을 외부 저장소로 보내기, 루트 span에만 속성 넣고 "필터가 안 된다"고 하기.

## 참고 링크

- 원문 — https://www.threads.com/@sergebevzenko/post/DTn5ptMjNyg · https://www.threads.com/@sergebevzenko/post/DTn5uJtDJC1 · https://www.threads.com/@selfhost.directory/post/Df2Wq8IDS7V
- 셀프호스팅 — https://langfuse.com/self-hosting
- OTel 연동 — https://langfuse.com/integrations/native/opentelemetry
- 저장소·라이선스 — https://github.com/langfuse/langfuse · https://github.com/langfuse/langfuse/blob/main/LICENSE
- 이 아카이브의 연결 문서 — [beszel-server-monitoring](2026-12-04-beszel-server-monitoring.md) · [unattended-run-recovery](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [서버·도커·디스크 감시를 2개 컨테이너로 — Beszel](2026-12-04-beszel-server-monitoring.md) — Beszel은 호스트 자원, 이 문서는 에이전트 실행 내부(프롬프트·도구·비용) — 관측 대상이 다르다
- 🔗 필수 선행 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 저널이 '어디까지 했나'를, 트레이스가 '무엇을 했나'를 남긴다
- 🤝 함께 쓰기 (0.5): [LiteLLM 예산·레이트리밋 — 호출 **전에** 막는다, 그리고 60줄 장부로 축소하기](2026-12-05-litellm-budget-gate.md) — 비용은 장부에서 막고, 트레이스에서 설명한다

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.5): [도구 호출은 실행 전에 "사용자가 시킨 일인가"를 묻는다 — Gemini Semantic governance policies](2026-12-05-semantic-governance-tool-gate.md) — 판정 로그가 있어야 오탐률을 계산할 수 있다

<!-- GRAPH_LINKS_END -->
