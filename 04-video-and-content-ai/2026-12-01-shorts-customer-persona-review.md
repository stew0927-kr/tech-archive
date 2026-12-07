# 판촉 쇼츠 커스토머 페르소나 검수 — 렌더 전·후 2단계 품질 필터 설계

<!-- relations
relations:
  - type: synergy
    target: 2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: 검수 단계를 끼워 넣을 파이프라인 구조와 렌더 비용 기준
  - type: depends_on
    target: ../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md
    weight: 1.0
    note: Stage 2 멀티모달 검수의 모델 선택(무료 hydrogen vs 유료 neon)과 단가 전제
  - type: guards
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.8
    note: 무료 티어는 입력이 학습에 쓰일 수 있다 — 남의 상품 영상을 무료 모델에 올리지 않는 안전선
  - type: synergy
    target: 2026-11-30-claude-shorts-reels-guide.md
    weight: 0.7
    note: 스토리보드 승인처럼 '사람이 마지막에 보는' 자리를 페르소나 검수 뒤에 붙인다
  - type: synergy
    target: ../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md
    weight: 0.6
    note: 평가 결과를 '자동 폐기'가 아니라 '사람에게 올리는 트리거'로 쓰는 승인 게이트 문법
-->

**날짜** 2026-12-01 · **태그** `#shorts` `#shorts-pipeline` `#페르소나` `#커스토머` `#검수` `#멀티모달` `#Gemini` `#적대적프롬프트` `#JSON스키마`

**한 줄** 페르소나 3~5인을 **렌더 전(대본·타임라인)과 렌더 후(mp4)** 두 번, 각각 격리 호출로 돌려 `3초 훅·광고 냄새·가격·CTA`를 JSON 점수와 이탈 타임스탬프로 뽑고 `plan_script → persona_review → revise_or_render` 루프로 묶는다 — 단 그 결과는 **자동 폐기 신호가 아니라 사람에게 올리는 트리거**이고, 5인이 찬성해도 실결제 전환율의 증거는 아니다 · **읽을 때** `profiles/product_promo.yaml`로 물건 소개·판촉 쇼츠를 굴리기 전 검수 단계를 넣을 때, 또는 커뮤니티 `focus-group`·`roast` 계열 스킬을 우리 파이프라인에 붙일 때

## 원본 질문 & 캡처

"프론티어스킬을 알아봐줘. 커스토머를 설정해서 이걸 살지 말지 여러가지 판단하는 기능도 있다고 하는데 여러 기능들을 소개해줘. 지금 나한테 깔려있는지도 봐줘"로 시작해, 이어진 질문이 **"만약 물건소개,판촉 쇼츠를 만들고 커스토머를 설정해서 돌릴 수 있을까?"** 였다. 답으로 ① 대본·기획 단계 ② 완성 영상 단계의 두 지점과 "역할만 주면 AI가 착해서 다 사겠다고 한다"는 함정을 짚었고, 마지막에 "적당히 구상해보고 기술(아카이브)에 저장해줘"로 이 문서가 나왔다.

캡처는 없다(텍스트 질문만). 근거로 쓴 코드는 `stew0927-kr/shorts-pipeline`(비공개)의 `profiles/product_promo.yaml`, `src/models.py`, `src/mcp_bridge/tools.py`, `src/profile.py`, `src/server/store.py`이며 2026-12-01 `main` 기준이다.

## 기술 핵심 요약

### 먼저 짚은 세 가지

1. **AI 커스토머의 기본값은 찬성이다.** 역할과 인구통계만 주면 "좋은 제품이네요, 살 것 같아요"가 나온다. 커뮤니티 스킬들이 하나같이 이 실패를 먼저 지적한다 — `GameOwerMedia/focus`는 *"Most 'ask the AI what users think' prompts return one polite reviewer with twenty names"*, `flo-flo-lenormand/roast`는 *"no flattery, no compliment sandwiches"*를 제1원칙으로 둔다. 그래서 프롬프트의 **기본값을 '안 살 이유부터'로 뒤집는 것**이 설계의 절반이다.
2. **검수 대상은 영상이 아니라 결정이다.** "이 영상 어때?"가 아니라 **살지/넘길지, 몇 초에 넘길지, 무엇이 걸려서 안 사는지**. 결과가 문장이면 아무 데도 못 쓰고, `scene_id`+`field`+`at_s`가 있어야 대본 수정으로 이어진다.
3. **같은 재료로 두 번 보면 안 된다.** 렌더 전에는 텍스트·타임라인만 보이고(훅 길이·가격 표기·주장의 근거), 렌더 후에만 보이는 것(자막이 배경에 묻힘·1.15배속이 급하게 들림·컷이 늘어짐)이 따로 있다. 단계를 나누는 이유는 비용이 아니라 **잡을 수 있는 결함의 종류가 다르기 때문**이다.

