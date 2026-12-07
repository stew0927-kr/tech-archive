# 스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다

<!-- relations
relations:
  - type: guards
    target: 2026-12-05-structured-output-value-check.md
    weight: 0.6
    note: 부분 JSON은 '아직 검증할 수 없는 상태' — 저장 시점을 완료로 미룬다
  - type: synergy
    target: 2026-12-05-unattended-run-recovery.md
    weight: 0.6
    note: 중단된 실행의 부분 결과 보존은 저널 재개와 같은 자리
  - type: alternative
    target: 2026-12-04-webapp-mcp-server-stateless.md
    weight: 0.5
    note: 세션 없는 서버 설계와 '끊김을 정상 상태로 다루기'는 다른 층
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#SSE` `#스트리밍` `#취소전파` `#부분JSON` `#백엔드낭비` `#표준라이브러리`

**한 줄** 스트리밍의 실패는 "느리다"가 아니라 **① 청크 경계에서 조용히 잘린다 ② 화면을 닫아도 토큰이 계속 생성된다** 두 가지다 — 둘 다 전송 계층의 규칙으로 막는다: **미완성 꼬리를 보존**(`buf = parts.pop()`)하고, 클라이언트 이탈을 **업스트림 호출까지 전파**한다 · **읽을 때** "가끔 답이 잘린다"는 버그를 잡을 때, Stop 버튼 뒤에서 돈이 새는 것 같을 때

## 원본 질문 & 캡처

- **원문**: @yozum.vibe · 2026-05-09(`05/09/26`) · https://www.threads.com/@yozum.vibe/post/DYI0HFPEhu7

> "사용자가 Stop 클릭 → `abortController.abort()` → fetch가 AbortError → `loading = false`. 서버가 `req.signal`을 LLM API 호출에 그대로 넘기면, OpenAI든 Anthropic이든 토큰 생성 자체가 취소돼. **연쇄 취소를 구현 안 하면 유저가 Stop 눌렀을 때 화면만 멈추고 백엔드에선 토큰이 계속 돌고 있어.**"

- **원출처 글**: dev.to, 2026-05-09 — "I built a 20 KB React hook that doesn't care which AI you use — here's how streaming actually works"
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 4회차 5번(`downloads/threads_20261205_4.md`).

## 기술 핵심 요약

### 원출처 글에서 확인한 원리

- **프로토콜은 3개 이벤트면 충분**: `{"type":"text","text":…}` / `{"type":"done"}` / `{"type":"error"}`. 서버는 어떤 LLM이든 이 형식으로 재방출한다.
- **SSE 형식**: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, 이벤트 구분자는 **빈 줄(`\n\n`)**.
- **버퍼 경계 버그(가장 중요)**: 네트워크 청크는 SSE 이벤트 경계와 **정렬되지 않는다**. 한 번의 `read()`가 이벤트 절반을, 다음이 3개+절반을 줄 수 있다.

```js
buf += decoder.decode(value, { stream: true })
const parts = buf.split('\n\n')
buf = parts.pop() ?? ''        // ← 미완성 꼬리를 반드시 보존
```

`buf = ''`로 비우면 **에러 없이 문장이 중간에 끊긴다.** "가끔 답이 잘린다"의 정체가 보통 이 한 줄이다.

- **렌더 폭주**: 토큰마다 `setState`하면 초당 수십 리렌더. 스토어에 쌓고 `useSyncExternalStore`로 변이율과 렌더율을 분리.
- **취소 전파**: 클릭 → `abort()` → `fetch`가 `AbortError` → `loading=false`, **부분 응답은 보존**. 서버는 `req.signal`을 **업스트림 호출에 그대로 전달**.

### 교차 검증

