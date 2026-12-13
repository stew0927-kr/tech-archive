# headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)

<!-- relations
relations:
  - type: depends_on
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 1.0
    note: Neon API 단가·$10 크레딧·앞단 라우터 구조가 이 문서의 적용 전제
  - type: depends_on
    target: ../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md
    weight: 1.0
    note: Neon 입력 $3 / 출력 $15 per 1M 단가와 '무료 API 티어 없음'이 절감 계산의 기준
  - type: synergy
    target: 2026-11-30-agent-architecture-roadmap.md
    weight: 0.7
    note: Phase 2(control-room 라우터)에서 압축 단계를 끼우는 위치
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md
    weight: 0.7
    note: 포니테일은 '덜 쓰기'(출력·코드량), headroom은 '덜 보내기'(입력) — 같은 한도·비용 문제의 양쪽
-->

**날짜** 2026-11-30 · **태그** `#headroom` `#토큰압축` `#context엔지니어링` `#Neon` `#Gemini` `#Hermes` `#control-room` `#CCR` `#MCP` `#비용절감` `#포니테일`

**한 줄** `headroomlabs-ai/headroom`(Apache-2.0, PyPI `headroom-ai` 0.45.0, Python ≥3.11)은 LLM 호출 **직전**에 긴 터미널 로그·JSON·파일 읽기·대화 기록을 로컬에서 **가역 압축**(실측 21~57%, 반복 JSON·로그는 90%+)해 보내고 원본은 로컬 캐시(CCR)에 두는 라이브러리·프록시 — 상시 `headroom wrap claude`는 Pro OAuth 환경에서 비추천, **control-room 백엔드의 `compress()` in-process 한 줄**이 Neon $10 크레딧 절약의 본체 · **읽을 때** Neon API에 긴 로그·검색 결과를 넣기 전에 토큰/크레딧을 아끼고 싶을 때, Hermes·Claude Code 앞에 프록시를 둘지 결정할 때, "토큰 절약 도구"의 실제 절감 범위를 확인할 때

## 원본 질문 & 캡처

2026-11-30, 준혁님이 메신저로 "클로드 토큰 아끼는 도구 3개"를 보내왔다. 그중 3번이 headroom이었다(텍스트만, 캡처 없음).

> 3. 헤드룸 (깃허브 별 …)
> 클로드한테 보내는 긴 로그랑 파일 읽기 결과를 미리 압축해서 토큰을 아껴요.
> 20~57% 줄어든대요. 클로드 코드 프록시로 쓰는 거고, Hermes도 지원해요.

이에 대한 판단은 세 갈래였다. ①**Claude Code(Pro 구독)**는 토큰이 아니라 5시간·주간 한도로 움직이므로 절감이 "달러"가 아니라 "한도 여유"이고, 로컬 프록시를 끼우는 만큼 디버깅이 둔해질 수 있다. ②**AI Studio `Gemini 4 Neon`**은 실제로 돈이 나가는 곳(월 $10 크레딧, Spend Cap $9)이라 여기의 절감이 진짜 절감이다. ③ **Hermes**는 "지원한다"는 말이 어디까지인지(프로바이더 제약) 확인이 필요하다. 이 문서는 그 세 갈래를 저장소·PyPI·문서 원문으로 대조한 기록이다.

## 기술 핵심 요약

### 1) 정체 — 확인한 값 (2026-11-30, 저장소·PyPI 직접 조회)

| 항목 | 값 | 근거 |
|---|---|---|
| 저장소 | `headroomlabs-ai/headroom` | GitHub API |
| 라이선스 | **Apache-2.0** | `LICENSE`, PyPI 메타데이터 |
| 배포판 | PyPI **`headroom-ai`**, 최신 **0.45.0** (2026-11-22 릴리스) | PyPI JSON. 0.44.0은 2026-11-10판 — 계획서에 적힌 `v0.44.0`은 하루 사이 값이 아니라 **한 세대 전** |
| Python | **>=3.11** (3.11~3.14 분류) | `pyproject.toml` |
| 별 | 약 **81,200** (2026-11-30 조회) | GitHub API |
| 설치 | `pip install headroom-ai` (라이브러리), `pip install "headroom-ai[all]"` / `uv tool install --python 3.13 "headroom-ai[all]"` (CLI·프록시) | README |
| 바이너리 | manylinux_2_28 **x86_64·aarch64**, macOS(x86_64·arm64), Windows **휠 제공** | PyPI 파일 목록 |

