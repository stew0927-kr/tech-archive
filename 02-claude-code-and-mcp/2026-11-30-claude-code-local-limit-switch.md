# Claude Code 한도 소진 시 갈아타기 — `claude-code-local`(`keep going`)과 `StopFailure` 훅

<!-- relations
relations:
  - type: depends_on
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.8
    note: 폴백에 쓸 무료 모델의 한도·품질 비교가 전제
  - type: alternative
    target: ../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md
    weight: 0.3
    note: 같은 '훅으로 강제' 발상이지만 호스트가 다르다(Claude Code vs Hermes)
-->

**날짜** 2026-11-30 · **태그** `#ClaudeCode` `#로컬모델` `#MLX` `#llama.cpp` `#OpenRouter` `#훅` `#한도` `#fallback` `#개인정보` `#Windows`

**한 줄** 한도에 걸리면 `exit` → `keep going`(수동) 또는 `StopFailure`(matcher `rate_limit`) 훅으로 **같은 대화를** 무료 OpenRouter 모델·로컬 모델에 이어 붙인다 — 로컬 품질은 Mac 통합메모리 8~16GB에서 Qwen 3.5 2B/4B·16K, 64~96GB에서 Gemma 4 31B·Qwen 3.8 27B · **읽을 때** Claude 구독 한도가 바닥났을 때 작업을 끊지 않을 방법을 정할 때, 또는 에이전트에 '한도 폴백' 스위치를 넣을 때

## 원본 질문 & 캡처

"이거 알아봐줘. 한도가 끝나도 계속 코드를 짠다는데 성능은 어떻게 돼? 로컬 pc의 성능에 달려 있는 거야?"라며 `nicedreamzapp/claude-code-local`을 소개하는 스레드 캡처를 보냈다(2026-11-30 10:42, 캡처 1장).

## 기술 핵심 요약

### 정체 (2026-11-30 저장소 직접 확인)

| 항목 | 값 |
|---|---|
| 저장소 | `nicedreamzapp/claude-code-local` — https://github.com/nicedreamzapp/claude-code-local (MIT, ⭐ 3,561, 마지막 푸시 2026-11-29) |
| 한 줄 정의 | **Anthropic Messages API를 그 자리에서 말하는** 로컬 추론 서버 + 실행 스크립트 묶음. Claude Code는 `ANTHROPIC_BASE_URL`만 바꿔 그 서버를 본다 |
| 엔진 | Mac = **Apple MLX**(`proxy/server.py`), Linux·Windows = **llama.cpp** 포터블 경로(`portable/ccl.py`), 모델은 GGUF/MLX 빌드 |
| 핵심 구성 | `proxy/server.py`(스트리밍·툴콜 포맷 변환·깨진 툴 JSON 복구·프롬프트 캐시), `bin/keepgoing`(마지막 대화 재개), `scripts/limit-handoff.py`(자동 전환 훅), `setup.sh`/`install.sh`/`install.ps1`(메모리 보고 모델 자동 선택), `scripts/doctor.sh` |

- 요점: 로컬 모델 서버가 **OpenAI 형식이 아니라 Claude Code가 쓰는 Anthropic 형식**으로 답하기 때문에, 파일 편집·명령 실행 같은 **도구 사용이 그대로 동작**한다. `sk-local` 같은 더미 키를 보내고 서버는 검사하지 않는다.

### 갈아타는 두 가지 경로

**① 수동 — `exit` → `keep going`**

1. Claude Code에서 `exit`.
2. `keep going` 입력 → 짧은 메뉴: ☁️ **OpenRouter 무료 모델**(무료 키 필요) / 💻 **이 PC의 로컬 모델**.
3. 고르면 **같은 대화가 이어진다**(내부적으로 `claude --resume`에 그 모델을 물림). 한도가 돌아오면 평소처럼 `claude`를 쓰면 된다(설치는 `claude`를 건드리지 않는다).

- `keep going`은 macOS/Linux는 셸 함수(`scripts/keepgoing-shell.sh`, `~/.zshrc`/`~/.bashrc`에 source), Windows는 PowerShell·cmd에서 `scripts\keepgoing-windows.ps1`로 동작.
- 상태줄에 안내를 띄우려면 `scripts/statusline-keepgoing.sh`.

**② 자동 — `StopFailure` 훅**

