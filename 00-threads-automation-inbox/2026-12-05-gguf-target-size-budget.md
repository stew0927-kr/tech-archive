# 양자화는 "파일 크기 예산"으로 — `--target-size`·`--target-bpw` (llama.cpp b12669)

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-05-llama-bench-param-sweep.md
    weight: 0.7
    note: 목표 크기를 정하려면 이 기계에서 KV 캐시·컴퓨트 버퍼가 얼마를 먹는지 먼저 재야 한다
  - type: alternative
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.4
    note: 모델을 바꾸는 대신 같은 모델을 VRAM 예산에 맞춰 굽는 선택지
  - type: guards
    target: ../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md
    weight: 0.4
    note: '파일 크기 ≠ 런타임 메모리' — 크레딧 계산에도 같은 함정이 있다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#양자화` `#llama.cpp` `#GGUF` `#VRAM` `#imatrix` `#로컬LLM`

**한 줄** llama.cpp b12669가 **"이 크기의 파일을 만들어라"(`--target-size`)** / **"평균 N비트로 맞춰라"(`--target-bpw`)** 를 추가했다 — 238개 비교에서 195승·26무·16패(93%), 그러나 **파일 크기는 런타임 메모리가 아니다**(KV 캐시·컴퓨트 버퍼·OS가 더 든다) · **읽을 때** "16.8GB(품질 손해) vs 24.1GB(안 들어감)" 사이에서 딱 맞는 GGUF 크기를 골라야 할 때, 양자화 품질 수치를 인용할 때

## 원본 질문 & 캡처