빌드 백엔드는 `maturin`(Rust)이지만 **OS·아키텍처별 휠이 올라와 있어** `pip install`은 컴파일 없이 끝난다. 다만 리눅스는 **glibc 2.28 이상**(manylinux_2_28)이라 Ubuntu 20.04+·Debian 10+·Oracle Linux 8+는 되고, 그보다 오래된 배포판은 sdist 빌드(Rust 툴체인 필요)로 떨어진다. 오라클 무료 서버(Ubuntu 24.04)는 해당 없음.

### 2) 무엇을 하는가 — 호출 직전에 줄이고, 원본은 로컬에

```
 내 앱/에이전트 (control-room · Hermes · Claude Code)
    │  프롬프트 · 도구 출력 · 로그 · RAG 결과 · 파일 읽기
    ▼
 Headroom (내 PC/서버 안에서만 실행)
    CacheAligner → ContentRouter ─┬─ SmartCrusher   (JSON 배열·중복)
                                  ├─ CodeCompressor (AST, 코드)
                                  └─ Kompress-v2-base (산문, HF 모델)
    CCR: 원본을 로컬 캐시에 보관 → 자리에 `<<ccr:해시>>` 마커
    ▼
 LLM 제공자 (Anthropic · OpenAI · OpenRouter · …)  ← 압축된 입력만 도착
```

- 요약·의역이 아니라 **결정적 규칙 기반 압축**이다. JSON은 중복 행·키를 접고, 코드는 AST로 구조를 남기고, 산문은 학습된 압축기가 줄인다.
- **CCR(reversible)**: 잘라낸 원문은 로컬에 남고, 모델이 필요하면 `headroom_retrieve`(MCP/플러그인) 도구나 `POST /v1/retrieve`로 **해시로 원문을 되받는다**. "압축이 정보를 영구히 버린다"가 아니라 "기본은 안 보내고, 필요할 때 되받는다"는 설계다.
- 압축은 **입력 토큰**에만 걸린다. 출력·추론 토큰은 줄지 않는다.
- 데이터는 로컬에서 처리되고, 압축을 위해 외부로 보내지 않는다. API 키도 필요 없다.

### 3) 네 가지 쓰는 법

| 형태 | 명령/코드 | 쓰는 자리 |
|---|---|---|
| **라이브러리** | `from headroom import compress` → `compress(messages, model=…)` | 내 코드가 프롬프트를 직접 만드는 곳(가장 통제가 쉽다) |
| **프록시** | `headroom proxy --port 8787` + 각 도구의 `*_BASE_URL` 을 로컬로 | 언어·도구를 가리지 않고 끼울 때 |
| **에이전트 래핑** | `headroom wrap claude\|codex\|hermes\|cursor\|aider\|…`, 해제는 `headroom unwrap <tool>` | CLI 에이전트를 코드 수정 없이 한 세션만 감쌀 때 |
| **MCP 서버** | `headroom_compress` / `headroom_retrieve` / `headroom_stats` | MCP 클라이언트에 압축·복원·통계 도구를 노출할 때 |

`headroom wrap`은 **세션 스코프**다(감싼 에이전트가 끝나면 프록시도 종료). 재부팅 뒤에도 남는 상시 프록시는 `headroom deploy`·`headroom install apply` 쪽이다.

### 4) 실제로 얼마나 줄어드나 — 저장소가 공개한 실측

`compress()` 기본 설정 + 제공자 토크나이저로 잰 값(시드 고정·오프라인 재현 가능):