`~/.claude/settings.json`에 아래를 직접 넣는다(설치 스크립트는 출력만 하고 **설정 파일을 고치지 않는다**).

```json
{
  "hooks": {
    "StopFailure": [
      { "matcher": "rate_limit",
        "hooks": [ { "type": "command", "command": "python3 ~/claude-code-local/scripts/limit-handoff.py" } ] }
    ]
  }
}
```

- **발동 조건은 `rate_limit` 하나**뿐이다. Claude Code가 짧은 끊김은 스스로 재시도하므로, 이 오류로 턴이 멈췄다면 작업이 실제로 멈춘 것이다. 다른 오류는 로그만 남긴다.
- **폴더당 30분에 1회**로 제한된다(계정이 막히면 열려 있는 모든 창이 동시에 걸리므로 창이 쏟아지는 것을 막는다). `KEEPGOING_AUTO=0`으로 훅만 끌 수 있다.
- 훅은 `keepgoing --auto`를 부르고, 고르는 순서가 정해져 있다: ① 무료 OpenRouter 모델(키가 있을 때) → ② 이미 떠 있는 로컬 모델 → ③ 이 PC 메모리에 맞는 가장 큰 모델. 이후는 수동 경로와 같다(`claude --resume`).
- 새 창은 **Moonstone**이 떠 있으면 그 런처로, 없으면 **macOS 터미널**로 연다(osascript). **Linux·Windows에서 Moonstone이 없으면 자동 창 열기는 안 되므로** `exit` → `keep going`(또는 `keepgoing --auto`)을 직접 쓴다.
- 로그: `~/.claude/logs/limit-handoff.log`. **원래 창은 그대로 남으므로** 두 창이 같은 대화에 동시에 쓰지 않도록 하나는 닫는다.

### 성능 — "로컬 PC 성능에 달려 있다"가 맞다 (기기별 실제 배정)

**Mac(Apple Silicon 통합메모리) 기준 자동 선택**

| 메모리 | 모델 | 서버 피크 | 속도(M4 Pro) |
|---|---|---|---|
| 8GB(16GB 미만) | Qwen 3.5 **2B**, 8-bit · 이미지 입력 · **16K 컨텍스트** | 4.2GB | 92 tok/s |
| 16GB | Qwen 3.5 **4B**, bf16 · 이미지 입력 · **16K 컨텍스트** | 10.6GB | 22 tok/s |
| 32~63GB | Gemma 4 12B | — | — |
| 64~95GB | **Gemma 4 31B**(4-bit) | — | — |
| 96GB+ | **Qwen 3.8 27B**(8-bit) | — | Claude Code 테스트(파일 쓰고 실행·보고) 38초 |

**Linux·Windows(llama.cpp) 기준 자동 선택** — 메모리가 아니라 **VRAM**으로 고른다.

| 하드웨어 | 배정되는 모델 |
|---|---|
| 24GB NVIDIA | Qwen 3.5 9B, BF16 |
| 12GB NVIDIA | Qwen 3.5 4B, BF16 |
| AMD·Vulkan GPU | VRAM에 들어가는 가장 큰 것 |
| GPU 없음(CPU) | RAM에 맞춘 4B·9B 비전 모델 |

> **중요**: "64~96GB에서 31B/27B"는 **Mac 통합메모리** 티어다. **Windows 데스크톱에는 그대로 적용되지 않는다** — VRAM 12~24GB면 4B~9B급이고, 31B급을 돌리려면 32GB 이상 VRAM(또는 아주 느린 CPU 오프로드)이 필요하다. 원하는 모델은 `CCL_MODEL_ID=gemma-4-12b python3 ~/claude-code-local/portable/ccl.py install`처럼 지정한다(카탈로그 `portable/catalog.json`).

**품질(제작자 자체 벤치마크, Agent-12 하니스)**

| 모델 | 점수 | 용도 |
|---|---|---|
| Qwen 3.8 27B(96GB Mac) | 12/12 easy · 7/8 hard · 20~29 tok/s | 신중한 코딩·이미지 |
| Gemma 4 31B(4-bit) | 11/12 · 8/8 · Qwen 3.8보다 약 30% 빠름 | 일상 코딩 |
| Qwen 3.5 2B/4B(8·16GB Mac) | 작은 모델 — **한 번에 한 단계씩** 시킬 때만 쓸 만함 | 한도 리셋까지 버티기 |

