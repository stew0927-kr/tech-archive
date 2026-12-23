# Antigravity 약관 6조 개정(2026-12-01) — agy를 다른 에이전트가 부려도 된다, 단 "원본 모델 프록시"는 금지

<!-- relations
relations:
  - type: guards
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.8
    note: BrainAdapter·라우터·기억 주입이 개정 약관의 허용선 안에 있는지 확인하는 안전장치
  - type: guards
    target: 2026-11-30-agent-architecture-roadmap.md
    weight: 0.8
    note: Phase 1~3에서 agy를 서버·Hermes·herdr로 부릴 때의 허용선
  - type: synergy
    target: 2026-11-29-herdr-and-orca-strategy.md
    weight: 0.7
    note: herdr-mcp로 agy pane에 일을 넣는 구성이 '하위 에이전트로 호출'로 허용됨
  - type: synergy
    target: ../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md
    weight: 0.7
    note: 구독(agy) 경로와 API 키 경로 중 어느 쪽을 쓸지 다시 나누는 근거
-->

**날짜** 2026-12-01 · **태그** `#Antigravity` `#agy` `#약관` `#Neon` `#GoogleAIPro` `#ACP` `#Hermes` `#herdr` `#control-room` `#BrainAdapter`

**한 줄** 2026-12-01 구글이 Antigravity 추가 약관 6조와 FAQ를 고쳐, **수정하지 않은 `agy`를 헤드리스(`agy -p`)·ACP로 띄우거나 다른 하네스의 도구·하위 에이전트로 부르는 것**이 명시적으로 허용됐다 — 여전히 금지는 **토큰·자격 증명을 꺼내 다른 소프트웨어에서 쓰기, 런타임 수정·우회, `agy`를 외부 에이전트 루프의 "원본 모델 프록시"로 쓰기, 여러 사람이 구독 나눠 쓰기** · **읽을 때** `agy`(구독 Neon)를 대시보드·Hermes·herdr·서버에서 자동으로 부릴 수 있는지 판단할 때

## 원본 질문 & 맥락

"구글이 오늘 약관을 개정했어. agy를 에이전트가 부릴 수 있게 됐어. 약관 다시 보고 지금 가능한 부분들 확인해주고, 기술 레포에 안 된다고 돼 있는 것들 싹 수정해줘"(2026-12-01 19:40).

그 전(2026-12-01 오전)까지의 판단은 이랬다: 약관 6조가 "구글이 제공하지 않은 제품과 함께 쓰는 것"을 막고, FAQ가 "소비자 요금제에서 `agy` 헤드리스를 제3자 에이전트로 감싸는 것은 지원하지 않는다"고 적어서, **구독 `agy`는 사람이 직접 입력하는 용도로만** 쓰고 대시보드·라우터·Hermes의 자동 두뇌는 **Gemini API 키(종량제)**로 만든다는 결론이었다. 이 문서는 그 결론을 개정 약관 기준으로 다시 연다.

## 기술 핵심 요약 (약관·FAQ 원문 확인, 2026-12-01)

### 허용 (6조 개정문 + FAQ)

| 허용되는 것 | 근거 |
|---|---|
| 수정하지 않은 하네스를 **지원되는 인터페이스**로 실행 | 6조 |
| 수정하지 않은 하네스를 **제3자 UI 안에** 넣기, ACP 포함 | 6조·FAQ |
| **다른 하네스의 도구 또는 하위 에이전트로** 호출 | 6조·FAQ |
| **헤드리스 모드**(`agy -p`) | 6조, FAQ "running the unmodified Antigravity CLI in headless mode is permitted" |
| 지원되는 확장 수단으로 설정: 커스텀 에이전트, **MCP 서버**, 스킬, 규칙, 훅, 플러그인, 지원되는 프롬프트 확장 | 6조 |

### 금지 (그대로 남음)

| 금지 | 우리 설계에서 해당될 수 있는 자리 |
|---|---|
| Antigravity가 준 권한·자격 증명(OAuth 토큰 등)을 공식 런타임 밖 제3자 소프트웨어에서 사용 | `~/.gemini/` 자격 증명을 복사해 다른 서버·프로그램에서 쓰기 |
| 런타임 수정·우회 | `agy` 바이너리·내부 API를 패치하거나 직접 호출 |
| 하네스를 **외부 에이전트 루프·추론 백엔드의 원본 모델 프록시**로 쓰기 | Hermes의 **모델 공급자(provider)**를 `agy`로 바꾸기, 우리 코드가 턴마다 자기 도구 정의·대화 기록을 넣고 `agy`를 "말만 하는 모델"로 돌리기 |
| 개인 권한을 여러 사용자에게 나누기·묶기·되팔기 | 대시보드를 남에게 열어 내 구독 Neon을 쓰게 하기 |