### 2단계 검수 파이프라인

```
상품 카드 + 대본(StoryScript)
      │
      ├─[Stage 1] 린트(코드) → 페르소나 패널(LLM, 3~5인 격리) → 집계·게이트
      │        └ 수정(scene_id 단위, 최대 2라운드) → 다시 Stage 1
      ▼
   렌더 (clip_kenburns / papercraft / video_api)
      │  BuildResult.output_path
      ├─[Stage 2] 멀티모달 페르소나 패널 → 이탈 타임스탬프·자막 가독성·음성 톤
      ▼
   포맷 수정(자막 크기·위치, 배속, 컷 길이) → 재렌더  또는  사람 승인 → 발행
```

#### Stage 1 — 대본·기획 검수 (렌더 전)

**입력 팩**(JSON 하나로 고정, 페르소나마다 같은 팩을 준다):

|키|내용|출처|
|---|---|---|
|`product`|상품명·카테고리·정가·할인가·배송비·보증/AS·반품·실사용 후기 1~2개, **단점도 포함**|사람이 채우는 카드(에이전트가 지어내지 않음)|
|`audience`|프로필이 선언한 타깃(연령대·상황)|`profiles/product_promo.yaml`|
|`script`|`scenes[]` — `id`·`narration`·`heading`·`visual`·`duration_hint_s`|`StoryScript.to_dict()`|
|`timeline`|문장별 `start_s`·`end_s`, 씬별 `effective_duration_s`, 총 길이|`TTSSyncResult`(`shorts_tts_sync`)|
|`hook`|선택된 첫 문장 + 후보 3개|`HookChipResult`|
|`price_cta`|화면에 올릴 가격 문구·CTA 문구·조건(쿠폰·기간)|사람|
|`layout`|`max_chars_per_line: 14`·`max_lines: 2`·`subtitle_y: 0.46`·`head_padding_s: 0.15`·`tts speed 1.15`|프로필|

`timeline`을 넣는 게 핵심이다. `shorts_tts_sync`가 문장별 실제 초를 주므로 **영상을 만들기 전에 "0.15~3.0초에 무슨 말이 나가는지"를 정확히 알 수 있다.** 모델에게 "3초 안에 넘길 것 같냐"고 물을 때도 근거가 생긴다.

**먼저 코드로 거르는 린트**(LLM 호출 전, 공짜·결정적):

- 훅: `end_s ≤ 3.0 - head_padding_s`(=2.85초) 안에 끝나는 문장 길이인가. 넘치면 "3초 훅 초과" 경고.
- 자막: 한 문장이 `14자 × 2줄 = 28자`를 넘는 컷 표시(프로필 값이 바뀌면 같이 바뀐다).
- 씬 길이: `duration_hint_s`와 실제 나레이션 길이 차이 ±1.5초 이상이면 컷이 늘어지거나 말이 잘린다.
- 표기: 가격이 정가·할인가·배송비 조건을 모두 갖췄는가, 숫자 표기가 씬마다 같은가.
- 금지 표현: `최고`·`1위`·`100%`·`부작용 없음`·`완치` 같은 문구(플랫폼 심사·표시광고 리스크). 이건 페르소나에게 묻지 않고 코드로 막는다.
- 소재: `blur_original_subtitles: true`인데 `layout.blur_box`(y 0.74~0.92)에 가릴 원어 자막이 실제 소재에 있는가.

린트 결과는 그대로 페르소나 입력에 넣는다("이 대본은 이미 훅 3.2초·자막 31자 초과다"). 단 **린트가 판정한 항목은 모델에게 다시 찾게 하지 않고 "이 결함이 실제로 이탈을 만드는지"만 묻는다** — 코드가 찾는 일과 모델이 판단하는 일을 섞으면 비용만 늘고 재현성이 떨어진다.

**페르소나 패널**(3~5인, 각각 별도 호출). 산출은 아래 §JSON 스키마의 `PersonaReview` 하나. Stage 1의 `verdict`는 `kill_3s`(3초 안에 넘김) / `doubt`(끝까지 보지만 안 산다) / `stay`(끝까지 보고 살 의향) 3값만 쓴다. 중간값을 늘리면 집계가 무의미해진다.

