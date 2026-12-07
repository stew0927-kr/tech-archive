# 기존 웹앱에 MCP 서버를 얹어 Claude에 연결 — stateless·토큰·도구 함정

<!-- relations
relations:
  - type: synergy
    target: ../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md
    weight: 0.7
    note: MCP 4종 소개 다음 단계 — 기존 웹앱 서버에 얹는 구현·함정
  - type: depends_on
    target: ../00-threads-inbox/2026-12-02-uber-mcp-gateway.md
    weight: 0.6
    note: 툴 표면은 최소로, 기본은 차단 — 노출 도구 수를 정하는 선행 원칙
  - type: alternative
    target: 2026-12-03-always-on-pc-remote-control.md
    weight: 0.5
    note: '폰에서 관제실 조회'의 두 경로 — 상시 PC·유료 vs 공개 HTTPS·무료 커넥터 1개
-->

**날짜** 2026-12-04 · **태그** `#Threads` `#자동화` `#MCP` `#커스텀커넥터` `#TypeScript` `#stateless` `#인증` `#무료한도`

**한 줄** 별도 서버를 세우지 않고 기존 웹앱에 `/api/mcp` 한 경로를 더해 Claude 커스텀 커넥터로 붙인다 — `StreamableHTTPServerTransport({ sessionIdGenerator: undefined })`로 **stateless**면 재시작·다중 인스턴스에서 세션이 깨지지 않고, **Bearer 토큰**과 **읽기 전용 도구**가 전제다. Free 플랜은 **커스텀 커넥터 1개** · **읽을 때** control-room 대시보드를 폰에서 조회하고 싶을 때, 사내 웹앱을 에이전트에 읽기 전용으로 열 때

## 원본 질문 & 캡처

- **원문**: @gasket_love · 2026-05-19 · https://www.threads.com/@gasket_love/post/DYg2M_ogRB9

> "클로드는 자신이 직접 만든 MCP 를 연결할 수 있는 커스텀 커넥터 추가를 할 수 있습니다. … 제가 공유드릴 한방 프롬프트는 **나의 웹앱을 MCP 로 소통할 수 있게끔** 만들어주는 프롬프트입니다. … MCP 서버를 구축하면서 겪었던 시행착오를 조심할 수 있도록 당부사항으로 남긴 내용들이 이 프롬프트가 값진 이유 입니다."

- 글에 전체 구현 문서가 붙어 있다(tRPC+Express 웹앱에 `/api/mcp` 추가, Bearer 토큰, stateless, Claude.ai 커스텀 커넥터 등록, 오류 표).
- **캡처 없음**(본문·구현 문서 텍스트만).

**수집 맥락** — 2026-12-04 쓰레드 자동화 리서치 16건(개발자 쪽) 중 8번(원자료 `downloads/threads_auto_20261204_2.md`).

## 기술 핵심 요약

### 6단계 요지

1. **별도 서버가 필요 없다** — 기존 웹앱 서버에 `/api/mcp` 경로를 추가한다(`@modelcontextprotocol/sdk` + `zod`).
2. **stateless 모드** — `new StreamableHTTPServerTransport({ sessionIdGenerator: undefined })`. 요청마다 서버·트랜스포트를 새로 만들고 응답이 끝나면 닫는다. 서버가 재시작돼도 Claude 쪽에 "서버 오류"가 반복되지 않는다.
3. **인증** — `Authorization: Bearer <토큰>`을 미들웨어에서 검사. 엔드포인트가 공개 인터넷에 있으므로 **토큰 없이는 거부**.
4. **도구 등록 함정** — 같은 이름의 `server.tool()`을 두 번 등록하면 **서버가 시작 시 크래시**(TS 컴파일로는 안 잡힘). `grep -n 'server\.tool(' | sort | uniq -d`로 확인.
5. **세션 없는 세계의 사용자** — MCP는 로그인 세션이 없다. DB에 `userId`가 필요하면 **오너 사용자를 조회하는 폴백**(환경변수 → admin → 첫 가입자)을 둔다. 하드코딩 `userId: 0`은 제약 위반.
6. **Claude.ai 등록** — Settings → Connectors → Add custom connector → URL + 인증 방식.

```ts
// 요청마다 새 서버·트랜스포트 (stateless)
app.post('/api/mcp', async (req, res) => {
  if (req.headers.authorization !== `Bearer ${process.env.MCP_TOKEN}`) return res.status(401).end();
  const server = new McpServer({ name: 'control-room', version: '1.0.0' });
  server.tool('get_status', '오늘 실행·실패·대기', {}, async () => ({ content: [{ type: 'text', text: await statusText() }] }));
  const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined });
  res.on('close', () => { transport.close(); server.close(); });
  await server.connect(transport);
  await transport.handleRequest(req, res, req.body);
});
```

### 검증 결과

