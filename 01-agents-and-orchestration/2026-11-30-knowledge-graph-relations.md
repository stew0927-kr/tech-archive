# 지식 그래프(relations) — 문서끼리 관계를 적어 에이전트가 최신 문서를 스스로 찾게 하기

<!-- relations
relations:
  - type: alternative
    target: 2026-11-30-agent-architecture-roadmap.md
    weight: 0.3
    note: 로드맵이 '적용 순서'라면 이 문서는 '문서 탐색 순서'
  - type: synergy
    target: 2026-11-29-gemini-neon-dashboard-orchestrator.md
    weight: 0.5
    note: GRAPH.json을 대시보드가 읽어 문서 지도를 그리는 용도
  - type: synergy
    target: 2026-11-28-jsk-hud.md
    weight: 0.5
    note: 옵시디언 볼트 시각화와 같은 데이터(GRAPH.json)를 쓴다
-->

**날짜** 2026-11-30 · **태그** `#지식그래프` `#relations` `#backlink` `#GRAPH.json` `#문서관리` `#에이전트` `#토큰절약` `#Obsidian` `#control-room`

**한 줄** 문서 48개를 `relations`(5타입·가중치)로 이어 붙이고 `scripts/build_graph.py`로 양방향 백링크 블록과 `GRAPH.json`을 자동 생성 — 에이전트는 문서 1~2개만 열어도 "무엇을 먼저 읽고, 무엇이 대체되었고, 무엇이 안전장치인지"를 안다 · **읽을 때** 이 아카이브에 문서를 추가할 때, 에이전트에게 "어떤 문서를 먼저 읽어라"를 규칙으로 정할 때, 문서 지도를 대시보드·옵시디언에 붙일 때

## 원본 질문 & 캡처

문서가 40개를 넘으면서 생긴 문제는 **"어느 문서가 최신이고, 무엇을 먼저 읽어야 하는지"를 사람이 매번 알려줘야 한다**는 것이었다. `README.md`의 상황별 인덱스와 태그 검색은 "무엇이 있는지"는 알려주지만, `herdr`와 `Orca`처럼 **서로를 비교해야 결론이 나는 문서**, `gemini-4-neon-hydrogen` → `gemini-neon-dashboard-orchestrator`처럼 **앞 문서의 결론이 뒤 문서의 전제인 관계**, 그리고 훅·Dryforge처럼 **같이 있어야만 실제로 동작하는 조합**은 드러나지 않았다.

2026-11-30, 이 저장소에 **① 문서 상단 `relations`(YAML) ② 자동 백링크·그래프 스크립트 ③ 이 기술을 설명하는 문서**를 한 번에 넣기로 했다. 요구는 다음 네 가지였다.

1. 관계 타입 5개(`depends_on`·`replaces`·`guards`·`synergy`·`alternative`)와 기본 가중치
2. 문서를 고칠 때 사람이 규칙을 배우지 않아도 읽히는 **한국어 안내를 자동 생성**(마커 사이만 갱신)
3. `GRAPH.json`(nodes·edges) — 나중에 `control-room` 대시보드·옵시디언이 읽을 수 있게
4. `--check` 한 번으로 깨진 경로·자기 참조·잘못된 가중치·오래된 블록을 잡기

(화면 캡처 없음 — 저장소 구조를 직접 고친 작업이다.)

## 기술 핵심 요약

### 1) 왜 "검색"이 아니라 "관계"인가

| 검색(태그·grep)이 답하는 것 | 관계(relations)가 답하는 것 |
|---|---|
| 이 주제 문서가 있는가 | 이 문서보다 **먼저** 읽어야 할 문서는 무엇인가 |
| 어떤 단어가 들어 있는가 | 이 문서의 방식은 **아직 유효한가**(대체되었는가) |
| 문서가 몇 개인가 | 이 문서만 읽으면 **무엇이 빠지는가**(안전장치·짝 문서) |

문서 하나를 읽을 때 같이 읽어야 할 문서를 문서 안에 적어 두면, 에이전트는 **인덱스를 다시 훑거나 48개를 grep하지 않고** 이웃 2~3개만 따라가면 된다. 토큰을 아끼는 동시에, 조사가 끝난 내용을 다시 조사하는 중복과 "이미 대체된 옛 방식"을 최신으로 착각하는 오용을 막는다.

### 2) 관계 타입 5개와 가중치