| 시나리오 | 전 | 후 | 절감 |
|---|---:|---:|---:|
| 코드 검색 결과 100건 | 17,199 | 13,597 | **21%** |
| SRE 장애 디버깅 로그 | 55,957 | 24,340 | **57%** |
| 코드베이스 탐색 | 58,801 | 33,895 | **42%** |
| GitHub 이슈 트리아지 | 46,067 | 32,429 | **30%** |

- **"20~57%"는 이 표의 범위**이고, 반복 JSON 배열·같은 형식의 로그 줄은 별도 벤치에서 **90% 이상**까지 간다.
- 반대로 **산문·이미 밀도 높은 출력은 거의 줄지 않는다.** 저장소도 "절감은 payload가 얼마나 반복적인지에 비례한다"고 명시한다. → 마케팅 숫자를 기대치로 잡으면 실망한다. 내 트래픽 기준 값은 `headroom savings`로 따로 재야 한다.
- 대표 데모: 10,144 토큰 로그 → **1,260 토큰**(87%↓)인데 `FATAL` 줄은 보존.

### 5) 라이브러리 API — `compress()`가 돌려주는 것

```python
from headroom import compress

result = compress(messages, model="gpt-4o")   # Anthropic 또는 OpenAI 형식 메시지
client.chat.completions.create(model="gpt-4o", messages=result.messages)
print(result.tokens_before, result.tokens_after, result.tokens_saved,
      round(result.compression_ratio, 3), result.transforms_applied)
```

- `CompressResult`: `messages`(같은 형식으로 돌아옴) · `tokens_before/after` · `tokens_saved` · `compression_ratio` · `transforms_applied` · `lossless`(손실 검증 여부) · `reverted_messages`.
- 사용자 메시지는 **기본으로 건드리지 않는다**(`compress_user_messages=False`). 도구·어시스턴트 메시지만 압축. 문서·RAG를 통째로 넣는 용도면 `True`로 켠다.
- `target_ratio`(남길 비율), `protect_recent`(최근 N개 코드는 보호), `min_tokens_to_compress`(기본 250 — 이보다 짧으면 손대지 않음) 같은 손잡이가 있다.
- `optimize=False`로 **압축 없이 통과**시켜 A/B 비교가 가능하다.

### 6) 정확도가 중요한 파이프라인용 — `mode="agent"`(무손실 밀집화)

`compress(..., mode="agent")`(축약형 `densify()`)는 다르게 동작한다.

- **손실 압축·CCR 제거를 쓰지 않고**, 결정적이고 되돌릴 수 있는 밀집화만 한다(`verify_lossless` 강제 — 왕복이 증명되지 않는 메시지는 원본으로 되돌림).
- ML 텍스트 압축기(Kompress)를 끄므로 **모델 다운로드도, 추론 지연도 없다**. 남는 건 SmartCrusher(JSON) + 규칙 기반 변환.
- 프롬프트 캐시 안전: 같은 도구 출력은 매 턴 **바이트 단위로 같은 결과**로 밀집화돼 캐시 접두부를 깨지 않는다(에이전트가 결과를 다시 읽는 구조에 맞춤).

→ **control-room처럼 "로그 원문이 판단 근거"인 파이프라인에는 이 모드가 안전한 기본값**이다. 절감률은 21~57%보다 낮게 나오는 대신, 모델이 잘린 내용을 못 보고 틀리는 위험이 사실상 없다.

### 7) 코드를 읽으며 확인한 주의점 3개