| 항목 | 확인 내용 | 출처 |
|---|---|---|
| stateless 스위치 | `sessionIdGenerator`를 주지 않으면 **세션 관리 비활성(stateless)**. stateless에서는 세션 ID를 응답에 넣지 않고 검증도 하지 않는다 | MCP TypeScript SDK 문서(StreamableHTTPServerTransport) |
| stateless 예시 | 요청마다 `new McpServer(...)` + `new …Transport({sessionIdGenerator: undefined})` + `server.connect` + `handleRequest` | SDK 문서 예시 |
| 세션 유무 차이 | stateful: `Mcp-Session-Id` 헤더, 잘못된 ID는 404, ID 없는 후속 요청은 400. stateless: 둘 다 없음 | SDK 문서 |
| 프로토콜 변화 | 2026-07-28 개정에서 **세션 자체가 제거**되고 `initialize` 핸드셰이크도 사라짐(요청마다 `_meta`에 버전·능력). SDK 1.30은 아직 2025-11-25까지 구현 | 2차 블로그(tpiros.dev) + SDK 주석 — **SDK 릴리스 노트로 재확인 필요(미확인)** |
| Claude 커스텀 커넥터 | **Free 포함 모든 플랜**에서 사용 가능, **Free는 1개**. 서버는 **Anthropic 클라우드에서 공개 인터넷으로 접근 가능**해야 함(VPN·사설망 불가) | support.claude.com(커스텀 커넥터) |
| 인증 옵션 | 커넥터 추가 시 인증 방식(Sign in now / when needed / No sign in) 선택 | 같은 문서 |
| 도구 로딩 | Claude가 tool 정의를 아직 안 읽었을 때 `has not been loaded yet` — 정상, `tool_search` 후 재시도 | 원문(작성자 경험) |

### 원문과 문서가 다른 점 / 주의

1. 원문은 "Stateless 모드가 **반드시** 필요하다"고 단정한다. 정확히는 **서버 재시작·다중 인스턴스** 환경에서 세션을 메모리에 두면 깨지기 때문이다. 단일 인스턴스·짧은 세션이면 stateful도 동작한다(대신 재시작 시 재연결).
2. **공개 인터넷 노출이 전제**다. 집/오라클 서버의 개인 데이터를 MCP로 열면, 토큰이 새는 순간 그대로 노출된다. **읽기 전용 도구만, 토큰은 최소 권한, 로그에 인자 남기기**가 기본값이어야 한다.
3. Claude.ai 커스텀 커넥터는 **Anthropic 클라우드에서 접속**한다. "내 PC의 localhost MCP"는 커스텀 커넥터로 안 되고, Claude Desktop의 로컬 MCP 설정을 써야 한다.
4. 무료 플랜은 **커스텀 커넥터 1개**뿐이라, control-room용과 다른 실험용을 동시에 둘 수 없다.

## 에이전트 적용 방안

**난이도 ★★★** — 라우트·인증·도구 스키마·배포(HTTPS)까지 반나절~1일. **비용** — 0원(서버는 기존 오라클 A1, Claude Free 커넥터 1개).

- **control-room**: 대시보드에 **읽기 전용 MCP 도구 3개**만 노출한다.
  - `get_status` — 오늘 실행·실패·대기
  - `list_handoffs` — 최근 N개
  - `get_artifact(path)` — 허용 디렉터리 내 파일 요약
  - **쓰기 도구는 만들지 않는다.**
- 인증: 임의 32바이트 토큰(`openssl rand -hex 32`)을 환경변수로, 리버스 프록시에서 HTTPS. **토큰 교체 절차를 문서에 남긴다.**
- 배포 후 Claude 앱에서 "오늘 실패한 작업 뭐야?"로 확인. 이게 되면 **"폰에서 관제실 조회"가 무료로 열린다**([상시 PC·원격 조종](2026-12-03-always-on-pc-remote-control.md)이 유료·상시 PC를 전제로 한 것과 대비되는 무료 경로).
- **하지 말 것**: 결제·발송·삭제 도구 노출, 토큰을 코드/깃에 커밋, 전체 파일시스템 읽기 도구, 무료 커넥터 1개를 실험용으로 먼저 낭비하기.

## 참고 링크

- 원문 — https://www.threads.com/@gasket_love/post/DYg2M_ogRB9
- MCP TypeScript SDK — https://ts.sdk.modelcontextprotocol.io/v2/api/@modelcontextprotocol/server/server/streamableHttp.html
- Claude 커스텀 커넥터 — https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
- 이 아카이브의 연결 문서 — [MCP 4종](../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md) · [Uber MCP Gateway](../00-threads-inbox/2026-12-02-uber-mcp-gateway.md) · [상시 PC·원격 조종](2026-12-03-always-on-pc-remote-control.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame](../02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md) — MCP 4종 소개 다음 단계 — 기존 웹앱 서버에 얹는 구현·함정
- 🔗 필수 선행 (0.6): [Uber MCP Gateway — '발견은 노출이 아니다', 등록부가 통제면이 되다](../00-threads-inbox/2026-12-02-uber-mcp-gateway.md) — 툴 표면은 최소로, 기본은 차단 — 노출 도구 수를 정하는 선행 원칙
- ↔️ 비교/대안 (0.5): [상시 가동 PC + 원격 조종 — "폰으로 다 된다"의 실제 조건](2026-12-03-always-on-pc-remote-control.md) — '폰에서 관제실 조회'의 두 경로 — 상시 PC·유료 vs 공개 HTTPS·무료 커넥터 1개

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [원격 MCP로 GPU 여러 대에 실험 큐 — CQ](2026-12-04-remote-mcp-gpu-queue.md) — 원격으로 실행·파일 쓰기를 노출하는 MCP의 공통 위험 — 읽기 전용·최소 권한·신뢰 검토
- 🤝 이 문서와 함께 쓰기 (0.6): [쓰레드 자동화 인덱스 — 검증·완료조건 8건 + 개발자 파이프라인 8건 (2026-12-04)](2026-12-04-threads-automation-overview.md) — 무료 원격 접근 갈래 — 웹앱에 MCP 얹기
- ↔️ 비교/대안으로 참조함 (0.5): [스트리밍은 UI가 아니라 전송 계약 — Stop을 눌러도 백엔드는 계속 돈다](2026-12-05-sse-stream-cancel.md) — 세션 없는 서버 설계와 '끊김을 정상 상태로 다루기'는 다른 층

<!-- GRAPH_LINKS_END -->