| `type` | 뜻 | 기본 `weight` | 이 아카이브의 예 |
|---|---|---|---|
| `depends_on` | 선행 필수 조건 — 이 문서의 결론이 저 문서의 전제 | **1.0** | `gemini-neon-dashboard-orchestrator` → `gemini-4-neon-hydrogen` (Neon 단가가 설계 전제) |
| `replaces` | 구버전·이전 방식을 대체함 | **1.0** | 새 조사가 옛 결론을 뒤집을 때 (현재 0건 — 완전히 대체된 문서가 아직 없다) |
| `guards` | 오작동·보안·약관 사고를 막는 안전장치 | **0.8** | `oracle-free-tier-risks` → `oracle-a1-retry-script`(무통보 정지·유휴 회수) |
| `synergy` | 함께 결합할 때만 시너지 | **0.7** | `dryforge-bounded-autonomy` ↔ `hermes-hook-harness`(스킬은 확률적, 강제는 훅) |
| `alternative` | 비교·참고 대안(같은 문제의 다른 답) | **0.3** | `herdr-and-orca-strategy` ↔ `orca` |

**가중치를 이렇게 나눈 이유** — 에이전트가 "무엇을 더 읽을까"를 판단할 때 쓰는 단일 기준이 필요했다.

- `1.0`: **어기면 결과가 틀어진다.** 선행 문서의 숫자·버전·전제를 확인하지 않고 진행하면 계획이 어긋난다. `replaces`도 1.0인 이유는 반대다 — 옛 문서를 따르면 **이미 폐기된 방법**을 쓰게 된다.
- `0.8`: **사고를 막는 문서.** 없으면 동작은 하지만, 결제·계정·약관·데이터에서 되돌리기 어려운 손해가 날 수 있다.
- `0.7`: **같은 작업에서 함께 읽어야 결론이 나는 문서.** 대부분의 `synergy`가 여기 있다. 임계값 `0.7`은 "읽을 때 최소 하나는 더 보라"는 뜻으로 `CLAUDE.md`에 규칙으로 박아 두었다.
- `0.3`: **알아 두면 좋은 대안.** 지금 선택을 뒤집을 근거는 아니고, 나중에 비교할 때 꺼낸다.

### 3) 관계를 어디에 어떻게 적는가

문서 제목(H1) 바로 아래에 **HTML 주석 안 YAML**로 둔다. 파서는 표준 `---` frontmatter도 읽지만, 이 저장소는 주석 쪽을 기본으로 쓴다.

```markdown
# 문서 제목

<!-- relations
relations:
  - type: depends_on
    target: ../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md
    weight: 1.0
    note: Phase 0 기반
-->

**날짜** … · **태그** …

**한 줄** … · **읽을 때** …
```

- **왜 주석인가** — 48개 문서 상단에 YAML 블록이 그대로 렌더링되면 GitHub에서 `**한 줄**`(결론)이 아래로 밀리고 `---`가 구분선으로 보인다. HTML 주석은 화면에서 보이지 않으면서 원문(markdown)에는 남아, **사람이 읽는 화면과 에이전트가 읽는 원문을 둘 다 해치지 않는다.**
- `target`은 **문서 파일 기준 상대 경로**(`../카테고리/파일.md`)다. 옵시디언·에디터에서 링크가 그대로 동작하고, 저장소를 옮겨도 깨지지 않는다.
- `weight`를 생략하면 타입 기본값을 쓴다. `note`는 "왜 이 관계인지"를 한 줄로 남긴다 — 나중에 관계를 지울지 판단하는 근거가 된다.
- 관계가 없는 문서는 `relations: []`이거나 블록 자체가 없어도 된다. 스크립트는 **없는 것을 오류로 보지 않고**, "아직 연결되지 않음"으로 표시한다.

### 4) 자동 생성물 — 마커 블록과 `GRAPH.json`

각 문서 **맨 아래**의 두 마커 사이만 스크립트가 갱신한다. 그 위(본문·참고 링크)는 건드리지 않는다.

