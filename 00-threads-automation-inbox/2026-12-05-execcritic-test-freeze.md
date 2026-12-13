# ExecCritic — 테스트를 쓰는 자와 고치는 자를 분리한다

<!-- relations
relations:
  - type: depends_on
    target: 2026-12-04-done-line-rollback.md
    weight: 0.7
    note: '끝'의 기준이 있어야 그 기준을 동결할 수 있다
  - type: synergy
    target: 2026-12-04-merge-ready-eval-set.md
    weight: 0.7
    note: 무엇으로 채점하나(그 문서) + 누가 테스트를 못 고치나(이 문서)가 짝이다
  - type: guards
    target: 2026-12-05-pdd-kit-mutation-proof.md
    weight: 0.6
    note: 테스트가 실제로 무엇을 지키는지는 조항별 변이로 확인한다
-->

**날짜** 2026-12-05 · **태그** `#Threads` `#논문` `#테스트동결` `#권한분리` `#fail-closed` `#SWE-bench` `#에이전트검증`

**한 줄** 같은 흐름이 패치와 테스트를 함께 쓰면 **틀린 이해를 둘이 공유**해 스스로를 통과시킨다 — 테스트 번들을 **버그 상태에서 깨끗하게 실패할 때만** 얼려 두고, 수정 에이전트는 그 테스트를 못 고치게 한다. 학습 조합은 61.2%→72.6%(+11.4p), 다만 **약한 테스트는 해롭다**(Qwen 테스트 고정 시 61.2%→57.3%) · **읽을 때** 완료 게이트에 "테스트 통과"를 넣으려 할 때, 에이전트가 테스트를 고쳐 초록불을 만드는 사고를 겪었을 때

## 원본 질문 & 캡처

- **원문**: @conanssam · 2026-09-09 · https://www.threads.com/@conanssam/post/DdFoSM3k4vi

> "구조는 단순하다. Test 에이전트가 이슈만 보고 리포지토리 네이티브 테스트 + 실행 커맨드 + JSON 행동 계약을 만든다. 하네스가 버그 상태에서 깨끗하게 실패하는지 검증하고 통과하면 테스트를 동결한다. Repair 에이전트는 그 테스트를 못 고치고 소스만 고친다."

- **논문**: *ExecCritic: Learn to Test, Test to Improve for Coding agents*(arXiv:2609.09133, Leitian Tao 외, UW–Madison·Microsoft Research)
- **참여(관찰 시점)**: 미확인
- **캡처 없음**. 수집 맥락 — 2026-12-05 리서치 3회차 2번(`downloads/threads_20261205_3.md`).

## 기술 핵심 요약

| 게시글 주장 | 확인된 사실 | 출처 |
|---|---|---|
| Test 에이전트가 테스트+실행 커맨드+JSON 행동 계약 제출 | ✅ "a Test agent independently generates repository-native tests … a structured behavior contract" — 산출물 `test.patch`·`test_command`·계약 | 논문 초록·§3 |
| 하네스가 버그 상태에서 깨끗하게 실패하는지 검증(fail-closed) | ✅ "a fail-closed harness qualifies and freezes them" — Base 체크아웃에서 **정상 실행 후 깨끗한 실패**가 아니면(실행 오류·이미 통과) 탈락 | 논문 §1 |
| 통과하면 동결, Repair는 테스트를 못 고침 | ✅ "the harness freezes the qualified Test bundle … the Repair agent changes only the source patch". 테스트 수정은 reward 0 | 논문 §1·§4.2 |
| (게시글에 없던 수치) 약한 테스트는 해롭다 | Qwen Repair 고정 시 무테스트 **61.2%** → Qwen 테스트 **57.3%**(−3.9p) / GPT-5.6 테스트 65.3%(+4.1p) / Oracle 69.4% | 논문 §5.2.1 |
| — | Test 에이전트 Base→Gold 성공률: 22.2%(base) → 39.6%(SFT) → **62.2%(RL)**. GPT-5.6-sol은 87.8% | 논문 Table 1 |
| — | Repair 학습: 무테스트 Round-0 61.2% → 68.3%. **두 역할 조합 72.6%(+11.4p)** | 논문 §5.2 |
| — | SWE-bench Pro에서는 생성 테스트 효과 **+0.7p**뿐(Oracle +11.8p) — 번들 하나의 행동 커버리지 한계 | 논문 §5.2.1 |

