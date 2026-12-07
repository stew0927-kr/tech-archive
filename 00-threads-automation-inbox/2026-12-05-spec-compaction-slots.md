# SpecCompact — 요약 슬롯을 병렬로 초안하고 타깃 모델이 줄 단위로 검증하는 세션 압축

<!-- relations
relations:
  - type: synergy
    target: ../00-threads-inbox/2026-12-02-compaction-policy-folding.md
    weight: 0.7
    note: 언제 압축할지(정책)는 그 문서, 무엇을 남길지(슬롯)는 이 문서
  - type: alternative
    target: 2026-12-05-context-compression-llmlingua.md
    weight: 0.5
    note: 문맥을 '보내기 전에' 줄이는 압축과 대화를 '요약해 대체하는' 압축은 다른 층
  - type: guards
    target: 2026-12-04-done-line-rollback.md
    weight: 0.5
    note: NEXT 슬롯은 검증 가능한 한 수여야 한다 — 완료 기준과 같은 문법
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#논문` `#세션압축` `#SpecCompact` `#슬롯` `#근거검증` `#에이전트운영`

**한 줄** 압축 템플릿을 **6개 슬롯(GOAL·CONSTRAINTS·PROGRESS·DECISIONS·OPEN·NEXT)** 으로 나누면 슬롯끼리 독립이라 **병렬 초안**이 가능하고, 타깃 모델이 **줄 단위로 "역사에 근거하는가"** 만 검증하면 된다 — 논문은 2.04~5.63배(사용자 연구 중앙값 8.68배) 가속을 보고했다. 개인 프로젝트에서 가져올 것은 **가속이 아니라 슬롯 스키마와 근거 검증 루프** · **읽을 때** 긴 작업에서 압축이 느리거나, 압축 후 에이전트가 결정·제약을 잊을 때

## 원본 질문 & 캡처

- **원문**: @arunsasi99 · 2026-11-05 · https://www.threads.com/@arunsasi99/post/DfXY9OiFBqc

> "Long agent runs stall when they must sum up a long past. SpecCompact cuts that cost. A small model drafts short summary slots in parallel. The main model checks each line and fixes bad ones. The result is faster context cuts with the facts kept."

- **논문**: *SpecCompact: Accelerating LLM Agent Context Compaction with Slot-Parallel Semantic Speculative Verification* — Yulu An, Yifei Feng, Xiangyang Yin(NYU), arXiv:2611.06876
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 2회차 5번(`downloads/threads_20261205_2.md`).

## 기술 핵심 요약

### 관찰 — 슬롯은 서로의 출력 없이도 유지된다

OpenClaw·Hermes 같은 프레임워크의 압축 템플릿은 요약을 **6개 필드**로 나눈다(goals, constraints, progress, decisions, next steps 등). 100개 트레이스 실험에서 **슬롯을 독립 생성해도 정보가 유지**되었고, 생성 순서를 뒤집어도 큰 차이가 없었다 → **슬롯이 병렬화 단위가 될 수 있다**.

### 방법

작은 **드래프터를 파인튜닝**해 슬롯별 초안을 병렬 생성 → **타깃 모델이 줄 단위로 "역사에 근거하는가 / 이미 수용된 내용과 일관되는가"를 검증**하고 거부된 줄만 국소 재생성 → 수용된 접두를 다음 드래프팅에 사용.

| 지표 | 값 |
|---|---|
| 가속 | AppWorld·τ³ 벤치마크, 타깃 모델 2종에서 Hermes식 요약 대비 **2.04~5.63배** |
| 사용자 연구 | Hermes 내 **중앙값 8.68배** |
| 저자 명시 | "downstream 성능은 모델·과제에 따라 트레이드오프가 있다"(**속도만 보장**) |

### 한계·주의

1. **드래프터 파인튜닝이 전제**다. "작은 모델에 요약시키고 큰 모델이 검사"만으로는 같은 배속이 나오지 않는다(재현 수치 미확인).
2. 대상은 요약 **지연**이지 요약 **품질**이 아니다.
3. 슬롯 6개는 OpenClaw/Hermes 템플릿 기준 — Claude Code의 compaction 등에 그대로 옮길지는 **미확인**.
4. 8.68배는 체감 중앙값이고 벤치마크 수치(2.04~5.63배)와 다르다.

