# `r.jina.ai/` 한 줄 — 웹을 LLM용 마크다운으로, 요율과 robots를 설계에 넣는다

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-scrapling-adaptive-selectors.md
    weight: 0.6
    note: 임의 HTML 한 장을 읽는 경로(Reader)와 깨진 셀렉터를 다시 찾는 경로(Scrapling)는 보완 관계
  - type: alternative
    target: 2026-12-04-pdf-parsing-opendataloader-docling.md
    weight: 0.6
    note: PDF는 로컬 파서, HTML은 원격 리더 — 입력 종류로 나누는 게 합리적
  - type: depends_on
    target: 2026-12-03-morning-topic-rss-pipeline.md
    weight: 0.6
    note: 1차 수집(RSS)이 있고 그 다음 'RSS에 없는 원문 페이지'를 맡기는 2차 경로다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#웹수집` `#JinaReader` `#마크다운` `#robots` `#요율` `#표준라이브러리`

**한 줄** 스크래퍼를 새로 짜는 대신 **URL 앞에 접두사 하나**를 붙여 "본문만 있는 마크다운"을 받는다 — 다만 키 없이 **20 RPM·평균 7.9초**이고, **robots.txt 준수는 자동이 아니며**(`X-Robots-Txt`를 켜야 한다) URL이 남의 서버로 나간다 · **읽을 때** RSS에 없는 원문 페이지를 읽어야 할 때, "그냥 긁으면 되지"로 시작하기 전에 요율·경계를 정할 때

## 원본 질문 & 캡처

- **원문**: @unclejobs.ai · 2026-03-22(Threads 표시 `03/22/26`) · 4개 연속 글
  - https://www.threads.com/@unclejobs.ai/post/DWNi3dMCYU9 — "URL 앞에 `https://r.jina.ai/`만 붙이면 핵심 콘텐츠만 깔끔한 마크다운으로"
  - https://www.threads.com/@unclejobs.ai/post/DWNi4GkiS1r — "광고·스크립트·네비게이션을 걷어내고 본문만, SPA도 Puppeteer/헤드리스 크롬으로 처리, PDF·이미지 캡셔닝도"
  - https://www.threads.com/@unclejobs.ai/post/DWNi5OxianW — "AI에 웹 정보를 먹일 때, RAG 전처리, 에이전트 탐색에 쓴다"
  - https://www.threads.com/@unclejobs.ai/post/DWQNhgKCUyj — "법적으로 괜찮나: `robots.txt`의 `Disallow` 확인, 이용약관의 자동 수집 금지 조항 확인"
- **참여(관찰 시점)**: 미확인(`web_fetch`로는 조회·좋아요 수가 보이지 않음)
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 4회차(스크래핑·검증·가드·스트리밍 5건) 중 1번. 원자료 `downloads/threads_20261205_4.md`. **로그인 세션 없이 공개 페이지만** 읽었다.

## 기술 핵심 요약

`r.jina.ai`는 단순 프록시가 아니라 **요청 헤더로 추출 범위를 조절하는 API**다.

| 목적 | 헤더/옵션 | 확인된 동작 |
|---|---|---|
| 엔진 선택 | `X-Engine` | `direct`(순수 HTTP, 가장 빠름) / 기본(헤드리스 브라우저로 JS 실행) / `cf-browser-rendering`(실험) |
| 본문 범위 | `X-Target-Selector`, `X-Remove-Selector` | CSS 선택자로 남길 것/뺄 것 |
| 동적 로딩 대기 | `X-Wait-For-Selector` | 요소가 나타날 때까지 기다린 뒤 추출 |
| 토큰 상한 | `X-Token-Budget` | 초과하면 **요청 실패** |
| 시간 상한 | `X-Timeout` | 느린 페이지에서 늘린다 |
| 이미지 | `X-Retain-Images`, `X-With-Generated-Alt` | 제거(토큰 절약) / 비전 모델 캡셔닝 |
| 정책 | `X-Robots-Txt` | **봇 이름을 지정해 robots.txt를 확인한 뒤** 가져온다 |
| 캐시 | `X-No-Cache`, `X-Cache-Tolerance` | 문서: 같은 URL을 **5분 안에** 다시 요청하면 캐시에서 즉시 |
| 그 외 | `X-Proxy-Url`, `X-Proxy`(국가), `X-Set-Cookie`, `DNT` | `DNT`는 캐시·로깅을 막는 헤더(안 보낸다는 뜻이 아니다) |
| 검색 | `https://s.jina.ai/?q=` | 상위 5개 결과의 URL+본문 |

### 요율(2026-12-05 확인)

| 구분 | Reader `r.jina.ai` | 검색 `s.jina.ai` |
|---|---|---|
| API 키 없음 | **20 RPM** | 차단 |
| 무료 API 키 | **500 RPM** | 100 RPM |
| 프리미엄 키 | 5,000 RPM | 1,000 RPM |
| 평균 지연 | **7.9초** | 2.5초 |
| 과금 | **출력 토큰 수** | 요청당 고정 |

### 게시글과 문서가 다른 점 — 여기가 실무 함정