1. **"모델 다운로드 없음"은 조건부다.** README는 "no model download"라고 쓰지만, 코드상 기본 텍스트 압축기는 HuggingFace `chopratejas/kompress-v2-base`를 **로컬 캐시 우선 → 없으면 내려받는다**. 폐쇄망·오라클 서버 첫 실행에서 네트워크가 없으면 여기서 막힌다. 회피: `HEADROOM_OFFLINE=1`(네트워크 0) 또는 `kompress_model="disabled"`, 또는 위 `mode="agent"`.
2. **프롬프트 캐시와 상충할 수 있다.** 압축이 캐시된 접두부를 다시 쓰면 제공자 캐시 읽기(0.1x)가 생성(1.25x)으로 바뀌어 **오히려 비싸질 수 있다.** 0.44/0.45 CHANGELOG에 관련 수정(대화 계보별 캐시 트래커 분리, `frozen_message_count`로 캐시된 앞부분 보호)이 들어와 있으니 **최신 버전을 쓰는 것이 전제**다. 라이브러리에서 직접 쓸 때는 앞선 요청의 메시지 수를 `frozen_message_count`로 넘기는 것이 안전하다.
3. **"1줄 에러"에는 불리할 수 있다.** 로그가 짧으면 `min_tokens_to_compress`(250)에 걸려 아무 일도 안 일어나지만, 큰 로그에서 그 1줄이 마커 뒤로 접히면 모델이 원문을 되받아야 한다. 정밀 디버깅 세션에서는 끄는 편이 낫다.

## 에이전트 적용 방안

### 결론 — 어디에 붙이고, 어디에 붙이지 않나

| 대상 | 판단 | 이유 |
|---|---|---|
| **control-room → Neon API (월 $10 크레딧)** | ✅ **여기에만 상시 적용** | 실제 돈이 나가는 유일한 지점. 백엔드 코드 한 곳에서 `compress()` |
| **Hermes (오라클 서버)** | ⚠️ 조건부 — 현재 무료 OpenRouter 구성엔 효과 없음 | `wrap hermes`는 `--provider anthropic\|openai`만 라우팅. 지금 메인 모델은 OpenRouter `:free` |
| **Claude Code (Pro 구독)** | ❌ 상시 비추천, 거대 로그 터질 때만 일시 사용 | 구독은 달러가 아니라 한도. 프록시를 끼운 만큼 디버깅이 둔해짐 |
| **기타(쇼츠·캠포 코드 작업)** | ❌ 지금은 불필요 | 캠포는 Claude 위임, 쇼츠는 직접 코딩 — 입력 폭발 지점이 아직 없음 |

### A) Claude Code — 상시 프록시는 두지 않는다

`headroom wrap claude`는 `ANTHROPIC_BASE_URL`을 로컬 프록시로 돌리는 방식이라 Pro 구독 OAuth 로그인 환경에서 **가끔 튈 수 있고**, 미세한 1줄 에러를 잡을 때 압축이 방해가 된다. 그래서 운용은 이렇게 둔다.

```bash
# ① 거대한 로그·JSON을 통째로 붙여야 하는 세션만
headroom wrap claude

# ② 그 세션 끝나면 반드시 원상복구 (환경변수·설정 되돌리기)
headroom unwrap claude

# ③ 적용 전후 확인
headroom doctor        # 라우팅이 실제로 잡히는지
headroom dashboard     # 프록시가 살아 있는 동안 절감량
```

- 상시 적용은 **포니테일**(`/ponytail lite`, 출력·코드량 절감) 쪽이 부작용이 적다. 포니테일은 이미 [34개 플러그인 문서](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md)에 정리돼 있으므로 여기서 중복하지 않는다 — **포니테일 = 덜 쓰기(출력), headroom = 덜 보내기(입력)** 로 역할이 다르고, 둘은 충돌하지 않는다.
- `headroom wrap claude`는 `--memory`·`--code-graph` 같은 옵션이 붙지만, 쓰지 않으면 기본은 프록시+압축만이다. 세션 스코프라 터미널 닫으면 프록시도 끝난다.

### B) 핵심 적용처 — `control-room` 백엔드에서 Neon 호출 직전 `compress()`

프록시를 세우지 않고 **Python 프로세스 안에서** 압축한다. API 키·모델 다운로드(§7-1 조건) 없이 동작하고, 어떤 요청을 압축할지 코드로 정확히 고를 수 있다.

```bash
pip install headroom-ai          # 0.45.0, Python ≥3.11
```

