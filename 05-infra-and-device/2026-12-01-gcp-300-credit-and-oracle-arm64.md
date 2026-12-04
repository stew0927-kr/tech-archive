# GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-oracle-a1-retry-script.md
    weight: 0.8
    note: A1이 잡힐 때까지 24시간 서버를 대신 세우는 임시 인프라 — 잡히면 이 경로로 이사
  - type: synergy
    target: 2026-11-29-oracle-free-tier-risks.md
    weight: 0.7
    note: 90일 만료 대비는 '서버는 사라질 수 있다' 전제(외부 백업·bootstrap)를 그대로 공유
  - type: alternative
    target: 2026-11-29-hostinger-vps.md
    weight: 0.3
    note: 90일 뒤 임시 서버를 무엇으로 이어갈지 — 유료 VPS vs GCP 유료 전환
  - type: alternative
    target: ../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md
    weight: 0.3
    note: AI Studio Gemini API는 $300 대상이 아니다 — 모델 비용은 기존 무료 티어·구독(agy) 경로 유지
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: Phase 0(오라클 A1 미확보)의 임시 서버로 Compute Engine을 쓰는 선택지
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: FFmpeg·Playwright 렌더를 Cloud Run 단발 워커나 GCS 임시 저장소로 빼는 구성
-->

**날짜** 2026-12-01 · **태그** `#GCP` `#GoogleCloud` `#FreeTrial` `#ComputeEngine` `#CloudRun` `#CloudSQL` `#OracleCloud` `#A1Flex` `#ARM64` `#비용`

**한 줄** $300 환영 크레딧(2026-11-30 가입 → 2027-02-28 만료)은 AI Studio Gemini·Gemini platform(옛 Vertex AI)·파트너 모델·GPU에 못 쓰고 인프라에만 쓰인다 — 서울 `e2-standard-2` 상시 24시간이면 90일 ~$193로 크레딧의 2/3, `e2-medium`이면 ~$99라 오라클 A1(2 OCPU·12GB, ARM64)이 잡힐 때까지의 임시 서버가 최적 · **읽을 때** GCP 크레딧으로 무엇을 돌릴지, 어느 사양이 90일을 버티는지 계산할 때, 오라클 A1과 성능·아키텍처를 비교할 때

## 원본 질문 & 캡처

2026-12-01 저녁 대화에서 텍스트로만 물었다(캡처 없음).

- "gcp임시 크레딧 활용 좋다. 내가 서버 자원 쓰는만큼 드는거야? 아니면 켜둔 시간만큼 드는거야?"
- "가입 크레딧을 또 어디에 활용가능해?"
- "각 작업에 크레딧 소모량이 얼마나 되는지 알려줘. 소모가 적고 편한거는 크레딧을 써서 해도 되지만 소모가 가성비가 떨어지는건 대체방식으로 해도 좋아서. 서버여는건 할 생각이고. 2번은 쇼츠파이프라인에서 어떻게 쓴다는거야. 3번은 가성비가 좋으면(3달동안 미미한 크레딧 사용) 하고 나쁘면 수퍼퍼베이스도 가능할까"
- "내가 잡는 오라클이 arm64 48 39인지 어케알아" (오라클 A1이 ARM64인지, 48GB·4 OCPU로 올릴 수 있는지)

## 기술 핵심 요약

### 1) 크레딧의 범위 — 못 쓰는 것부터

- **기간·금액**: 2026-11-30 Free Trial 가입, `$300` 환영 크레딧, 90일 → **2027-02-28 만료**. 90일이 지나거나 `$300`을 다 쓰면 Free Trial 결제 계정이 **자동 폐쇄 → 프로젝트·리소스 중지 → 30일 유예 → 삭제**된다.
- **적용 불가(2026-11-16 이후 가입자·유료 전환자 기준, 공식 문서 문구 그대로)**:
  1. **AI Studio의 Gemini API** 요금 — 대신 Gemini API 무료 티어나 Prepay 결제 플랜을 쓰라고 안내한다.
  2. **Gemini platform(옛 Vertex AI) 서비스** — 2026-11-16 이후에 무료 체험을 시작하거나 유료로 전환한 계정은 대상 아님.
  3. **관리형 API로 제공되는 생성형 AI 파트너 모델(model as a service)**.