- **위반 시**: Antigravity 접근 정지, 재활성화 이의 절차 있음. 6조는 **Google 계정 전체에는 영향이 없다**고 적는다.
- **명시가 없는 것**: 시스템 프롬프트를 바깥에서 붙이는 것은 이름으로 나오지 않는다. "지원되는 프롬프트 확장"은 허용, "런타임 수정"은 금지라서, 지시는 **`AGENTS.md`/`GEMINI.md`·규칙·커스텀 에이전트**처럼 공식 확장 자리에 두는 편이 안전하다(판단).
- **예약·백그라운드 실행**: 약관·FAQ가 따로 다루지 않는다. 헤드리스가 허용이고 "자동 루프" 금지 문구가 빠졌으므로, 1인이 쓰는 예약 실행은 허용 범위로 읽힌다(판단, 공식 문구 아님).

### 운영상 주의 (약관 외)

- 헤드리스는 **미리 대화형 로그인**이 있어야 하고, 없으면 `authentication required`로 끝난다.
- 헤드리스는 권한을 물을 수 없어서 막힌 동작이 **자동 거부**되는데 결과가 `SUCCESS`로 올 수 있다 → 결과 JSON의 거부 목록을 반드시 확인한다(제3자 사용기).
- Neon 고강도 호출은 `--print-timeout`을 넉넉히(예: 300초) 주지 않으면 시간 초과가 난다(제3자 사용기).
- 서버(브라우저 없음) 로그인: SSH에서 인증 URL을 내 PC 브라우저로 열고 코드를 붙여넣는 방식, `agy acp --login`이 공식 지원된다. **자격 증명 파일 복사는 금지 쪽**이다.
- ARM64: ACP 서버가 39비트 가상 주소 커널에서 죽는 알려진 버그 보고가 있다. 오라클 A1을 받으면 `CONFIG_ARM64_VA_BITS`를 먼저 확인한다.

## 에이전트 적용 방안

### 바뀐 판정표 (2026-12-01 오전 → 개정 후)

| 구성 | 이전 판정 | 개정 후 |
|---|---|---|
| 대시보드 채팅창 → `agy acp`(내가 친 문장 그대로) | 보류(공식 근거 없음) | ✅ **허용**(제3자 UI·ACP) |
| `control-room` `BrainAdapter` → `agy -p`/stream-json, `agy`가 자기 루프와 MCP 도구로 일함 | ❌ 구독으로는 불가 → API 키 | ✅ **허용**(헤드리스·하위 에이전트) |
| Groq 라우터·코드 규칙이 "이 질문은 Neon"으로 정해 `agy`에 넘김 | ❌ | ✅ **허용**(다른 하네스가 하위 에이전트로 호출). 단 `agy`에 넘긴 뒤의 루프는 `agy`가 돈다 |
| Hermes가 스킬·도구로 `agy -p`를 불러 결과만 받음(무거운 일 위임) | ❌ | ✅ **허용**(도구·하위 에이전트) |
| Hermes의 **모델 공급자**를 `agy` 세션으로 교체 | ❌ | ❌ **여전히 금지**(원본 모델 프록시). Hermes 두뇌로 Neon을 쓰려면 API 키 |
| herdr pane에 `agy`를 띄우고 `herdr-mcp`/Neon이 일을 넣고 기다림 | 회색 지대 | ✅ **허용**(수정 안 한 하네스를 다른 하네스가 부름) |
| 결정 카드 답 뒤 백엔드가 `agy` 세션을 자동으로 이어 깨우기(`resume.py`식) | ❌ | ✅ 허용으로 읽힘(헤드리스 + 하위 에이전트). 같은 세션 이어가기는 `-c`/`--conversation` |
| 우리 코드가 매 턴 자기 시스템 프롬프트·도구 정의·전체 대화 기록을 붙여 `agy`를 모델처럼 씀 | ❌ | ❌ **금지 쪽**(원본 모델 프록시). 기억은 MCP 도구(`control-room` `/mcp`)나 규칙 파일로 넘긴다 |
| 오라클 서버에서 `agy` 직접 로그인(SSH URL+코드) 후 24시간 상시 | 미확인 | ✅ 공식 로그인 방식이면 허용. 토큰 복사는 금지 |
| 대시보드를 친구에게 열어 같이 쓰기 | ❌ | ❌ 공유 금지 그대로 |