**집계는 평균이 아니라 게이트**다(찬성 4표가 반대 1표를 덮지 않는다):

|조건|판정|다음 동작|
|---|---|---|
|`kill_3s` ≥ 1인|`revise`|`shorts_hook_chips`로 첫 문장 3개 재요청 → 가장 많이 지목된 `fixes[].text` 반영|
|`trust` ≤ 2인 페르소나 ≥ 2명|`revise`|가격 조건·보증·후기 근거를 `scene_02`~`03`에 보강(없는 스펙은 추가 금지)|
|`cta_pull` ≤ 2인 ≥ 2명|`revise`|CTA를 "지금 사라"에서 "총액 얼마·언제 도착" 같은 사실 문장으로|
|`kill_3s` 0명 & 점수 게이트 이상 없음|`pass`|렌더로 넘김|
|2라운드 뒤에도 `kill_3s` ≥ 2인|`escalate`|**자동 폐기 아님.** 사람에게 "이 상품·이 앵글로는 3초를 못 넘긴다"고 올리고 앵글 교체 여부를 묻는다|

수정은 **1라운드에 모아서** 한다(페르소나별 수정을 하나씩 반영하면 대본이 5번 흔들리고 서로 충돌한다). 최대 2라운드, 그 뒤엔 멈춘다.

#### Stage 2 — 완성 영상 검수 (렌더 후)

`BuildResult.output_path`의 `.mp4`를 멀티모달 모델에 넣는다. 38초·1080×1920·CRF 22짜리 판촉 영상은 인라인 조건(**100MB 미만·1분 미만**)을 넉넉히 만족해 업로드 없이 바로 보낼 수 있다(Files API는 100MB+·10분+·재사용 때). 편당 정확한 용량은 첫 렌더에서 확인해 `review.stage2.max_video_mb` 상한으로 박아 둔다.

Gemini 영상 입력에서 확인한 사실(같은 날 공식 문서):

- 기본 **static 모드**: **1fps 프레임 + 오디오(1Kbps, 모노)**, 1초마다 타임스탬프가 붙는다. 빠른 장면 전환은 놓칠 수 있다.
- `processing.fps`(0 초과 24 이하)로 샘플링을 바꾸고, `content_layers`로 `frames`/`audio`/`transcript`를 골라 **그 레이어만 과금**받는다. `start_offset`/`end_offset`으로 구간을 잘라 그 구간만 볼 수 있다.
- **짧은 클립에는 agentic 모드를 쓰지 않는다.** 88% 토큰 절감은 장편 기준이고, 5분 미만·넓은 질문에서는 내부 추론·도구 왕복으로 TTFT와 토큰이 늘 수 있다고 문서가 직접 적는다.
- 한 요청에 영상 1개, 프롬프트는 영상 뒤에. 타임스탬프는 `MM:SS`.

그래서 Stage 2는 **2패스**로 부른다:

1. `content_layers: ["transcript"]`만 지정(프레임을 아예 보내지 않으므로 `fps`는 의미 없음) → 자막·나레이션 텍스트와 초 단위 위치만 싸게 받아 "어디가 늘어지는지" 후보 구간을 잡는다.
2. 후보 구간(보통 `0s~3.5s` 훅 + 이탈 의심 구간)만 `start_offset`/`end_offset` + `fps: 4` + `frames`+`audio`로 확대해 자막 가독성·표정/손동작·음성 톤을 본다.

Stage 2에서만 볼 수 있는 항목(Stage 1 항목을 다시 묻지 않는다):

|항목|보는 법|전형적 결함|
|---|---|---|
|자막 가독성|프레임에서 자막과 배경의 대비, 자막이 제품 위에 겹치는 구간|밝은 상품컷 + 흰 자막 + alpha 70 → 안 읽힘|
|자막 길이/잘림|1초당 글자 수, 줄바꿈, `subtitle_y 0.46` 위치가 썸네일·UI에 가리는지|2줄 초과·문장 중간 잘림|
|컷 템포|씬별 실제 길이 vs `effective_duration_s`, 같은 그림이 3초 이상 정지|`clip_kenburns` 줌 1.12가 약해 정지처럼 보임|
|음성 톤|1.15배속·+15% rate에서 고저·끊김, 강조가 가격에 걸리는지|설명 구간이 빨라 숫자가 안 들림|
|첫 프레임 정보량|0~1초 프레임에 상품이 보이는가, 글자만 있는가|상단 제목 2줄만 있는 인트로|
|오디오 마감|`ducking`(threshold 0.06, ratio 12) 뒤 BGM이 나레이션을 덮는 구간|후반 CTA에서 BGM이 올라옴|

