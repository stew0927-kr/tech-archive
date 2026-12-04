# 의미 캐시는 "정답률"로 재라 — 610히트 중 39건 오답과 부정 반전 74/75

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-prompt-prefix-cache-contract.md
    weight: 0.7
    note: 접두사 캐시는 '같은 요청', 의미 캐시는 '비슷한 질문' — 후자만 값·부정 가드가 필요하다
  - type: alternative
    target: ../00-threads-inbox/2026-12-02-compaction-policy-folding.md
    weight: 0.4
    note: 둘 다 토큰을 아끼지만 이 문서는 '틀린 답을 재사용하는 실패 모드'를 다룬다
  - type: synergy
    target: 2026-12-05-structured-output-value-check.md
    weight: 0.6
    note: 값 대조를 별도 함수로 빼는 원리가 같다 — 숫자·날짜 정확 일치 검사
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#의미캐시` `#오답률` `#임베딩` `#가드` `#토큰절감` `#Actian`

**한 줄** 캐시 히트율이 높아도 **틀린 답을 자신 있게** 돌려줄 수 있다 — 유사도 0.80에서 610히트 중 39건(6.4%) 오답, 부정 반전 75쌍 중 74쌍 오매칭, `$250`과 `$2,500`을 96.2% 유사도로 혼동. 임계값을 올리는 대신 **값·부정·테넌트·신선도 4개 규칙 가드**를 앞단에 둔다 · **읽을 때** 의미 캐시·시맨틱 검색·FAQ 재사용을 도입하기 전, "캐시 히트율이 올랐다"는 보고를 판단할 때

## 원본 질문 & 캡처