```markdown
<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.5): [jsk-hud — 옵시디언 볼트를 60fps 3D 네온 대시보드로](2026-11-28-jsk-hud.md) — 옵시디언 볼트 시각화와 같은 데이터(GRAPH.json)를 쓴다
- 🤝 함께 쓰기 (0.5): [Gemini 4 Neon 대시보드 오케스트레이터 설계 (Orca/agy + Groq 라우터)](2026-11-29-gemini-neon-dashboard-orchestrator.md) — GRAPH.json을 대시보드가 읽어 문서 지도를 그리는 용도
- ↔️ 비교/대안 (0.3): [에이전트 환경 통합 로드맵 — Phase 0~4 적용 순서와 의존성](2026-11-30-agent-architecture-roadmap.md) — 로드맵이 '적용 순서'라면 이 문서는 '문서 탐색 순서'

**이 문서를 참조하는 문서 (역참조)**

- 🛡️ 이 문서를 안전장치로 참조함 (0.7): [PR마다 HTML·링크 자동 검사 + Ruleset 필수 통과 — 사람 눈을 대신하는 결정론](../00-threads-automation-inbox/2026-12-04-pr-link-html-ci-gate.md) — 이 아카이브는 링크 오타가 곧 그래프 오류 — 상대 링크 검사가 relations 무결성의 안전장치
- 🤝 이 문서와 함께 쓰기 (0.7): [기억은 무엇을 남길까 — 413개 노트가 배지 1개, 9개가 배지 4개](../00-threads-inbox/2026-12-02-agent-memory-salience.md) — 위키 밀도·상호 링크가 검색 비용을 줄인다 — 토픽 인덱스 운영과 같은 원리
- 🤝 이 문서와 함께 쓰기 (0.7): [Basic Memory — 마크다운 폴더 하나를 모든 AI의 공용 기억으로 (Claude 아티팩트 세팅 가이드 정리 + 우리 환경 비교)](2026-11-30-basic-memory-mcp.md) — 같은 '문서를 잇는 지식 그래프'지만 이쪽은 가중치·관계 타입이 없는 [[링크]] 수준 — 대체가 아니라 역할 분담
- 🤝 이 문서와 함께 쓰기 (0.5): [Skills over MCP — 스킬 원본을 n8n 한곳에 두기](../00-threads-automation-inbox/2026-12-04-skills-over-mcp-n8n.md) — '원본이 여러 곳에 복사되면 최신이 갈린다'는 같은 원칙 — 문서는 relations, 스킬은 Hub

<!-- GRAPH_LINKS_END -->
```

- **정방향**(이 문서가 적은 관계)과 **역참조**(다른 문서가 이 문서를 가리킨 관계)를 나눠 보여 준다. 역참조는 손으로 적지 않는다 — 55개 관계의 반대편이 자동으로 채워진다.
- `replaces`의 역방향만 문장이 바뀐다: **"⛔ 대체됨: 이 방식은 [최신 문서]로 대체되었습니다."** 에이전트가 이 문장을 보면 그 문서의 방법을 쓰지 않고 최신 문서로 이동한다.

`GRAPH.json`은 저장소 루트에 생기고, 문서 목록·관계를 기계가 읽는 형태로 담는다.

```json
{
  "schema": "tech-archive-graph/v1",
  "counts": { "documents": 48, "edges": 55, "not_connected": 3,
              "by_type": { "depends_on": 9, "synergy": 24, "alternative": 20, "guards": 2 } },
  "nodes": [ { "id": "01-…/2026-11-30-agent-architecture-roadmap.md", "category": "01-agents-and-orchestration",
               "title": "…", "date": "2026-11-30", "summary": "…", "tags": ["#로드맵"], "out_degree": 8, "in_degree": 0 } ],
  "edges":     [ { "source": "…", "target": "…", "type": "depends_on", "weight": 1.0, "note": "…" } ],
  "backlinks": [ { "source": "…", "target": "…", "type": "depends_on", "weight": 1.0, "note": "…" } ]
}
```

`generated_at` 같은 시각 값은 **넣지 않았다.** 커밋할 때마다 diff가 생겨 "내용이 바뀌었는지"를 판단할 수 없게 되기 때문이다. 생성 결과는 입력이 같으면 항상 같다(멱등).

### 5) `--check`가 잡는 것

`python3 scripts/build_graph.py --check`는 파일을 고치지 않고 아래를 검증하고, 하나라도 걸리면 **exit 1**로 끝난다.

| 검사 | 예 |
|---|---|
| target 문서가 없음 | 파일명 오타, 문서 이동 후 경로 미갱신 |
| 자기 참조 | `target`이 자기 자신 |
| 잘못된 `type` | `depend_on`, `depends` 같은 오타 |
| `weight` 범위·형식 | `1.5`, `high`, 문자열 |
| 같은 대상·같은 타입 중복 | 복사·붙여넣기 사고 |
| 마커 블록이 최신이 아님 | `relations`만 고치고 스크립트를 안 돌림 |
| `GRAPH.json`이 최신이 아님 | 위와 같음 |
| 본문 상대 링크 깨짐 | 캡처 이미지·문서 링크 경로 오류 |

`--check`를 CI나 커밋 전 습관으로 두면, **관계를 적는 사람은 YAML 한 줄만 고치면 되고** 나머지(역참조·JSON·링크)는 기계가 맞춘다.

## 에이전트 적용 방안

### 1) 실행 — 세 줄

```bash
python3 scripts/build_graph.py            # 문서 48개의 관계 블록 + GRAPH.json 갱신
python3 scripts/build_graph.py --check    # 검증만 (문제 있으면 exit 1)
python3 -m unittest discover -s tests -v  # 파서·백링크·검증 로직 회귀 테스트
```