```python
# control-room: brain 어댑터 안, Neon 호출 직전
from headroom import compress

def ask_neon(log_text: str, question: str) -> str:
    messages = [
        {"role": "system", "content": "너는 로그를 근거로 원인을 판정하는 분석가다."},
        {"role": "assistant", "content": log_text},      # ← 압축 대상(도구 출력 자리)
        {"role": "user", "content": question},
    ]
    result = compress(messages, model="gemini-4-neon", mode="agent")  # 무손실 밀집화
    log_savings(result)                                   # tokens_saved/ratio를 DB·대시보드에 기록
    return call_gemini(result.messages)                   # 압축된 메시지로 호출
```

- **메시지 형식 주의(중요)**: `compress()`는 **Anthropic 또는 OpenAI 메시지 형식**을 받는다. Gemini `generateContent`의 `contents/parts`는 그 형식이 아니다. 두 가지 길이 있다.
  1. Neon을 **OpenAI 호환 경로**(OpenRouter `google/gemini-4-neon`)로 부르면 `messages`를 그대로 넘기면 된다.
  2. Gemini SDK를 그대로 쓰려면, 압축 결과 `result.messages`에서 **content 문자열만 뽑아 `contents=[{...}]`에 넣는 얇은 어댑터**를 둔다(압축 대상은 어차피 로그 한 덩어리라 손실 없이 옮겨진다).
- **왜 `mode="agent"`인가**: control-room은 "로그 원문을 근거로 판정"하는 구조다. 손실 압축+CCR이면 모델이 `<<ccr:…>>` 마커를 보고 원문을 되받아야 하는데, 그 왕복이 없으면 잘린 채 판정한다. 무손실 밀집화는 절감률이 낮은 대신 이 위험이 없다. 절감률을 더 뽑고 싶으면 `mode`를 빼고 `target_ratio=0.5`처럼 보수적으로 잡아 A/B로 비교한다(`optimize=False`가 대조군).
- **얼마나 아끼나(계산)**: Neon 입력 **$3/1M**. 56k 토큰짜리 장애 로그 1건이 **$0.168**인데, 57% 절감이면 **$0.072**. 같은 $10 크레딧으로 **약 59회 → 139회**다. 반대로 출력·추론($15/1M)은 압축과 무관하므로, **답변 길이 제한·앞단 라우터(무료 Groq)** 를 같이 둬야 실제 크레딧이 산다([Neon 오케스트레이터](2026-11-29-gemini-neon-dashboard-orchestrator.md)의 3단 라우팅이 그 역할).
- **넣지 말 것**: 시스템 프롬프트·도구 정의가 압축되면 판단이 흔들릴 수 있다 → `compress_system_messages=False`(또는 애초에 messages에 시스템을 넣지 않고 별도 필드로 전달). 짧은 생활 조회(LMS·일정)는 250토큰 미만이라 자동으로 손대지 않는다.
- **Spend Cap과의 관계**: 압축은 "한도 안에서 더 많이 쓰기"를 돕는 것이지, **$9 Spend Cap·자동충전 OFF를 대체하지 않는다**. 폭주 방지는 그대로 캡이 맡는다.

### C) Hermes — "공식 지원"의 실제 범위

`headroom wrap hermes`는 존재하고 문서화돼 있다. 다만 **프로바이더 제약**이 있다.

- 래퍼는 `OPENAI_BASE_URL`·`ANTHROPIC_BASE_URL`을 프록시로 바꿔 끼우고, Hermes는 **`anthropic`·`openai` 프로바이더에서만** 이 변수를 존중한다.
- **Hermes 기본 프로바이더(`openrouter`)와 `nous` 등은 자기 엔드포인트로 직접 쏘므로 Headroom을 건너뛴다.** 저장소는 `--provider`가 없거나 `anthropic|openai`가 아니면 **프록시를 띄우기 전에 에러로 멈춘다**고 적는다.
- 즉 **지금의 `nvidia/nemotron-3-ultra-550b-a55b:free`(OpenRouter) 구성에서는 `wrap hermes`가 아무것도 압축하지 않는다.** (애초에 무료 모델이라 절감할 달러도 없다.)

