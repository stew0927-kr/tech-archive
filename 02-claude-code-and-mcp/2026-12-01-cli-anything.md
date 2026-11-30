# CLI-Anything & CLI-Hub — GUI 데스크톱 앱을 에이전트용 CLI로 바꾸는 하네스

<!-- relations
relations:
  - type: synergy
    target: 2026-11-27-mcp-code-mode.md
    weight: 0.7
    note: 에이전트에게 무거운 MCP 대신 CLI + SKILL.md를 주는 같은 방향성
  - type: alternative
    target: 2026-12-01-playwright-vs-playwriter.md
    weight: 0.6
    note: 웹 앱 제어는 Playwright/Playwriter, 로컬 데스크톱 GUI 앱 제어는 CLI-Anything
  - type: guards
    target: ../03-models-and-apis/2026-11-29-free-llm-compare.md
    weight: 0.5
    note: /cli-anything 7단계 자동 생성은 토큰 소모가 커서 Claude Pro 한도 관리 필요
-->

**날짜** 2026-12-01 · **태그** `#CLI-Anything` `#CLI-Hub` `#ClaudeCode` `#Hermes` `#SKILL` `#GUI자동화` `#오픈소스`

**한 줄** `HKUDS/CLI-Anything`은 GIMP·Blender·LibreOffice·draw.io·OBS 같은 데스크톱 GUI 앱을 에이전트가 바로 부릴 수 있는 상태 기반 CLI(`--json`, REPL, undo/redo)로 바꾸거나(`CLI-Anything` 플러그인), 이미 만들어진 하네스를 받아 쓰는(`CLI-Hub`) 도구다 — 새 CLI 자동 생성은 토큰을 많이 먹으므로, 실전에서는 **`CLI-Hub` 메타 스킬**을 먼저 깔아 다이어그램·문서 변환에 쓰는 편이 가성비가 높다 · **읽을 때** 발표자료 도식(`draw.io`)이나 오피스·영상 툴을 에이전트에 붙이고 싶을 때, `/cli-anything`으로 새 하네스를 생성할지 판단할 때

## 원본 질문 & 캡처

"클로드 cli anything은 어때? 알려주고 어떻게 쓸 수 있을까?"라는 질문과 함께, 이후 `tech-archive`에 별도 문서로 저장해 달라는 요청으로 정리했다. 이번 요청은 텍스트만 있었고 캡처는 없다.

확인 시점은 2026-12-01이며, `HKUDS/CLI-Anything` 공식 GitHub 저장소(Apache-2.0, 68k+ stars)와 `cli-anything-plugin/README.md`를 기준으로 작성했다.

## 기술 핵심 요약

### 1) 두 가지 사용 경로

| 구분 | **경로 A: CLI-Hub (바로 설치해 쓰기)** | **경로 B: CLI-Anything 플러그인 (새로 생성)** |
|---|---|---|
| 목적 | 이미 만들어진 GUI 앱용 CLI를 검색·설치해 사용 | 레지스트리에 없는 앱·저장소용 CLI를 직접 빌드 |
| 설치 명령 | `pip install cli-anything-hub`<br>`npx skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill -g -y` | Claude Code에서:<br>`/plugin marketplace add HKUDS/CLI-Anything`<br>`/plugin install cli-anything` |
| 실행 방식 | 에이전트가 메타 스킬을 보고 `cli-hub search/install` 후 해당 CLI의 `SKILL.md`를 읽어 실행 | `/cli-anything <로컬 경로 또는 GitHub URL>` (필요 시 `/cli-anything:refine`으로 보완) |
| 토큰 비용 | 낮음 (미리 만들어진 CLI와 `SKILL.md`만 소비) | **높음** (7단계 파이프라인 전체를 LLM이 분석·구현·테스트) |

### 2) 생성 파이프라인 (7단계)

`/cli-anything <software>`를 실행하면 플러그인(`HARNESS.md`)이 아래 순서를 밟아 `agent-harness/cli_anything/<app>/` 패키지를 만든다.