- **원문**: @alwayspriyesh · 2026-11-17(Threads 표기, UTC 미확인) · [1/2](https://www.threads.com/@alwayspriyesh/post/Df1rXrWDTXZ) · [2/2](https://www.threads.com/@alwayspriyesh/post/Df1rXsxDUXN)
- **참여(관찰 시점)**: 1/2 좋아요 1·답글 1, 2/2 좋아요 1(프로필 목록 관찰 시점)
- **본문 요지**

> "Your AI app can have a high cache hit rate and still give users completely wrong answers. • 39 out of 610 cache hits returned wrong answers. • 74 out of 75 questions with opposite meanings were incorrectly matched. • The cache confused $250 with $2,500 at 96.2% similarity."
>
> (2/2) "Check for changes in meaning, numbers, and dates. • Prevent cached answers from being shared across unrelated customers. • Remove outdated cached responses. • Measure incorrect cache hits alongside cost savings. … A faster AI application isn't necessarily a more reliable one."

- 2/2가 직접 인용한 1차 출처: Actian 블로그, "Stop Trusting Your Cache Hit Rate. 7 Tests Show Why."(2026-11-13)
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 1회차 2번(`downloads/threads_20261205_1.md`).

## 기술 핵심 요약

### 1차 실험(Actian) 대조 — 게시글 수치는 모두 일치, 게시글에 없는 값이 더 중요하다

| 게시글 수치 | 1차 자료의 값 | 판정 |
|---|---|---|
| 610히트 중 39건 오답 | 유사도 0.80에서 조회 770건 중 610히트, 그중 39건 오답 → **FPR 6.4%** | ✅ |
| 부정 반전 75쌍 중 74쌍 | **98.7%** 오매칭. "Should I cancel my card?" ↔ "Should I not cancel my card?" 유사도 0.990 | ✅ |
| `$250` vs `$2,500`, 96.2% | "Set my daily card limit to $2,500" ↔ "…to $250" **0.962** | ✅ |
| (게시글에 없음) 테넌트 | 필터 없이는 610히트 중 **425건(69.7%) 오답**, 그중 409건이 테넌트 경계를 넘음 | ✅ 추가 |
| (게시글에 없음) 임계값으로 해결? | 0.83으로 올리면 FPR 4.8%·히트율 70.1%. 그러나 부정은 0.99까지 올려도 95% 이상 오류, 값 변경은 **0.97**이 필요해 패러프레이즈 적중률이 95.5%→13.6%로 붕괴 | ✅ 추가 |
| (게시글에 없음) 실효 가드 | 부정어 존재 여부만 비교해 부정 오답 98.7%→**4.0%**(패러프레이즈 72.1% 유지). 숫자·날짜 **정확 일치** 검사로 값 오답 전부 차단(패러프레이즈 95.5% 유지) | ✅ 추가 |
| (게시글에 없음) 신선도 | 77개 intent 중 15개를 "원천 변경"으로 바꾸자 FPR 24.9%. 무효화 후 11.4% | ✅ 추가 |

**실험 조건이 결론만큼 중요하다**: Banking77에서 3,075문항 저장 + 770문항 조회, `sentence-transformers/all-MiniLM-L6-v2`, 코사인 유사도. 테넌트·원천 변경은 **모의**, 부정·숫자 쌍은 **템플릿 생성**. 즉 "실패 모드가 어떻게 나타나는가"의 증거이지, "운영 환경 오답률이 6.4%다"는 예측이 아니다.

### 핵심 원리 — 유사도는 후보 검색에만, 재사용 결정은 규칙이

1. **값 가드** — 두 질의의 숫자·날짜·통화·단위 토큰 집합이 **정확히 같지 않으면** 히트 거부.
2. **부정 가드** — 한쪽에만 부정 표지(not, no, -지 말, 안, 못)가 있으면 거부.
3. **경계 가드** — `tenant_id`·`user_id`·`doc_version`을 캐시 키의 **필수 파티션**으로.
4. **신선도 가드** — 원천 문서 해시·버전을 저장하고, 바뀌면 참조 항목 무효화(TTL은 보조).

지표도 바꾼다: 히트율 옆에 **오답 히트율(FPR)**을 나란히 둔다. `net_saving = saved_calls × cost_call − wrong_hits × cost_wrong_answer`.

### 한계·미확인

1. 값 가드는 "fifty dollars"와 "$50"을 다르게 본다(오탐). 부정 가드는 우회적 부정("해지하지 않는 방법")을 놓친다 — 1차 자료 저자도 명시.
2. 임베딩 모델·데이터셋이 다르면 수치가 달라진다 → **자기 질의셋으로 임계값 캘리브레이션** 필요(0.83은 그들의 데이터 기준).
3. 고위험 intent에 소형 모델 검증기를 붙이는 선택지는 미검증 — 1차 실험에서 검증기가 좋은 히트도 26.6% 거부했다.
4. **한국어 성능은 미측정.** Actian 실험은 영어 Banking77이다. 조사 노트도 "한국어에서 부정·숫자 가드의 오탐률은 미측정"으로 남겼다.

## 에이전트 적용 방안

**control-room** — 의미 캐시를 아직 쓰지 않는다면, **도입 전에 가드 레이어부터** 만든다. 나중에 캐시를 붙일 때 기본값이 안전해진다.

```python
import re, unicodedata
NEG = re.compile(r"\b(not|no|never|without|except)\b|않|안\s|못|말", re.I)
NUM = re.compile(r"\d[\d,\.]*")
DATE = re.compile(r"\d{1,4}[-/.월]\s?\d{1,2}[-/.일]?|\d{4}년", re.I)

def signature(s: str):
    s = unicodedata.normalize("NFKC", s).lower()
    return {"nums": tuple(sorted(x.replace(",", "") for x in NUM.findall(s))),
            "dates": tuple(sorted(DATE.findall(s))),
            "neg": bool(NEG.search(s))}

def may_reuse(q, cached, *, same_tenant, source_version_ok):
    if not same_tenant: return False, "tenant-boundary"
    if not source_version_ok: return False, "stale-source"
    a, b = signature(q), signature(cached)
    if a["nums"] != b["nums"]: return False, "value-changed"
    if a["dates"] != b["dates"]: return False, "date-changed"
    if a["neg"] != b["neg"]: return False, "negation-flip"
    return True, "ok"
```

**morning-radar / 브리핑 재사용** — "어제 브리핑에서 오늘 답을 재사용"하는 형태는 **날짜 가드가 곧 신선도 가드**다. 날짜 토큰이 다르면 재사용하지 않는 것만으로 사고 대부분이 막힌다.

**판단 기준** — 절감이 목적이면 `net_saving`을 계산하고, **재문의·오답 건수를 최소한 건수로라도** 잡아야 의사결정이 된다. "히트율 90%"는 그 자체로 성과가 아니다.

**하지 말 것** — 임계값 하나(0.85 등)로 안전을 확보하려는 설계. 1차 실험이 보여준 것은 **임계값으로는 부정·값 변경을 못 막는다**는 것이다.

## 참고 링크

- 원문 — https://www.threads.com/@alwayspriyesh/post/Df1rXrWDTXZ · https://www.threads.com/@alwayspriyesh/post/Df1rXsxDUXN
- 1차 실험 — https://www.actian.com/blog/developer/stop-trusting-your-cache-hit-rate-7-tests-show-why/
- 이 아카이브의 연결 문서 — [prompt-prefix-cache-contract](2026-12-05-prompt-prefix-cache-contract.md) · [structured-output-value-check](2026-12-05-structured-output-value-check.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [프롬프트 캐시는 "접두사 계약" — 도구 순서를 고정하고 변경은 뒤에 붙인다](2026-12-05-prompt-prefix-cache-contract.md) — 접두사 캐시는 '같은 요청', 의미 캐시는 '비슷한 질문' — 후자만 값·부정 가드가 필요하다
- 🤝 함께 쓰기 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 값 대조를 별도 함수로 빼는 원리가 같다 — 숫자·날짜 정확 일치 검사
- ↔️ 비교/대안 (0.4): [컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"](../00-threads-inbox/2026-12-02-compaction-policy-folding.md) — 둘 다 토큰을 아끼지만 이 문서는 '틀린 답을 재사용하는 실패 모드'를 다룬다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [프롬프트 캐시는 "접두사 계약" — 도구 순서를 고정하고 변경은 뒤에 붙인다](2026-12-05-prompt-prefix-cache-contract.md) — 접두사 캐시(입력 재처리)와 의미 캐시(응답 재사용)는 다른 층이다 — '캐시'로 뭉뚱그리면 가드가 엉뚱한 곳에 붙는다
- 🤝 이 문서와 함께 쓰기 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 값·숫자 정확 일치 검사라는 같은 원리를 캐시에 적용한 쪽

<!-- GRAPH_LINKS_END -->