- README도 "**로컬 모델은 Claude Opus가 아니다**. 64·96GB의 큰 모델은 여러 단계 작업을 감당하지만, 8·16GB의 작은 모델은 한 번에 한 단계가 적당하다"고 명시한다. 작은 티어는 **컨텍스트가 16K로 잘려** 긴 세션·큰 파일 작업에서 금방 넘친다.

### 정직한 한계 (README가 직접 밝힌 것)

- 무료 OpenRouter 모델은 **하루 늦은 시간대에 몰린다**. 첫 모델이 과부하면 `exit` → `keep going`으로 다른 모델을 고르거나 로컬로 간다.
- **무료 클라우드 모델을 고르면 그 대화가 OpenRouter로 나간다.** 로컬 모델만 코드가 PC 밖으로 나가지 않는다.
- 훅의 자동 창 열기는 Moonstone 또는 macOS 터미널뿐이라 **Linux·Windows는 수동**이다.
- `claude-failover`(같은 제작자, MIT)는 **`claude -p` 헤드리스 스크립트용** 별도 도구다. `agent-llm`이 `claude -p` 대역을 하고 `llm-failover local|claude`로 **수동 플래그 파일**을 뒤집는다. 단 **macOS(MLX·launchd) 전용**이고, 로컬 모드에서는 **도구·세션 없이 단발 텍스트만** 돌아간다 → 코딩 위임에는 부적합하고 텍스트 요약·분류 스크립트에만 맞다.

## 에이전트 적용 방안

### 1) 어디에 끼우면 값이 큰가

| 우리 구조 | 적용 | 주의 |
|---|---|---|
| **Hermes `cc-delegate`**(텔레그램 → `claude -p` 위임) | 한도 소진으로 위임이 죽는 문제를 **폴백 스위치**로 흡수. 다만 `claude-failover`의 로컬 모드는 도구가 없으므로, **텍스트 작업만** 폴백하고 코딩 위임은 `blocked/`로 세운다 | 폴백으로 만든 결과물은 **'로컬 초안'으로 표시**하고 PR 검토를 생략하지 않는다 |
| **`control-room` `작업` 탭** | 지금 어떤 백엔드가 답했는지(`claude`/`local`/`openrouter`)를 작업 카드에 남긴다. 한도 소진은 `결정` 탭 카드(`계속 두기`·`로컬로 폴백`·`한도 리셋까지 대기`)로 올린다 | 조용히 로컬로 갈아타면 **품질이 다른 결과가 같은 이름으로 섞인다** |
| **`agent-inbox/` `blocked_reason`** | `quota` 사유를 표준값으로 두고, **자동 폴백은 기본 꺼짐**. 사용자가 켠 경우에만 `fallback=local` 카드에서 이어 간다 | 결제·과금이 걸린 폴백(클라우드 유료 모델)은 승인 없이 금지 |
| **오라클 서버(리눅스)** | 로컬 모델 폴백은 GPU가 없어 사실상 불가. 서버 쪽은 **무료 API 모델**(Groq·Hydrogen)로 대체하고, 로컬 폴백은 PC에만 둔다 | 서버에 모델을 올리려 하지 않는다 |

### 2) 이 PC(윈도우)에서 실제로 기대할 수 있는 것

- 윈도우는 **llama.cpp 경로**라 `install.ps1` 한 줄로 설치되고, 설치가 **VRAM을 보고 모델을 고른다**(12GB→4B, 24GB→9B, GPU 없으면 CPU로 4B/9B). 즉 **"64~96GB에서 31B"는 이 PC엔 해당 없음**이다.
- 확인 순서: ① `nvidia-smi`로 VRAM 확인 ② 설치 후 `scripts/doctor`(윈도우는 `scripts\doctor.ps1 -Report`)로 모델·서버 상태 확인 ③ `keep going` 한 번 눌러 실제 tok/s와 16K 컨텍스트 한계 체감.
- **자동 훅은 윈도우에서 창을 못 열므로**, 대시보드 쪽에서 "한도 소진"을 감지해 `결정` 카드로 띄우고 사용자가 `keep going`을 누르는 반자동이 현실적이다.

### 3) 대안·조합

