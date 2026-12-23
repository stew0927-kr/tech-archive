# Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)

<!-- relations
relations:
  - type: depends_on
    target: ../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md
    weight: 1.0
    note: Neon 단가와 '무료 API 티어 없음'이 이 우회 설계의 전제
  - type: synergy
    target: 2026-11-29-orca.md
    weight: 0.7
    note: 세션을 띄우고 호출하는 실행 주체
  - type: synergy
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.7
    note: Groq 라우터 모델의 무료 한도·품질 근거
-->

**날짜** 2026-11-29 (2026-11-30 보강) · **태그** `#Gemini` `#Neon` `#오케스트레이션` `#Groq` `#Orca` `#control-room` `#MCP` `#agy` `#AntigravityCLI` `#GoogleAIPro` `#quota` `#BrainAdapter`

**한 줄** 사용자 입력을 한 글자도 바꾸지 않고 agy/Orca 세션에 넘기고 원문을 그대로 반환 — 전달 계층에 LLM(Groq)을 프록시로 끼우면 요약·의역으로 왜곡된다 · 라우팅은 3단(코드 하드룰 → Groq 라벨 → 자동 에스컬레이션) · **읽을 때** 여러 에이전트 세션을 대시보드에서 지휘하는 구조를 짤 때, Google AI Pro 구독 세션으로 Neon을 붙일 때

## 원본 질문 & 맥락

"neon을 메인 두뇌로 부리려는데 대시보드에서 부리고 싶다면 groq 무료를 이용해서 내가 한 입력을 orca에 전달하고, neon이 자기의 세션 기억 등을 활용해서 한 답변을 그대로 대시보드로 들고오게 하는 구조를 짤 수 있어? 이 구조의 한계도 있을까? 왜곡되지 않게 한다거나. 이 구조로 대시보드에서 neon을 오케스트레이션으로 쓸 수 있어?"라고 물었다(텍스트만, 캡처 없음).

배경은 바로 앞의 [`Gemini 4 Neon / Hydrogen`](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) 조사였다. 거기서 **Neon은 API로 붙이면 100만 토큰당 입력 $3·출력 $15 종량제이고 무료 API 티어가 없다**는 걸 확인했기 때문에, API 과금을 피하면서 Neon을 `control-room` 대시보드의 메인 두뇌로 쓰는 우회로를 상정한 질문이다. 요지: **Google AI Pro/Ultra 구독 세션(`agy` = Antigravity CLI, 또는 [Orca](2026-11-29-orca.md)가 띄우는 CLI 세션)을 대시보드가 호출**하고, 무료 **Groq**을 조합해 입출력을 왜곡 없이 주고받는 구조.

## 적용 방향 (아키텍처)

```
[대시보드 UI]
      │ ① 입력 원문 그대로
      ▼
[control-room 백엔드]
      │ ② 앞단 라우터 (무료 Groq 분류 → 3단 규칙은 아래 '2026-11-30 보강 ②')
      ├── 단순 조회·가벼운 작업 ──> Groq / gemini-4-hydrogen (무료 티어)
      └── 고난도 추론·다단계 판단 ─> 로컬 agy / Orca 세션 (= Neon)
                                      ├─ --resume : 세션 기억
                                      ├─ /mcp     : control-room LMS·일정·작업 DB
                                      └─ 하위 워커 : shorts-pipeline · herdr · 무료 모델
      │ ③ 응답 원문 그대로 (요약·재작성 없음)
      ▼
[대시보드 화면]
```

1. **입력·출력 패스스루(Pass-through) — 왜곡 0%**
   - `control-room` 백엔드가 사용자 입력을 **1글자도 바꾸지 않고** 로컬 공식 `agy`/Orca 세션에 넘긴다(프롬프트 재작성·요약·번역 금지).
   - Neon이 뱉은 답변도 **Groq에게 다시 요약시키지 않고** stdout/JSON 원문을 그대로 대시보드에 반환한다.
   - 핵심은 **Groq을 중간 전달자(프록시)로 두지 않는 것**. 전달 계층에 LLM을 끼우면 그 단계에서 요약·의역이 일어나 원문이 왜곡된다. 전달은 Python 코드가, 판단은 모델이 맡는다.