- **Free Trial(비과금 계정) 상태에서 아예 못 하는 것**: VM에 **GPU·TPU 추가**, Cloud Marketplace 사용, 할당량 증가 요청, Windows Server 이미지 VM 생성, VMware Engine. 약관상 **Compute Engine 동시 8코어** 제한도 있다.
  - GPU는 **유료 계정으로 전환해야** VM에 붙일 수 있고, 전환 후에도 남은 크레딧은 최초 90일 안에서만 유효하다. 공식 문서의 크레딧 제외 목록에 GPU가 없어 **전환 뒤 GPU 사용에도 크레딧이 적용된다고 안내되지만**(지원 답변·해석 기준), 금액이 큰 항목이라 콘솔 청구서에서 직접 확인하고 쓰는 게 안전하다.
- 정리하면 이 크레딧은 **LLM 크레딧이 아니라 인프라·데이터·음성 API 크레딧**이다. Gemini 호출은 기존 무료 티어(`gemini-4-hydrogen` 등)나 Google AI Pro 구독 세션(`agy`)으로 계속 돌린다.

### 2) Compute Engine 과금 구조 — "켜 둔 시간"만큼

- **vCPU·RAM**: `RUNNING` 상태의 **시간(초 단위, 최소 1분)** 과금. CPU를 1% 쓰든 100% 쓰든 같다.
- **Stop(`TERMINATED`)**: vCPU·RAM 요금 **0원**. 설정·디스크·IP는 남는다.
- **Suspend**: RAM 내용을 **표준 디스크에 저장**하므로 그 용량이 디스크 요금으로 붙는다(서울 $0.052/GB·월 → 8GB면 월 ~$0.42). 60일을 넘기면 자동으로 `TERMINATED`로 떨어진다.
- **중지해도 계속 나가는 것**:
  - **디스크**: 프로비저닝한 용량 전액. 서울 표준(HDD) **$0.052/GB·월**, SSD **$0.221/GB·월** → 30GB 표준 ≈ **$1.56/월**.
  - **고정 외부 IP**: VM에 붙어 있으면 중지 중에도 "사용 중"으로 **$0.005/시간(≈$3.65/월)**. VM을 지우고 IP만 예약해 두면 "미사용"으로 더 비싼 **$0.01/시간(≈$7.3/월)**. 임시(ephemeral) IP는 중지 시 반납되어 과금이 없다.
  - **아웃바운드 인터넷 트래픽**: GB당 별도(아시아 약 $0.12/GB). 인바운드는 무료.
- **아끼는 법**: 개발할 때만 켜고 끄면 된다. 하루 8시간만 켜면 `e2-standard-2`가 월 ~$21 수준. **Cloud Scheduler + start/stop**(또는 resource policy)로 자동화.

### 3) 서울 리전(`asia-northeast3`) 3개월 소모량 비교

2026-12-01 Billing Catalog 기준 서울 단가. 730시간/월 가정.

| 항목 | 단가 | 3개월 예상 | 판단 |
|---|---|---|---|
| **Compute Engine `e2-standard-2`** (2 vCPU·8GB, 30GB 표준 디스크) | $0.086/시간 + 디스크 $1.56/월 | **~$193** (월 ~$64) | 오라클 A1 대체 임시 24시간 서버로 **추천** (크레딧의 약 64%) |
| **Compute Engine `e2-medium`** (2 vCPU·4GB, 30GB) | $0.043/시간 | **~$99** (월 ~$33) | 가벼운 Hermes·봇이면 충분, Playwright 여러 개는 빠듯 |
| **Cloud Run + Cloud Scheduler** | 무료 티어: 월 **200만 요청·18만 vCPU초·36만 GiB초** | **~$0** (초과 시 ~$3) | 요청·스케줄 때만 뜨는 웹훅·단발 워커에 **최적** |
| **Cloud Storage(Standard)** | **$0.023/GB·월** (Class A $0.005/1천, Class B $0.0004/1천) | 50GB ≈ **월 $1.15 → ~$3.5** | mp4·이미지·TTS 캐시 임시 저장에 **추천** |
| **Cloud SQL(PostgreSQL, Enterprise)** | `db-f1-micro`(0.6GB) 월 ~$12 / `db-g1-small`(1.7GB) 월 ~$35 | **~$36 / ~$105** | 90일 뒤에도 계속 돈이 나가 **비추천** → Supabase로 |
| **Speech-to-Text · TTS · BigQuery** | 무료 티어 큼(월 수십만~수백만 단위) | **~$0** | 자막 타임코드·음성 합성·데이터 분석에 적용 가능 |

