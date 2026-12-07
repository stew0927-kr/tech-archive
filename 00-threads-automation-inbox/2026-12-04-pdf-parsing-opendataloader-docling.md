# PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling

<!-- relations
relations:
  - type: synergy
    target: 2026-12-03-morning-topic-rss-pipeline.md
    weight: 0.6
    note: 수집 파이프라인에 'PDF → 표 구조 보존 마크다운' 단계를 붙이는 자리
  - type: synergy
    target: 2026-12-03-building-register-api-automation.md
    weight: 0.5
    note: '공공 API 먼저, 문서 파싱 다음, 스크래핑 마지막' 순서의 가운데 단계
  - type: guards
    target: ../00-threads-automation-inbox/2026-12-03-excel-bulk-edit-3step.md
    weight: 0.3
    note: 표 데이터를 다룰 때의 공통 함정 — 병합 셀·서식·백업 없이 일괄 수정 금지
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#PDF파싱` `#OpenDataLoader` `#Docling` `#OCR` `#RAG` `#오픈소스`

**한 줄** PDF 파싱은 **글자를 읽는 일(OCR)과 값의 위치를 아는 일(파싱)** 이 다르다 — OpenDataLoader PDF가 자체 벤치 0.907(1위)·0.463초/페이지로 앞서고, 복잡 표·스캔본은 로컬 `docling-fast` 하이브리드로 넘긴다. **Java 11+·Python 3.11+** 필요, **HWP는 아직 미지원**, 0원(Apache-2.0) · **읽을 때** 논문·정책·보고서 PDF에서 표를 뽑아 인용 가능한 형태로 만들 때

## 원본 질문 & 캡처

- **원문(직접 사례)**: @catlovessubakba(강정석, 문서 파싱 실무자) · 2026-03-25 · https://www.threads.com/@catlovessubakba/post/DWTmHR3EkJr

> "한컴에서 나온 Opendataloader-pdf 후다닥 써봤습니다 … 모든걸 이미지로 읽어도 수준이 나오면 아마 Layout + 글자 OCR인것 같은데, 신박한 접근이네요"

- **같은 계정의 OCR vs 파싱 설명(프로필, 2026-05 무렵 요지)**

> "13쪽 페이지를 200dpi로 만들어 PaddleOCR 3.8에 넣었더니 bbox 127개가 나왔다. … 좌우에 나란히 놓인 두 표가 **한 줄씩 번갈아 뒤섞였다.** 오타는 없지만 '147.1이 매출 표 숫자'라는 정보가 사라졌다. 파싱은 레이아웃을 보고 표의 행·열·헤더를 세운 뒤 마크다운/JSON으로 만든다."