2. **무료 Groq의 역할 재정의 — 중간자가 아니라 앞단 라우터/분류기**
   - "이건 단순 일정 조회니 무료 모델로 끝내고, 복잡한 판단만 Neon 세션으로 넘긴다"는 **교통정리**만 담당한다.
   - 분류 출력은 `{"route": "groq|hydrogen|neon", "reason": ...}` 같은 **짧은 JSON 한 줄**로 제한해 토큰·지연을 최소화한다.
   - 단순 조회·가벼운 작업은 Groq(`gpt-oss-120b`, `qwen3.8-27b`) 또는 `gemini-4-hydrogen` 무료 티어가 직접 처리하고, 대시보드에는 "이 답은 무료 모델이 처리했다"는 표시만 붙인다.
3. **오케스트레이션 핵심 연결 — `/mcp` + 세션 기억**
   - `control-room`에 이미 있는 **`/mcp` 엔드포인트(LMS·일정·작업 DB 도구)**를 `agy`의 MCP 설정에 물린다. 이 한 가지가 "대시보드에서 Neon을 오케스트레이터로 쓴다"의 성립 조건이다.
   - 그때 Neon은 **자기 세션 기억(`--resume`) + `control-room`의 실시간 생활 데이터**를 동시에 읽고 판단해, 가벼운 작업은 무료 모델·스크립트에 넘기고 결과만 모아 대시보드에 돌려준다.
   - 하위 워커(`shorts-pipeline` 실행, `herdr` 창의 다른 에이전트)는 Neon이 지휘하고, 완료 대기는 `herdr`의 `wait_agent`로 받는다.

## 장점

