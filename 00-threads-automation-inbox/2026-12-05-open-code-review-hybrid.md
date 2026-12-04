# open-code-review — 결정론 파이프라인 + LLM 리뷰, 토큰 1/9에 정밀도 우선

<!-- relations
relations:
  - type: synergy
    target: 2026-12-05-execcritic-test-freeze.md
    weight: 0.7
    note: 리뷰(무엇이 문제인가)와 검증(테스트로 증명)이 짝을 이룬다
  - type: alternative
    target: 2026-12-04-claude-security-ci-gate.md
    weight: 0.7
    note: 보안 단일 게이트 vs 범용 리뷰 엔진 — 이쪽은 재현율을 일부러 버렸다
  - type: synergy
    target: 2026-12-04-pr-link-html-ci-gate.md
    weight: 0.5
    note: 결정론으로 잡을 수 있는 것은 LLM에 맡기지 않는다는 같은 원칙
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#코드리뷰` `#알리바바` `#결정론파이프라인` `#토큰절감` `#정밀도` `#CI`

**한 줄** 리뷰에서 **틀리면 안 되는 단계**(파일 선택·번들·규칙 매칭·코멘트 위치)는 코드가 고정하고 LLM은 판단만 한다 — Claude Code 대비 **토큰 1/9**에 정밀도·F1은 더 높지만 **재현율은 일부러 낮췄다**. 보안 게이트처럼 놓치면 안 되는 용도에는 단독으로 부적합 · **읽을 때** PR이 많아 사람이 다 못 읽을 때, 리뷰 에이전트 비용이 부담될 때

## 원본 질문 & 캡처

- **원문**: @paeyoung.park · 2026-11-13 · https://www.threads.com/@paeyoung.park/post/DfrgNqNIswg

> "'토큰 9분의 1, 정밀도는 더 높다'는 주장과 함께 알리바바가 사내 AI 코드리뷰 도구를 오픈소스로 꺼내놨습니다. 2년간 수만 명이 쓰고 수백만 건 결함을 잡은 도구입니다. Git diff를 넣으면 LLM 에이전트가 전체 파일을 읽고 줄 단위로 코멘트를 냅니다. XSS·SQL 인젝션·null 포인터 규칙이 내장되어 있고 OpenAI·Anthropic 엔드포인트 모두 붙습니다. Claude Code 대비 토큰 1/9 — 의도적으로 재현율을 낮추고 정밀도를 택한 설계라고 명시해 놨습니다."

- **보조 원문**: @sergeinboca · 2026-07-29 · https://www.threads.com/@sergeinboca/post/DbYEs45oHtS — "hybrid deterministic pipelines + LLM agent … Benchmark on 50 repos / 200 PRs shows ~1/9 the tokens of Claude Code with higher Precision and F1"
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 3번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

저장소 `alibaba/open-code-review`(Apache-2.0, 2026-05-18 생성, 조회 시점 ★58,211·fork 4,627)와 README 대조:

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 2년간 수만 명·수백만 건 결함 | ✅ "served tens of thousands of developers and identified millions of code defects" | README |
| Git diff → 전체 파일 읽고 줄 단위 코멘트 | ✅ 전체 파일·코드베이스 검색·다른 변경 파일까지 읽는다. `ocr scan`은 diff 없이 전체 파일 감사 | README |
| XSS·SQL 인젝션·null 포인터 규칙 내장 | ✅ NPE·thread-safety·XSS·SQL injection 내장 룰셋 | README |
| OpenAI·Anthropic 호환 | ✅ | README |
| 토큰 1/9·정밀도↑·재현율↓ | ✅ "~1/9 of the tokens … higher Precision and F1 … Recall is lower than general-purpose agents — a deliberate trade-off" | README Benchmark |
| (게시글에 없던 근거) | AACR-Bench: 50개 인기 저장소·200개 실제 PR·10개 언어·선임 엔지니어 80+명 교차 검증·**1,505개 정답 이슈** | README·Hugging Face |

### 핵심 원리 — 무엇을 결정론으로 고정했나

문제 진단: "에이전트에게 PR을 통째로 맡기면 큰 변경에서 구석을 친다(cut corners), 위치가 어긋난다(position drift), 프롬프트에 따라 품질이 흔들린다".

그래서 **파일 선택·스마트 번들링·세밀한 규칙 매칭·코멘트 위치/성찰 모듈**을 결정론 코드로 고정하고, LLM은 "무엇이 문제인가"라는 판단과 문맥 검색에만 쓴다. 번들은 각각 격리된 context의 서브에이전트로 돌아 큰 변경에서도 안정적이고 병렬화된다.