- **한 시나리오**: `e2-standard-2` 90일 + GCS 50GB + Cloud Run 소액 ≈ **~$200**. `$300` 안에서 끝나고 나머지는 남는다.
- **Cloud SQL 대신 Supabase 무료 티어**(DB 500MB·파일 1GB·2 프로젝트, 기간 제한 없음)를 쓰면 **90일 뒤 이사 비용이 0**이다. 이미 campo에서 쓰고 있어 운영 방식도 하나로 합쳐진다.
- 주의: Cloud SQL의 shared-core 사양(`db-f1-micro`/`db-g1-small`)은 에디션·리전에 따라 선택지가 다를 수 있으니 콘솔 견적에서 확인한다.

### 4) 오라클 A1(ARM64)과 비교 — 사양을 낮추지 말아야 하는 이유

- **A1 = `VM.Standard.A1.Flex` = Ampere ARM64(`aarch64`)**. 무료 한도는 월 1,500 OCPU시간·9,000GB시간이라 **상시 2 OCPU·12GB**가 무료다. `E2/E3/E4` 계열은 **`x86_64`**(AMD/Intel).
- **판별법 2가지**:
  1. Shape 이름 — `A1`이면 ARM64, `E2/E3/E4`면 x86_64.
  2. 접속 후 터미널에서 `uname -m` → `aarch64`면 ARM64, `x86_64`면 일반 64비트.
  - `lscpu | grep Architecture`, `docker version --format '{{.Server.Arch}}'`도 같은 답을 준다.
- **12GB를 유지해야 하는 이유**: 브라우저 자동화(Chromium/Playwright)가 탭·컨텍스트당 **2~4GB+**, FFmpeg 렌더가 피크에서 GB 단위를 쓴다. **1 OCPU·6GB로 낮추면 OOM·스와프**로 오히려 작업이 막힌다.
- **ARM64 호환성**: Python·Node.js·Docker·Playwright(Chromium arm64)·Hermes·`control-room`·n8n Nod self-host 모두 ARM64를 지원한다. 걸리는 것은 **x86 전용 바이너리**(일부 유료 CLI, 구형 OCR·미디어 도구, 미리 빌드된 wheel)뿐 → Dockerfile을 **multi-arch**(`--platform linux/arm64`)로 짜 두면 GCP `e2`(x86)와 오라클 A1(ARM)을 같은 Compose로 옮길 수 있다.
- **비교 결론**: 오라클 A1은 **12GB + 영구 무료**, GCP `e2-standard-2`는 **8GB + 90일 한정**이지만 **재고 문제 없이 즉시 생성**. 그래서 "A1 재시도 스크립트는 계속 돌리고, 개발·테스트는 GCP에서" 병행이 합리적이다.

### 5) 90일 만료 대비 체크리스트

- [ ] GCP **예산 알림**(Budget) $50/$150/$250 + 50% 임계값 알림 설정.
- [ ] 만료일 **2027-02-28**을 캘린더에 등록(30일 전·7일 전 알림).
- [ ] 코드·설정은 **GitHub + Docker Compose**(볼륨은 named volume, 백업 스크립트 동봉) — 서버가 사라져도 새 인스턴스에서 10분 내 복구.
- [ ] 데이터는 GCS에만 두지 말고 **매일 Supabase·Drive로 덤프**(90일 뒤 프로젝트와 함께 삭제됨).
- [ ] 3개월 뒤 선택지: ① 오라클 A1(무료·12GB) ② Hostinger VPS(유료·즉시) ③ GCP 유료 전환. 유료로 전환해도 **남은 크레딧은 최초 90일 안에서만** 유효하고, 2026-11-16 이후 가입자는 **Gemini platform에는 여전히 못 쓴다**.

## 에이전트 적용 방안

- **Phase 0 임시 서버**(오라클 A1 미확보 상태): 서울 `asia-northeast3`에 Ubuntu 24.04 + `e2-medium`(가벼운 봇) 또는 `e2-standard-2`(Playwright 포함) → `docker compose`로 **Hermes + control-room + 브라우저 워커**를 올린다. A1이 잡히면 같은 Compose로 이사하고 GCP 인스턴스는 삭제.
- **비용 가드**: `control-room`에 GCP Budget API 요약 위젯(이번 달 사용액·남은 크레딧·만료 D-day)을 붙이고, 야간에는 stop하는 스케줄을 기본값으로 둔다.
- **shorts-pipeline**: FFmpeg + Playwright 렌더는 VM 안에서, 오라클 이주 후에는 **Cloud Run Job 단발 렌더 워커**(호출 때만 뜨고 `.mp4`를 GCS에 올린 뒤 종료)로 분리. GCS는 signed URL로 `control-room`에서 바로 재생, 90일 뒤엔 Supabase Storage/Drive로 이전.
- **DB**: Cloud SQL은 쓰지 않고 **Supabase 무료 티어**로 고정. campo와 같은 프로젝트 패턴을 재사용한다.
- **모델**: Gemini는 크레딧 대상이 아니므로 `gemini-4-hydrogen` 무료 티어·`agy` Neon 구독 경로를 그대로 유지하고, GCP 크레딧은 **STT/TTS·번역·데이터 처리**에만 쓴다.
- **아키텍처 규칙**: 처음부터 **amd64/arm64 멀티아치 이미지**로 빌드해 두면 GCP(x86) → 오라클(A1, aarch64) 이사에서 재빌드·디버깅이 사라진다.

