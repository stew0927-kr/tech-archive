# Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-semantic-cache-guards.md
    weight: 0.6
    note: 값·숫자 정확 일치 검사라는 같은 원리를 캐시에 적용한 쪽
  - type: guards
    target: 2026-12-04-done-line-rollback.md
    weight: 0.6
    note: evidence 계약(명령·출력 해시)도 스키마 통과만으로 done이 되지 않게 하는 같은 자리
  - type: depends_on
    target: 2026-12-05-sse-stream-cancel.md
    weight: 0.5
    note: 스트리밍 중에는 스키마 검증이 불가능하다 — 저장 시점을 완료로 미루는 규칙이 필요
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#StructuredOutputs` `#JSONSchema` `#검증` `#Decimal` `#Gemini` `#OpenAI`

**한 줄** 스키마 강제는 **모양**만 맞춘다 — 값이 원문과 맞는지는 아무도 보장하지 않는다. 두 회사 문서 모두 "값은 애플리케이션에서 검증하라"고 명시하며, Gemini는 `minLength`·`maxLength` 같은 제약을 **에러 없이 조용히 제거**한다. 자동 등록 조건은 `형식 통과 AND 원문 대조 통과` · **읽을 때** 모델 출력을 시스템에 자동 등록할 때, "스키마 검증 중" 400이 안 나는데 제약이 안 걸릴 때

## 원본 질문 & 캡처

- **원문**: @jason.jaewon.hur · 2026-10-23(`10/23/26`) · https://www.threads.com/@jason.jaewon.hur/post/De1dIIuieRx

> "AI가 견적서에서 금액을 뽑아 시스템에 넣는다면요? 정해진 칸을 채웠는지와 금액이 맞는지를 따로 확인해요. … 공식 문서는 구조화된 출력이 올바른 JSON 형식이어도 값은 별도로 검증하라고 안내해요. … ① 형식 검사: 금액 칸에 숫자가 들어갔나요? ② 내용 검사: 원문의 금액·통화·부가세 포함 여부와 일치하나요?"

- **보조 원문**
  - @nikitajanockin · 2026-03-28 · https://www.threads.com/@nikitajanockin/post/DWcQLARiLfi — Zod → JSON Schema → `strict:true` → Zod parse. "v1은 `json_object`(그냥 JSON 달라는 부탁)라 필드 누락·타입 오류로 파이프라인이 깨졌다."
  - @gksmth.153 · 2026-11-17 — "입출력을 Pydantic/JSON 스키마로 묶고, 단계 상태를 코드로 제어. 환각은 코드 단에서 거른다." (게시글의 참고 URL이 무관한 링크라 **인용 신뢰도는 낮게** 본다. 내용은 문서와 일치)
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 4회차 3번(`downloads/threads_20261205_4.md`).

## 기술 핵심 요약

### 세 계층을 분리한다

| 계층 | 무엇을 보장 | 누가 보장 | 실패의 모습 |
|---|---|---|---|
| **형식(스키마)** | 키 존재·타입·enum·필수 필드 | 모델/API의 constrained decoding | 400, refusal, 잘린 응답 |
| **내용(값)** | 단위·통화·부가세·원문 일치·범위 | **내 코드** | 스키마는 통과, 값은 틀림 |
| **정책(계약)** | 필수/선택, `null`과 `""` 구분, 모르는 필드 처리, 크기 제한 | **내 코드 + 문서** | 다운스트림에서 터짐 |

**정형 변환의 계약 항목 체크리스트**: ① 소비자 ② 정확한 필드명 ③ 의미 ④ 출처 ⑤ 필수/선택 ⑥ **모르는 값일 때의 표현**(`null` / `""` / `[]` / `0` / 필드 없음 — 넷은 서로 다르다) ⑦ 크기 제한 ⑧ 호환성.

### Gemini 문서에서 확인

- 요청: `response_format={"type":"text","mime_type":"application/json","schema": …}`. REST는 JSON Schema, SDK는 Pydantic/Zod.
- 지원 범위: **JSON Schema의 부분집합** — `string/number/integer/boolean/object/array/null`, `enum`, `format`, `minimum/maximum`, `items/prefixItems`, `minItems/maxItems`, `additionalProperties`.
- **강제되지 않는 제약**: `minLength`, `maxLength`, `minProperties`, `maxProperties`, `uniqueItems`, `contains`, `minContains`, `maxContains` — **문법 엔진이 강제하지 않고 요청 정규화 단계에서 조용히 제거된다(400도 아니다)**. Pydantic `Field(min_length=…)`나 Zod `.min()`이 자동 생성한 제약이 여기 해당.
- 복잡한 스키마: 상태 머신 한도 초과 시 `400 INVALID_ARGUMENT`.
- **공식 권고**: "출력이 문법적으로 올바른 JSON이어도 **값은 항상 애플리케이션에서 검증**하라" + "스키마를 준수하지만 **의미적으로 틀린** 출력에 대한 오류 처리를 구현하라".
- 스트리밍: 청크가 **유효한 partial JSON**이고 이어 붙이면 최종 객체.

### OpenAI 문서에서 확인

- Structured Outputs는 **"완료된(complete), 거부가 아닌(non-refusal)" 출력**만 스키마에 묶는다. 거부·불완전 응답·API 오류는 **내가 처리**.
- "**애플리케이션은 스키마가 표현하지 못하는 비즈니스 규칙을 검증**해야 한다."
- 이점: 스키마 준수 · **거부(refusal)를 프로그래밍적으로 감지** · 프롬프트를 강하게 쓸 필요 없음.
- `additionalProperties:false` + `strict:true`가 기본형 — **스키마 밖 필드를 닫는다**.

