# 클로드 디자인 스킬 5종 추가 — 파일 수 제한과 추천기

**날짜** 2026-11-26 · **태그** `#스킬` `#디자인` `#UIUX` `#설치`

**한 줄** 디자인 스킬 5종은 Ui ux pro max(83파일)·Design taste frontend 등이고, zip 업로드 200파일 제한 때문에 핵심 파일만 넣었다 · **읽을 때** 디자인 스킬을 추가·적용할 때

## 원본 질문 & 캡처

(2026-11-26 캠포 2차 피드백 대화 중) 디자인 스킬 5종을 `claude.ai` 계정에 추가하도록 지시했고, 이어 "범용 스킬 추천기"가 있는지 물었다.

## 기술 핵심 요약

- **추가된 5종**:
  - `Ui ux pro max` — 83파일
  - `Design taste frontend` — zip 업로드 **200파일 제한** 때문에 핵심 167파일만
  - `Apple liquid glass` — 범용 9파일
  - `Astryx`
  - `Popular web designs` — 56파일
- **업로드 제약**: 클로드 스킬 zip은 **파일 수 제한**이 있어 대형 스킬은 핵심 파일만 추려 올려야 한다(레퍼런스 이미지·예제를 덜어내고 `SKILL.md`·핵심 md 유지).
- **스킬 추천기**: 공식 디렉토리에는 없음. `vercel-labs/skills`의 **`find-skills`**를 터미널에 추가하면 이름·용도로 검색 가능.
- **적용 위치 차이**: `claude.ai` 일반 채팅 Skills는 프롬프트 지침 문서 기반 → 슬라이드·문서 디자인에 바로 효과. 실행형(브라우저 등)은 Claude Code 전용.

## 에이전트 적용 방안

- **shorts-pipeline(Studio UI)**: `Ui ux pro max` + `Design taste frontend` 지침을 디자인 규칙 문서로 요약해 `profiles/*.yaml`의 `design_rules`로 흡수 → 매 요청마다 스킬을 부르지 않아도 일관된 톤 유지.
- **control-room**: 다크 톤·글래스 모티프를 `Apple liquid glass` 원칙으로 정리해 CSS 토큰으로 고정.
- **Hermes**: "스킬 이름만 붙이면 알아서"에 기대지 말고, 자주 쓰는 디자인 규칙은 짧은 시스템 지침으로 승격(컨텍스트·한도 절약).

## 참고 링크

- https://github.com/vercel-labs/skills
- https://claude.ai/customize/skills

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [AI가 "사용자"가 되어 UX를 재는 방식 — 페르소나 에이전트 시뮬레이션](../00-threads-automation-inbox/2026-12-05-ai-ux-simulation-agents.md) — 디자인 스킬이 '어떻게 고칠까'를 담당하면, 시뮬레이션이 '무엇을 고칠지'를 준다
- 🤝 이 문서와 함께 쓰기 (0.7): [클로드 스킬 설치 경로와 보안 감사 스킬 적용 시점](2026-11-15-skills-install-paths.md) — 설치 경로 규칙 위에 실제 디자인 스킬 5종을 얹은 기록
- 🤝 이 문서와 함께 쓰기 (0.7): [Spotted in Prod에서 고른 캠포 UI 레퍼런스 7개 — 지도 핀·지도↔리스트·사진 앨범·Liquid Glass 탭·온보딩·경로 애니메이션](../06-tools-and-ui/2026-12-01-spottedinprod-campo-ui-references.md) — 이 레퍼런스를 클로드 디자인 스킬(impeccable·ui-ux-pro-max·apple liquid glass)에 물려 UI 개선을 시킬 때

<!-- GRAPH_LINKS_END -->
