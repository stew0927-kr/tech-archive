# 엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"

<!-- relations
relations:
  - type: guards
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.8
    note: 단계별 재조회·입출구 대조가 없으면 '고쳤다'는 로그만 남고 값은 틀린다
  - type: synergy
    target: 2026-12-03-apps-script-price-watch.md
    weight: 0.7
    note: 같은 스프레드시트 자동화 — 읽기·쓰기의 안전 규칙을 공유
  - type: synergy
    target: ../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md
    weight: 0.7
    note: CSV/엑셀 입출력이 있는 파이프라인 — 쓰기 전 백업·재조회를 공통 함수로
-->

**날짜** 2026-12-03 · **태그** `#Threads` `#자동화` `#엑셀` `#openpyxl` `#ROUND` `#대량수정` `#검증` `#Univer`

**한 줄** 3,000~55,000행 수정은 **원본 가격 열 백업 → `=IF(B2="","",ROUND(B2*1.05,-1))` 같은 파생 열 → 10건 → 일부 → 전체 순서로 실행하며 매번 재조회**가 정답이고, 파이썬에서는 `openpyxl`이 **수식을 계산하지 않으며**(`data_only=True`는 Excel이 저장한 캐시만 반환, 그대로 저장하면 수식이 사라짐) "Univer가 오픈소스니까 XLSX 내보내기도 무료"는 **부분 사실**이다 · **읽을 때** 가격 일괄 인상·이미지 주소 변경·정산 파일 통합을 자동화하기 전에

## 원본 질문 & 캡처

- **출처 A** — `@metaovis`(업무자동화 계정), 2026-12-02 · https://www.threads.com/@metaovis/post/DgceA9Agbfa

> "사진은 **3,000개 가격을 5% 올리는 시연**을 단계로 나눠 돌린 결과예요. 먼저 **원래 가격을 따로 저장**하고, **10개, 200개, 전체** 순서로 바꾸며 **매번 다시 조회해 맞췄습니다.** 원래 가격이 빈 **8개는 따로 남겼고요.**"
>
> "고치기 전에 원래 가격 열부터 복사해 두세요. 그 옆 칸에 `=IF(B2="","",ROUND(B2*1.05,-1))` 를 넣고 끝까지 채우면 **10원 단위**로 계산됩니다. 그다음 **10개만 먼저 맞는지 본 뒤** 나머지를 하세요."

- **출처 B**(같은 계정) — 24개 정산 파일의 합계를 한 장으로: **합계 옆 칸에 "그 숫자가 나온 파일 이름"을 적어두기** https://www.threads.com/@metaovis/post/Dgbjsl_jrxK
- **프로필 소개(교차 근거)** — "스마트스토어 **3곳 약 5만 5천 개 이미지 주소 변경, 재조회 새로 깨진 이미지 0건**"
- **이해관계** — 자동화 제작·판매 계정(CTA 있음). **시연은 합성 데이터**라고 본문에 명시 → 수치는 "자체 시연" 범위.

**수집 맥락** — 쓰레드 자동화 리서치 16건 중 15번(원자료 `downloads/threads_auto_2.md`). 쓰레드는 읽기 전용 열람.

## 기술 핵심 요약

### 검증 결과

| 주장 | 확인한 원본 | 판정 |
|---|---|---|
| `ROUND(x,-1)` = 10원 단위 | Microsoft ROUND 문서: "If num_digits is less than 0, then number is rounded to the **left of the decimal point**", 예: `=ROUND(21.5,-1)` → **20**, `=ROUND(626.3,-3)` → **1000** | **사실** |
| 빈 칸은 비워 둔다 | `IF(B2="","",…)` — 빈 셀에 곱셈하면 0이 되어 가격이 0원이 되는 사고를 막음 | **사실(구문 타당)** |
| "매번 다시 조회해 맞췄다" | 실행 후 **읽기 → 기대값 비교 → 다음 단계** 루프. 10건/200건/전체 3단 | **방법 타당**(자동화의 표준 패턴) |
| "원래 가격 열부터 복사" | ① 사람이 쓰는 스프레드시트 ② **파이썬 라이브러리에서도 필수** — openpyxl은 수식을 계산하지 않는다 | **사실** |
| "엑셀 파일 내보내기는 오픈소스로 된다"(별도 글 `@dogfooter`) | Univer: **Apache-2.0 코어**는 편집·수식·필터·정렬, 그러나 **XLSX 내보내기·차트·피벗·인쇄·실시간 협업은 상용 SDK**. Freemium은 워터마크 + **월 10회 내보내기**, Business **$99/월** | **부분 사실** — "오픈소스니까 클로드로 붙이면 된다"는 **내보내기·협업에는 해당 안 됨** |

### 라이브러리 함정(중요)