그래서 오라클 서버에서의 순서는 이렇게 둔다.

1. **Hermes가 control-room의 도구를 부르는 구조**라면, 압축은 **B) 백엔드 한 곳**에서 이미 끝난다. Hermes를 감쌀 필요가 없다 — 지금 아키텍처와 가장 잘 맞는다.
2. Neon을 **Hermes 두뇌로 직접** 물릴 때(유료 경로): `headroom wrap hermes -- --provider openai`로 띄우고, 프록시 백엔드를 OpenRouter로 지정하는 조합(`--backend openrouter`, `OPENROUTER_API_KEY` 필요)이 이론상 가능하다. **이 조합은 저장소 문서에 명시된 경로가 아니라 미검증**이다 — 붙이기 전에 `headroom doctor`로 라우팅이 잡히는지, `headroom savings`로 실제 절감이 0이 아닌지 확인해야 한다. 0으로 나오면 Hermes가 프록시를 안 거치는 것이다.
3. 프록시를 실제로 끼울 때는 **복원 도구를 같이** 넣는다: Hermes는 자기 도구를 등록하므로 Claude Code처럼 `headroom_retrieve`가 자동 주입되지 않는다. `plugins/hermes/headroom_retrieve`를 `~/.hermes/plugins/`에 복사하고 `~/.hermes/config.yaml`의 `plugins.enabled`에 추가해야 마커가 블랙박스가 되지 않는다. `read_file`은 원문이 필요하므로 `HEADROOM_EXCLUDE_TOOLS=read_file`로 제외(기본 제외 목록에 병합됨).
4. 오라클 서버 첫 실행에서 HF 모델을 받기 싫으면(§7-1) `HEADROOM_OFFLINE=1` 또는 `mode="agent"`. 무료 티어 아웃바운드는 월 10TB라 다운로드 자체는 요금 문제가 아니다.

### D) 붙일 때의 체크리스트 (되돌리기 쉬운 순서)

1. **A/B 먼저**: 같은 로그·같은 질문으로 `optimize=False`(원본)와 압축본을 두 번 돌려 **답 품질이 같은지** 눈으로 확인. 다르면 `mode="agent"` 또는 `target_ratio=0.7`.
2. **숫자 남기기**: `tokens_saved`·`compression_ratio`를 control-room DB에 적어 대시보드에 표시. "체감"이 아니라 실측으로 판단.
3. **버전 고정**: 프롬프트 캐시·CCR 관련 수정이 0.44~0.45에 몰려 있다. `headroom-ai==0.45.0`처럼 핀을 두고 올릴 때 CHANGELOG를 본다.
4. **비밀값**: 압축은 로컬에서 하지만, 압축된 로그가 그대로 Neon으로 간다는 사실은 변하지 않는다. API 키·토큰·주민번호가 로그에 섞이지 않게 **마스킹은 따로** 한다(Headroom은 비밀값 마스킹 도구가 아니다).
5. **Claude Code는 세션 단위로만**: `wrap` 했으면 `unwrap`을 같은 날 습관으로. 상시화가 필요해지면 `headroom install apply`로 서비스화하되, 그 전에 Pro OAuth 동작을 며칠 관찰한다.

## 참고 링크

