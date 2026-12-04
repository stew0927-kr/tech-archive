# Scrapling — 사이트가 바뀌어도 요소를 다시 찾는다, 다만 "복구"만 가져온다

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-jina-reader-webfetch.md
    weight: 0.6
    note: 임의 HTML 한 장은 Reader, 반복 수집·구조 변경 대응은 파서 쪽
  - type: alternative
    target: 2026-12-03-changedetection-selfhost.md
    weight: 0.7
    note: 변경을 '알려주는' 도구 vs 바뀐 페이지에서 값을 '다시 찾는' 도구 — 경쟁이 아니라 보완
  - type: guards
    target: 2026-12-05-structured-output-value-check.md
    weight: 0.6
    note: 적응형 매칭은 엉뚱한 값을 조용히 긁는다 — 값 검증이 뒤에 있어야 한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#웹스크래핑` `#Scrapling` `#셀렉터드리프트` `#robots` `#자동화경계` `#파이썬`

**한 줄** 크롤러의 유지비는 "긁기"가 아니라 **사이트 개편 때 셀렉터를 다시 맞추는 일**에서 나온다 — Scrapling은 **유사도 기반 요소 재탐색**으로 그 부분을 줄인다. 다만 적응형 매칭은 휴리스틱이라 **엉뚱한 값을 조용히 긁을 수 있고**, 차단 우회(Cloudflare·Akamai)는 우리 경계 밖이다 · **읽을 때** 수집 파이프라인이 개편 때마다 0건이 될 때, "774배 빠르다" 같은 주장을 검증하려 할 때

## 원본 질문 & 캡처

- **원문**: @ai.winey_ny · 2026-03-07(`03/07/26`) · https://www.threads.com/@ai.winey_ny/post/DVnI40iEjkz
  - 작성자는 소개 글 뒤 "쿠팡은 안 되지 않나요?"라는 댓글을 받고 직접 시도했다. 쿠팡은 **Akamai Bot Manager**를 쓴다(작성자 표현: Cloudflare보다 뚫기 어렵다). 결과는 성공이었지만 **Scrapling 단독이 아니라 Claude Code와의 협업**이었다고 밝힌다.
  - 핵심 트릭은 `page_action` 콜백: 메인 페이지에 먼저 들어가 **브라우저를 20초간 열어 둔 채 버티면** Akamai JS 챌린지가 스스로 풀리고, 그다음 원하는 페이지로 이동.
  - 작성자가 꼽는 **진짜 강점**: "추후에 셀렉터가 변경이 되더라도 Scrapling이 해당 요소 위치, 속성 패턴을 기억하고 있어서 알아서 자동 적용할 수 있고."
- **보조 원문**: @h2smusic · 2026-05-03(「BeautifulSoup보다 774배」 주장) · @akiraxtwo · 2026-02-23(「로컬 파싱은 무료, 단 robots·약관 준수」)
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 4회차 2번(`downloads/threads_20261205_4.md`).

## 기술 핵심 요약

README(2026-12-05 확인)에서 주장과 맞닿는 기능:

| 기능 | 문서 표현 | 의미 |
|---|---|---|
| **Smart Element Tracking** | "Relocate elements after website changes using intelligent similarity algorithms" | 저장한 요소의 위치·속성 유사도로 **깨진 셀렉터를 다시 찾는다** |
| Smart Flexible Selection | CSS·XPath·filter·text·regex | 한 셀렉터에 목숨 걸지 않는다 |
| Find Similar Elements | "Automatically locate elements similar to found elements" | 목록형 페이지 반복 추출 |
| **Pause & Resume** | `crawldir`에 대기 요청·방문 URL 저장, Ctrl+C 후 재시작 | 긴 크롤을 끊어도 이어진다 |
| Streaming Mode | `async for item in spider.stream()` | 수집 즉시 흘려보낸다 |
| **AutoThrottle** | 응답 속도로 도메인별 지연 조정, 차단/레이트리밋 시 2배 또는 `Retry-After` | 예절 + 차단 회피의 최소선 |
| **Robots.txt Compliance** | `robots_txt_obey` 플래그가 `Disallow`·`Crawl-delay`·`Request-rate`를 준수 | 정책 준수가 **옵션** |
| Export | `to_json()/to_jsonl()/to_csv()/to_xml()` | 정형 변환의 출구 |
| RAG-ready Markdown | `page.markdown()`, `ContentSpider` | LLM 입력용 |
| Development Mode | 첫 실행 응답을 디스크에 캐시, 이후 재생 | 파서 로직을 서버 안 때리고 반복 |
| Anti-bot | `StealthyFetcher`가 Cloudflare Turnstile 처리 | (우리는 쓰지 않는다) |

**저장소 확인값**: ★107,978 · fork 11,374 · **BSD-3-Clause** · Python · 2024-10-13 생성 · 테스트 커버리지 92%(README 주장).

### 교차 검증 — 세 주장이 틀렸다

| 게시글 주장 | 확인 결과 | 출처 |
|---|---|---|
| 셀렉터가 바뀌어도 기억해 자동 적용 | ✅ "Smart Element Tracking — 유사도 알고리즘으로 재배치". 단 **"자동 적용"이지 "100% 정확"은 아니다** | README |
| Akamai JS 챌린지는 시간을 벌면 풀린다 | ⚠️ **게시글 주장**. 문서에 Akamai 서술 없음(Cloudflare Turnstile만) | 게시글 |
| BeautifulSoup보다 774배 빠르다 | ❌ **미확인**. README는 "most Python scraping libraries보다 빠르다"까지만, 벤치마크 링크 없음 | @h2smusic·README |
| 봇 탐지 확률이 제로에 가깝다 | ❌ **검증 불가·과장**. README도 "all types of Cloudflare Turnstile"까지만 | 게시글 |
| 로컬에서 돌면 무료 | ✅ BSD-3, 로컬 실행. 프록시는 별도 유료 | README |
| robots.txt를 지킬 수 있다 | ✅ `robots_txt_obey` **옵션**. 기본값이 아니다 | README |