- **토큰 종량제 회피**: 입력 $3·출력 $15/1M을 쓰지 않고 이미 내는 **Pro/Ultra 구독 사용량 안에서** Neon급 추론을 쓴다. 생활 관제처럼 호출이 잦은 용도에서 비용 차이가 가장 크다.
- **구글 약관 준수(2026-12-01 개정 반영)**: 수정하지 않은 `agy`를 헤드리스·ACP·하위 에이전트로 부르는 것은 개정 6조가 명시적으로 허용한다([`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md)). 단 `agy`가 자기 루프로 일하게 두고, 우리 코드가 턴마다 자기 시스템 프롬프트·도구 정의·대화 기록을 넣어 모델처럼 돌리는 '원본 모델 프록시'는 금지다. OAuth 토큰을 빼돌려 프록시 서버로 돌리는 방식이 아니라, **공식 `agy`/Orca 세션을 대시보드가 호출**하는 형태라 계정 정지 위험이 없다.
- **Neon의 역량을 그대로**: **100만 토큰 컨텍스트 + 도구 호출**로 회의록·생활 로그·문서를 통째로 넣고 다단계 판단을 시킬 수 있다.
- **왜곡 없는 원문 응답**: 요약·재작성 계층이 없어 Neon의 판단 근거와 문장이 대시보드까지 그대로 도달한다(디버깅·신뢰 면에서 유리).

## 한계

1. **응답 지연(Latency)**: API 직접 호출보다 CLI/세션을 한 번 거치므로 매 턴 몇 초씩 더 걸린다. 세션 기동·MCP 핸드셰이크 비용도 붙는다.
2. **구독 사용량 한도 + 로컬 전용 경계**: Pro/Ultra도 주간·시간당 한도가 있어 모든 잡무를 Neon으로 보내면 금방 소진된다. 다중 사용자 서비스로는 낼 수 없다(구독 공유 금지). **2026-12-01 보강**: 서버에서도 SSH 로그인(인증 URL을 내 PC 브라우저로 열고 코드 붙여넣기) 또는 `agy acp --login`으로 공식 로그인하면 1인용 24시간 구성이 가능하다. 자격 증명 파일 복사는 금지. 폰에서는 Tailscale 등 사설 원격 접속.
3. **세션 기억과 대시보드 DB 기억의 분리**: `agy` 세션의 기억(`--resume`)은 코딩·이전 대화 맥락만 담는다. `control-room`의 LMS·일정 DB는 `/mcp`로 물리기 전까지 모르고, 반대로 대시보드에 쌓인 대화 로그도 세션 기억에 자동으로 들어가지 않는다.
4. **1세션 동시성 제약**: 한 세션은 한 번에 한 작업이다. `--resume`로 기억은 이어지지만 동시에 두 일을 시키면 앞 작업이 끝날 때까지 대기해야 한다. 병렬 처리는 세션을 나누거나 별도 워커를 붙여야 한다.

## 개선법 & 확장성

- **스트리밍 출력**: 세션 stdout을 대시보드로 흘려보내 체감 지연을 줄인다. 전체 완료를 기다리지 않고 첫 토큰부터 표시.
- **앞단 라우터로 Neon 호출 최소화**: 라우팅 규칙을 고정 목록(일정 조회·LMS 상태·단순 요약 → 무료, 다단계 계획·충돌 해결·문서 판단 → Neon)으로 두고, 라우팅 결정을 로그로 남겨 한도 소진 지점을 관찰한다. 무료 한도가 급하면 자동으로 무료 모델로 내리는 폴백도 같은 지점에 둔다. 이 규칙을 3단(코드 하드룰 → Groq 라벨 → 자동 에스컬레이션)으로 고정한 내용은 아래 '2026-11-30 보강 ②'에 있다.
- **다중 워커 병렬 오케스트레이션**: `/mcp` + `herdr`(`wait_agent`) 조합으로 Neon이 여러 창의 워커(`agy`, Codex, Claude Code, 쇼츠 파이프라인)에 일을 나눠 주고 완료를 기다리는 구조로 확장. 오라클 서버에 `herdr`을 두면 SSH가 끊겨도 세션이 유지된다.
- **두 기억의 연결**: 매 턴 요약을 `control-room` DB에 저장하고, 세션 시작 시 그 요약을 시스템 프롬프트로 주입해 "대시보드 기억 → 세션 기억" 단방향 동기화부터 붙인다.
- **어댑터 구조 유지**: 대시보드 쪽은 `brain` 인터페이스(호출·스트리밍·MCP 도구 목록) 하나만 의존하고 구현체를 `agy-session` / `gemini-4-neon-api`로 갈아끼운다. 나중에 유료 API로 전환해도 라우터·UI·DB 코드는 그대로 두고 어댑터만 교체하면 된다.

## 2026-11-30 보강 ① — 학생 할인 Google AI Pro의 실제 진입 경로·한도·`BrainAdapter` 2단계 전환

> 2026-11-30에 `antigravity.google/docs/models`·`/docs/plans`·`/docs/cli/headless`와 `google-gemini/gemini-cli` Discussion #27274를 직접 대조했다. 앞의 설계(원문 패스스루 + 앞단 라우터)는 그대로 유효하고, 이 절은 **무엇으로·얼마나** 호출하는지를 확정한다.

### 1) 진입 경로 — `gemini` CLI가 아니라 `agy` 하나뿐

- 2026-05-19 구글 공지(Discussion #27274)로 터미널 경험이 **`Gemini CLI` → `Antigravity CLI`(`agy`, Go로 작성)** 로 넘어갔다. **2026-06-18부로 `Gemini CLI`는 Google AI Pro·Ultra 및 무료 사용자 요청을 받지 않는다**(Gemini Code Assist IDE 확장·GitHub 연동분도 동일). 기업 라이선스(Gemini Code Assist Standard/Enterprise, Google Cloud)와 **유료 API 키**는 계속 지원된다.
- 따라서 **월 7,300원 학생 할인 Google AI Pro 구독으로 Neon을 쓰는 경로는 `agy` 하나**다. `gemini` CLI를 유료 API 키로 돌리는 것은 구독 세션이 아니라 종량제(입력 $3·출력 $15/1M)다.
- `agy`는 Agent Skills·Hooks·Subagents·Extensions(Antigravity 플러그인)를 그대로 갖는다 — Dryforge 플러그인도 `agy plugin install …/antigravity` 경로를 지원한다([`dryforge-bounded-autonomy`](2026-11-29-dryforge-bounded-autonomy.md)).

### 2) Google AI Pro에서 실제로 열리는 것

공식 모델 표(2026-11-30 확인):

| 모델 | Free·AI Plus | Google AI Pro(유료) | 비고 |
|---|---|---|---|
| `Gemini 4 Neon` | ❌ | ✅ | 새 대화의 기본 모델, 컨텍스트 최대 **512K** |
| `Gemini 4 Carbon` · `Gemini 4 Argon` | ❌ | ✅ | |
| `Gemini 4 Hydrogen` | ✅ | ✅ | 실행(executor) 기본값, 무료 플랜의 기본 모델 |
| `Orchestrator` | ❌ | ✅ | 플래너 기본 Neon + 실행기 기본 Hydrogen |

- **추론 강도**: `low` · `medium`(기본) · `high` · `Extra`. CLI에서는 `low`/`medium`/`high`/`xhigh`이고 `--model gemini-4-neon-xhigh` 또는 `--effort xhigh`처럼 준다.
- **체험(trial) 주의 — 결제 전에 확인할 것**: 공식 표의 Neon·Carbon·Argon·Orchestrator에는 † 표시가 붙고, 주석은 "**유료 Google AI Pro 플랜 또는 자격 있는 프리미엄 기기 동봉 체험**에서 사용 가능"이다. `Plans` 문서도 "일반 무료·프로모션 체험 구독자는 유료 Pro와 다른 자격(더 낮은 쿼터, Hydrogen 등 일부 모델만)"이라고 적는다. → **학생 할인이 체험으로 시작되면 Neon이 안 보일 수 있으니**, 구독 상태가 '유료(paid)'인지 먼저 확인한다.
- **`Orchestrator`는 앞단 라우터와 층이 다르다**: 프롬프트를 한 번 분류해 한 모델로 보내는 라우터가 아니라, 한 대화 안에서 플래너(Neon)가 계획·검토하고 실행기(Hydrogen)가 검색·편집·빌드·테스트를 하는 **두 모델 협업 모드**다. "대시보드 → (파이썬) 라우터 → Neon 세션" 구조를 대체하지 않고, **Neon 세션 안에서 토큰을 아끼는 옵션**으로 본다.
- **모델 은퇴 주의(2026-11-30부)**: `Gemini 4 Argon` · `Gemini 3.8 Flash` · `GPT-OSS-120b` · `Claude 4.6` 계열이 이날자로 빠진다. **`--model`·모델 ID를 코드에 하드코딩하지 말고 설정값으로 두고, 그날 `agy --help`와 모델 선택창에서 실제 이름을 확인**해 쓴다.

### 3) 한도(Quota) 구조 — 2중이고, Neon은 Gemini 풀을 나눠 쓴다

- 공식 `Plans` 문서: Ultra는 "5시간마다 갱신되는 최대 쿼터 + 최고 주간 한도", **유료 Pro는 "5시간마다 갱신되는 넉넉한 쿼터(주간 한도에 닿을 때까지) + 더 높은 주간 한도"**. 모델 선택창에 뜨는 **`Weekly Limit Remaining`·`Five Hour Limit Remaining`** 두 줄이 이 구조다.
- **차감은 횟수가 아니라 일한 양**: "rate limits correlate with the amount of work done by the agent" — 단순한 작업은 프롬프트를 더 받고, 복잡한 작업은 쿼터를 더 먹는다. 그래서 "프롬프트 N회"로 셀 수 없다.
- **풀 분리**: Neon·Carbon·Argon은 **shared Gemini quota** 안에서 Hydrogen과 한도를 나눠 쓴다(Neon이 따로 우대받지 않는다). **Claude·GPT 계열은 별도 풀**이다. → **무거운 코딩을 Claude Code(Claude 풀)에 넘기면 Gemini 쿼터는 줄지 않는다**는 뜻이라, Phase 2·3의 역할 분담(Neon은 판단, Claude Code는 구현)이 한도 면에서도 맞다.
- **남은 양 확인**: 모델 선택창과 Settings 페이지(모델별 baseline 쿼터 사용량). 대화형 CLI의 `/usage`·`/quota`도 안내되지만 **버전에 따라 이름이 다를 수 있으니 `agy --help`로 한 번 확인**한다.
- **초과분은 기본으로 막아 둔다**: Pro·Ultra는 AI 크레딧(또는 1회성 프로모션 크레딧)으로 baseline 너머를 쓸 수 있고, Settings의 `AI Credit Overages`가 `Never`/`Always`다. **`Never`면 한도가 바닥나도 결제가 자동으로 나가지 않는다** — 자동화에는 `Never`가 기본값이어야 한다.
- **공식 수치 비공개**: 용량 기반이라 주간 한도의 절대 토큰·달러 값은 공식 문서에 없다. 커뮤니티의 "주간 API 환산 약 $520"은 **비공식 추정**이므로 계획 근거로 쓰지 않는다.
- **운영 결론**: 앞단 무료 Groq 라우터로 잡무를 쳐내고 **Neon은 `medium` 위주로 "무엇을 누구에게 시킬지" 판단에만** 쓴다. `Neon high/xhigh`로 무거운 코딩을 직접 돌리면 주간 한도가 며칠 만에 닳는다는 사용자 후기가 많다(체감값, 비공식).

### 4) 호출 방법 — `LocalSessionAdapter`가 실제로 부를 명령

`agy`는 헤드리스(print) 모드를 공식 지원한다. `control-room` 백엔드는 이걸 서브프로세스로 부르고 **stdout만** 응답으로 쓴다(진단·인증 안내는 stderr로 가서 원문이 오염되지 않는다).

| 목적 | 명령 | 돌려받는 것 |
|---|---|---|
| 한 번 묻고 끝 | `agy -p "<원문>" --output-format json` | `conversation_id`·`status`·`response`·`usage`(input/output/thinking/cache_read/total)·`duration_seconds` |
| 이어 묻기 | `agy -p "…" --continue` 또는 `--conversation <conversation_id>` | 같은 형태, 기억 유지 |
| 한 프로세스로 여러 턴 | `agy --input-format stream-json --output-format stream-json` (stdin에 `{"event":"user","message":{"content":"…"}}`) | `init` → `step_update`(델타) → 턴마다 `result` |
| 구조 고정 출력 | `--json-schema '{…}'` | `structured_output` (라우터 분류 JSON에도 쓸 수 있다) |
| 모델·강도 | `--model gemini-4-neon` · `--effort medium` | — |

- **지속 세션**: 대시보드는 **`--input-format stream-json` 프로세스 하나를 띄워 두고 턴을 밀어 넣는 방식**이 맞다. 매 턴 새 프로세스를 띄우는 `-p`+`--conversation`보다 기동·워밍업 비용이 없고, "한 세션은 한 번에 한 작업" 제약도 그대로 지킨다.
- **자격증명**: 헤드리스는 **대화형 `agy`로 한 번 로그인해 둔 캐시 자격증명**을 쓴다. 터미널이 없는 곳에서 미인증이면 매달리지 않고 `authentication required`로 끝난다 → **재로그인 필요를 대시보드가 감지해 `결정` 탭에 카드로 띄우는** 처리가 필요하다.
- **MCP 등록**: `agy mcp add [--type stdio|http] [--header "…"] <이름> <명령|URL>`, 확인은 `agy mcp list`/`enable`/`disable`, 대화형은 `/mcp` 패널. 설정 파일은 전역 `~/.gemini/config/mcp_config.json`, 워크스페이스 `.agents/mcp_config.json`(수동 편집)로 알려져 있으나 **공식 MCP 문서 페이지가 이날 열리지 않아 경로는 2차 출처 기준**이다 — `agy mcp list`와 `agy mcp add --help`로 1회 확인한다. **플래그는 이름 앞에 와야 하고**, 인자 순서도 `agy mcp add --help`로 확인한다(문서·블로그가 갈린다).
- **`control-room` 쪽 주의**: `control-room`은 `/mcp`·`/mcp-agenda`를 FastAPI 앱에 얹어 노출하고 에이전트 호출은 **Bearer 토큰**(`bearer_matches`, 토큰 미설정 시 전원 거부)으로 막는다. `agy mcp add --header "Authorization: Bearer …"`로 넣으면 **그 토큰이 `mcp_config.json`에 평문으로 저장**되므로 ① 저장소 밖 경로에만 두고 ② 파일 권한을 좁히고 ③ 재발급 가능한 토큰만 쓴다(셸 변수로 넘겨도 파일에는 확장된 값이 남는다).
- **로컬 전용 경계**: 이 구조는 PC에서 도는 로컬 세션이다. 오라클 리눅스로 옮겨 서버처럼 쓰는 것은 구글 로그인·자격증명 문제로 권하지 않는다(2026-11-29 결론 그대로).

### 5) `BrainAdapter` 2단계 전환 — 지금 갈아끼울 수 있게

```python
# backend/app/brain/base.py (제안)
class BrainAdapter(Protocol):
    name: str
    def ask(self, messages: list[Message], *, tools: list[ToolSpec] | None,
            session_id: str | None, model: str, effort: str) -> BrainReply: ...
    def stream(self, messages, *, tools=None, session_id=None, ...) -> Iterator[BrainChunk]: ...
    def close(self) -> None: ...
```

- **1단계(현재) `LocalSessionAdapter`**: 위 `agy` 헤드리스 세션을 서브프로세스로 잡고 원문을 그대로 넣어 `response`를 그대로 돌려준다. `conversation_id`를 `session_id`로 저장해 이어 붙인다.
- **2단계(추후) `OfficialNeonAdapter`**: 구글이 구독 OAuth/연동 API를 공식 지원하면 **이 구현체만** 추가한다. **UI·DB·`/mcp`·Groq 라우터·`결정` 탭 코드는 한 줄도 바뀌지 않아야 한다** — 그래서 1단계부터 `agy`의 명령·플래그·출력 파싱을 전부 `BrainAdapter` 뒤에 가둔다.
- **계약(공통 테스트)**: ① 응답 패스스루(사용자 원문과 `response`가 왜곡 없이 대응) ② 한도 소진·인증 실패를 **구조화된 오류**로 올림(조용히 다른 모델로 바꿔 답하지 않음 — 라우터가 결정) ③ `session_id` 없이도 동작 ④ 스트리밍 델타 순서 보존. 이 4개를 어댑터 공통 테스트로 두면 구현체 교체가 안전하다.
- **기억 연결**: 매 턴 요약 1줄을 `control-room` DB에 남긴다. **2026-12-01 수정**: 새 세션에 요약을 시스템 프롬프트로 주입하지 않고, `agy`가 `control-room` `/mcp`의 읽기 도구로 최근 요약을 스스로 읽게 한다(바깥 시스템 프롬프트 주입은 개정 약관의 '원본 모델 프록시' 쪽에 가깝다 — [`Antigravity 약관 6조 개정`](2026-12-01-antigravity-terms-update.md)).

### 6) 프라이버시 — "구독이니 안전하다"고 말하면 안 되는 부분

- **Gemini 앱**(개인 Google 계정)은 Google `Gemini Apps Privacy Hub`(2026-12-02 갱신, Privacy Notice 2026-11-16) 기준으로, 데이터를 "Maintain and improve our services" 목적으로 쓰고 "These uses extend to the generative AI models…"라고 적는다. **유료 Pro 예외 조항이 없고**, 일부는 사람 검토자가 본다. 대신 2026-11-16 업데이트로 **기록 보관(History)과 학습 사용(chat content incl. text & attachments) 설정이 분리**되어, 기록을 유지하면서 학습만 끄는 선택이 생겼다.
- **학습 제외가 명시된 쪽**은 Workspace(회사·학교) 데이터와 **유료 API 키**다. 즉 "구독 세션이라 프라이버시가 안전"이 아니라 **"API 키가 아니라서 종량 과금이 없다"** 가 정확한 차이다.
- **`agy`(Antigravity CLI)로 주고받는 코드·프롬프트의 학습 사용 여부는 공식 문서에서 확인하지 못했다(미확인)**. 사적인 문서·민감 코드를 넣을 때는 이 점을 전제로 다룬다.

## 2026-11-30 보강 ② — 3단 라우팅·에스컬레이션 (Python 하드룰 → Groq 라벨 → 자동 넘김)

> 2026-11-30에 확정한 내용. 위의 "앞단 라우터"를 **프롬프트 지시가 아니라 코드 계약**으로 고정한 것이다. 프롬프트에 "잡무는 네가 하고 복잡한 건 Neon에 넘겨"라고 적어 두면 ① Groq이 원문을 요약·의역해 넘기거나 ② "이 정도는 내가 하겠다"며 임의로 처리해 버릴 수 있다. 그래서 **원문 전달과 최종 문단속은 Python 코드가 쥐고, 유연한 예외 판단만 Groq에 맡긴다.**

### 왜 3단인가 — 각 층이 막는 사고

| 층 | 막는 사고 | 누가 판단 | 권한 |
|---|---|---|---|
| **1차 코드 하드룰** | 확실한 고위험 입력이 분류기로 새는 것 | Python `if` | 원문 그대로 `agy` 직행 |
| **2차 Groq 분류** | "겉보기엔 단순하지만 문맥상 복잡한" 예외를 코드가 놓치는 것 | Groq | **라벨 1개만** 반환(전달·재작성 권한 없음) |
| **3차 에스컬레이션** | `simple`로 받았는데 실제로는 못 푸는 경우(도구 부족·예외) | 처리 모델이 신호만 냄 | Python이 보관 원문을 Neon으로 재전송 |

### 1차 · Python 하드 룰 (무조건 직행 — Groq에게 묻지 않음)

- **`/neon` 접두어**와 대시보드의 "Neon 직통" 토글.
- **코드 수정·파일 쓰기·일정 쓰기·삭제·결제·외부 발송** 같은 고위험·복잡 키워드.
- **바로 직전 턴이 Neon이었던 경우** — 대화 연속성. 같은 맥락을 무료 모델에 끊어 주면 세션 기억이 끊긴다.
- 그 밖에 사용자가 정한 고정 목록. 목록은 코드의 **설정값(JSON·상수)**으로 두고, 키워드만 늘려도 라우터 로직은 건드리지 않는다.
- 걸린 경우 로그에 `route=neon`, `by=hard_rule:<규칙 이름>`을 남긴다(어느 규칙이 잡았는지 모르면 오탐을 못 고친다).

### 2차 · Groq 문맥 분류 (라벨만 반환, 전달 금지)

- 1차에 안 걸린 **자연어·문맥 예외**만 Groq이 읽고 **`{"route": "simple" | "neon"}` 한 줄**만 돌려준다. 스키마는 `agy`의 `--json-schema` 또는 Groq의 JSON mode로 고정한다.
- **Groq에게는 원문을 다시 쓰거나 넘길 권한을 주지 않는다.** Python 백엔드가 입력 원문을 `raw_input`으로 보관하고 있다가, `neon`이면 **그 원문 그대로** `agy`(Neon)에 패스스루한다.
- `simple`이면 **Groq의 무료 모델**(모델명·한도는 설정값으로 두고 그날 `console.groq.com`에서 확인) 또는 `gemini-4-hydrogen` 무료 티어가 직접 답하고, 대시보드에는 "무료 모델이 처리했다"는 표시를 붙인다.
- **라벨은 2값으로 줄인다**: 앞 절의 `groq|hydrogen|neon` 구분 중 `groq|hydrogen`은 "simple 안에서 어느 무료 모델이 답할지"의 문제이므로 백엔드가 정하고, 분류기에는 `simple`/`neon`만 묻는다.
- 분류 입력에는 **원문 한 턴만** 넣고 대화 전체를 넣지 않는다(토큰·지연·유출 최소화). `reason` 한 줄을 로그에 남겨 오판을 나중에 재현할 수 있게 한다.

### 3차 · 자동 에스컬레이션 + UI 버튼 (오판 복구)

- Groq이 `simple`로 넘겨받아 처리하던 중 **도구가 부족하거나 예외**가 나면, 억지로 추측·생성하지 않고 **`escalate: true` 신호만** 반환한다.
- Python 코드가 보관 중이던 **원문을 즉시 Neon으로 재전송**하고, 대시보드 응답에는 "Neon으로 넘겼다"는 상태를 표시한다.
- 대시보드 응답 하단에 **`[Neon으로 다시 묻기]`** 버튼 — 사용자가 1클릭으로 같은 원문을 Neon에 재질의한다. 자동 판정이 `simple`로 잘못 내려갔을 때의 마지막 복구 수단이다.
- **주의(설계 유의)**: 이미 도구 쓰기(일정 등록·파일 수정)가 실행된 턴을 에스컬레이션하면 같은 작업이 두 번 실행될 수 있다. 그래서 ① 쓰기 도구는 1차 하드룰로 애초에 Neon에 보내고 ② 부득이 재전송할 때는 `retry_of`/`input_id`를 붙여 중복 실행을 감지하게 한다.

### 라우팅 응답 계약(제안)

```json
{
  "route": "neon",
  "by": "slash_neon | write_keyword | prev_turn_neon | groq",
  "reason": "한 줄"
}
```

- 처리 응답에는 `escalate: true`와 `escalate_reason`을 붙여 올린다. 백엔드는 이 신호를 받으면 **새 판단 없이** 원문 재전송만 한다.
- 로그 필수 항목: `input_id`, `route`, `by`, `reason`, 처리 모델명, `escalate`, `escalate_reason`, 소요 시간. **한도 소진 폴백(구조화된 오류)과 에스컬레이션은 서로 다른 사건**이므로 로그에서 구분한다.
- 이 구조는 `BrainAdapter` 계약 4종(패스스루·오류 승격·세션 없이 동작·스트리밍 순서) 위에 얹힌다 — 라우터는 어댑터를 모르고, 어댑터는 라우터를 모른다.

## 참고 링크

- 모델 스펙·가격·무료 티어: [`Gemini 4 Neon / Hydrogen`](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md)
- 2026-11-30 보강 원문: https://antigravity.google/docs/models · https://antigravity.google/docs/plans · https://antigravity.google/docs/cli/headless · https://github.com/google-gemini/gemini-cli/discussions/27274 · https://support.google.com/gemini/answer/13594961
- 전체 적용 순서: [`에이전트 환경 통합 로드맵(Phase 0~4)`](2026-11-30-agent-architecture-roadmap.md)
- 관제 앱·세션 층위: [`Orca`](2026-11-29-orca.md)
- 구독 세션으로 위임하는 선례: [`Hermes에 Claude Code를 OAuth로 붙이기`](2026-11-28-hermes-claude-code-oauth.md)
- 무료 모델 한도(Groq·Hydrogen): [`무료 LLM 3종 비교`](../03-models-and-apis/2026-11-29-free-llm-compare.md)
- https://aistudio.google.com
- https://console.groq.com
- https://github.com/StablyAI/orca
- 대안 작업대·1차 전략: [`herdr · Orca 비교와 1차 전략`](2026-11-29-herdr-and-orca-strategy.md) — 서버·구독제 CLI 오케스트레이션 구조와 "1차는 `herdr`만" 결정

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) — Neon 단가와 '무료 API 티어 없음'이 이 우회 설계의 전제
- 🤝 함께 쓰기 (0.7): [Orca(오르카) — 여러 CLI 에이전트를 한 화면에서 병렬 실행하는 관제 앱](2026-11-29-orca.md) — 세션을 띄우고 호출하는 실행 주체
- 🤝 함께 쓰기 (0.7): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — Groq 라우터 모델의 무료 한도·품질 근거

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 2 두뇌·라우팅 설계의 원문
- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [headroom — LLM에 보내기 전 긴 로그·JSON을 가역 압축 (Neon $10 API · Hermes 적용)](2026-11-30-headroom-token-compression.md) — Neon API 단가·$10 크레딧·앞단 라우터 구조가 이 문서의 적용 전제
- 🤝 이 문서와 함께 쓰기 (0.9): [멀티에이전트 오케스트레이션 — 토폴로지·조정·재개·프로토콜·팬아웃·프레임워크](../00-threads-inbox/2026-12-02-multi-agent-orchestration-topology.md) — 3단 라우팅의 비용·캐시 근거를 붙이는 자리
- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지](2026-12-01-antigravity-terms-update.md) — BrainAdapter·라우터·기억 주입이 개정 약관의 허용선 안에 있는지 확인하는 안전장치
- 🤝 이 문서와 함께 쓰기 (0.8): [모델 라우팅과 캐시 경계 — 모델을 바꾸지 말고 세션을 나눈다, 그리고 '스위치 세금'](../00-threads-inbox/2026-12-02-model-routing-cache-boundary.md) — 3단 라우팅에 '스위치 세금' 계측 필드를 붙이는 자리
- 🤝 이 문서와 함께 쓰기 (0.8): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](2026-11-30-claude-7-agent-patterns.md) — 라우터·오케스트레이터 패턴의 현재 구현(3단 라우팅·BrainAdapter)
- 🤝 이 문서와 함께 쓰기 (0.7): [가상 오피스 UI — 서브에이전트를 눈으로 보는 스킬](2026-11-29-agent-office-ui.md) — 대시보드에 얹을 진행 시각화 뷰 후보
- 🤝 이 문서와 함께 쓰기 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](2026-11-30-basic-memory-mcp.md) — Claude 한도 소진 후 agy·Neon으로 넘어갈 때 '작업 맥락'을 들고 가는 통로
- 🤝 이 문서와 함께 쓰기 (0.7): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](2026-12-23-three-ai-universal-harness.md) — `BrainAdapter`·3단 라우팅은 이 글의 '교대 가능한 본부장·한도 자동 폴백'을 이미 일부 구현한 조각
- 🤝 이 문서와 함께 쓰기 (0.5): [지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기](2026-11-30-knowledge-graph-relations.md) — GRAPH.json을 대시보드가 읽어 문서 지도를 그리는 용도

<!-- GRAPH_LINKS_END -->
