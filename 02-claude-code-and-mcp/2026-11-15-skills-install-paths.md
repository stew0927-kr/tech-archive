# 클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점

<!-- relations
relations:
  - type: synergy
    target: 2026-11-26-design-skills-5.md
    weight: 0.7
    note: 설치 경로 규칙 위에 실제 디자인 스킬 5종을 얹은 기록
-->

**날짜** 2026-11-15 · **태그** `#스킬` `#플러그인` `#보안감사` `#설치경로`

**한 줄** 보안 감사 스킬은 DB·인증 표면이 생긴 뒤(스토어 테스트 배포 직전)에 돌려야 의미가 있고, 설치는 전역 ~/.claude/skills/ 또는 npx skills add -g · **읽을 때** 스킬 설치 위치와 보안 감사 시점을 정할 때

## 원본 질문 & 캡처

"클로드코드 보안감사스킬 클라우드플레어가 있어. 이 스킬은 조원들이랑 최종 앱과 데이터베이스까지 만든 다음에 사용하는 게 맞을까?", "클로드코드에 find skill이랑 mcp builder 까는 프롬프트를 줘", "병렬로 가능하겠지?", "이건 터미널 클로드에서만 쓰는 거야? 클로드 앱이나 모바일 클로드에서는?"이라고 물었다.

## 기술 핵심 요약

- **보안 감사 타이밍**: DB·인증 표면이 없는 단계에서 돌리면 얻을 게 없다. **Supabase DB·Admin Web 연결 후, 스토어 테스트 배포 직전**에 돌려 DB 키 노출·RLS 누락을 점검하는 것이 맞다.
- **설치 명령**(전역 `~/.claude/skills/`):
  - `npx skills add vercel-labs/skills --skill find-skills -g`
  - `npx skills add anthropics/skills --skill mcp-builder -g`
  - 전역 설치라 **진행 중인 코드 작업과 충돌 없이 새 터미널에서 병렬 설치 가능**.
- **공유 범위(중요)**:
  - PC 앱 `Code` 탭(로컬)은 `~/.claude/`를 **공유** → 터미널과 같은 스킬을 본다.
  - 모바일 앱·웹 `claude.ai/code`는 **앤트로픽 클라우드 임시 컨테이너**에서 돌아 PC와 자동 동기화되지 않는다.
  - `claude.ai` 일반 채팅의 Skills는 또 별개(계정 단위 업로드).
- **정정 기록**: 11-12에 "터미널에서 플러그인을 껐다"고 잘못 기억했으나, 실제로는 토글 방법(`/plugin` → `Installed` 탭)만 안내했을 뿐 끈 기록이 없었다 → 설치 위치를 묻는 질문에는 **기록 대조 후** 답한다.

## 에이전트 적용 방안

- **오라클 서버**: 서버에는 `-g` 전역 설치로 스킬을 넣고, `~/.claude`를 git으로 관리하면 서버 재생성 시 복원이 빠르다.
- **Hermes**: 위임(`claude -p`) 시 사용할 스킬을 서버 전역에 미리 깔아두고, 프로젝트별 스킬은 저장소 `.claude/skills/`에 둔다.
- **control-room**: 배포 직전 체크리스트에 "보안 감사 스킬 실행" 항목을 넣어 시점을 고정.

## 참고 링크

- https://github.com/vercel-labs/skills
- https://github.com/anthropics/skills

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [클로드 디자인 스킬 5종 추가 — 파일 수 제한과 추천기](2026-11-26-design-skills-5.md) — 설치 경로 규칙 위에 실제 디자인 스킬 5종을 얹은 기록

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.8): [Skills over MCP — 스킬 원본을 n8n 한곳에 두기](../00-threads-automation-inbox/2026-12-04-skills-over-mcp-n8n.md) — 스킬을 어디에 두고 누가 읽는가 — 설치 경로의 클라이언트별 중복 문제를 서버 한곳으로 모으는 답
- 🤝 이 문서와 함께 쓰기 (0.7): [Everything Claude Code(ECC) — 계획→테스트→리뷰→기억 루프를 플러그인 하나로 묶은 종합 하네스 팩](2026-12-12-everything-claude-code-ecc.md) — ECC에서 원하는 스킬만 뽑아 넣을 목적지가 이 문서의 설치 경로(~/.claude/skills vs 프로젝트 .claude/skills, 중첩 금지)
- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](../07-claude-duet-and-muse/2026-12-12-claude-duet-setup-and-context.md) — 듀엣은 claude.ai 계정 스킬만 읽는다 — 로컬 설치 경로와 다르므로 이관 위치를 먼저 확인
- 🤝 이 문서와 함께 쓰기 (0.6): [클로드로 에이전트 7가지 만드는 법 — 도구·스킬·순차·병렬·라우터·휴먼인더루프·오케스트레이터 (Notion 원문 수록)](../01-agents-and-orchestration/2026-11-30-claude-7-agent-patterns.md) — 스킬 에이전트의 설치 경로(.claude/skills vs ~/.claude/skills)
- 🤝 이 문서와 함께 쓰기 (0.6): [클로드 코드 플러그인 34가지 — 설치 명령·저장소·라이선스 한 번에 (learn.bizni.us 원문 수록)](2026-11-30-claude-code-34-plugins.md) — 플러그인 vs 스킬 폴더 vs MCP 등록 — 설치 위치가 갈리는 지점
- ↔️ 비교/대안으로 참조함 (0.5): [클로드 트레이더 스킬(Trader Skill) — SEC 공시·실적·의원 거래를 공개 자료로 직접 읽기 (learn.bizni.us 원문 수록)](2026-11-30-claude-trader-skill-sec.md) — 플러그인 설치 vs ~/.claude/skills 직접 복사 — 이름 앞에 묶음 이름이 붙는 차이

<!-- GRAPH_LINKS_END -->