- **두 번째 구독 두뇌**: `agy`(Gemini 4 Neon)는 **별도 풀**이라 Claude 한도와 무관하게 판단을 이어 갈 수 있다([`Gemini Neon 대시보드 오케스트레이터`](../01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) 보강 절).
- **품질 사다리**: Claude Opus/Sonnet(구현) → `agy` Neon(판단·계획) → 무료 클라우드(잡무·텍스트) → 로컬 2B~9B(한도 리셋까지 버티기). **아래로 갈수록 '검토 없는 병합'은 금지**가 안전선이다.
- **프라이버시 사다리**: 로컬(코드 안 나감) > 유료 구독(과금 없음, 학습 설정은 별도) > 무료 클라우드(대화가 OpenRouter로 나감). 사적인 코드는 **무료 클라우드 폴백을 끈다**.

### 4) 도입 판단

| 쓸 때 | 안 쓸 때 |
|---|---|
| 한도 소진이 잦고, 그때마다 작업이 멈추는 게 아까울 때 | 결과물 품질이 곧 신뢰인 릴리스 작업(폴백 결과를 섞으면 검토 비용이 더 든다) |
| 사적인 코드를 클라우드에 못 보내는 작업(로컬 모델만) | 큰 리팩터링·다중 파일 설계(작은 모델·16K 컨텍스트로는 불가) |
| 텍스트 요약·분류 스크립트(`claude-failover`) | 도구·세션이 필요한 코딩 위임(`claude-failover` 로컬 모드는 도구 없음) |

## 참고 링크

- https://github.com/nicedreamzapp/claude-code-local — 본체(MIT, 2026-11-29)
- https://github.com/nicedreamzapp/claude-code-local/blob/main/docs/AUTO-HANDOFF.md — `StopFailure` 훅 설정·발동 조건·한계
- https://github.com/nicedreamzapp/claude-code-local/blob/main/docs/SMALL-MACS.md — 8·16GB 실측 수치
- https://github.com/nicedreamzapp/claude-failover — `claude -p` 스크립트용 수동 폴백(macOS 전용, 단발 텍스트)
- https://nicedreamzapp.github.io/claude-code-local/ — 설치·사용 문서
- 관련: [`에이전트 환경 통합 로드맵(Phase 0~4)`](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) · [`Hermes에 Claude Code를 OAuth로 붙이기`](../01-agents-and-orchestration/2026-11-28-hermes-claude-code-oauth.md) · [`Hermes 훅 하네스`](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.8): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — 폴백에 쓸 무료 모델의 한도·품질 비교가 전제
- ↔️ 비교/대안 (0.3): [Hermes 훅 하네스 — "프롬프트 말고 코드로 강제하기"](../01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) — 같은 '훅으로 강제' 발상이지만 호스트가 다르다(Claude Code vs Hermes)

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](2026-12-12-everything-claude-code-ecc.md) — ECC 풀 설치는 세션 시작 컨텍스트와 모델 호출 수를 늘린다 — 5시간/주간 한도가 먼저 바닥날 때 작업을 잇는 안전선
- 🤝 이 문서와 함께 쓰기 (0.7): [Hermes에 Claude Code를 OAuth로 붙이기 — 구독 한도로 무거운 작업 위임](../01-agents-and-orchestration/2026-11-28-hermes-claude-code-oauth.md) — 구독 한도로 위임하는 구성의 반대편 — 한도가 바닥날 때의 폴백
- 🤝 이 문서와 함께 쓰기 (0.7): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](../01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md) — Phase 3 선택 항목 — 한도 소진 폴백 스위치
- 🤝 이 문서와 함께 쓰기 (0.7): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — 한도 소진 시 다른 모델·도구로 넘기는 두 방식 — StopFailure 훅/keep going vs 예약 실행기 폴백
- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Code 실행 모드 정리 — 오토모드·플랜모드·`/model opusplan`](2026-11-11-claude-code-modes.md) — 모델·사용량 운용의 연장 — 한도가 바닥날 때
- ↔️ 비교/대안으로 참조함 (0.7): [Claude Duet 실행·검증·비용 — 22종과 안티패턴 10종](../07-claude-duet-and-muse/2026-12-12-claude-duet-execution-and-cost.md) — 한도 소진 시 대응 — 듀엣은 음성 모드·Claude Code로 이어 가는 폴백이 있다

<!-- GRAPH_LINKS_END -->
