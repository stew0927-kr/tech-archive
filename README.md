# 기술 아카이브 (tech-archive)

스레드·레딧·인스타·커뮤니티에서 가져온 **AI·에이전트·자동화·인프라 기술 질문**을 원본 캡처와 함께 정리한 개인 아카이브입니다. 날짜는 질문한 날(2026-11-11 ~ 2026-11-29) 기준입니다.

각 문서는 같은 5개 섹션으로 되어 있습니다.

1. **원본 질문 & 캡처** — 당시 무엇을 보고 무엇을 물었는지 (화면 캡처만 첨부, 카메라 촬영 사진은 제외)
2. **기술 핵심 요약** — 그 기술이 무엇이고, 비용·제한·함정은 무엇인지 당시 조사한 사실
3. **에이전트 적용 방안** — `Hermes` · `control-room` · `shorts-pipeline` · 오라클 서버에 어떻게 붙일지
4. **참고 링크** — 공식 문서·GitHub·블로그

## 요약

| 항목 | 값 |
|---|---|
| 기간 | 2026-11-11 ~ 2026-11-29 |
| 문서 수 | **44** |
| 카테고리 | 6개 |
| 첨부 캡처 | `assets/{YYYY-MM-DD}/` (화면 스크린샷만) |

## 카테고리

- [`01-agents-and-orchestration/`](01-agents-and-orchestration/) **에이전트 & 오케스트레이션** — 에이전트 프레임워크, 관제·시각화 UI, 훅/하네스, 원격 제어, 로컬 에이전트 앱, 비동기 공유 창구 (12개)
- [`02-claude-code-and-mcp/`](02-claude-code-and-mcp/) **Claude Code & MCP** — 클로드 코드 모드·CLI·스킬·플러그인·Mod, MCP 커넥터, Duet/Mythos (13개)
- [`03-models-and-apis/`](03-models-and-apis/) **모델 & API** — 무료 LLM 비교, Gemini 4 계열, Hermes 다중 모델/폴백 (2개)
- [`04-video-and-content-ai/`](04-video-and-content-ai/) **영상·콘텐츠 AI** — Higgsfield·OpenDesign·Isom Studio·papercraft 쇼츠 파이프라인 (4개)
- [`05-infra-and-device/`](05-infra-and-device/) **인프라 & 디바이스** — 오라클 클라우드·VPS·도커·Cloudflare·맥미니·안드로이드 기기 자동화 (11개)
- [`06-tools-and-ui/`](06-tools-and-ui/) **툴 & 기타** — 자동화 경계/정책, 코드 구조 원칙 (2개)

## 에이전트 & 오케스트레이션 (01-agents-and-orchestration)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-27 | [openjarvis](01-agents-and-orchestration/2026-11-27-openjarvis.md) | 스탠포드 OpenJarvis — 로컬 모델로 돌리는 개인 AI 비서 | — |
| 2026-11-27 | [posteady](01-agents-and-orchestration/2026-11-27-posteady.md) | Posteady — 클로드 커스텀 커넥터로 붙는 SNS 발행 플러그인 | ✅ |
| 2026-11-28 | [jsk-hud](01-agents-and-orchestration/2026-11-28-jsk-hud.md) | jsk-hud — 옵시디언 볼트를 60fps 3D 네온 대시보드로 | ✅ |
| 2026-11-28 | [lablab-aigo20](01-agents-and-orchestration/2026-11-28-lablab-aigo20.md) | 래블업 AI:GO 2.0 — PC에서 도는 로컬 AI 에이전트 앱(도커 샌드박스·Codex OAuth) | ✅ 2장 |
| 2026-11-28 | [hermes-claude-code-oauth](01-agents-and-orchestration/2026-11-28-hermes-claude-code-oauth.md) | Hermes에 Claude Code를 OAuth로 붙이기 — 구독 한도로 위임 | — |
| 2026-11-29 | [orca](01-agents-and-orchestration/2026-11-29-orca.md) | Orca — 여러 CLI 에이전트를 한 화면에서 병렬 실행하는 관제 앱 | ✅ |
| 2026-11-29 | [aside-discord-remote](01-agents-and-orchestration/2026-11-29-aside-discord-remote.md) | Aside + 디스코드 vs Claude 리모트 컨트롤 | ✅ 2장 |
| 2026-11-29 | [agent-office-ui](01-agents-and-orchestration/2026-11-29-agent-office-ui.md) | 가상 오피스 UI — 서브에이전트를 눈으로 보는 스킬 | ✅ |
| 2026-11-29 | [hermes-hook-harness](01-agents-and-orchestration/2026-11-29-hermes-hook-harness.md) | Hermes 훅 하네스 — 프롬프트 말고 코드로 강제하기 | — |
| 2026-11-29 | [gemini-neon-dashboard-orchestrator](01-agents-and-orchestration/2026-11-29-gemini-neon-dashboard-orchestrator.md) | Neon을 대시보드 오케스트레이터로 — agy/Orca 세션 + Groq 라우터 | — |
| 2026-11-29 | [herdr-and-orca-strategy](01-agents-and-orchestration/2026-11-29-herdr-and-orca-strategy.md) | herdr vs Orca — 중복 70%·상호보완, 오라클+구독 CLI 구조, 1차는 herdr만 | — |
| 2026-11-29 | [async-agent-inbox-protocol](01-agents-and-orchestration/2026-11-29-async-agent-inbox-protocol.md) | 피클·대시보드 비동기 공유 창구 — `control-room` 중앙 `agent-inbox/`, 폴더 이동 선점 + 하트비트 1시간/3시간 판단 | — |