1. **Analyze**: 소스코드·백엔드 엔진(MLT, GEGL, XML/JSON 데이터 모델 등)과 GUI 액션을 API에 매핑해 SOP 문서 생성
2. **Design**: 명령 그룹, 상태 모델, human/JSON 출력 포맷 설계
3. **Implement**: Click 기반 CLI + REPL(`ReplSkin`), `--json` 플래그, 세션 undo/redo 구현
4. **Plan Tests / Write Tests / Document**: `TEST.md` 및 단위·E2E 테스트 작성·실행
5. **Publish / Install**: `setup.py` 생성 및 `SKILL.md` 동봉, `pip install -e .`로 PATH 등록 (`cli-anything-<app>`)

### 3) 주의할 제약 사항

- **원본 데스크톱 앱 필수**: `cli-hub install gimp`나 `draw.io` CLI를 깔아도 실제 렌더링·변환을 수행하는 **원본 데스크톱 애플리케이션이 같은 PC에 설치되어 있어야** 동작한다.
- **대상 범위 제한**: 소스코드나 파일 포맷(XML/JSON 등)이 열려 있는 앱에 적합하며, 비공개 상용 바이너리나 순수 GPU/실시간 인터랙션 앱에는 적합하지 않다.
- **Windows 환경**: Claude Code가 내부 셸 명령을 `bash`로 실행하므로 Git for Windows(`bash`·`cygpath` 포함) 또는 WSL 환경이 없으면 `cygpath: command not found` 오류로 실패할 수 있다.

## 에이전트 적용 방안

### 준혁님 환경에서의 추천 쓰임새

1. **추천 (가성비 높음): `CLI-Hub` 메타 스킬만 먼저 도입**
   - 공모전·캠포 발표자료에 들어갈 아키텍처 도식(`draw.io` CLI → PNG 내보내기), 문서 포맷 변환(`LibreOffice`), 간단한 영상 컷(`Shotcut`)처럼 GUI 앱 산출물이 필요할 때 유용하다.
   - `CLI-Hub` 메타 스킬(`cli-hub-meta-skill`)은 Claude Code, Codex, Antigravity, Hermes 계열 에이전트에서 공용으로 쓸 수 있다.
2. **비추천 (불필요): 기존 CLI/MCP 프로젝트에 `/cli-anything` 돌리기**
   - `shorts-pipeline`처럼 이미 Python CLI + MCP 도구를 갖춘 프로젝트에는 돌릴 필요가 없다.
   - `/cli-anything` 7단계 생성은 Claude Pro 5시간/주간 한도를 크게 소모하므로, 꼭 필요한 오픈소스 GUI 앱이 레지스트리에 없을 때만 제한적으로 사용한다.

### 도입 체크리스트

- [ ] Windows PC에 Git for Windows(또는 WSL) 및 Python 3.10+ 확인
- [ ] `pip install cli-anything-hub` 설치 후 `cli-hub list`로 필요한 앱(예: `draw.io`, `libreoffice`) 지원 여부 확인
- [ ] 에이전트에 `npx skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill -g -y` 등록
- [ ] 사용할 원본 데스크톱 앱이 PC에 설치되어 있는지 확인

## 참고 링크

- 공식 저장소: https://github.com/HKUDS/CLI-Anything
- CLI-Hub 레지스트리: https://clianything.cc/
- Claude Code 플러그인 README: https://github.com/HKUDS/CLI-Anything/blob/main/cli-anything-plugin/README.md

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): ["MCP 시대가 끝나가고 있다" — Code Mode와 Programmatic Tool Calling](2026-11-27-mcp-code-mode.md) — 에이전트에게 무거운 MCP 대신 CLI + SKILL.md를 주는 같은 방향성
- ↔️ 비교/대안 (0.6): [Playwright vs Playwriter — 격리 브라우저를 새로 띄울 것인가, 내 크롬 탭에 붙을 것인가](2026-12-01-playwright-vs-playwriter.md) — 웹 앱 제어는 Playwright/Playwriter, 로컬 데스크톱 GUI 앱 제어는 CLI-Anything
- 🛡️ 안전장치 (0.5): [무료 LLM 3종 비교 — Nemotron 3 Ultra · Gemini 3.8 Flash · Groq](../03-models-and-apis/2026-11-29-free-llm-compare.md) — /cli-anything 7단계 자동 생성은 토큰 소모가 커서 Claude Pro 한도 관리 필요

<!-- GRAPH_LINKS_END -->