Stage 2의 출력은 대본을 고칠 수 없으므로 `target`이 `render`가 된다 — `{"target": "render", "field": "subtitles.font_size", "text": "62 → 72"}`처럼 **프로필·렌더 파라미터 또는 소재 교체**로만 처방한다. 재렌더는 `clip_kenburns`(FFmpeg)라 API 0원이지만 시간이 들기 때문에, Stage 2 지적은 한 번에 모아 한 번만 재렌더한다.

### 커스토머 페르소나 세트 — `product_promo` 기본 5인

인구통계가 아니라 **사는 방식**으로 나눈다(이게 `bradautomates/focus-group`이 실제 통화록에서 뽑는 방식이고, `josherau`의 "personas > prompts"와 같은 결론이다).

|id|이름|3초에 보는 것|결제 전에 확인하는 것|무시하는 것|
|---|---|---|---|---|
|`value_comparator`|가성비 비교형 직장인(30대 후반)|총액이 얼마인지, 단위 가격|배송비 포함 총액, 최저가, 쿠폰 중복|감성 문구·브랜드 스토리|
|`ad_skeptic`|광고 의심형(20대 후반)|"이거 협찬이지" 냄새|후기 진위, 보증 주체, 과장 표현|리뷰 많은 순위, 조회수|
|`impulse_20s`|충동구매형 자취생(20대 초)|3만원 이하면 일단 멈춤|배송이 언제 오는지 하나|스펙 표·비교표(안 읽음)|
|`researcher`|구매 전 후기 30개 읽는 사람(30대 초)|스펙·AS·반품 정책|환불 조건, 소모품 주기|모델 얼굴·연출|
|`gift_buyer`|선물 구매자(40대)|받는 사람이 좋아할지, 포장|도착 예정일, 교환 가능 여부|본인 취향 비교|

- `value_comparator`·`ad_skeptic`·`impulse_20s`가 **타깃**, `researcher`·`gift_buyer`는 **준타깃**. 상품이 선물성(주방·뷰티 세트)이면 `gift_buyer`를 타깃으로 올리고 `impulse_20s`를 뺀다 — 세트는 상품별로 3~5인을 고르되 **반대 성향 1명은 반드시 포함**(`ad_skeptic`)한다.
- 페르소나는 프롬프트에 즉석으로 쓰지 않고 `personas/product_promo.yaml`에 도시에(dossier)로 적어 둔다: 최근 산 것 3개·안 산 것 3개, 광고를 볼 때 드는 첫 생각, 실패한 구매 1건, 쓰는 말투. 3줄짜리 역할극은 5명이 한 목소리로 수렴한다.

### 적대적 프롬프트 원칙 7개

1. **먼저 죽인다.** "살 이유 3개를 적기 전에 **안 살 이유 3개**를 먼저 적는다."
2. **3초 규칙은 숫자로.** "첫 3초 안에 넘길 것 같으면 `scroll_at_s`를 3.0 이하로 적고 `verdict: kill_3s`. 두루뭉술한 '아쉽다'는 금지."
3. **격리 실행.** 페르소나마다 별도 호출(서브에이전트). 한 채팅에 5명을 두면 앞사람 의견에 맞춰 목소리가 하나로 뭉친다(`laymom/synthetic-focus-group`이 *isolated personas*로 해결한 문제).
4. **반수렴 2라운드.** 1라운드에서 갈린 지점만, 상대 의견을 보여주고 "무엇이 바뀌면 마음이 바뀌는가" 한 줄을 받는다(`bradautomates`: *Round 2 only the contested seats, anti-convergence instruction*). 5명이 다 같으면 페르소나 설정이 실패한 신호다.
5. **처방 없는 지적은 버린다.** 모든 지적에 `target`(scene_id 또는 render)·`field`·대체 문장. "후킹이 약하다"는 결과물이 아니다.
6. **사실 라벨.** 페르소나가 모르는 스펙은 지어내지 말고 `NO_DATA`로 적는다. 페르소나가 말한 수치는 `FACT`(입력 팩에 있음) / `ASSUMPTION`(추론) 라벨을 붙인다(`idea-roaster`의 FACT/ESTIMATE/ASSUMPTION 규칙 차용). 없는 후기·판매량을 만들어내면 그게 그대로 기획으로 돌아온다.
7. **집계에 이름을 남긴다.** "3/5가 반대"는 "대부분 고객이 반대"가 아니다(`GameOwerMedia/focus`: *Counts are not shares*). 리포트에 페르소나별 원문 인용과 표를 남기고, 합성된 한 줄 요약만 사람에게 보여주지 않는다.