- 저장소: https://github.com/headroomlabs-ai/headroom (Apache-2.0)
- PyPI: https://pypi.org/project/headroom-ai/ (0.45.0, Python ≥3.11)
- 문서: https://docs.headroomlabs.ai — [Architecture](https://docs.headroomlabs.ai/docs/architecture) · [CCR](https://docs.headroomlabs.ai/docs/ccr) · [Hermes Agent](https://docs.headroomlabs.ai/docs/hermes) · [API reference](https://docs.headroomlabs.ai/docs/api-reference) · [Persistent installs](https://docs.headroomlabs.ai/docs/persistent-installs)
- Hermes 플러그인 원문: [`plugins/hermes/README.md`](https://github.com/headroomlabs-ai/headroom/blob/main/plugins/hermes/README.md) — `--provider anthropic|openai` 제약, `HEADROOM_EXCLUDE_TOOLS=read_file`
- 압축 모델 카드: https://huggingface.co/chopratejas/kompress-v2-base
- 같은 날 같이 검토한 도구: [클로드 코드 플러그인 34개](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md) (포니테일 = 출력·코드량 절감, 상시 적용)
- 절감 계산의 기준 단가: [Gemini 4 Neon / Hydrogen](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) · [Neon 대시보드 오케스트레이터](2026-11-29-gemini-neon-dashboard-orchestrator.md) · [통합 로드맵](2026-11-30-agent-architecture-roadmap.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — Neon API 단가·$10 크레딧·앞단 라우터 구조가 이 문서의 적용 전제
- 🔗 필수 선행 (1.0): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) — Neon 입력 $3 / 출력 $15 per 1M 단가와 '무료 API 티어 없음'이 절감 계산의 기준
- 🤝 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 2(control-room 라우터)에서 압축 단계를 끼우는 위치
- 🤝 함께 쓰기 (0.7): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](../02-claude-code-and-mcp/2026-11-30-claude-code-34-plugins.md) — 포니테일은 '덜 쓰기'(출력·코드량), headroom은 '덜 보내기'(입력) — 같은 한도·비용 문제의 양쪽

**이 문서를 참조하는 문서 (역참조)**

- ↔️ 비교/대안으로 참조함 (0.8): [압축은 손실을 신고하는 계약이 된다 — Pithio 3레벨 자기신고·handle 복구, Context Mode FTS5·Code Mode(ELv2)](../00-threads-automation-inbox/2026-12-14-pithio-context-mode-loss-disclosure.md) — headroom은 호출 직전 로그·JSON을 가역 압축 — Pithio는 압축 결과가 자기 손실 수준을 신고하고 원문 handle로 되찾는 계약을 더한다
- 🤝 이 문서와 함께 쓰기 (0.7): [에이전트 거버넌스 — 대장·중단 조건·비용 한도·섀도 탐지](../00-threads-inbox/2026-12-02-agent-governance-registry.md) — 토큰 절감의 실제 수단 — 모델 교체보다 반복 호출 제거·캐시·프롬프트 다이어트가 먼저
- 🤝 이 문서와 함께 쓰기 (0.7): [기억 계층 — 쓰기는 한 곳(SSOT), 읽기는 뷰](../00-threads-inbox/2026-12-02-agent-memory-ssot.md) — 컨텍스트 예산을 아끼는 압축 계층 — 이 문서는 '무엇을 남길지'의 상위 규칙
- 🤝 이 문서와 함께 쓰기 (0.7): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) — 같은 토큰 예산의 다른 절단면 — 압축(보내는 양) vs 캐시(다시 읽는 양)
- 🤝 이 문서와 함께 쓰기 (0.7): [Uber MCP Gateway — '발견은 노출이 아니다', 등록부가 통제면이 되다](../00-threads-inbox/2026-12-02-uber-mcp-gateway.md) — Response Projection·점진적 발견은 출력·스키마 쪽 토큰 절감(입력 압축과 직교)
- ↔️ 비교/대안으로 참조함 (0.7): [압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가](../00-threads-automation-inbox/2026-12-05-context-compression-llmlingua.md) — headroom은 가역 압축 프록시, LLMLingua는 손실(추출식) 압축 — 되돌릴 수 있느냐가 갈린다
- 🤝 이 문서와 함께 쓰기 (0.6): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](../00-threads-inbox/2026-12-02-agent-memory-salience.md) — 질문당 토큰 절감(위키+검색)은 입력 압축과 다른 절단면
- 🤝 이 문서와 함께 쓰기 (0.6): [컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"](../00-threads-inbox/2026-12-02-compaction-policy-folding.md) — 보내기 전 압축(headroom)과 실행 중 압축(compaction)은 다른 층

<!-- GRAPH_LINKS_END -->