### 2) 동작 순서 (의존성 없음, 표준 라이브러리만)

1. `0*/**.md`를 훑어 H1 제목·`**날짜**`·`**태그**`·`**한 줄**`과 `relations`를 읽는다. YAML은 **PyYAML 없이** `type`/`target`/`weight`/`note` 4키만 읽는 최소 파서를 쓴다(서버·다른 PC에서 `pip install` 없이 돌아야 한다).
2. 각 관계의 `target`을 실제 파일로 해석해 존재·자기 참조·중복을 검증하고, **역참조 목록**을 만든다.
3. 문서마다 마커 블록을 렌더링해 제자리에 덮어쓴다(마커가 없으면 문서 끝에 추가).
4. `GRAPH.json`을 쓴 뒤, 본문 상대 링크를 검사한다.

### 3) `CLAUDE.md`에 넣은 규칙 5줄

에이전트가 이 구조를 "알아서" 쓰게 하려면 진입점에 규칙이 있어야 한다. `CLAUDE.md` 상단에 다음 다섯 줄을 넣었다.

1. 문서를 열면 본문보다 먼저 **상단 `relations` 또는 하단 `GRAPH_LINKS`**를 본다.
2. **`weight >= 0.7`** 관계와 **`guards`**는 같은 작업에서 함께 읽는다.
3. **`⛔ 대체됨`/`replaces`** 경고가 있으면 이 문서의 방법은 쓰지 않고 최신 문서로 옮긴다.
4. **`depends_on`**은 선행 조건이다 — 그 문서의 `**날짜**`와 결론(버전·요금·전제)을 확인하고 시작한다.
5. 문서를 추가·수정하면 **`build_graph.py` 실행 → `--check` 통과** 후 커밋한다.

### 4) `GRAPH.json`을 어디에 쓰나

| 대상 | 쓰는 법 |
|---|---|
| **Claude Code / 다른 에이전트** | `GRAPH.json`을 통째로 읽히기보다, 필요한 문서 id의 `out_degree`·이웃만 뽑아 "다음에 읽을 2개"를 고르게 한다. 문서 48개 전문을 넣는 것보다 훨씬 싸다. |
| **`control-room` 대시보드** | 노드=문서, 엣지=`weight`를 굵기로, `type`을 색으로. `guards`·`replaces`만 따로 강조하면 "지금 쓰면 안 되는 문서"가 한눈에 보인다. |
| **옵시디언** | 볼트에 이 저장소를 넣으면 마커 블록의 상대 링크가 그대로 노트 링크가 된다. 그래프 뷰를 쓰려면 `relations`를 표준 `---` frontmatter로 옮기면 된다(파서가 두 형태를 모두 읽으므로 스크립트는 그대로 동작). |

### 5) 한계 — 자동 추론하지 않는다

- **관계는 사람이 적는다.** 문장 유사도로 자동 연결하면 "비슷한 주제"만 잡히고, `replaces`·`guards`처럼 **판단이 필요한 관계**는 틀리기 쉽다. 이 그래프의 값은 "정확한 55개"에 있지 "자동 500개"에 있지 않다.
- **문서를 옮기면 `target` 경로를 같이 고쳐야 한다.** `--check`가 즉시 잡아 준다.
- **`weight`는 절대 점수가 아니라 상대 순위**다. 문서가 늘면 같은 관계의 가중치를 다시 볼 수 있다.
- **문서 내용의 최신성은 보장하지 않는다.** 관계는 "어느 문서를 먼저 볼지"만 알려 준다. 요금·버전은 여전히 각 문서 `**날짜**`와 원본 링크로 확인한다.

## 참고 링크

- 스크립트: [`scripts/build_graph.py`](../scripts/build_graph.py) · 테스트: [`tests/test_build_graph.py`](../tests/test_build_graph.py) · 산출물: [`GRAPH.json`](../GRAPH.json)
- 읽기 규칙: [`CLAUDE.md`](../CLAUDE.md) (§문서 관계 해석 규칙) · 인덱스: [`README.md`](../README.md)
- 적용 순서(작업 로드맵): [`에이전트 환경 통합 로드맵`](2026-11-30-agent-architecture-roadmap.md)
- 지침 파일 분량·구조: [`CLAUDE.md vs AGENTS.md`](../02-claude-code-and-mcp/2026-11-16-agent-instruction-file-limits.md)
- 옵시디언: https://obsidian.md — 그래프 뷰·볼트
- JSON Canvas(옵시디언 캔버스 규격): https://jsoncanvas.org