### 프롬프트·스키마 초안

시스템 프롬프트(페르소나 1명당 1회, 나머지는 입력 팩이 채운다):

```text
너는 아래 인물이다. 상품을 사려는 사람이고, 마케터가 아니다.
- 이름/상황: {persona.name} — {persona.situation}
- 최근 산 것: {persona.bought} / 안 산 것: {persona.not_bought}
- 광고를 보면 처음 드는 생각: {persona.first_thought}
- 결제 전에 꼭 확인하는 것: {persona.checks}
- 말투: {persona.voice}

규칙:
1. 살 이유를 쓰기 전에 안 살 이유를 최소 3개 쓴다. 칭찬으로 시작하지 않는다.
2. 첫 3초 안에 스크롤을 넘길 것 같으면 verdict=kill_3s, scroll_at_s<=3.0을 적는다.
3. 지적마다 target(씬 id) / field / at_s(초) / 대체 문장을 적는다. 못 쓰겠으면 그 지적을 지운다.
4. 입력에 없는 스펙·가격·후기는 지어내지 않는다. 필요하면 NO_DATA로 적고 objections에 남긴다.
5. 네가 이미 아는 상품 지식(실제 시장가 등)은 쓰지 않는다. 주어진 팩만 본다.
6. 점수는 1~5 정수. 3은 '애매'가 아니라 '평범'이다. 잘 모르면 confidence=low.
7. 출력은 아래 JSON 하나. 코드펜스·설명 금지.
```

출력 스키마(`shorts-pipeline/persona-review@1`, `src/models.py`의 `PersonaReview.to_dict()`가 그대로 낸다):

```json
{
  "schema": "shorts-pipeline/persona-review@1",
  "stage": "script",
  "persona_id": "ad_skeptic",
  "persona_name": "광고 의심형",
  "verdict": "kill_3s",
  "scroll_at_s": 2.4,
  "scores": {"hook_3s": 2, "trust": 2, "price_clarity": 4, "cta_pull": 2, "fit": 5},
  "kill_reasons": ["첫 문장이 '역대급'으로 시작해 협찬 냄새가 난다"],
  "objections": [
    {"at_s": 2.4, "type": "ad_smell", "text": "'역대급'이라고만 하고 근거가 없다", "evidence": "scene_01.narration"}
  ],
  "would_act": {"action": "none", "why": "끝까지 안 봄"},
  "fixes": [
    {"target": "scene_01", "field": "narration", "at_s": 0, "text": "이 컵, 3주 써보고 물때 안 생긴 이유"},
    {"target": "scene_03", "field": "visual", "at_s": 6, "text": "실사용 컷 옆에 보증·반품 표기를 같이 띄운다"}
  ],
  "no_data": ["실사용 후기 원문"],
  "confidence": "medium"
}
```

`objections[].type`은 닫힌 목록으로 둔다(집계가 쉬워진다): `ad_smell` `price_doubt` `no_proof` `boring` `confusing` `cta_weak` `subtitle_unreadable` `audio_off` `mismatch`(화면과 말이 다름). `verdict`는 `kill_3s|doubt|stay`, Stage 2에서만 `skip`(스킵한 구간)을 추가한다.

### 비용

|구간|드는 것|크기|
|---|---|---|
|린트|0원, CPU 밀리초|—|
|Stage 1 패널|텍스트 수천 토큰 × 3~5인|무료 티어로 충분, 2라운드까지 감당|
|Stage 2 패널|38초 mp4 → 1fps 프레임 38장 + 오디오 38초, 후보 구간 4fps|토큰 실측 **미확인**(첫 3편은 `usage_metadata` 기록해서 편당 단가 확정)|
|렌더|`clip_kenburns`는 FFmpeg 로컬 → 0원 / `video_api`로 바꾸면 1편 $1~3(Higgsfield 기준, `2026-11-29-higgsfield-pricing`)|Stage 1이 이 돈을 먼저 아낀다|

Stage 1의 값어치는 "렌더 시간 절약"보다 **유료 I2V 프로필로 바꿨을 때 1편 $1~3을 죽은 대본에 쓰지 않는 것**이다. `product_promo` 기본값(`clip_kenburns`)에서는 렌더가 무료라 절감액이 0에 가깝고, 대신 재렌더 왕복 시간이 줄어든다 — 이 차이를 섞어서 "편당 $3 절약"이라고 쓰면 거짓말이 된다.

