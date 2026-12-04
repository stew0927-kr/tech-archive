# 로컬 추론은 그리드로 재고 고정한다 — llama-bench 파라미터 스윕

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-gguf-target-size-budget.md
    weight: 0.8
    note: 스윕은 '어떤 조합이 빠른가', target-size는 '얼마 크기로 구울까' — 측정과 배포가 짝이다
  - type: alternative
    target: 2026-12-04-remote-mcp-gpu-queue.md
    weight: 0.4
    note: 여러 기계에 작업을 큐잉하는 것과 한 기계의 플래그 조합을 찾는 것은 다른 문제다
  - type: synergy
    target: 2026-12-04-small-model-harness-first.md
    weight: 0.5
    note: 모델 선택·하네스 최적화의 로컬판 — 측정 없이 체감으로 고르지 않는다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#로컬LLM` `#llama.cpp` `#llama-bench` `#튜닝` `#측정` `#Windows`

**한 줄** "최대 속도"는 감으로 고르는 게 아니라 **파라미터 스윕 그리드를 만들어 재고** flash attention·양자화 KV 캐시·컨텍스트 깊이·MoE 오프로드를 조합해 **한 조합으로 고정**한다 — llama-bench가 조합(카르테시안 곱)과 JSON 출력을 이미 제공하므로 우리가 만들 것은 얇은 오케스트레이터다 · **읽을 때** 로컬 모델을 Windows PC에서 돌리는데 "왜 이 플래그인가"를 설명해야 할 때, 모델·드라이버를 바꿔 속도가 달라졌을 때

## 원본 질문 & 캡처

- **원문**: @c1t1zen · 2026-09-16 16:16 UTC(KST 09-17 01:16, Threads 표기 `09/16/26`) · https://www.threads.com/@c1t1zen/post/DdWsdFflBzi
- **참여(관찰 시점)**: 미확인
- **본문 요지**

> "To maximize the speeds have AI build an automated parameter sweep grid parameters test. Use llama.cpp with the llama-server and test the right flags. Things like flash attention, quantized KV cache and context length options help. I'm running Qwen 3.8 Flash Next on M5 Max 128GB at around 40 tok/sec over API. Use it with Hermes and Cline harnesses and my own custom designed ones."

- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 1회차 4번(`downloads/threads_20261205_1.md`).

## 기술 핵심 요약

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 스윕을 자동화할 수 있다 | `llama-bench`가 옵션마다 여러 값을 주면 **모든 조합(카르테시안 곱)** 을 실행. 범위 문법 `first-last`, `first-last+step`, `first-last*mult` | [llama-bench README](https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md) |
| flash attention이 변수다 | `-fa, --flash-attn <on\|off\|auto>`(기본 auto) | 위 README · [server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) |
| 양자화 KV 캐시가 변수다 | `-ctk/-ctv`: `f32,f16,bf16,f8_e4m3,q8_0,q4_0,q4_1,iq4_nl,q5_0,q5_1`(기본 f16) | 위 두 README |
| 컨텍스트 길이가 변수다 | `-c/--ctx-size` + **깊이별 측정** `-d/--n-depth`(KV 캐시를 채운 상태에서 잰다) | llama-bench README |
| 결과를 기계가 읽을 수 있다 | `-o csv\|json\|jsonl\|md\|sql`. JSON에 `type_k/type_v/n_gpu_layers/n_cpu_moe/flash_attn/n_depth/avg_ts/stddev_ts` | llama-bench README |
| VRAM이 모자랄 때 | `-ncmoe N` = 앞 N개 레이어의 MoE 가중치를 CPU에. `-cmoe`는 전부 CPU, `--moe-cache-mib`는 CPU expert용 GPU 캐시 | server README |
| 메모리에 맞춰 자동 측정 | `-fitt/--fit-target <MiB>` + `-fitc/--fit-ctx` | llama-bench README |
| "M5 Max에서 40 tok/s" | ❌ **재현·확인 불가**(모델 표기 `Qwen 3.8 Flash Next`도 외부에서 확인 못함). 개인 측정값 | — |
| (보조) MoE 오프로드 사례 | @dextune(2026-05-15): i7-10700+32GB+RTX 3060 12GB에서 35B-A3B Q4, 64K **42 TPS** / 128K **40 TPS**, "ncmoe 낮추면 GPU에 더 올라가 빠르지만 OOM 위험" | 플래그 **의미는 ✅**, 수치는 ❌ |

**가장 중요한 계측 한계**: llama-bench 측정에는 **토크나이즈·샘플링 시간이 포함되지 않는다**(README 명시). 실제 체감과 다를 수 있으므로 최종 후보 2~3개는 `llama-server`로 실제 요청을 보내 확인해야 한다.

### 1차 스윕 한 줄