- **적용 예**: @curisus.cpai · 2026-03-26 · https://www.threads.com/@curisus.cpai — "IFRS 실무서 PDF → 챕터별 자동 분할 → 마크다운 노트 → 플래시카드 → 간격 반복. 스캔본은 Opendataloader-pdf로 커버"
- **Docling 소개**: @meta.ai · 2026-10-02 · https://www.threads.com/@meta.ai/post/DeAwRRCEg0x · @choi.openai · 2024-11-05 · https://www.threads.com/@choi.openai/post/DB_AvfgJ6WA
- **벤더 글 구분**: 같은 @catlovessubakba의 2026-11-01 글(https://www.threads.com/@catlovessubakba/post/DfMLPddkn3u)은 **자사 OCR 서비스 요금** 홍보(1,000장 $7, 일 50장 무료) — 사례로 쓰지 않고 숫자만 "벤더 주장"으로 남긴다.
- **캡처 없음**(본문·README·벤치마크 표만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 2번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 두 갈래

1. **결정론적 로컬 파서(기본값)** — PDF 스트림에서 글자·좌표를 직접 읽고 XY-Cut++ 방식으로 읽기 순서를 세운다. 빠르고(단순 페이지 0.02초대) 결과가 매번 같다.
2. **하이브리드(복잡한 페이지만 AI 백엔드로)** — 병합 셀·테두리 없는 표, 스캔본, 수식, 차트를 로컬 `docling-fast` 서버로 넘긴다. OCR 80+ 언어, **GPU 불필요**.

```bash
# 기본(결정론)
pip install -U opendataloader-pdf
opendataloader-pdf file1.pdf folder/ --format markdown,json

# 복잡한 표·스캔본
pip install "opendataloader-pdf[hybrid]"
opendataloader-pdf-hybrid --port 5002 --force-ocr
opendataloader-pdf --hybrid docling-fast --hybrid-mode full file1.pdf folder/
```

**출력** — Markdown(청킹용), JSON(요소별 bbox·타입, 출처 인용용), HTML. Python/Node/Java SDK, LangChain 연동.

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| 저장소 규모 | **★30,383 · fork 2,901 · Apache-2.0** (2026-12-04). 2026-04 Threads 글의 ★17,574에서 3배 가까이 늘었다 | github.com/opendataloader-project/opendataloader-pdf |
| 요구사항 | **Java 11+ 및 Python 3.11+**, `pip install`, GPU 불필요. `convert()` 1회마다 JVM을 띄우므로 **파일은 한 번에 묶어서** 넘긴다 | 저장소 README |
| 벤치마크 | 200개 실문서, 종합 **0.907**(1위), 읽기순서 0.934, 표 0.928, 제목 0.821, **0.463초/페이지**. 2위 docling 0.882(0.762초/페이지, MIT), markitdown 0.589 | 저장소·opendataloader-bench |
| 기능 등급 | 텍스트·bbox·간단 표·목록·이미지 좌표·태그드 PDF 구조 = **무료**. 복잡 표·OCR·수식·차트 설명 = **무료(하이브리드)**. **PDF/UA-1·2 내보내기·접근성 스튜디오 = Enterprise** | README 기능표 |
| OCR | 하이브리드에서 **80+ 언어**, 300DPI 이상 스캔 대응 | README |
| HWP | **원본 HWP/HWPX 지원은 아직 "Coming Soon"**(한컴 Data Loader 연동, 엔터프라이즈). 오픈소스 경로에는 없다 | README |
| Docling | MIT, PDF/DOCX/PPTX/이미지/HTML → Markdown/JSON, Table Transformer, EasyOCR/Tesseract | github.com/docling-project/docling |
| 한계 | **Word/Excel/PPT 처리 안 함**(README 명시). 스캔본 정확도는 OCR 엔진 품질에 좌우 | README |

### 원문과 문서가 다른 점 / 주의

1. 원문이 감탄한 "이미지로 다 읽어도 수준이 나온다"는 **하이브리드 모드** 이야기다. 기본 모드는 텍스트 PDF 전용이고, 스캔본은 `--force-ocr` 없이는 빈 결과가 나온다.
2. 벤치마크는 **제작사가 공개한 자체 벤치마크**다. "1위"는 이 벤치마크 안에서의 1위이고, 문서 유형(한국어 공문·스캔·수식)에 따라 순위가 달라질 수 있다.
3. **HWP는 오픈소스로 안 된다.** 한글 문서는 기존 도구로, PDF만 이 파서로 처리하는 분리가 맞다.
4. OCR과 파싱을 혼동하면 표가 섞인다(원문 예시). **"글자를 읽었다"와 "값의 위치를 안다"는 다르다.**

### 미확인

- 자사 OCR 단가($7/1,000장 등)는 **벤더 주장**이며 결론에 쓰지 않았다.
- 한국어 공문·스캔본에서의 실제 정확도(우리 문서 기준)는 **미측정**.

## 에이전트 적용 방안

**난이도 ★★☆** — JDK 11 설치가 유일한 관문. 30분~1시간. **비용** — 0원. 하이브리드도 로컬 docling 백엔드면 0원(느리지만 무료).

- **tech-archive**: arXiv/정책 PDF를 **마크다운 + bbox JSON**으로 떨어뜨려 `03-models-and-apis`·`05-infra-and-device` 문서의 근거 링크 옆에 붙인다. JSON의 bbox가 있으면 "몇 쪽 몇 번째 표" 인용이 가능해진다.
- **morning-radar**: 뉴스레터·보고서 PDF를 하루 1회 파싱해 "표만" 뽑는 단계.
- **shorts-pipeline**: 대본·자료 PDF에서 문단을 뽑아 장면 나누기 입력으로.
- **Oracle A1(ARM64)** 에서 돌릴 때는 `JDK arm64` 설치가 선행. Windows PC에서는 JDK 경로만 잡으면 된다.
- 원문의 교훈을 파이프라인 규칙으로: **"표가 있는 문서는 OCR 결과를 그대로 쓰지 않는다. 파서 출력의 표 구조(HTML/JSON)를 확인한 뒤 저장한다."**

## 참고 링크

- OpenDataLoader PDF — https://github.com/opendataloader-project/opendataloader-pdf
- 벤치마크 — https://github.com/opendataloader-project/opendataloader-bench
- Docling — https://github.com/docling-project/docling
- 원문 — https://www.threads.com/@catlovessubakba/post/DWTmHR3EkJr · https://www.threads.com/@meta.ai/post/DeAwRRCEg0x · https://www.threads.com/@choi.openai/post/DB_AvfgJ6WA
- 이 아카이브의 연결 문서 — [아침 글감 RSS 파이프라인](2026-12-03-morning-topic-rss-pipeline.md) · [건축물대장 API](2026-12-03-building-register-api-automation.md) · [엑셀 대량 수정](2026-12-03-excel-bulk-edit-3step.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.6): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 수집 파이프라인에 'PDF → 표 구조 보존 마크다운' 단계를 붙이는 자리
- 🤝 함께 쓰기 (0.5): [건축물대장·등기부등본 자동화 — 무료 공식 API와 "없는 API"](2026-12-03-building-register-api-automation.md) — '공공 API 먼저, 문서 파싱 다음, 스크래핑 마지막' 순서의 가운데 단계
- 🛡️ 안전장치 (0.3): [엑셀 3,000~55,000건을 안전하게 고치기 — "10건 → 일부 → 전체"](2026-12-03-excel-bulk-edit-3step.md) — 표 데이터를 다룰 때의 공통 함정 — 병합 셀·서식·백업 없이 일괄 수정 금지

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 입력 갈래 — PDF 구조 파싱
- ↔️ 비교/대안으로 참조함 (0.6): [`r.jina.ai/` 한 줄 — 웹을 LLM용 마크다운으로, 요율과 robots를 설계에 넣는다](2026-12-05-jina-reader-webfetch.md) — PDF는 로컬 파서, HTML은 원격 리더 — 입력 종류로 나누는 게 합리적
- 🔗 이 문서를 선행 조건으로 참조함 (0.5): [Anthropic Contextual Retrieval — 청크마다 50~100토큰 문맥, 그리고 문맥 BM25](2026-12-05-contextual-retrieval-chunking.md) — 문맥을 붙이려면 청크가 '문서 구조'를 갖고 있어야 한다 — 파서가 앞단이다

<!-- GRAPH_LINKS_END -->