### 커뮤니티 스킬에서 가져온 것 / 안 가져온 것

|스킬|가져온 것|안 가져온 것|
|---|---|---|
|`soulfir/focus-group-skill`|6 human + 5 agent 2패널, 가중 합성, Impact/Feasibility 매트릭스|11 에이전트 병렬(우리는 5인이면 충분, 비용·수렴 위험)|
|`GameOwerMedia/focus`|20석 캐스팅 규칙(카테고리 회의론자 필수), *counts and names*, "고객과 이야기하는 것의 대체물 아님"|돈/시장 2방 구조(투자 판단은 우리 일이 아님)|
|`laymom/synthetic-focus-group`|페르소나 **격리**, 승인 게이트, 모든 주장에 라벨, "Synthetic, not evidence"|5단계 진행·30콜(쇼츠 1편에 과함)|
|`bradautomates/focus-group`|**사는 방식으로 아키타입**, 라운드2 반수렴, `NO-DATA` 태그, 인용 은행|통화록 인덱싱(우리에겐 상품 카드가 그 자리)|
|`flo-flo-lenormand/roast`|"먼저 죽인다", verdict 3값, **통과 조건(conditions to pass)**|제품 빌드/말기 판정(우리는 영상 1편 판정)|
|`dipto-thakur/idea-roaster`|FACT/ESTIMATE/ASSUMPTION 라벨, "no data found" 원칙|경쟁사 웹 조사·샤크탱크(쇼츠 검수에 불필요)|

`roast`의 "통과 조건"을 우리 게이트로 옮긴 것이 위 집계표다. `kill`은 **판정**이 아니라 **사람에게 올릴 조건**으로만 쓴다.

### 한계

- **같은 모델이 5역을 한다.** 격리·적대 프롬프트로 수렴을 줄일 뿐 없애지 못한다. 5인이 다 찬성하면 "좋다"가 아니라 "페르소나가 죽었다"로 읽어야 한다.
- **3/5 동의는 대부분 고객이 아니다.** 표본이 아니라 가설이다.
- **플랫폼 알고리즘 노출·실결제 전환율은 대체하지 못한다.** 이 검수는 1차 필터다. 진짜 숫자는 발행 후 조회 유지율(3초/전체)과 장바구니 클릭으로만 나온다.
- **역방향 실패가 있다.** 5인이 죽인 대본이 실제로는 잘 될 수 있다(취향·타이밍·알고리즘). 그래서 자동 폐기를 하지 않는다.
- **한국어 자막·TTS 톤 판단은 모델이 못 보는 부분이 있다.** 1fps 샘플링은 자막 깜빡임·0.1초 잘림을 놓친다. 마지막은 사람 눈·귀로 본다(`2026-11-30-earshot-sfx-guide`와 같은 결론 — "마지막 확인은 내 귀").
- **무료 티어 주의.** Gemini 무료 티어는 **입력이 모델 학습에 쓰일 수 있다**. 남의 상품 영상·미공개 가격표·거래처 소재는 무료 모델에 올리지 않고, 유료 티어(`gemini-4-neon`)나 로컬로 돌린다. 내 상품·공개 소재만 무료 경로.

## 에이전트 적용 방안

### 1) 계약 — `src/models.py`에 4개 추가

이 파일은 "표준 라이브러리만 import, 단계 사이 주고받는 값만" 규칙이므로 검수 결과도 여기 둔다(렌더러·서버·UI·에이전트가 같은 이름을 쓴다).

```python
@dataclass(frozen=True)
class PersonaSpec:  # personas/product_promo.yaml 의 한 칸
    id: str
    name: str
    role: str = "target"          # target | semi | skeptic
    situation: str = ""
    bought: list[str] = field(default_factory=list)
    not_bought: list[str] = field(default_factory=list)
    first_thought: str = ""
    checks: list[str] = field(default_factory=list)
    voice: str = ""


@dataclass
class PersonaReview:  # 페르소나 1명의 판정 (위 JSON과 1:1)
    persona_id: str
    stage: str                    # script | video
    verdict: str                  # kill_3s | doubt | stay | skip
    scroll_at_s: float | None = None
    scores: dict[str, int] = field(default_factory=dict)
    kill_reasons: list[str] = field(default_factory=list)
    objections: list[dict] = field(default_factory=list)
    fixes: list[dict] = field(default_factory=list)
    no_data: list[str] = field(default_factory=list)
    confidence: str = "medium"

    def to_dict(self) -> dict[str, Any]: ...


@dataclass
class PersonaPanelResult:  # 3~5인 묶음 + 집계
    stage: str
    profile: str
    persona_set: str
    reviews: list[PersonaReview] = field(default_factory=list)
    decision: str = "pass"     # pass | revise | escalate
    gates: list[dict] = field(default_factory=list)   # 어떤 규칙이 걸렸는지
    lint: list[dict] = field(default_factory=list)    # 코드 린트 결과
    revision_round: int = 0
    model: str = ""
    cost_tokens: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]: ...
```