### 한계·미확인

1. **재현율을 일부러 버렸다** — 정밀도 우선 설계라 "놓치는 결함"이 늘어난다.
2. **모델이 필요하다** — 도구 무료, 토큰 유료. 위임 모드(`ocr delegate`)는 호스트 에이전트의 모델·인증을 쓰지만 그 구독 사용량은 그대로 든다.
3. **Git 2.41 이상** 요구.
4. 별 58k는 공개 6개월여 만의 급상승 — 생태계 성숙도는 별 수만큼 검증되지 않았다.
5. 벤치마크는 저자들이 만든 AACR-Bench다. **독립 재현 결과는 확인하지 못했다.**

## 에이전트 적용 방안

```bash
npm install -g @alibaba-group/open-code-review   # ocr CLI
ocr config provider        # OpenAI/Anthropic 호환 엔드포인트 선택
ocr config model
ocr review --from main --to feature/x --format json --output review.json
ocr scan --path backend    # diff 없는 구간 감사
```

**CI 게이트** — `ocr review --from $BASE_SHA`가 0이 아닌 종료 코드를 내면 머지 차단. GitHub Actions·GitLab CI·Gerrit 연동 문서가 있다.

**에이전트 루프 안에서** — `--format json`으로 받아 **지적된 줄만** 수정 대상으로 넘기면 diff 전체를 다시 읽히는 것보다 토큰이 훨씬 적다. control-room의 verifying 단계에 붙이면 "수정자가 자기 diff를 스스로 리뷰"하는 자기확증을 줄일 수 있다.

**키 없이 먼저 시험** — `ocr delegate preview` + `ocr delegate rule <files>`로 파일 선택·규칙 해석만 먼저 돌려 보고, 만족하면 모델을 붙인다. **이 "패킷 빌더"만으로도 유용하다.**

**CAMPO** — 팀 규칙이 `AGENTS.md`에 있으므로 `ocr`의 규칙 매칭에 "맡은 폴더 밖 수정 금지", "화면 문구는 한국어 존댓말" 같은 팀 규칙을 얹는 것이 자연스럽다. 사람 리뷰 전 1차 필터로 두고 **재현율이 낮다는 점을 팀에 명시**해야 한다.

**stdlib로 가져올 몫 — `review_packet.json` 빌더(300~500줄)** — `git diff` 파싱, 리뷰 대상 파일 선택/제외, 관련 파일 번들링(설정·i18n 쌍 묶기), 파일 특성별 규칙 매칭, 코멘트 위치 후보 계산, JSON 리포트. 모듈은 `subprocess`(git)·`difflib`·`pathlib`·`fnmatch`·`json`·`re`. **"무엇을 리뷰할지 정하는 결정론"** 이 가치 있는 지점이고, 이 패킷은 어떤 에이전트에게든 넘길 수 있어 도구 교체에도 살아남는다.

**하지 말 것** — 보안 게이트를 이것 하나로 대체하기(재현율 손실), 큰 PR에 프롬프트 한 번으로 전체 리뷰 맡기기.

## 참고 링크

- 원문 — https://www.threads.com/@paeyoung.park/post/DfrgNqNIswg
- 보조 — https://www.threads.com/@sergeinboca/post/DbYEs45oHtS
- 저장소 — https://github.com/alibaba/open-code-review (Apache-2.0)
- 문서 — https://open-codereview.ai/docs
- 이 아카이브의 연결 문서 — [claude-security-ci-gate](2026-12-04-claude-security-ci-gate.md) · [execcritic-test-freeze](2026-12-05-execcritic-test-freeze.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 리뷰(무엇이 문제인가)와 검증(테스트로 증명)이 짝을 이룬다
- ↔️ 비교/대안 (0.7): [PR을 머지 전에 막는 Claude Security GitHub Action — fail_on과 필수 상태 검사](2026-12-04-claude-security-ci-gate.md) — 보안 단일 게이트 vs 범용 리뷰 엔진 — 이쪽은 재현율을 일부러 버렸다
- 🤝 함께 쓰기 (0.5): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](2026-12-04-pr-link-html-ci-gate.md) — 결정론으로 잡을 수 있는 것은 LLM에 맡기지 않는다는 같은 원칙

<!-- GRAPH_LINKS_END -->