## 참고 링크

- https://docs.cloud.google.com/free/docs/free-cloud-features — $300·90일, 적용 불가 항목(2026-11-16 기준), Free Trial 제한
- https://cloud.google.com/terms/free-trial — 약관(동시 8코어, 종료 조건)
- https://cloud.google.com/compute/pricing · https://cloud.google.com/compute/disks-image-pricing — 머신·디스크 단가
- https://cloud.google.com/vpc/network-pricing — 고정/임시 외부 IP, egress
- https://cloud.google.com/run/pricing — Cloud Run 무료 티어·초과 단가
- https://cloud.google.com/storage/pricing — Cloud Storage 클래스별 단가
- https://cloud.google.com/sql/pricing — Cloud SQL 에디션·사양별 단가
- https://docs.cloud.google.com/compute/docs/instances/stop-start-instance · https://docs.cloud.google.com/compute/docs/instances/suspend-resume-instance — Stop/Suspend 동작
- 오라클 A1 확보: [`오라클 오사카 A1 잡기 — 자동 재시도 스크립트`](2026-11-29-oracle-a1-retry-script.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [오라클 오사카 A1(2 OCPU·12GB) 잡기 — 자동 재시도 스크립트](2026-11-29-oracle-a1-retry-script.md) — A1이 잡힐 때까지 24시간 서버를 대신 세우는 임시 인프라 — 잡히면 이 경로로 이사
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 0(오라클 A1 미확보)의 임시 서버로 Compute Engine을 쓰는 선택지
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — FFmpeg·Playwright 렌더를 Cloud Run 단발 워커나 GCS 임시 저장소로 빼는 구성
- 🤝 함께 쓰기 (0.7): [오라클 무료 티어의 함정 — 무통보 정지와 요금 폭탄은 사실일까](2026-11-29-oracle-free-tier-risks.md) — 90일 만료 대비는 '서버는 사라질 수 있다' 전제(외부 백업·bootstrap)를 그대로 공유
- ↔️ 비교/대안 (0.3): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) — AI Studio Gemini API는 $300 대상이 아니다 — 모델 비용은 기존 무료 티어·구독(agy) 경로 유지
- ↔️ 비교/대안 (0.3): [Hostinger — 오라클 대신 유료 VPS를 살 필요가 있나](2026-11-29-hostinger-vps.md) — 90일 뒤 임시 서버를 무엇으로 이어갈지 — 유료 VPS vs GCP 유료 전환

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [실행 계층 — 두뇌(harness)와 손(sandbox)을 나누고, 자율성은 단계별로 준다](../00-threads-inbox/2026-12-02-agent-runtime-harness-sandbox.md) — 격리 실행 환경을 얹을 ARM64 서버 후보(오라클 A1·GCP)
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [서버·도커·디스크 감시를 2개 컨테이너로 — Beszel](../00-threads-automation-inbox/2026-12-04-beszel-server-monitoring.md) — 오라클 A1(arm64)에 올릴 때 필요한 이미지 아키텍처 확인이 선행
- 🤝 이 문서와 함께 쓰기 (0.5): [Google Workspace MCP·CLI GA와 AI Tools Addendum — 2027-02-01부터 에이전트는 MCP로](../00-threads-inbox/2026-12-02-google-workspace-mcp-addendum.md) — 같은 구글 계정 계열의 쿼터·과금 변화를 함께 볼 때
- 🛡️ 이 문서를 안전장치로 참조함 (0.4): [양자화는 "파일 크기 예산"으로 — `--target-size`·`--target-bpw` (llama.cpp b12669)](../00-threads-automation-inbox/2026-12-05-gguf-target-size-budget.md) — '파일 크기 ≠ 런타임 메모리' — 크레딧 계산에도 같은 함정이 있다

<!-- GRAPH_LINKS_END -->