`PersonaPanelResult.decision`이 `revise|escalate`일 때만 렌더를 막는다 — 이 판단을 렌더 잡이 아니라 **검수 결과 객체**가 들고 있어야 UI·MCP·CLI가 같은 결론을 본다.

### 2) 프로필 — `review:` 블록과 페르소나 세트

`Profile.raw`가 원본 dict를 그대로 보관하므로 새 최상위 키를 넣어도 기존 로더·렌더러는 깨지지 않는다(`src/profile.py`). `default.yaml`에 기본값을, `product_promo.yaml`에 덮어쓸 값만 적는다.

```yaml
# profiles/product_promo.yaml 에 추가
review:
  enabled: true
  persona_set: product_promo          # personas/product_promo.yaml
  stage1:
    provider: openai_compatible       # 플래너와 같은 공급자 추상화 재사용
    model: gemini-4-hydrogen          # 무료 티어(내 상품만) / 남의 상품은 gemini-4-neon
    max_revision_rounds: 2
    block_on: ["kill_3s_count>=1", "low_trust_count>=2", "lint.banned_phrase"]
  stage2:
    model: gemini-4-hydrogen
    pass1_layers: ["transcript"]
    pass2_clip_s: [0.0, 3.5]          # 훅 구간 확대
    pass2_fps: 4
    require_human_ok: true
```

페르소나는 `personas/product_promo.yaml`에 `PersonaSpec` 목록으로 둔다(프로필과 분리해야 상품군별로 세트를 갈아 끼울 수 있다).

### 3) 실행기 — `src/review/` 새 패키지

|파일|역할|의존|
|---|---|---|
|`lint.py`|타임라인·자막·가격·금지어 검사(순수 함수, 네트워크 없음)|`models`, `profile`|
|`persona.py`|`ReviewProvider`(ABC) + `openai_compatible`/`gemini` 구현, 페르소나별 격리 호출·JSON 파싱·재시도 1회|`planner/contract.py`의 패턴 그대로|
|`prompts.py`|시스템 프롬프트·입력 팩 직렬화|—|
|`aggregate.py`|게이트 표·decision·수정 묶음(`fixes` 병합 규칙)|`models`|
|`video.py`|Stage 2용 mp4 업로드/inline 분기, 구간 2패스|`google-genai`|

플래너(`PlannerProvider.generate_plan`)와 같은 모양으로 `ReviewProvider.review(pack, persona) -> PersonaReview` 하나만 구현하면 공급자를 갈아 끼울 수 있다. `aggregate.py`의 게이트 규칙은 **코드에 두고** 프롬프트에 맡기지 않는다(모델이 "전반적으로 좋습니다"로 뭉개는 것을 막는 자리).

### 4) CLI·MCP

```bash
# Stage 1 (렌더 전)
python -m src.cli review projects/cup/story.json --profile product_promo --stage script \
  --personas product_promo --out projects/cup/reviews
# 결과: projects/cup/reviews/script-20261201T1015.json + 사람용 리포트 .md

# Stage 2 (렌더 후)
python -m src.cli review projects/cup/story.json --stage video \
  --video projects/cup/output/output_ko.mp4 --timeline projects/cup/output/timeline.json
```

- `src/cli.py`의 서브커맨드(`build`·`inspect`·`voices`·`profiles`)에 `review` 하나를 더한다. 결과는 `projects/{id}/reviews/{stage}-{ts}.json`에 남기고, 최신 포인터만 `story.json`의 `meta.review`에 쓴다(`save_render_layout`이 `meta.control_room.render`에 쓰는 방식과 동일 — `story.json`이 단일 진실 공급원이라는 규칙 유지).
- MCP 도구 7번째 `shorts_persona_review`: 입력 `{project_id, stage: "script"|"video", persona_set?, revision_round?}` → `PersonaPanelResult.to_dict()`. `shorts_render_video`에 `require_review: true`(프로필 `review.enabled` 기본)를 두고, 최신 `decision`이 `revise`면 잡을 `blocked`로 마감한다(`EPISODE_STATUS_BLOCKED`가 이미 있으므로 상태 어휘를 늘리지 않는다). 에이전트는 `shorts_update_scene` → `shorts_persona_review` → `shorts_render_video` 순으로 풀어 나간다.