- **원문**: @ingoampt_apps · 2026-11-24 05:06 UTC(KST 11-24 14:06, Threads 표기 `11/23/26`) · https://www.threads.com/@ingoampt_apps/post/DgHKnaUFdqD
- **참여(관찰 시점)**: 미확인
- 게시글은 자사 기사(INGOAMPT)를 링크하며, 그 기사가 1차 자료(PR #15550, 릴리스 문서)를 인용한다. **홍보 글의 수치를 그대로 쓰지 않고 PR 원문과 대조**했다.

> "llama.cpp b12669 adds a way to target a GGUF file size or average bits per weight. Its contributor reports 195 wins, 26 ties and 16 losses across 238 listed comparisons. Our guide explains the new flags and why a **file-size budget is not a runtime-memory budget**."

- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 1회차 5번(`downloads/threads_20261205_1.md`).

## 기술 핵심 요약

### 1차 자료 대조(PR #15550, 병합 2026-11-23)

| 주장 | PR/README의 사실 | 판정 |
|---|---|---|
| 238개 비교, 195승·26무·16패 | "34 models across 238 tests … matched or exceeded the quality of standard quantization in **93%** of cases (lower KLD)" | ✅ |
| 새 플래그 | `--target-size 1.5g`, `--target-bpw 4.5678` | ✅ |
| 어떻게 최적화하나 | 텐서별 오차를 **몬테카를로 샘플링 + imatrix 가중**으로 추정 → **파레토 프런트** → **라그랑주 완화**로 전역 비트 배분 | ✅ |
| 느리다 | 표준 대비 **5~10배** 소요. `--state-file`로 중단·재개 | ✅ |
| 전제 조건 | **imatrix 필수**(`llama-imatrix` commit 0504396 이상). 없으면 실행 거부 | ✅ |
| 부작용 | `--target-exclude` 사용 중에는 **state 체크포인트를 쓰지 않는다** | ✅ |
| 품질 보증? | "최적화 목표는 **모델 성능의 대리 지표**"일 뿐 — 층 간 오차 상호작용 때문에 최적 조합 보장 없음 | ✅(PR 저자 본인) |
| 파일 크기 ≠ 메모리 | 컨텍스트·**KV 캐시**·컴퓨트 버퍼·멀티모달·백엔드가 추가로 필요 | ✅ |

**품질 예외**: PR 표에서 `mamba-2.8b-hf`는 **전 구간 LOSS**, `Falcon-H1-7B-Instruct`는 IQ1_M·Q2_K·Q3_K에서 LOSS. "93%"는 평균이고 **아키텍처에 따라 역효과**가 날 수 있다.

### 실행과 크기 계산

```bash
# 1) imatrix 생성(모델·대표 텍스트 필요)
./llama-imatrix -m model-f16.gguf -f calibration.txt -o imatrix.gguf

# 2) 목표 크기로 양자화(중단되면 같은 명령 재실행 → 이어서 진행)
./llama-quantize --target-size 11.5g --state-file qwen.bpw_state \
  --imatrix imatrix.gguf model-f16.gguf model-target11.5-Q4.gguf
```

런타임에 예약해야 하는 것(모두 **런타임** 소비):

| 항목 | 대략식 | 비고 |
|---|---|---|
| 가중치 | 목표 파일 크기 | `--target-size`가 직접 제어 |
| KV 캐시 | `2 × n_layer × n_ctx × n_kv_head × head_dim × bytes` | f16=2B, q8_0≈1B |
| 컴퓨트 버퍼 | 백엔드·배치 의존 | **측정 필요**(llama-bench `-fitt`) |
| 멀티모달(mmproj) | 별도 파일 크기 | 보통 bf16/q8 유지 |
| OS·드라이버 | 수백 MB~ | Windows에서 특히 |

```
target_size ≈ VRAM_total − (KV 캐시 + 컴퓨트 버퍼 실측 + OS 예약)
```

### 검증 절차(생략 금지)

1. 같은 프롬프트셋으로 **고정 프리셋(Q4_K_M)** vs **target-size판** 비교.
2. 잰다: 파일 크기, **최대 VRAM/RAM**, 첫 토큰 지연, 생성 속도, **작업 정답률**(KLD는 대리 지표).
3. 긴 프롬프트(목표 컨텍스트의 90%)로 **한 번은 반드시** 돌려 OOM 여부 확인.

### 한계·미확인

1. 컴퓨트 버퍼는 백엔드마다 달라 계산으로 확정 불가 → "예약값은 실측으로 보정".
2. 품질은 KLD(대리 지표) 기준이다. 실제 과제 정답률은 별도 측정.
3. 게시글의 238개 비교는 PR 작성자 보고이며, 독립 재현 결과는 확인하지 못했다.

## 에이전트 적용 방안

**`vram-budget` (stdlib, 계획·계산 도구로 한정)** — "이 GPU·이 컨텍스트에서 목표 파일 크기는 얼마인가" 계산기 + `llama-quantize` 명령 생성기.

- 입력: VRAM 총량, 목표 컨텍스트, 모델 GGUF(또는 `n_layer/n_kv_head/head_dim`), KV 타입
- 출력: KV 캐시 크기, 권장 `--target-size`, 예상 여유, 실행 명령, 경고("여유 1GiB 미만 → 컴퓨트 버퍼 위험")
- 모듈: `argparse`·`json`·`math`·`struct`(GGUF 헤더 파싱, 선택)·`subprocess`(선택). 반나절~1일.
- GGUF 헤더 파싱은 스펙 변동에 취약 → 실패 시 수동 입력 경로를 둔다.

**control-room** — 로컬 모델을 쓰는 작업(자막 교정·문서 요약)의 실행 전 점검에 이 계산을 넣는다. `여유 = VRAM − (가중치 + KV + 실측 버퍼)`가 1GiB 미만이면 그 작업을 `blocked`로 두고 더 작은 컨텍스트나 더 작은 목표 크기를 제안한다.

**shorts-pipeline** — 편집 보조 모델을 상시 띄울 때 "24GB 중 얼마를 모델에 주고 얼마를 남길까"를 이 표로 정한다. 영상 인코딩이 GPU를 같이 쓰면 컴퓨트 버퍼 실측값이 특히 중요하다.

**하지 말 것** — 파일 크기만 보고 "들어간다"고 판단하기. 그리고 `--target-exclude`와 `--state-file`을 동시에 기대하지 않기(문서에 체크포인트 미사용 명시).

## 참고 링크

- 원문 — https://www.threads.com/@ingoampt_apps/post/DgHKnaUFdqD
- PR #15550(병합 2026-11-23) — https://github.com/ggml-org/llama.cpp/pull/15550
- quantize README(b12669) — https://github.com/ggml-org/llama.cpp/blob/b12669/tools/quantize/README.md
- INGOAMPT 기사 — https://ingoampt.com/llama-cpp-b12669-custom-gguf-size-targets/
- 이 아카이브의 연결 문서 — [llama-bench-param-sweep](2026-12-05-llama-bench-param-sweep.md) · [gcp-300-credit-and-oracle-arm64](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.7): [로컬 추론은 그리드로 재고 고정한다 — llama-bench 파라미터 스윕](2026-12-05-llama-bench-param-sweep.md) — 목표 크기를 정하려면 이 기계에서 KV 캐시·컴퓨트 버퍼가 얼마를 먹는지 먼저 재야 한다
- 🛡️ 안전장치 (0.4): [GCP $300 환영 크레딧 90일 활용 가이드 — 서울 리전 비용 계산과 오라클 ARM64 A1 비교](../05-infra-and-device/2026-12-01-gcp-300-credit-and-oracle-arm64.md) — '파일 크기 ≠ 런타임 메모리' — 크레딧 계산에도 같은 함정이 있다
- ↔️ 비교/대안 (0.4): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 모델을 바꾸는 대신 같은 모델을 VRAM 예산에 맞춰 굽는 선택지

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [로컬 추론은 그리드로 재고 고정한다 — llama-bench 파라미터 스윕](2026-12-05-llama-bench-param-sweep.md) — 스윕은 '어떤 조합이 빠른가', target-size는 '얼마 크기로 구울까' — 측정과 배포가 짝이다

<!-- GRAPH_LINKS_END -->