### 원문과 문서가 다른 점 — 경계가 여기 있다

1. **"쿠팡을 뚫었다"는 재현 가능한 절차가 아니다.** 작성자 본인도 "Scrapling 단독 100%는 아니고 Claude Code와 협업"이라고 적었다 — 그 성공은 도구 성능의 증거가 아니다.
2. **차단 우회는 우리 파이프라인에 넣지 않는다.** Akamai·Turnstile을 뚫는 행위는 이용약관 위반일 수 있고, 크롤링 자체가 공개 데이터라도 약관·저작권·개인정보에서 문제가 된다. **차용할 것은 "깨진 파서를 다시 찾는 복구"이지 "차단을 푸는 은폐"가 아니다.**
3. **적응형 매칭은 휴리스틱이다.** 개편으로 비슷한 요소가 여럿 생기면 **엉뚱한 값을 조용히 긁는다** → "찾았다"를 신뢰하지 말고 **값 검증**을 뒤에 붙인다.
4. **`robots_txt_obey`는 기본값이 아니다.** 켜지 않으면 `Crawl-delay`도 무시한다. 켜고 `AutoThrottle`과 함께 둔다.

## 에이전트 적용 방안

**먼저 만드는 것은 Scrapling이 아니라 "드리프트 감지기"다.**

- 수집 결과를 `fields.json`으로 남긴다: `{field: {selector, sample_hash, extracted_at}}`.
- 다음 실행에서 ① 요소를 못 찾음 ② 찾았는데 `sample_hash`가 **3회 연속 변함** → "드리프트" 경보.
- 이 로그가 쌓여야 **Scrapling 도입 여부를 판단할 근거**가 생긴다. 지금 도입하면 "조용한 오답"만 늘 수 있다.

**Scrapling을 실제로 쓸 때의 최소 설정**

```python
from scrapling.spiders import Spider, Response

class RadarSpider(Spider):
    name = "radar"
    start_urls = ["https://example.com/list"]
    robots_txt_obey = True      # 기본값 아님 — 반드시 켠다
    concurrent_requests = 2     # 예절: 작게 시작
    download_delay = 1.0

    async def parse(self, response: Response):
        for row in response.css("article.item"):
            yield {"title": row.css("h2::text").get(),
                   "url":   row.css("a::attr(href)").get(),
                   "seen_at": response.meta.get("fetched_at")}
```

실행은 `Spider().start()` → `result.items.to_jsonl("items.jsonl")` → 이후 단계는 **JSONL만** 읽는다(수집과 변환의 분리).

**하지 말 것** — `StealthyFetcher(solve_cloudflare=True)`를 수집 경로에 넣기, 프록시 회전으로 차단 우회, 로그인 세션 재사용으로 유료 콘텐츠 긁기.

**stdlib로 만들 것(Scrapling 없이)** — ① 위 드리프트 감지기 ② 수집 JSONL → 정규화 레코드 변환기 ③ `robots.txt` 파서(`urllib.robotparser`는 표준 라이브러리 — `Crawl-delay`·`Request-rate`는 직접 보완). **라이브러리 자체(브라우저·TLS 지문·유사도 매칭)는 stdlib로 불가**하므로, 의존성이 정당한 곳은 여기뿐이라 보고 그건 만들지 않는다.

**morning-radar** — 이미 오프라인 fixture가 있으니, fixture의 셀렉터를 **일부러 깨뜨린 테스트 1개**로 "드리프트가 조용히 0건이 되지 않는지" 검증한다.

## 참고 링크

- 원문 — https://www.threads.com/@ai.winey_ny/post/DVnI40iEjkz
- 보조 — https://www.threads.com/@h2smusic/post/DX5Et2sk79F · https://www.threads.com/@akiraxtwo/post/DVGN00dEhFG
- 저장소 — https://github.com/D4Vinci/Scrapling · 문서 https://scrapling.readthedocs.io/en/latest/
- 이 아카이브의 연결 문서 — [changedetection-selfhost](2026-12-03-changedetection-selfhost.md) · [structured-output-value-check](2026-12-05-structured-output-value-check.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- ↔️ 비교/대안 (0.7): [셀프호스트 웹 변경 감지 — changedetection.io](2026-12-03-changedetection-selfhost.md) — 변경을 '알려주는' 도구 vs 바뀐 페이지에서 값을 '다시 찾는' 도구 — 경쟁이 아니라 보완
- 🛡️ 안전장치 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 적응형 매칭은 엉뚱한 값을 조용히 긁는다 — 값 검증이 뒤에 있어야 한다
- 🤝 함께 쓰기 (0.6): [`r.jina.ai/` 한 줄 — 웹을 LLM용 마크다운으로, 요율과 robots를 설계에 넣는다](2026-12-05-jina-reader-webfetch.md) — 임의 HTML 한 장은 Reader, 반복 수집·구조 변경 대응은 파서 쪽

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.6): [`r.jina.ai/` 한 줄 — 웹을 LLM용 마크다운으로, 요율과 robots를 설계에 넣는다](2026-12-05-jina-reader-webfetch.md) — 임의 HTML 한 장을 읽는 경로(Reader)와 깨진 셀렉터를 다시 찾는 경로(Scrapling)는 보완 관계

<!-- GRAPH_LINKS_END -->
