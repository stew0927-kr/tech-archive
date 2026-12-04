# PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-05-execcritic-test-freeze.md
    weight: 0.6
    note: 동결된 테스트가 있어야 '변이를 잡는가'를 물을 수 있다
  - type: synergy
    target: 2026-12-05-codegraph-ast-index.md
    weight: 0.6
    note: 리팩토링은 배선을 바꾼다 — 호출 경로 계약은 그래프로, 조항 준수는 변이로
  - type: guards
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.5
    note: '테스트 통과'와 '수학적 보장'을 같은 초록불로 보여주지 않는다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#형식검증` `#PDDKit` `#Verus` `#변이검사` `#의도아티팩트` `#Rust`

**한 줄** "이 코드가 맞나"를 사람이 다 읽는 대신 **"우리가 의도한 게 이게 맞나"**를 확인하고 나머지는 Verus 증명에 맡긴다 — 핵심은 **조항마다 일부러 버그를 심어**(변이 검사) 검증기가 거부하는지 보는 것: 거부하지 않으면 그 조항은 **아무것도 제약하지 않는다**. Rust+Verus 전용이라 직접 적용은 불가, **패턴만** 가져온다 · **읽을 때** 테스트가 실제로 무엇을 지키는지 측정하고 싶을 때, LLM이 쓴 코드의 "증명됨/테스트됨/가정됨"을 구분할 때

## 원본 질문 & 캡처

- **원문**: @kimform2024 · 2026-10-21 · https://www.threads.com/@kimform2024/post/DeyFRqVE5bE

> "GitHub Next와 Microsoft Research가 AI 생성 코드의 검증을 겨냥한 Proof-Driven Development Kit(PDD Kit)를 연구용 미리보기로 공개했습니다. 도구는 개발 의도를 정형 명세로 바꾸고, 생성된 코드가 명세를 만족하는지 검증하는 흐름을 제안합니다. 현재는 Verus를 이용한 Rust를 대상으로 하며, 팀 단위 계획 도구 Chopin과 통합됩니다. 다만 Chopin은 지원되는 상용 제품이 아닌 실험용 연구 소프트웨어입니다. 공개 인스턴스도 제공하지 않으며, 로컬 또는 자체 호스팅이 필요합니다."

- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 5번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

GitHub Next 프로젝트 페이지와 MSR 블로그(2026-11-05) 대조:

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| 연구용 미리보기 | ✅ GitHub Next 페이지가 **"Prototype"**, first published November 2026. Universe 2026에서 제한 프리뷰로 소개. (게시글은 10/21 선공개 — 날짜 차이는 공개 시점 vs 페이지 등록 차이로 보이며 미확인) | GitHub Next |
| 의도를 정형 명세로 변환 | ✅ `pdd-plan`이 코드를 읽고 **결정 카드**로 질문 → 답을 **의도 아티팩트**에 기록 → 정형화 가능한 부분은 Verus 명세로 | MSR 블로그 |
| Verus + Rust만 | ✅ "It verifies Rust only, because Verus is a Rust proof language" | GitHub Next |
| Chopin 통합 | ✅ Chopin(실시간 협업 계획 환경) 안에서 파트너로 동작 | GitHub Next |
| Chopin은 상용 아님·공개 인스턴스 없음 | ✅ 실험용 연구 소프트웨어, 공개 인스턴스 없음 | GitHub Next |
| (원문에 없던 핵심) **변이 검사** | `pdd-prove`가 `ensures` 조항마다 버그를 하나씩 심고 Verus가 그 변이를 거부하는지 확인. 통과하면 그 조항은 아무것도 제약하지 않는다는 뜻 → gap으로 반환 | MSR 블로그 |
| — `pdd-ship` | PR을 열고 **Verus 검사를 CI에 추가**. 이후 리팩토링해도 증명이 깨지면 빌드 실패. 이미 증명된 것을 다시 확인하는 테스트는 제거 | MSR 블로그 |
| — 실증 | Rust 풀스택 앱 Pet Store(약 5,000줄, Axum+SQLite+Leptos) 로그인. 핵심 함수 5개 증명, **6개 신뢰 지점은 테스트**. **기존 버그도 발견**. 개발자는 코드를 한 줄씩 읽지 않고 머지 | MSR 블로그 |

### 핵심 원리 — 세 겹

1. **의도 아티팩트** — 요구사항을 평문으로 고정하고 각 요구사항을 명세 구간·테스트에 연결. 리뷰는 코드가 아니라 이 문서에서 일어난다.
2. **증명 vs 증거의 구분** — 모든 결과가 "증명됨 / 신뢰하고 테스트함 / 가정함" 중 무엇에 기대는지 표기. 증명이 못 미치는 곳(라이브러리·UI·시계·서명)은 **TCB(신뢰 컴퓨팅 기반)** 로 명시하고 사람이 승인.
3. **변이 검사로 'vibe verification' 차단** — 모델이 스스로 명세를 쓰면 "검증은 되지만 아무것도 배제하지 않는" 약한 불변식에 정착하기 쉽다. 조항별 변이 주입이 그걸 기계적으로 잡는다.

### 한계·미확인