| 주장 | 확인 결과 | 출처 |
|---|---|---|
| SSE는 `\n\n` 구분, `text/event-stream` | ✅ | dev.to 글 |
| 청크 ≠ 이벤트 경계, 꼬리 보존 필요 | ✅ 본문 코드 | dev.to 글 |
| `req.signal`을 업스트림에 넘기면 생성 취소 | ✅ **Web `Request`**(Next.js/Edge)에서는 맞다 | dev.to 글 |
| 부분 JSON을 스트리밍으로 처리 | ✅ Gemini 문서: 청크는 **유효한 partial JSON** | [Gemini 구조화 출력](https://ai.google.dev/gemini-api/docs/structured-output) |
| 취소하면 과금이 멈춘다 | ⚠️ **부분적으로만**. 이미 생성된 토큰은 과금. 막는 것은 "앞으로 생성될 토큰" | 문서 명시 아님 — **추론** |

### 원문과 문서가 다른 점

1. **`req.signal`은 어디에나 있지 않다.** Express의 `req`는 Node `http.IncomingMessage`라 `signal`이 없다 → `res.on('close')`나 `req.destroyed`로 이탈 감지. FastAPI/Starlette는 `await request.is_disconnected()` 또는 `asyncio.Task.cancel`.
2. **프록시가 버퍼링하면 취소가 늦다.** nginx·CDN이 응답을 모았다 보내면 클라이언트가 끊어도 서버는 한참 뒤에 안다 → `X-Accel-Buffering: no`, 압축 비활성.
3. **부분 결과는 "검증 불가" 상태** — 스키마 검증은 완료 후에만. 중간 UI는 **관대한 파서**, 저장·등록은 완료 후.
4. **`AbortError`를 사용자 오류로 보여주지 않는다** — 분기가 없으면 "Stop을 눌렀더니 에러"가 된다.

## 에이전트 적용 방안

**stdlib SSE 소비(★4, 반나절~하루)** — `http.client` + `json`이면 끝난다. `requests`·`httpx` 불필요.

```python
import http.client, json, urllib.parse

def iter_events(url, body: bytes, headers: dict, *, timeout=60):
    u = urllib.parse.urlsplit(url)
    conn = http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=timeout)
    path = u.path + (f"?{u.query}" if u.query else "")
    conn.request("POST", path, body=body,
                 headers={"Content-Type": "application/json",
                          "Accept": "text/event-stream", **headers})
    resp = conn.getresponse()
    if resp.status != 200:
        raise RuntimeError(f"HTTP {resp.status}")
    buf = b""
    try:
        while True:
            chunk = resp.read(1024)          # 청크 경계는 이벤트 경계가 아니다
            if not chunk:
                break
            buf += chunk
            while b"\n\n" in buf:
                raw, buf = buf.split(b"\n\n", 1)   # 꼬리는 buf에 남는다
                for line in raw.split(b"\n"):
                    if line.startswith(b"data:"):
                        payload = line[5:].strip()
                        if payload and payload != b"[DONE]":
                            yield json.loads(payload)
    finally:
        resp.close(); conn.close()          # 취소·예외에도 연결을 닫는다
```

**핵심 가치는 두 곳** — **꼬리 보존**과 **finally close**. 이 둘이 실무 버그의 대부분을 막는다. "SSE → 완성 레코드 yield" CLI는 morning-radar·control-room·shorts-pipeline 셋 다에서 재사용된다.

**control-room — 예약 작업의 LLM 호출에 deadline과 부분 저장**
- 모든 호출에 `deadline_sec`를 두고, 초과하면 취소 + `partial_<job>.md`에 지금까지의 텍스트 저장 + 상태 `blocked(reason=timeout)`.
- 재개는 "처음부터"가 아니라 **부분 결과를 붙여** 이어쓴다(비용 절감).

**morning-radar — 브리핑 생성 중단** — 요약이 길어져 중단되면 **부분 마크다운을 그대로 보관**하고 브리핑 하단에 "일부 섹션 생성 실패" 한 줄. 조용히 빈 문서를 내지 않는다.

**부분 JSON 표시** — `json.JSONDecoder().raw_decode()`는 **완성된 객체만** 소비한다(연속 JSON에 유용). 미완성 꼬리는 버리거나 괄호를 닫아 "지금까지의 모양"만 보여준다. **저장은 완료 후.**

**한계** — 재연결(last-event-id)은 직접 구현, `gzip` 응답은 `zlib`로 직접, Windows에서는 소켓 timeout 단위라 **전체 deadline은 따로** 계산.

## 참고 링크

- 원문 — https://www.threads.com/@yozum.vibe/post/DYI0HFPEhu7
- 원출처 — https://dev.to/trimooo/i-built-a-20-kb-react-hook-that-doesnt-care-which-ai-you-use-heres-how-streaming-actually-works-432g
- Gemini 구조화 출력(partial JSON) — https://ai.google.dev/gemini-api/docs/structured-output
- 이 아카이브의 연결 문서 — [structured-output-value-check](2026-12-05-structured-output-value-check.md) · [unattended-run-recovery](2026-12-05-unattended-run-recovery.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.6): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 부분 JSON은 '아직 검증할 수 없는 상태' — 저장 시점을 완료로 미룬다
- 🤝 함께 쓰기 (0.6): [무인 운영이 멈추는 방식 — 조용한 0건·재실행 중복·승인 무한 대기, 그리고 3중 계측·3장치](2026-12-05-unattended-run-recovery.md) — 중단된 실행의 부분 결과 보존은 저널 재개와 같은 자리
- ↔️ 비교/대안 (0.5): [기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정](2026-12-04-webapp-mcp-server-stateless.md) — 세션 없는 서버 설계와 '끊김을 정상 상태로 다루기'는 다른 층

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (0.5): [Structured Outputs는 **형식만** 보장한다 — 값은 두 번째 검사로](2026-12-05-structured-output-value-check.md) — 스트리밍 중에는 스키마 검증이 불가능하다 — 저장 시점을 완료로 미루는 규칙이 필요

<!-- GRAPH_LINKS_END -->