## 에이전트 적용 방안

**가속은 버리고 스키마·검증 루프만 가져온다.** 개인 프로젝트에서 파인튜닝은 과하다.

```text
[COMPACTION v1] 반드시 6슬롯으로만 요약한다. 각 줄은 원문 근거를 포함한다.
1 GOAL        : 사용자가 요청한 최종 목표 (1~2줄)
2 CONSTRAINTS : 지켜야 할 규칙·금지사항 (불릿)
3 PROGRESS    : 완료한 것 / 진행 중 (파일·명령·결과 포함)
4 DECISIONS   : 결정과 그 이유, 버린 대안
5 OPEN        : 미해결 질문·대기 중인 답
6 NEXT        : 다음 한 수 (검증 가능한 형태)
```

**검증 루프(단일 모델로도 가능)**: ① 슬롯별 초안 → ② 각 줄에 "원문에 근거가 있는가? 예/아니오 + 근거 인용"을 묻는 검사 → ③ '아니오'인 줄만 재작성 → ④ 조립. 줄 단위로 쪼개면 병렬 호출이 가능하다.

**압축 트리거** — 턴 수(8~10턴)보다 **토큰 임계 + 작업 경계**가 낫다. 작업 경계 판정은 "다음 행동이 기존 상세 컨텍스트를 필요로 하는가"로 물으면 된다.

**control-room** — `inbox_task`의 압축 결과를 **6슬롯 파일**로 남긴다. `DECISIONS`·`CONSTRAINTS`가 남아 있으면 재개 시 "왜 이렇게 했나"를 다시 묻지 않는다. `NEXT`는 `done_line`과 같은 문법(검증 가능한 한 수)으로 쓴다.

**stdlib로 가능한 부분 `compaction-gate`** — 압축 도구가 아니라 **압축 품질 게이트 CLI**: ① 슬롯 누락 탐지(6개 키 존재) ② 근거 없는 줄 탐지(인용 토큰이 원문에 있는지 — 부분 문자열·해시) ③ 압축 전후 토큰 계측(문자 수 근사) ④ 압축 이력 저장(SQLite). 표준 라이브러리만으로 되고, "압축했더니 결정이 사라졌다"를 사람이 읽지 않고 잡는다.

**shorts-pipeline** — 장면 단위로 긴 대화가 이어지면 압축이 필요하다. 여기서는 `DECISIONS`(왜 이 장면을 버렸나)와 `CONSTRAINTS`(캐릭터·톤)가 핵심 슬롯이다.

## 참고 링크

- 원문 — https://www.threads.com/@arunsasi99/post/DfXY9OiFBqc
- 논문 — https://arxiv.org/abs/2611.06876
- 코드 — https://github.com/shawnyin128/Speculative-Compaction
- 이 아카이브의 연결 문서 — [compaction-policy-folding](../00-threads-inbox/2026-12-02-compaction-policy-folding.md) · [context-compression-llmlingua](2026-12-05-context-compression-llmlingua.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🤝 함께 쓰기 (0.7): [컴팩션 정책 — 400K 기본값·13K 버퍼, 그리고 "폴딩 > 컴팩션"](../00-threads-inbox/2026-12-02-compaction-policy-folding.md) — 언제 압축할지(정책)는 그 문서, 무엇을 남길지(슬롯)는 이 문서
- 🛡️ 안전장치 (0.5): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — NEXT 슬롯은 검증 가능한 한 수여야 한다 — 완료 기준과 같은 문법
- ↔️ 비교/대안 (0.5): [압축은 "검색된 문맥"만 — LLMLingua의 3,000→600과 그 대가](2026-12-05-context-compression-llmlingua.md) — 문맥을 '보내기 전에' 줄이는 압축과 대화를 '요약해 대체하는' 압축은 다른 층

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.5): [계층형 메모리 L0→L3 + BM25·벡터·RRF — TencentDB Agent Memory](2026-12-05-hierarchical-memory-l0-l3.md) — L2 '시나리오' 블록은 세션 압축의 슬롯과 같은 발상(작업 맥락 복원)

<!-- GRAPH_LINKS_END -->