### 핵심 원리 — 세 가지가 한 묶음

1. **권한 분리** — 검사 기준을 정하는 자와 그 기준을 만족시키는 자를 나눈다.
2. **fail-closed 자격 심사** — "버그 상태에서 깨끗하게 실패"를 통과 조건으로 걸어, 아무것도 검사하지 않는 테스트를 걸러낸다.
3. **동결** — 자격을 통과한 번들의 해시를 고정해, 수정 루프가 기준을 느슨하게 만들거나 테스트를 지워 실패를 덮는 지름길을 막는다.

### 한계·미확인

1. **계산량이 공정하지 않다** — 논문 스스로 "composed gain reflects the full system, including additional test-generation and revision computation, rather than a compute-matched improvement".
2. **테스트 품질이 성능을 깎을 수 있다**(57.3%가 증거). "테스트를 붙이면 좋아진다"는 통념의 반례.
3. **번들 하나의 커버리지 한계** — SWE-bench Pro +0.7p의 이유로 F2P 케이스 수 차이(Verified 중앙 1·평균 3.03 vs Pro 중앙 3·평균 14.43)를 든다.
4. 최종 판정은 여전히 **공식 평가기** 몫. 로컬 초록불은 루프 종료 조건일 뿐이다.
5. 언어 전이 수치(파이썬 학습 Test 에이전트의 Java 2.4% 등)는 해설 블로그에서 봤고 **논문 원표로 확인하지 못했다(⚠️)**.
6. 저장소 `MSR-Orchard/execcritic`(Apache-2.0)은 **모델이 아니라 프로토콜·하네스·학습 런처**다. 논문 수치 재현에는 GPU 학습이 필요하다.

## 에이전트 적용 방안

**control-room — 완료 게이트에 "동결 테스트 번들"을 넣는다.** 현재 게이트(acceptance 9종 + mtime·sha256 + run 소유 + tier2 부정 검사)에 세 장치를 그대로 옮긴다.

| 추가 | 내용 |
|---|---|
| `test_bundle` 컬럼 | `{test_patch_sha256, test_command, behavior_contract(json), qualified_at, base_commit}`. `evidence`는 이 해시가 일치할 때만 유효 |
| fail-closed 자격 심사 | `base_commit` 체크아웃에서 `test_command`를 돌려 **정상 실행 + 깨끗한 실패** 확인. 아니면 attempt를 `blocked`로 두고 에이전트를 부르지 않는다 |
| 쓰기 권한 분리 | verifying 단계에서 `git diff --name-only`에 테스트 경로가 하나라도 있으면 **거부**. 정당한 경우는 별도 승인 |
| 반복 상한 | 논문은 수정 5회·회당 40턴. `attempt.round <= 5`를 서버 `advance()`에서 강제 |

이 설계는 **"에이전트가 done이라고 했다"가 evidence인 현재 구조**를 **"에이전트가 손댈 수 없는 테스트가 통과했다"** 로 바꾼다.

**stdlib 하네스(400~600줄)** — `subprocess`·`hashlib`·`json`·`tempfile`·`pathlib`·`argparse`. 계약 파일 예:

```json
{
  "issue_id": "CR-142",
  "base_commit": "8f3a1c2",
  "test_command": ["python", "-m", "pytest", "tests/test_orders.py::test_none_vs_empty", "-q"],
  "frozen_paths": ["tests/test_orders.py"],
  "behavior_contract": {"requirement": "filter 생략은 전체, 빈 리스트는 0건",
                         "must_fail_on_base": true, "observable": ["return_value"]},
  "bundle_sha256": "…"
}
```

게이트 논리 세 줄: ① `base`에서 실행 → `returncode != 0` **이고 출력에 수집 오류가 없어야** 통과 ② 번들 파일 해시를 기록하고 이후 라운드에서 변하면 거부 ③ 수정 diff에 `frozen_paths`가 있으면 거부. **에이전트 없이도 단독 CLI로 쓸 수 있는 게 장점**이다.