### 5) 루프 — `plan_script → persona_review → revise_or_render`

1. 플래너가 계획서(`shorts-pipeline/plan@1`)를 낸다.
2. `shorts_tts_sync`로 문장 타임코드를 먼저 뽑는다(렌더 없이 초 단위 근거 확보).
3. Stage 1 패널 + 린트 → `revise`면 `fixes`를 `scene_id` 단위로 병합해 `shorts_update_scene` 1회 → 2라운드.
4. `pass`면 `shorts_render_video`.
5. Stage 2 패널 → 렌더 파라미터/소재 지적을 모아 재렌더 1회 → 사람 승인.
6. 검수 리포트 두 장(script/video)을 편에 남긴다. 발행 후 실제 3초 유지율을 같은 파일에 적으면, 그게 다음 편의 `block_on` 임계값을 조정하는 유일한 근거가 된다(지금 임계값은 모두 **잠정**이다).

### 하지 말 것

- 한 프롬프트에 5역을 몰아 넣기(격리 위반 — 수렴해서 전부 찬성으로 나온다).
- `kill`을 자동 폐기로 연결하기. 상품·앵글 교체는 사람 결정이다.
- "전환율 12% 예측" 같은 숫자 산출. 근거가 없다.
- 무료 티어에 남의 상품 영상 올리기(학습 활용).
- 페르소나가 지어낸 스펙을 대본에 반영하기. 없는 보증·후기는 표시광고 리스크다.

## 참고 링크

- Gemini 영상 입력(static/agentic, fps·content_layers·구간 자르기·타임스탬프): https://ai.google.dev/gemini-api/docs/video-understanding
- https://github.com/soulfir/focus-group-skill — 6 human + 5 agent 2패널
- https://github.com/GameOwerMedia/focus — 20석 캐스팅, *counts and names*
- https://github.com/laymom/synthetic-focus-group — 격리 페르소나, 라벨, "Synthetic, not evidence"
- https://github.com/bradautomates/focus-group — 사는 방식으로 아키타입, 라운드2 반수렴
- https://github.com/flo-flo-lenormand/roast — verdict 3값, 통과 조건
- https://github.com/dipto-thakur/idea-roaster — FACT/ESTIMATE/ASSUMPTION 라벨
- https://github.com/josherau/claude-operating-core — "personas > prompts"
- https://github.com/stew0927-kr/shorts-pipeline (비공개) — `profiles/product_promo.yaml`, `src/models.py`, `src/mcp_bridge/tools.py`

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (1.0): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) — Stage 2 멀티모달 검수의 모델 선택(무료 hydrogen vs 유료 neon)과 단가 전제
- 🛡️ 안전장치 (0.8): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — 무료 티어는 입력이 학습에 쓰일 수 있다 — 남의 상품 영상을 무료 모델에 올리지 않는 안전선
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](2026-11-29-papercraft-shorts-pipeline.md) — 검수 단계를 끼워 넣을 파이프라인 구조와 렌더 비용 기준
- 🤝 함께 쓰기 (0.7): [learn.bizni.us 「클로드로 AI 영상 편집기 만들기」 — 폴더 셋·프롬프트 셋으로 릴스 편집](2026-11-30-claude-shorts-reels-guide.md) — 스토리보드 승인처럼 '사람이 마지막에 보는' 자리를 페르소나 검수 뒤에 붙인다
- 🤝 함께 쓰기 (0.6): [Dryforge(드라이포지) — 의도에 묶인 bounded autonomy 하네스, 그리고 훅과의 역할 분리](../01-agents-and-orchestration/2026-11-29-dryforge-bounded-autonomy.md) — 평가 결과를 '자동 폐기'가 아니라 '사람에게 올리는 트리거'로 쓰는 승인 게이트 문법

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [세일즈·CS 자동화 — '사람 냄새'와 AI 표시 의무가 긋는 경계](../00-threads-inbox/2026-12-02-sales-cs-human-touch.md) — '고객이 어떻게 느끼는가'를 게이트로 만드는 같은 발상 — 판촉 콘텐츠 검수와 문장 경계

<!-- GRAPH_LINKS_END -->