## Claude Code & MCP (02-claude-code-and-mcp)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-11 | [claude-code-modes](02-claude-code-and-mcp/2026-11-11-claude-code-modes.md) | Claude Code 실행 모드 — 오토모드·플랜모드·`/model opusplan` | — |
| 2026-11-15 | [skills-install-paths](02-claude-code-and-mcp/2026-11-15-skills-install-paths.md) | 클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점 | — |
| 2026-11-16 | [agent-instruction-file-limits](02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md) | 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md | ✅ |
| 2026-11-17 | [codex-guide-and-connectors](02-claude-code-and-mcp/2026-11-17-codex-guide-and-connectors.md) | Codex 사용 조원용 가이드와 커넥터·플러그인 현황 | — |
| 2026-11-20 | [claude-cli-noninteractive](02-claude-code-and-mcp/2026-11-20-claude-cli-noninteractive.md) | 클로드 CLI 설치와 비대화형(`claude -p`) 모드 | — |
| 2026-11-20 | [claude-desktop-computer-use](02-claude-code-and-mcp/2026-11-20-claude-desktop-computer-use.md) | Claude Desktop Computer use로 PC 앱 자동 조작·예약 실행 | — |
| 2026-11-25 | [mcp-4kinds](02-claude-code-and-mcp/2026-11-25-mcp-4kinds.md) | MCP 4종 조사 — 구글·Composio·Baalda·(미확인)hapoprame | — |
| 2026-11-25 | [hyperframes-mcp](02-claude-code-and-mcp/2026-11-25-hyperframes-mcp.md) | HyperFrames — 영상 제작 MCP 두 갈래 | — |
| 2026-11-26 | [design-skills-5](02-claude-code-and-mcp/2026-11-26-design-skills-5.md) | 클로드 디자인 스킬 5종 추가 — 파일 수 제한과 추천기 | — |
| 2026-11-27 | [claude-code-mods-4](02-claude-code-and-mcp/2026-11-27-claude-code-mods-4.md) | "Orca가 필요 없어지는" Claude Code Mod 4종 | ✅ |
| 2026-11-27 | [mcp-code-mode](02-claude-code-and-mcp/2026-11-27-mcp-code-mode.md) | "MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling | ✅ |
| 2026-11-29 | [claude-duet](02-claude-code-and-mcp/2026-11-29-claude-duet.md) | Claude Duet 대기신청 — 입력 항목과 조건 | ✅ |
| 2026-11-29 | [claude-mythos-cvp](02-claude-code-and-mcp/2026-11-29-claude-mythos-cvp.md) | Claude Mythos / CVP — 신청·심사 단계·통과 가능성 | ✅ 2장 |

## 모델 & API (03-models-and-apis)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-29 | [free-llm-compare](03-models-and-apis/2026-11-29-free-llm-compare.md) | 무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq | — |
| 2026-11-29 | [gemini-4-neon-hydrogen](03-models-and-apis/2026-11-29-gemini-4-neon-hydrogen.md) | Gemini 4 Neon / Hydrogen — Hermes 두뇌로 쓸 수 있나 | — |

## 영상·콘텐츠 AI (04-video-and-content-ai)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-29 | [higgsfield-pricing](04-video-and-content-ai/2026-11-29-higgsfield-pricing.md) | Higgsfield 블랙프라이데이 세일과 API 단가 | ✅ |
| 2026-11-29 | [isom-studio](04-video-and-content-ai/2026-11-29-isom-studio.md) | Isom Studio 구조 이식 — 편(Episode) 단위 편집기 설계 | ✅ 3장 |
| 2026-11-29 | [opendesign-go](04-video-and-content-ai/2026-11-29-opendesign-go.md) | OpenDesign $7 `Go` — 대본엔 되고 이미지·TTS엔 안 되는 이유 | ✅ |
| 2026-11-29 | [papercraft-shorts-pipeline](04-video-and-content-ai/2026-11-29-papercraft-shorts-pipeline.md) | 종이인형 신화 쇼츠 — papercraft 엔진과 반자동 파이프라인 | — |