1. **"그냥 붙이면 끝"은 반쪽이다.** 키 없이 20 RPM, 평균 7.9초면 동시 2~3장이 한계. 100건을 한 번에 돌리면 대부분 429.
2. **robots.txt는 자동이 아니다.** `X-Robots-Txt`를 켜지 않으면 서버측 fetch가 그대로 나간다 → 우리 파이프라인은 **항상 켠다**를 기본값으로.
3. **URL이 Jina로 나간다.** 사내 문서·비공개 대시보드·토큰이 붙은 URL은 보내면 안 된다 → **허용 도메인 목록**으로 막는다.
4. **모델 라이선스는 오픈소스가 아니다.** `ReaderLM-v2`·`jina-vlm`은 **CC-BY-NC 4.0**(비상업 무료, 상업 프로덕션은 별도 라이선스). **API로 쓰는 것**과 **모델을 직접 돌리는 것**은 조건이 다르다.
5. **캐시가 최신성을 깎는다** — 5분 캐시는 비용·속도에 유리하지만 "방금 바뀐 가격"은 `X-No-Cache`가 필요.

**미확인**: 무료 토큰 충전량(요율 페이지에 숫자 없음).

## 에이전트 적용 방안

**morning-radar — 수집 2차 경로**
- 1차는 지금처럼 RSS/정적 fetch. 2차로 **RSS에 없는 원문 페이지**만 Reader에 넘긴다.
- 호출 규칙: `X-Engine: direct` → 실패하면 기본 엔진, `X-Target-Selector`는 도메인별 설정 파일, `X-Token-Budget: 20000`, `X-Robots-Txt: <봇이름>`, `X-Cache-Tolerance: 300`.
- 실패 등급: 429면 `Retry-After`만큼 대기 후 1회, 5xx면 그 URL만 건너뛰고 **건수 보고**(기존 4계층 하네스의 `exit 10/20`과 같은 철학).

**stdlib `webfetch.py`(반나절, ★★★★★)** — 클라이언트는 HTTP GET 한 번 + 헤더 몇 개 + 파일 쓰기다. `urllib.request`·`argparse`·`json`·`hashlib`·`pathlib`·`time`으로 끝난다.

```python
def read_url(url, *, selector=None, token_budget=20_000, robots_name="my-pipeline", timeout=60):
    req = urllib.request.Request("https://r.jina.ai/" + url, headers={
        "X-Robots-Txt": robots_name, "X-Token-Budget": str(token_budget),
        "X-Timeout": str(timeout), "X-Cache-Tolerance": "300",
        **({"X-Target-Selector": selector} if selector else {})})
    with urllib.request.urlopen(req, timeout=timeout + 10) as r:
        body = r.read().decode("utf-8", "replace")
    return {"url": url, "content": body,
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
```

설계 포인트: ① `Retry-After` 존중 ② `X-Token-Budget`으로 폭발 방지 ③ **결과 해시**를 남겨 "본문이 바뀌었나"를 무료로 판정 ④ 허용 도메인 목록을 코드 상수로.

**tech-archive** — 인용할 외부 글을 `downloads/`에 마크다운으로 떨어뜨릴 때 frontmatter에 `source_url`·`fetched_at`·`content_sha256`을 남긴다. 나중에 "그때 그 본문"과 대조할 수 있다.

**control-room** — `webfetch` 도구를 **읽기 전용·허용 도메인 제한**으로 노출. 에이전트가 생 HTML을 컨텍스트에 넣지 않게 된다(토큰·환각 둘 다 감소).

**경계** — 로그인 필요한 페이지·유료 기사·robots `Disallow` 경로는 **대상 아님**. "긁을 수 있느냐"가 아니라 "긁어도 되는 문서냐"의 문제다. 외부 서비스는 **2차 경로**로만.

## 참고 링크

- 원문 — https://www.threads.com/@unclejobs.ai/post/DWNi3dMCYU9 · https://www.threads.com/@unclejobs.ai/post/DWQNhgKCUyj
- Jina Reader — https://jina.ai/reader/ · https://github.com/jina-ai/reader
- 이 아카이브의 연결 문서 — [scrapling-adaptive-selectors](2026-12-05-scrapling-adaptive-selectors.md) · [morning-topic-rss-pipeline](2026-12-03-morning-topic-rss-pipeline.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.6): [아침 글감 파이프라인 — RSS 3곳 → 마크다운 한 장 (API 키 0)](2026-12-03-morning-topic-rss-pipeline.md) — 1차 수집(RSS)이 있고 그 다음 'RSS에 없는 원문 페이지'를 맡기는 2차 경로다
- 🤝 함께 쓰기 (0.6): [Scrapling — 사이트가 바뀌어도 요소를 다시 찾는다, 다만 "복구"만 가져온다](2026-12-05-scrapling-adaptive-selectors.md) — 임의 HTML 한 장을 읽는 경로(Reader)와 깨진 셀렉터를 다시 찾는 경로(Scrapling)는 보완 관계
- ↔️ 비교/대안 (0.6): [PDF를 RAG용 마크다운·JSON으로 — OpenDataLoader PDF와 Docling](2026-12-04-pdf-parsing-opendataloader-docling.md) — PDF는 로컬 파서, HTML은 원격 리더 — 입력 종류로 나누는 게 합리적

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [Scrapling — 사이트가 바뀌어도 요소를 다시 찾는다, 다만 "복구"만 가져온다](2026-12-05-scrapling-adaptive-selectors.md) — 임의 HTML 한 장은 Reader, 반복 수집·구조 변경 대응은 파서 쪽

<!-- GRAPH_LINKS_END -->