1. **Rust + Verus 전용.** 파이썬·TS는 포팅·바인딩이 필요 — 사용자의 주력(FastAPI·React Native)에 직접 적용 불가.
2. **명세가 틀리면 증명된 코드도 틀린다** — "Not a guard against a wrong spec". 사람의 의도 검토가 여전히 병목.
3. **TCB가 약한 고리** — Pet Store에서 6개 신뢰 지점 중 `check_password`와 두 조회가 대부분의 무게를 진다.
4. **성능·완료 보장 없음** — "Proved"는 기능 계약에 대한 것.
5. Chopin은 상용 지원 없음·자체 호스팅 비용·실험 소프트웨어 리스크.
6. 게시글에는 **변이 검사·CI 통합**이 빠져 있다 — 원문만 보고 도입을 판단하면 안 된다.

## 에이전트 적용 방안

**도구를 들이지 말고 세 패턴만 가져온다.**

**(1) 의도 아티팩트 → `BACKLOG.md` 강화** — 지금 항목은 "대상 파일·완료 기준·검증 명령"이 있다. 여기에 **"이 요구사항이 무엇을 배제하는가"**를 한 줄 추가한다. 예: "올바른 비밀번호에만 토큰"은 *모두 거부*도 만족한다 — 반대편(converse)을 적는 것만으로 테스트 누락이 줄어든다.

**(2) 변이 검사 → acceptance에 `mutation` 1종** — tier2 부정 검사가 이미 "일부러 깨진 fixture"를 쓴다. 이를 **조항 단위로** 확장해, 핵심 acceptance마다 작은 변이(경계값 `<=`→`<`, `None` 처리 제거, 상태 전이 한 칸 건너뛰기)를 심고 테스트가 실패하는지 확인한다. **실패하지 않는 변이는 "그 테스트가 아무것도 지키지 않는다"는 증거**다.

**(3) 증거 등급 표기** — `evidence` 행에 `proved / tested / assumed` 라벨. "테스트 통과"와 "수학적 보장"을 같은 초록불로 보여주지 않는 것만으로 리뷰 판단이 달라진다.

**리팩토링 가드의 핵심 문장** — *"the handler is where the lookups get awaited and the token gets signed, and that glue is exactly where a refactor can quietly swap two lines."* 리팩토링은 로직을 바꾸지 않는 것처럼 보이지만 **배선을 바꾼다**. 그래서 가드는 "함수 하나의 입출력"이 아니라 **호출 경로 전체의 계약**이어야 한다 → `codegraph impact` + 조항별 변이의 조합이 이 층을 싸게 덮는다.

**stdlib 변이 러너(350~550줄)** — `ast.NodeTransformer`로 비교 연산자 뒤집기·`not` 삽입·상수 1 증감·조기 반환 제거 → 변이 파일 생성 → `subprocess`로 pytest 실행 → **살아남은 변이 리포트**. `ast`·`subprocess`·`json`·`pathlib`·`tempfile`·`hashlib`만 쓴다.

```python
import ast

class FlipCompare(ast.NodeTransformer):
    OPS = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE,
           ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
    def visit_Compare(self, node):
        node = self.generic_visit(node)
        node.ops = [self.OPS.get(type(op), type(op))() for op in node.ops]
        return node
```

**tech-archive** — `CLAUDE.md`가 형식 계약이고 `build_graph.py --check`가 검증기다. PDD Kit식으로 말하면 **"의도(문서 형식) − 검증기(스크립트) − 부정 fixture(테스트)"** 가 이미 3겹으로 서 있다. 빠진 것은 "조항별 변이"뿐 → `relations` 타입 하나를 일부러 틀리게 만든 fixture가 잡히는지 확인하는 테스트 1개면 된다.

## 참고 링크

- 원문 — https://www.threads.com/@kimform2024/post/DeyFRqVE5bE
- GitHub Next 프로젝트 — https://githubnext.com/projects/pdd-kit/
- MSR 블로그(상세) — https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/
- Chopin — https://github.com/githubnext/chopin
- Verus — https://github.com/verus-lang/verus
- 이 아카이브의 연결 문서 — [execcritic-test-freeze](2026-12-05-execcritic-test-freeze.md) · [codegraph-ast-index](2026-12-05-codegraph-ast-index.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.6): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 동결된 테스트가 있어야 '변이를 잡는가'를 물을 수 있다
- 🤝 함께 쓰기 (0.6): [CodeGraph — grep 대신 AST 지식그래프 한 번, 파일 탐색 호출 88% 감소](2026-12-05-codegraph-ast-index.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약은 그래프로, 조항 준수는 변이로
- 🛡️ 안전장치 (0.5): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — '테스트 통과'와 '수학적 보장'을 같은 초록불로 보여주지 않는다

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [CodeGraph — grep 대신 AST 지식그래프 한 번, 파일 탐색 호출 88% 감소](2026-12-05-codegraph-ast-index.md) — 리팩토링은 배선을 바꾼다 — 호출 경로 계약을 그래프로 확인하는 쪽이 함수 단위 테스트보다 넓다
- 🛡️ 이 문서를 안전장치로 참조함 (0.6): [ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다](2026-12-05-execcritic-test-freeze.md) — 테스트가 실제로 무엇을 지키는지는 조항별 변이로 확인한다

<!-- GRAPH_LINKS_END -->