- `openpyxl.load_workbook(data_only=True)`는 **Excel이 마지막으로 계산해 저장한 캐시 값**을 돌려준다. openpyxl이 만든 파일이나 한 번도 Excel로 연 적 없는 파일은 **`None`** 이 나온다.
- `data_only=True`로 읽어서 **저장하면 수식이 사라진다**(값만 남음). → "백업 열" 규칙이 코드에서도 그대로 필요하다.
- 수식 계산이 필요하면 **Excel/LibreOffice 같은 실제 계산 엔진**(xlwings, headless 변환)을 거쳐야 한다. 순수 파이썬 수식 평가 라이브러리는 지원 범위가 제한적이다.

## 에이전트 적용 방안

**3단 실행 + 3중 검증**

```
0) 원본 파일 복사(읽기 전용 원본 유지) + "원래값" 열 추가
1) 10건만 수정 → 원본 소스에서 재조회 → 기대값 비교 → 불일치 0 확인
2) 1%(또는 200건) 수정 → 같은 검증
3) 전체 수정 → 전체 재조회로 (건수, 합계, 빈값 수, 최소/최대) 대조
4) 예외 목록 별도 저장: 빈값 / 0원 / 음수 / 상한 초과
5) 결과 표에는 "출처 파일명" 열을 붙인다(합계 불일치 시 역추적)
```

| 단계 | 할 일 | 게이트 |
|---|---|---|
| 0 | 원본 복사·백업 열·예외 목록 템플릿 | 원본 불변 |
| 1 | 10건 수정 후 **재조회로** 기대값 비교 | 불일치 0 |
| 2 | 200건 수정 → 같은 검증 | 불일치 0 |
| 3 | 전체 수정 → 건수·합계·빈값·최소/최대 대조 | 4개 지표 일치 |
| 4 | 반올림 규칙(10원/1원)을 **사람이 먼저 결정** | 규칙 문서화 |
| 5 | 결과 파일과 원본을 함께 보관(덮어쓰기 금지) | 롤백 가능 |

- **난이도 중** — 첫 주에는 1개 파일, 100행으로 1~2단계만.
- **하지 말 것** — 원본 덮어쓰기, 전체 일괄 실행부터, 반올림 규칙을 말없이 정하기, `data_only`로 읽고 그대로 저장.
- **응용** — `shorts-pipeline`·`campo`처럼 CSV/엑셀 입출력이 있는 파이프라인은 "쓰기 전 백업 + 단계별 재조회"를 **공통 함수**로 만들어두면 재사용된다.

## 참고 링크

- Microsoft ROUND 함수(음수 자릿수 동작) — https://support.microsoft.com/en-us/office/round-function-c018c5d8-40fb-4053-90b1-b3e7f61a213c
- openpyxl Tutorial(`data_only` 설명) — https://openpyxl.readthedocs.io/en/latest/tutorial.html
- openpyxl 수식 캐시·`None` 이슈 — https://stackoverflow.com/questions/36116162/python-openpyxl-data-only-true-returning-none
- Univer 라이선스·요금 — https://univer.ai/pricing/ · https://github.com/dream-num/univer/
- 원문 — https://www.threads.com/@metaovis/post/DgceA9Agbfa · https://www.threads.com/@metaovis/post/Dgbjsl_jrxK
- 이 아카이브의 연결 문서 — [무인 운영 — 조용한 0건·중복 실행](2026-12-05-unattended-run-recovery.md) · [Apps Script 가격 추적](2026-12-03-apps-script-price-watch.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 단계별 재조회·입출구 대조가 없으면 '고쳤다'는 로그만 남고 값은 틀린다
- 🤝 함께 쓰기 (0.7): [구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일](2026-12-03-apps-script-price-watch.md) — 같은 스프레드시트 자동화 — 읽기·쓰기의 안전 규칙을 공유
- 🤝 함께 쓰기 (0.7): [종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인](../04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) — CSV/엑셀 입출력이 있는 파이프라인 — 쓰기 전 백업·재조회를 공통 함수로

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [구글시트 + Apps Script로 하루 1회 가격 추적, 목표가에 메일](2026-12-03-apps-script-price-watch.md) — 같은 스프레드시트 자동화 계열 — 쓰기 전 백업·단계별 재조회 원칙을 공유
- ↔️ 비교/대안으로 참조함 (0.4): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](2026-12-04-overwrite-guard-read-diff.md) — 같은 '대량 수정 안전' 문제지만 대상이 데이터가 아니라 코드 생성 에이전트의 편집 범위
- 🛡️ 이 문서를 안전장치로 참조함 (0.3): [PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling](2026-12-04-pdf-parsing-opendataloader-docling.md) — 표 데이터를 다룰 때의 공통 함정 — 병합 셀·서식·백업 없이 일괄 수정 금지

<!-- GRAPH_LINKS_END -->