### 원문과 문서가 다른 점 / 주의

1. **"구조화 출력이면 안전하다"는 오해를 만든다.** 두 회사 문서 모두 값 검증을 명시한다.
2. **조용한 제거가 가장 위험하다.** 나는 `min_length=10`을 적었다고 믿는데 실제로는 아무도 안 본다.
3. **`strict` 모드는 표현력의 대가** — `additionalProperties:false`·모든 필드 `required`를 지켜야 하고 어기면 API가 거부.
4. **스트리밍 중에는 스키마 검증이 불가능** — 부분 JSON이라 완료를 기다려야 한다.

## 에이전트 적용 방안

**3단 게이트**

| 단계 | 검사 | 실패 시 |
|---|---|---|
| 1. 형식 | 필수 키·타입·enum·`additionalProperties` | 재시도 1회(프롬프트에 오류 첨부) → 실패면 `blocked` |
| 2. 내용 | 숫자·통화·단위 정규화 후 **원문 대조**, 범위(0≤x≤1e9), 날짜 형식 | **자동 등록 금지**, 사람 확인 큐 |
| 3. 계약 | `null`/`""`/`0` 구분, 모르는 필드 정책, 길이 | 다운스트림 assert |

**stdlib 검증기(★4, 100줄 남짓)** — 필요한 검증은 JSON Schema 전체가 아니다. 실제로 쓰는 키워드는 `type/required/enum/pattern/additionalProperties/minItems/maxItems/minimum/maximum` 정도이고, `json` + 재귀 함수면 된다(`jsonschema`는 표준 라이브러리가 **아니다**). 금액은 `decimal.Decimal`, 원문 대조는 문자열 정규화 + 정규식.

**가장 중요한 함정 — 단위 배수(만/억).** `금액: 100` vs 원문 "100만원"을 둘 다 통과시키는 검사기는 검사기가 아니다.

```python
from decimal import Decimal, InvalidOperation
import re

_MAG = {"천": 10**3, "만": 10**4, "억": 10**8, "조": 10**12}

def same_amount(extracted: str, source_text: str) -> bool:
    try:
        want = Decimal(re.sub(r"[,\s원₩]", "", extracted))
    except (InvalidOperation, TypeError):
        return False
    for m in re.finditer(r"([\d,]+(?:\.\d+)?)\s*(만|억|조|천)?", source_text):
        try:
            num = Decimal(m.group(1).replace(",", ""))
        except InvalidOperation:
            continue
        if m.group(2):
            num *= _MAG[m.group(2)]      # ← 이 한 줄이 '100만원' 사고를 막는다
        if num == want:
            return True
    return False
```

**shorts-pipeline — 대본 JSON** — `scenes[].duration_sec` 합 = 목표 길이 ±2초, `text` 비어 있지 않음, `speaker` enum, 장면 수 3~12. 형식은 스키마, **합계·중복 문장은 코드**. 실패하면 렌더를 시작하지 않는다(비용이 드는 단계 앞에서 막는다).

**morning-radar — 브리핑의 숫자** — "환율 1,3xx원" 같은 사실은 **원문 문자열에 그 숫자가 있는지** 확인. 없으면 문장을 버리고 `(미확인)`으로 대체.

**control-room — evidence 계약** — `{cmd, exit_code, stdout_sha256, artifact_path}`를 갖는지 검사. 스키마 통과만으로 `done`이 되지 않게.

**하지 말 것** — `minLength` 같은 미강제 제약에 의존하기, 부분 JSON을 그대로 DB에 저장하기, 모델의 "확인했습니다"를 값 검증으로 인정하기.

## 참고 링크

- 원문 — https://www.threads.com/@jason.jaewon.hur/post/De1dIIuieRx
- Gemini 구조화 출력 — https://ai.google.dev/gemini-api/docs/structured-output
- OpenAI Structured Outputs — https://developers.openai.com/api/docs/guides/structured-outputs
- 이 아카이브의 연결 문서 — [semantic-cache-guards](2026-12-05-semantic-cache-guards.md) · [done-line-rollback](2026-12-04-done-line-rollback.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.6): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — evidence 계약(명령·출력 해시)도 스키마 통과만으로 done이 되지 않게 하는 같은 자리
- 🤝 함께 쓰기 (0.6): [의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75](2026-12-05-semantic-cache-guards.md) — 값·숫자 정확 일치 검사라는 같은 원리를 캐시에 적용한 쪽
- 🔗 필수 선행 (0.5): [스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다](2026-12-05-sse-stream-cancel.md) — 스트리밍 중에는 스키마 검증이 불가능하다 — 저장 시점을 완료로 미루는 규칙이 필요

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가](2026-12-05-context-compression-llmlingua.md) — 압축이 수치·고유명사를 뭉개므로 값 대조가 뒷단에 있어야 한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [Scrapling — 사이트가 바뀌어도 요소를 다시 찾는다, 다만 "복구"만 가져온다](2026-12-05-scrapling-adaptive-selectors.md) — 적응형 매칭은 엉뚱한 값을 조용히 긁는다 — 값 검증이 뒤에 있어야 한다
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다](2026-12-05-sse-stream-cancel.md) — 부분 JSON은 '아직 검증할 수 없는 상태' — 저장 시점을 완료로 미룬다
- 🤝 이 문서와 함께 쓰기 (0.6): [의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75](2026-12-05-semantic-cache-guards.md) — 값 대조를 별도 함수로 빼는 원리가 같다 — 숫자·날짜 정확 일치 검사
- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 수집 갈래의 정본 — 형식 통과와 값 대조의 분리

<!-- GRAPH_LINKS_END -->