**CAMPO** — 팀 규칙(`AGENTS.md`)에 이미 "스키마 변경 시 SPEC·fixture·테스트 동반"이 있다. 여기에 **"수정 담당은 같은 PR에서 테스트 단언을 약화시킬 수 없다. 필요하면 별도 PR로 리뷰"** 를 추가하면 freeze를 사람 프로세스로 옮긴 셈이다. CI에서는 `git diff --name-only origin/main... | grep -E '(__tests__|\.test\.)'`가 비어 있지 않으면 라벨을 붙여 사람 리뷰를 요구하는 정도로 가볍게 시작.

**shorts-pipeline** — P2의 "검증 명령"을 파이프라인이 아니라 **별도 러너가 소유**하게 한다. 에이전트가 검증 스크립트를 고칠 수 있으면 테스트를 고치는 것과 같다.

**경고** — 약한 테스트를 붙이면 성능이 떨어진다(57.3%). 테스트를 **많이** 만드는 것보다 **버그 상태에서 실제로 실패하는** 테스트만 얼리는 게 핵심이다.

## 참고 링크

- 원문 — https://www.threads.com/@conanssam/post/DdFoSM3k4vi
- 논문 — https://arxiv.org/abs/2609.09133
- 코드 — https://github.com/MSR-Orchard/execcritic (Apache-2.0)
- 이 아카이브의 연결 문서 — [done-line-rollback](2026-12-04-done-line-rollback.md) · [merge-ready-eval-set](2026-12-04-merge-ready-eval-set.md) · [pdd-kit-mutation-proof](2026-12-05-pdd-kit-mutation-proof.md)

<!-- GRAPH_LINKS_START -->
## 🔗 문서 관계 (자동 생성)

> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 `relations`를 고친 뒤 스크립트를 다시 실행하세요. 표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 (괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).

**이 문서를 읽을 때 함께 볼 문서**

- 🔗 필수 선행 (0.7): ["이러면 끝" 한 줄 + 되돌리기 — 감시 노동을 줄이는 두 장치](2026-12-04-done-line-rollback.md) — '끝'의 기준이 있어야 그 기준을 동결할 수 있다
- 🤝 함께 쓰기 (0.7): [테스트 통과 ≠ 머지 가능 — 400개 중 172개(43%)와 동결 평가셋](2026-12-04-merge-ready-eval-set.md) — 무엇으로 채점하나(그 문서) + 누가 테스트를 못 고치나(이 문서)가 짝이다
- 🛡️ 안전장치 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 테스트가 실제로 무엇을 지키는지는 조항별 변이로 확인한다

**이 문서를 참조하는 문서 (역참조)**

- 🤝 이 문서와 함께 쓰기 (0.7): [open-code-review — 결정론 파이프라인 + LLM 리뷰, 토큰 1/9에 정밀도 우선](2026-12-05-open-code-review-hybrid.md) — 리뷰(무엇이 문제인가)와 검증(테스트로 증명)이 짝을 이룬다
- 🤝 이 문서와 함께 쓰기 (0.7): [쓰레드 자동화 인덱스 — 토큰·메모리·개발 루프·수집·무인 운영 26건 (2026-12-05)](2026-12-05-threads-automation-overview.md) — 개발 루프 갈래의 정본 — 테스트를 쓰는 자와 고치는 자의 분리
- 🔗 이 문서를 선행 조건으로 참조함 (0.6): [PDD Kit — 코드 리뷰를 '의도 리뷰'로, 조항마다 변이를 심어 증명을 시험한다](2026-12-05-pdd-kit-mutation-proof.md) — 동결된 테스트가 있어야 '변이를 잡는가'를 물을 수 있다
- 🤝 이 문서와 함께 쓰기 (0.6): [하네스 편집을 채점하는 법 — ASSAY 페어 테스트, verification loop 5문, `/doctor` 실비용 감사](2026-12-14-assay-harness-eval-verification-loop.md) — 테스트를 쓰는 자와 고치는 자의 분리 — 한계를 낮춰 통과시키지 않게 만드는 장치가 채점에도 필요하다
- 🛡️ 이 문서를 안전장치로 참조함 (0.4): [dmux — tmux 패널마다 git worktree 하나, 에이전트 11종을 병렬로](2026-12-05-git-worktree-parallel-agents.md) — 병렬 작업이 늘면 '누가 테스트를 고쳤나'를 더 강하게 막아야 한다

<!-- GRAPH_LINKS_END -->