### 설계 규칙 (이 문서 이후 기본값)

1. **`agy`가 일을 끝까지 하게 둔다.** 우리 쪽은 "무엇을 해 달라"는 요청 한 덩어리와 결과 회수만 한다. 턴마다 `agy` 출력을 받아 우리 코드가 다음 프롬프트를 지어 넣는 반복은 만들지 않는다(필요하면 그 반복은 API 키 경로로).
2. **도구는 MCP로, 지시는 규칙 파일로.** `control-room` `/mcp`·`/mcp-agenda`를 `agy mcp add`로 붙이고, 역할·원칙은 작업 폴더의 `AGENTS.md`/`GEMINI.md`에 둔다. 요청문에 긴 시스템 프롬프트를 붙이지 않는다.
3. **기억 연결은 MCP 읽기로.** "새 세션 첫 턴에 요약을 시스템 프롬프트로 주입"하던 설계는 **`agy`가 MCP 도구로 최근 요약을 읽게** 바꾼다.
4. **Hermes는 위임만.** Hermes 두뇌(공급자)는 지금의 무료·API 모델 그대로, 무거운 판단·코딩은 Hermes 도구가 `agy -p`를 불러 결과만 받는다.
5. **1인 전용.** 대시보드·텔레그램 봇은 Tailscale 안 나 혼자. 다른 사람이 쓰면 그 사람 몫은 API 키.
6. **결과는 검증한다.** 헤드리스 결과의 거부 목록·종료 코드를 확인하고, 실패를 `SUCCESS`로 믿지 않는다.

### Neon 구독 한도를 아끼는 규칙 (그대로 유효)

- 기다리기·상태 확인·창 읽기·로그 자르기 같은 **기계적인 지휘는 파이썬**이, **판단이 필요한 순간만 `agy`**.
- 잡무는 Groq·Hydrogen 무료, 쓰기·삭제는 코드 규칙이 판단, 애매하면 Neon으로 에스컬레이션.
- API 크레딧($10/월)은 PC·서버의 `agy`가 모두 안 될 때의 예비, 또는 Hermes 두뇌로 Neon이 필요할 때만.

## 참고 링크

- Antigravity 추가 약관(6조): https://antigravity.google/terms
- Antigravity FAQ(제3자 도구·헤드리스): https://antigravity.google/docs/faq
- 개정 보도: https://news.sulat.com/2026/12/01/antigravity-terms-update/
- 하위 에이전트 사용기(제3자, 운영 주의): https://flaviocopes.com/antigravity-subagent/
- 개정 전 논의(참고): https://github.com/google-antigravity/antigravity-cli/issues/1493 · https://discuss.ai.google.dev/t/a-question-regarding-the-usage-limitations-of-antigravity-acp/202556
- ACP 문서: https://antigravity.google/docs/cli/acp

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🛡️ 안전장치 (0.8): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — BrainAdapter·라우터·기억 주입이 개정 약관의 허용선 안에 있는지 확인하는 안전장치
- 🛡️ 안전장치 (0.8): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — Phase 1~3에서 agy를 서버·Hermes·herdr로 부릴 때의 허용선
- 🤝 함께 쓰기 (0.7): [herdr · Orca 비교와 1차 전략 — 에이전트용 터미널 작업대 vs 사람용 관제 앱](2026-11-29-herdr-and-orca-strategy.md) — herdr-mcp로 agy pane에 일을 넣는 구성이 '하위 에이전트로 호출'로 허용됨
- 🤝 함께 쓰기 (0.7): [Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나](../03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) — 구독(agy) 경로와 API 키 경로 중 어느 쪽을 쓸지 다시 나누는 근거

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.8): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](2026-12-23-three-ai-universal-harness.md) — `agy`(Neon)를 래퍼·워커로 불러도 되는지 — 2026-12-01 약관 개정 6조를 먼저 확인

<!-- GRAPH_LINKS_END -->
