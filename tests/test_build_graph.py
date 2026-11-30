#!/usr/bin/env python3
"""scripts/build_graph.py 회귀 테스트 — 표준 라이브러리 unittest만 사용.

실행:
    python3 -m unittest discover -s tests -v
    python3 tests/test_build_graph.py
"""

import io
import json
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_graph as bg  # noqa: E402


DOC_TMPL = """\
# {title}

{relations}

**날짜** 2026-11-30 · **태그** `#test` `#{slug}`

**한 줄** {title}의 결론 · **읽을 때** 테스트할 때

## 원본 질문 & 캡처

테스트용 문서.

## 참고 링크

- 없음
"""


def make_doc(root: Path, rel: str, title: str, relations: str = "") -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(DOC_TMPL.format(title=title, relations=relations,
                                    slug=Path(rel).stem), encoding="utf-8")
    return path


def card(rels: str) -> str:
    return "<!-- relations\nrelations:\n%s\n-->" % textwrap.indent(rels.rstrip(), "  ")


def run_main(root: Path, *args) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = bg.main(["--root", str(root), *args])
    return code, out.getvalue(), err.getvalue()


class FrontmatterParsingTests(unittest.TestCase):
    def test_comment_block(self):
        text = "# T\n\n<!-- relations\nrelations:\n  - type: synergy\n" \
               "    target: ../a/b.md\n    weight: 0.7\n    note: 이유\n-->\n\n**날짜** x\n"
        rels, err = bg.extract_relations(text)
        self.assertIsNone(err)
        self.assertEqual(len(rels), 1)
        self.assertEqual(rels[0]["type"], "synergy")
        self.assertEqual(rels[0]["target"], "../a/b.md")
        self.assertEqual(rels[0]["note"], "이유")

    def test_standard_frontmatter(self):
        text = "---\ndate: 2026-11-30\nrelations:\n  - type: guards\n" \
               "    target: ../a/b.md\n    weight: 0.8\n---\n\n# T\n\n**날짜** x\n"
        rels, err = bg.extract_relations(text)
        self.assertIsNone(err)
        self.assertEqual(rels[0]["type"], "guards")

    def test_empty_list(self):
        text = "# T\n\n<!-- relations\nrelations: []\n-->\n\n**날짜** x\n"
        rels, err = bg.extract_relations(text)
        self.assertIsNone(err)
        self.assertEqual(rels, [])

    def test_no_relations(self):
        rels, err = bg.extract_relations("# T\n\n**날짜** x\n")
        self.assertIsNone(err)
        self.assertEqual(rels, [])

    def test_example_in_code_fence_is_ignored(self):
        """본문 코드 예시의 `<!-- relations`를 실제 관계로 오해하지 않는다."""
        text = ("# T\n\n<!-- relations\nrelations: []\n-->\n\n**날짜** x\n\n"
                "## 예시\n\n```markdown\n<!-- relations\nrelations:\n"
                "  - type: depends_on\n    target: ../x/y.md\n-->\n```\n")
        rels, _ = bg.extract_relations(text)
        self.assertEqual(rels, [])

    def test_comments_and_quotes(self):
        body = "# T\n\n<!-- relations\nrelations:\n  # 주석\n" \
               "  - type: \"alternative\"\n    target: '../a/b.md'\n" \
               "    weight: '0.3'\n-->\n"
        rels, _ = bg.extract_relations(body)
        self.assertEqual(rels[0]["type"], "alternative")
        self.assertEqual(rels[0]["weight"], "0.3")


class GraphBuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_doc(self.root, "01-a/2026-11-30-old.md", "옛 방식")
        make_doc(self.root, "01-a/2026-11-30-new.md", "새 방식",
                 card("  - type: replaces\n    target: 2026-11-30-old.md\n"
                      "    weight: 1.0\n    note: 새 조사가 결론을 뒤집음"))
        make_doc(self.root, "02-b/2026-11-30-base.md", "기반 문서")
        make_doc(self.root, "02-b/2026-11-30-user.md", "사용 문서",
                 card("  - type: depends_on\n    target: ../02-b/2026-11-30-base.md\n"
                      "    weight: 1.0\n    note: 전제\n"
                      "  - type: synergy\n    target: ../01-a/2026-11-30-new.md\n"
                      "    weight: 0.7\n    note: 함께\n"
                      "  - type: alternative\n    target: ../02-b/2026-11-30-base.md\n"
                      "    weight: 0.3\n    note: 같은 대상 다른 타입"))

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def test_build_writes_block_and_json(self):
        code, _, _ = run_main(self.root)
        self.assertEqual(code, 0)

        old = self.read("01-a/2026-11-30-old.md")
        self.assertIn(bg.START_MARK, old)
        self.assertIn(bg.END_MARK, old)
        self.assertIn("⛔ 대체됨: 이 방식은 [새 방식](2026-11-30-new.md)로 대체되었습니다.",
                      old)

        user = self.read("02-b/2026-11-30-user.md")
        self.assertIn("🔗 필수 선행 (1.0): [기반 문서](2026-11-30-base.md)", user)
        self.assertIn("🤝 함께 쓰기 (0.7): [새 방식](../01-a/2026-11-30-new.md)", user)

        base = self.read("02-b/2026-11-30-base.md")
        self.assertIn("이 문서를 선행 조건으로 참조함", base)

        graph = json.loads(self.read("GRAPH.json"))
        self.assertEqual(graph["counts"]["documents"], 4)
        self.assertEqual(graph["counts"]["edges"], 4)
        self.assertEqual(graph["counts"]["by_type"]["replaces"], 1)
        self.assertEqual(len(graph["backlinks"]), 4)
        node = next(n for n in graph["nodes"] if n["id"].endswith("user.md"))
        self.assertEqual(node["out_degree"], 3)
        self.assertEqual(node["in_degree"], 0)
        new = next(n for n in graph["nodes"] if n["id"].endswith("new.md"))
        self.assertEqual(new["in_degree"], 1)  # user → synergy
    def test_idempotent(self):
        run_main(self.root)
        first = self.read("02-b/2026-11-30-user.md")
        code, out, _ = run_main(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(first, self.read("02-b/2026-11-30-user.md"))
        self.assertIn("갱신된 파일 0개", out)

    def test_check_passes_after_build(self):
        run_main(self.root)
        code, out, _ = run_main(self.root, "--check")
        self.assertEqual(code, 0, out)

    def test_check_flags_stale_block(self):
        run_main(self.root)
        path = self.root / "02-b/2026-11-30-user.md"
        text = path.read_text(encoding="utf-8")
        # relations만 고치고 스크립트를 안 돌린 상태를 재현한다
        text = text.replace(
            "    note: 같은 대상 다른 타입",
            "    note: 같은 대상 다른 타입\n  - type: guards\n"
            "    target: 2026-11-30-base.md\n    weight: 0.8\n    note: 나중에 추가",
            1,
        )
        path.write_text(text, encoding="utf-8")
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("GRAPH_LINKS 블록이 최신이 아닙니다", err)

    def test_check_flags_missing_json(self):
        run_main(self.root)
        (self.root / "GRAPH.json").unlink()
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("GRAPH.json", err)

    def test_check_flags_broken_target(self):
        make_doc(self.root, "03-c/2026-11-30-bad.md", "깨진 참조",
                 card("  - type: depends_on\n    target: ../03-c/없는문서.md\n    weight: 1.0"))
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("target 문서가 없습니다", err)

    def test_check_flags_self_reference(self):
        make_doc(self.root, "03-c/2026-11-30-self.md", "자기 참조",
                 card("  - type: synergy\n    target: 2026-11-30-self.md\n    weight: 0.7"))
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("자기 자신을 참조", err)

    def test_check_flags_bad_type(self):
        make_doc(self.root, "03-c/2026-11-30-type.md", "타입 오타",
                 card("  - type: depend_on\n    target: ../01-a/2026-11-30-old.md\n    weight: 1.0"))
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("알 수 없는 type", err)

    def test_check_flags_bad_weight(self):
        make_doc(self.root, "03-c/2026-11-30-w1.md", "가중치 범위",
                 card("  - type: synergy\n    target: ../01-a/2026-11-30-old.md\n    weight: 1.5"))
        make_doc(self.root, "03-c/2026-11-30-w2.md", "가중치 문자",
                 card("  - type: synergy\n    target: ../01-a/2026-11-30-old.md\n    weight: high"))
        _, _, err = run_main(self.root, "--check")
        self.assertIn("weight는 0.0~1.0", err)
        self.assertIn("weight가 숫자가 아닙니다", err)

    def test_check_flags_duplicate(self):
        make_doc(self.root, "03-c/2026-11-30-dup.md", "중복",
                 card("  - type: synergy\n    target: ../01-a/2026-11-30-old.md\n"
                      "  - type: synergy\n    target: ../01-a/2026-11-30-old.md"))
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("중복", err)

    def test_check_flags_broken_markdown_link(self):
        make_doc(self.root, "03-c/2026-11-30-link.md", "링크",
                 card("  - type: synergy\n    target: ../01-a/2026-11-30-old.md"))
        path = self.root / "03-c/2026-11-30-link.md"
        path.write_text(path.read_text(encoding="utf-8") +
                        "\n![캡처](../assets/2026-11-30/없는이미지.jpg)\n", encoding="utf-8")
        code, _, err = run_main(self.root, "--check")
        self.assertEqual(code, 1)
        self.assertIn("깨진 상대 링크", err)

    def test_doc_without_relations_is_safe(self):
        make_doc(self.root, "04-d/2026-11-30-alone.md", "혼자")
        code, _, _ = run_main(self.root)
        self.assertEqual(code, 0)
        alone = self.read("04-d/2026-11-30-alone.md")
        self.assertIn("아직 다른 문서와 연결되지 않았습니다", alone)
        self.assertIn(bg.END_MARK, alone)

    def test_stats_does_not_write(self):
        make_doc(self.root, "04-d/2026-11-30-alone2.md", "통계만")
        before = self.read("04-d/2026-11-30-alone2.md")
        code, out, _ = run_main(self.root, "--stats")
        self.assertEqual(code, 0)
        self.assertIn("문서 5개", out)
        self.assertEqual(before, self.read("04-d/2026-11-30-alone2.md"))


class RealRepoTests(unittest.TestCase):
    """이 저장소 자체가 검증을 통과하는지."""

    def test_check_mode_passes(self):
        result = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "build_graph.py"), "--check"],
            capture_output=True, text=True, cwd=str(REPO_ROOT),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_every_doc_has_block(self):
        docs = bg.iter_docs(REPO_ROOT)
        self.assertGreaterEqual(len(docs), 48)
        for doc in docs:
            self.assertIn(bg.START_MARK, doc.text, f"{doc.id}: GRAPH_LINKS_START 없음")
            self.assertIn(bg.END_MARK, doc.text, f"{doc.id}: GRAPH_LINKS_END 없음")

    def test_weights_follow_schema(self):
        docs, _, edges, errors = bg.load_graph(REPO_ROOT)
        self.assertEqual(errors, [])
        for e in edges:
            self.assertIn(e["type"], bg.TYPE_SPEC)
            self.assertGreaterEqual(e["weight"], 0.0)
            self.assertLessEqual(e["weight"], 1.0)
        # 핵심 허브는 최소한 이만큼 연결돼 있어야 한다
        ids = {d.id for d in docs}
        self.assertIn("01-agents-and-orchestration/2026-11-30-agent-architecture-roadmap.md", ids)


if __name__ == "__main__":
    unittest.main(verbosity=2)
