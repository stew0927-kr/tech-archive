# "MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling

**날짜** 2026-11-27 · **태그** `#MCP` `#Cloudflare` `#Anthropic` `#토큰절약`

**한 줄** MCP는 '끝'이 아니라 방식 전환 — Cloudflare Code Mode는 도구 2~3개(약 1,000토큰)만 노출하고 코드 샌드박스에서 실행해 스키마 토큰 99.9% 절감을 주장, Anthropic PTC는 아직 API 전용 · **읽을 때** MCP 대신 코드 실행으로 토큰을 줄이는 방식을 검토할 때

## 원본 질문 & 캡처

인스타그램 캡처("MCP 시대가 끝나가고 있다")를 올리며 "알아봐줘"라고 요청했다.

![캡처](../assets/2026-11-27/1000052154-e2d3d268fbea468593f2fc5f03202d13.jpg)

## 기술 핵심 요약

- **핵심은 "끝"이 아니라 방식 전환**: 도구를 수십 개 스키마로 올려놓고 모델이 고르게 하는 방식 → **코드로 찾아 실행**하는 방식.
- **Cloudflare Code Mode**: 공식 MCP(`https://mcp.cloudflare.com/mcp`)가 `search()`, `execute()`, `docs()` **2~3개 도구(약 1,000토큰)** 만 노출하고, 실제 API 호출은 **코드 샌드박스에서 실행**. 도구 정의를 전부 컨텍스트에 넣지 않아 **도구 스키마 토큰 99.9% 절감**을 주장.
- **Anthropic Programmatic Tool Calling**: 모델이 도구를 "함수 호출"로 부르는 대신 코드에서 호출하도록 하는 API 기능. 2026-11 기준 **API 개발자용**이며 **MCP 커넥터(클로드 앱)에는 아직 미지원**.
- **실무 의미**: 도구가 많은 에이전트일수록 컨텍스트 절약 효과가 크고, 중간 결과를 코드로 걸러 LLM에 덜 보여줄 수 있다.

## 에이전트 적용 방안

- **Hermes**: 도구가 늘면 "모든 도구 스키마 상시 노출" 대신 **`search_tools()` + 코드 실행 샌드박스** 패턴으로 전환. 토큰 절약이 곧 한도 절약.
- **control-room**: `/mcp`가 노출하는 도구를 3~4개(조회·실행·문서)로 줄이고, 세부 API는 백엔드 코드에서 처리하는 편이 안전.
- **shorts-pipeline**: MCP 브릿지도 "얇은 게이트웨이 + 코드 실행" 구조로 두면 모델 교체 시 재작업이 적다.

## 참고 링크

- https://blog.cloudflare.com/code-mode-mcp/
- https://docs.anthropic.com (Programmatic Tool Calling)