```bash
./llama-bench -m ./models/qwen3.6-35b-a3b-q4_k_m.gguf \
  -p 512 -n 128 -d 0,8192,32768 \
  -fa on,off -ctk f16,q8_0 -ctv f16,q8_0 \
  -ngl 99 -ncmoe 0,8,16,24 -t 8 -r 3 \
  -o json > sweep_$(date +%Y%m%d_%H%M).json
```

조합 수 = 3(depth)×2(fa)×2(ctk)×2(ctv)×4(ncmoe) = **96회 × 반복 3**. `-d`는 **필수**다 — 짧은 컨텍스트에서 가장 빠른 조합이 긴 컨텍스트에서도 빠르지 않다. VRAM 한계에 걸린 조합은 **OOM으로 죽는데 그 자체가 정보**(불가 조합 목록).

### 스윕 설계 규칙

- 1차는 넓게(4~5축), 2차는 상위 8개만 **반복 5회**로 좁혀 분산 확인.
- `stddev_ts`가 평균의 5%를 넘으면 **측정 불안정**(열 스로틀·백그라운드 부하) → 순위를 믿지 말고 재측정.
- 결과 파일은 커밋하고 `build_commit`을 함께 저장(드라이버·빌드가 바뀌면 순위가 바뀐다).

### 한계·미확인

1. 게시글의 모델명·하드웨어·수치는 개인 측정값이며 재현 불가.
2 스윕은 수 시간이 걸린다 → 대화형이 아니라 예약 작업·백그라운드로 돌려야 한다.
3. 컴퓨트 버퍼·토크나이즈 비용은 측정에 포함되지 않는다.

## 에이전트 적용 방안

**`llamabench-plan` (stdlib, 가장 추천되는 항목)** — llama-bench가 이미 JSON·조합 문법·깊이 측정을 제공하므로 우리가 만드는 것은 **얇은 오케스트레이터**다. 외부 의존 0, 네트워크 0, 오프라인 완결.

- 서브커맨드: `gen`(그리드 계획) → `run`(실행·부분 결과 보존) → `rank`(조건별 최적) → `emit`(`llama-server` 명령 생성)
- 모듈: `subprocess`·`json`·`statistics`·`itertools`·`argparse`·`pathlib`(+선택 `sqlite3`로 실행 누적)
- 예상 1일, 난이도 낮음. 리스크는 OOM·크래시(부분 결과 보존), Windows 경로·CUDA 빌드, 장시간 실행.

**control-room** — "로컬 모델로 돌리기" 결정을 내릴 때 이 도구의 산출물(최적 조합표 + 측정 일시 + 빌드 커밋)이 **근거 문서**가 된다. `--fit-target`으로 OOM을 줄이고, 최종 조합은 `llama-server` 실요청으로 재확인한 뒤에만 운영 설정에 넣는다.

**shorts-pipeline** — 영상 파이프라인에 로컬 모델(자막 교정·태깅)을 붙일 때, 같은 스윕으로 "이 기계에서 몇 K 컨텍스트까지 감당하는가"를 먼저 고정한다. 그 뒤에 배치 크기·동시성을 정한다.

**Windows PC 운용** — 스윕은 예약 작업으로 야간에 돌리고, 결과 JSON만 아침에 읽는다. 대화형으로 돌리면 노트북이 몇 시간 묶인다.

## 참고 링크

- 원문 — https://www.threads.com/@c1t1zen/post/DdWsdFflBzi
- 보조 — https://www.threads.com/@dextune/post/DYXe6Ojk2WU
- llama-bench README — https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md
- llama-server README — https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- 이 아카이브의 연결 문서 — [gguf-target-size-budget](2026-12-05-gguf-target-size-budget.md) · [remote-mcp-gpu-queue](2026-12-04-remote-mcp-gpu-queue.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.8): [양자화는 "파일 크기 예산"으로 — `--target-size`·`--target-bpw` (llama.cpp b12669)](2026-12-05-gguf-target-size-budget.md) — 스윕은 '어떤 조합이 빠른가', target-size는 '얼마 크기로 구울까' — 측정과 배포가 짝이다
- 🤝 함께 쓰기 (0.5): [소형 92.13% vs 대형 90.70% — 모델보다 하네스, 증류보다 라우팅](2026-12-04-small-model-harness-first.md) — 모델 선택·하네스 최적화의 로컬판 — 측정 없이 체감으로 고르지 않는다
- ↔️ 비교/대안 (0.4): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — 여러 기계에 작업을 큐잉하는 것과 한 기계의 플래그 조합을 찾는 것은 다른 문제다

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.7): [양자화는 "파일 크기 예산"으로 — `--target-size`·`--target-bpw` (llama.cpp b12669)](2026-12-05-gguf-target-size-budget.md) — 목표 크기를 정하려면 이 기계에서 KV 캐시·컴퓨트 버퍼가 얼마를 먹는지 먼저 재야 한다

<!-- GRAPH_LINKS_END -->