## 인프라 & 디바이스 (05-infra-and-device)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-16 | [vworld-ngii-api](05-infra-and-device/2026-11-16-vworld-ngii-api.md) | 국토지리정보원 영상지도 API vs 브이월드 | — |
| 2026-11-26 | [cloudflare-pages-upload](05-infra-and-device/2026-11-26-cloudflare-pages-upload.md) | Cloudflare Pages Direct Upload — 관리자 웹 배포 경로 | — |
| 2026-11-26 | [github-device-auth](05-infra-and-device/2026-11-26-github-device-auth.md) | GitHub `Authorize your device` — 8자리 코드는 어디서 보나 | — |
| 2026-11-27 | [linux-server-docker-trina](05-infra-and-device/2026-11-27-linux-server-docker-trina.md) | Trina AX · 리눅스 서버 · 도커 — 지금 필요한가 | — |
| 2026-11-28 | [mac-mini](05-infra-and-device/2026-11-28-mac-mini.md) | 맥미니는 무엇이고, 지금 필요한가 | — |
| 2026-11-28 | [oracle-signup-card](05-infra-and-device/2026-11-28-oracle-signup-card.md) | 오라클 클라우드 가입 — 체크카드 거절과 MFA 통과기 | ✅ 4장 |
| 2026-11-29 | [oracle-free-tier-risks](05-infra-and-device/2026-11-29-oracle-free-tier-risks.md) | 오라클 무료 티어의 함정 — 무통보 정지와 요금 폭탄 | — (카메라 촬영분 제외) |
| 2026-11-29 | [oracle-a1-retry-script](05-infra-and-device/2026-11-29-oracle-a1-retry-script.md) | 오라클 오사카 A1(2 OCPU·12GB) — 자동 재시도 스크립트 | — (카메라 촬영분 제외) |
| 2026-11-29 | [hostinger-vps](05-infra-and-device/2026-11-29-hostinger-vps.md) | Hostinger — 오라클 대신 유료 VPS를 살 필요가 있나 | ✅ |
| 2026-11-29 | [app-cloning-freeze](05-infra-and-device/2026-11-29-app-cloning-freeze.md) | 앱 복제(Island·Shelter)와 앱 동결 — 업무용 보조 에이전트 | — |
| 2026-11-29 | [shizuku-autojs6](05-infra-and-device/2026-11-29-shizuku-autojs6.md) | Shizuku + AutoJs6 — 루팅 없이 폰 화면 자동 조종 | ✅ |

## 툴 & 기타 (06-tools-and-ui)

| 날짜 | 문서 | 한 줄 요약 | 캡처 |
|---|---|---|---|
| 2026-11-13 | [toss-automation-policy](06-tools-and-ui/2026-11-13-toss-automation-policy.md) | 토스 "0원 뽑기" 자동화는 왜 안 되나 — 구조적 불가 + 정책 리스크 | — |
| 2026-11-29 | [code-structure-for-review](06-tools-and-ui/2026-11-29-code-structure-for-review.md) | "나중에 더 똑똑한 모델이 구조를 뜯어볼" 코드 짜기 | — |

## 태그로 찾기

문서 첫 줄의 `**태그**` 값으로 검색합니다. GitHub 검색 예시:

```
repo:stew0927-kr/tech-archive agent 훅
repo:stew0927-kr/tech-archive OracleCloud
repo:stew0927-kr/tech-archive MCP
```

주요 태그: `#agent` `#Hermes` `#ClaudeCode` `#MCP` `#스킬` `#LLM` `#OracleCloud` `#VPS` `#도커` `#Cloudflare` `#안드로이드` `#영상AI` `#shorts-pipeline` `#control-room` `#herdr` `#Orca` `#tmux` `#약관`

## 수록 기준

- **포함**: 스레드·레딧·인스타·커뮤니티에서 가져온 기술 질문(사진 첨부 여부와 무관), 도구·모델·인프라 조사, 에이전트 설계 논의
- **제외**: 일상 잡담, 학교 수업·과제·시험, 합주실 예약, 단순 쇼핑·퀴즈·요금제 비교, 캠포 단순 진행 로그
- **이미지**: 화면 캡처본만. 폰 카메라로 찍은 모니터·실물 사진(`camera-*`)은 개인 화면이 담겨 있어 제외
- **비밀값·개인정보**: 주소·카드번호·API 키·토큰은 문서에 남기지 않음(경로·절차만 기록)

## 갱신 방법

새 기술 질문이 생기면 해당 카테고리에 `YYYY-MM-DD-{slug}.md`를 추가하고, 캡처는 `assets/{YYYY-MM-DD}/`에 넣은 뒤 이 표에 한 줄 추가합니다. 이미지 경로는 문서 위치 기준 `../assets/{YYYY-MM-DD}/...` 입니다.
