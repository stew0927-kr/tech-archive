# 에이전트 지침 파일은 몇 KB까지 읽히나 — CLAUDE.md vs AGENTS.md

**날짜** 2026-11-16 · **태그** `#ClaudeCode` `#Codex` `#AGENTS.md` `#팩트체크`

**한 줄** 20KB 하드 컷오프는 과장 — CLAUDE.md는 4MB까지 읽고 200줄 이하 권장, Codex AGENTS.md는 기본 32KB에서 뒤가 잘린다 · **읽을 때** CLAUDE.md/AGENTS.md의 분량·구조를 설계할 때

## 원본 질문 & 캡처

"에이전트가 읽어오는 지침 파일이 20kB를 넘어가면 그 이상을 읽지 못한다"는 스레드 게시물 캡처를 보내며 **"사실이야? 내 지침은 어떻게 돼 있어?"**라고 물었다.

![캡처](../assets/2026-11-16/1000051844-60b047a3c92f4762b56caf22549e4bf7.jpg)

## 기술 핵심 요약

- **결론: 반만 사실.** 20KB 하드 컷오프는 과장이다.
- **Claude Code `CLAUDE.md`**: 최대 **4MB**까지 전부 읽는다. 다만 주의력 분산을 막기 위해 **200줄 이하 권장**(강제 아님). `MEMORY.md`만 200줄/25KB 제한.
- **Codex `AGENTS.md`**: 기본 **32KB**(`project_doc_max_bytes`) 상한이 있어 초과분은 **뒤가 잘린다**. → "20KB 넘으면 못 읽는다"는 Codex 쪽 동작을 Claude에 잘못 옮긴 이야기.
- **실측(당시 캠포 저장소)**: `CLAUDE.md` 11바이트(`@AGENTS.md` 한 줄), `AGENTS.md` 2,841바이트(42줄), `.claude/agents/` 5개 파일 각 1.3~1.9KB → 권장치의 1/10 수준으로 매우 슬림.

## 에이전트 적용 방안

- **Hermes**: 시스템 지침은 "짧고 항상 참인 규칙"만 남기고, 상황별 절차는 스킬/문서로 분리(참조 로딩). 긴 지침은 뒷부분이 무시되거나 주의를 흐린다.
- **control-room / shorts-pipeline**: `CLAUDE.md`는 `@AGENTS.md` 한 줄로 두고 실제 규칙은 `AGENTS.md`에 모으는 현재 패턴 유지. 리팩터링 때 **줄 수를 지표로** 관리.
- **Codex 조원**: `AGENTS.md`가 32KB를 넘지 않게 문서를 쪼개고, 상세 설계는 `docs/`로 분리 후 링크.

## 참고 링크

- https://docs.anthropic.com/en/docs/claude-code/memory
- https://github.com/openai/codex (`project_doc_max_bytes`)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- 🔗 이 문서를 선행 조건으로 참조함 (1.0): [1인 사업의 'AI 직원' — 규칙 파일 4개와 출력 계약이 검토 시간을 줄인다](../00-threads-inbox/2026-12-02-solo-business-rule-files.md) — 규칙 파일·MEMORY.md의 분량 상한 — 150줄·500줄 같은 숫자의 근거
- 🤝 이 문서와 함께 쓰기 (0.7): [AI가 기존 코드를 덮어쓸 때 — 먼저 읽기·diff만·한 파일 한 기능](../00-threads-automation-inbox/2026-12-04-overwrite-guard-read-diff.md) — CLAUDE.md/GEMINI.md에 규칙을 고정하는 위치와 길이 한도 — 200줄 권장이 준수율의 전제
- 🤝 이 문서와 함께 쓰기 (0.7): [지시 계층 — 에이전트는 폴더 하나에서 시작하고, 위임은 세 줄에서 갈린다](../00-threads-inbox/2026-12-02-agent-instruction-layer.md) — AGENT.md·SKILLS.md 분량 한계의 실측 근거
- 🤝 이 문서와 함께 쓰기 (0.7): [3종 AI 범용 하네스 — Claude Code·Codex·Antigravity 중 누구를 메인으로 세워도 도는 "AI 회사" 개편기](../01-agents-and-orchestration/2026-12-23-three-ai-universal-harness.md) — `AGENTS.md` 공용화와 34,686B→21,416B 압축의 근거 — Codex의 32KB 뒤 잘림 상한과 함께 읽는다
- 🤝 이 문서와 함께 쓰기 (0.7): [Claude Duet 세팅 — 메모리 청소·채널 조직도·거부 목록·스킬 이관 19종](../07-claude-duet-and-muse/2026-12-12-claude-duet-setup-and-context.md) — 규칙·메모리도 지침 파일과 같은 분량 문제 — 짧고 판정 가능한 문장만 남긴다
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [평가 대상에게 아무것도 모르게 — 설정·기억·도구를 4겹으로 끊는 격리](../00-threads-automation-inbox/2026-12-04-eval-context-isolation.md) — 상위 디렉터리 CLAUDE.md가 자동 로드되는 성질이 격리를 깨는 경로 — --bare로 차단

<!-- GRAPH_LINKS_END -->
