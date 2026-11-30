#!/usr/bin/env python3
"""tech-archive 지식 그래프 빌더.

문서 상단의 `relations`(YAML)를 읽어
  1) 양방향 역참조(backlink)를 계산하고
  2) 각 문서 맨 아래 `<!-- GRAPH_LINKS_START --> ~ <!-- GRAPH_LINKS_END -->` 사이에
     사람·에이전트가 규칙을 따로 배우지 않아도 읽히는 한국어 안내를 써 넣고
  3) 저장소 루트에 `GRAPH.json`(nodes/edges)을 만든다.

표준 라이브러리만 쓴다(PyYAML 불필요). `relations`는 아래 두 형태를 모두 읽는다.

  (A) 문서 제목 아래 HTML 주석 블록 (이 저장소의 기본값 — GitHub 화면에 안 보인다)

      <!-- relations
      relations:
        - type: depends_on
          target: ../05-infra-and-device/2026-11-29-oracle-a1-retry-script.md
          weight: 1.0
          note: Phase 0 기반
      -->

  (B) 파일 맨 앞의 표준 YAML frontmatter (`---` ... `---`)

관계 타입: depends_on / replaces / guards / synergy / alternative
사용법:
  python3 scripts/build_graph.py            # 문서 갱신 + GRAPH.json 생성
  python3 scripts/build_graph.py --check    # 고치지 않고 검증만 (문제 있으면 exit 1)
  python3 scripts/build_graph.py --stats    # 요약만 출력
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------- #
# 스키마
# --------------------------------------------------------------------------- #

TYPE_SPEC = {
    "depends_on": {"emoji": "🔗", "label": "필수 선행", "default_weight": 1.0,
                   "reverse": "🔗 이 문서를 선행 조건으로 참조함"},
    "replaces": {"emoji": "⛔", "label": "대체함", "default_weight": 1.0,
                 "reverse": "⛔ 대체됨: 이 방식은 {title}로 대체되었습니다."},
    "guards": {"emoji": "🛡️", "label": "안전장치", "default_weight": 0.8,
               "reverse": "🛡️ 이 문서를 안전장치로 참조함"},
    "synergy": {"emoji": "🤝", "label": "함께 쓰기", "default_weight": 0.7,
                "reverse": "🤝 이 문서와 함께 쓰기"},
    "alternative": {"emoji": "↔️", "label": "비교/대안", "default_weight": 0.3,
                    "reverse": "↔️ 비교/대안으로 참조함"},
}

TYPE_ORDER = list(TYPE_SPEC)

START_MARK = "<!-- GRAPH_LINKS_START -->"
END_MARK = "<!-- GRAPH_LINKS_END -->"
BLOCK_RE = re.compile(
    re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.DOTALL
)

CATEGORY_RE = re.compile(r"^0\d-.+$")
GRAPH_JSON_NAME = "GRAPH.json"


# --------------------------------------------------------------------------- #
# 아주 작은 YAML 서브셋 파서 (relations 전용)
# --------------------------------------------------------------------------- #

def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _split_key(line: str):
    """`key: value` → (key, value). 값 안의 콜론은 건드리지 않는다."""
    if ":" not in line:
        return None, None
    key, _, value = line.partition(":")
    return key.strip(), value.strip()


def parse_relations_yaml(text: str) -> list[dict]:
    """`relations:` 목록만 읽는 최소 파서.

    지원 형태:
        relations: []
        relations:
          - type: synergy
            target: ../x/y.md
            weight: 0.7
            note: 이유
    그 밖의 키(date:, tags: 등)와 주석은 무시한다.
    """
    items: list[dict] = []
    current: dict | None = None
    in_relations = False
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())

        if not in_relations:
            if stripped.startswith("relations:"):
                in_relations = True
                rest = stripped[len("relations:"):].strip()
                if rest in ("[]", "{}"):
                    return []
                if rest and not rest.startswith("#"):
                    # `relations: [{...}]` 같은 인라인 표기는 지원하지 않는다.
                    raise ValueError(f"'relations:' 뒤에는 목록만 올 수 있습니다: {rest!r}")
            continue

        # in_relations — 들여쓰기 없는 다른 키가 나오면 목록이 끝난 것
        if indent == 0 and not stripped.startswith("-"):
            if current:
                items.append(current)
            current = None
            in_relations = False
            continue

        if stripped.startswith("- "):
            if current:
                items.append(current)
            current = {}
            body = stripped[2:]
            key, value = _split_key(body)
            if key:
                current[key] = _strip_quotes(value)
            continue
        if stripped == "-":
            if current:
                items.append(current)
            current = {}
            continue
        key, value = _split_key(stripped)
        if key is None:
            continue
        if current is None:
            current = {}
        current[key] = _strip_quotes(value)

    if current:
        items.append(current)
    return items


def header_text(text: str) -> str:
    """H1 ~ 첫 `## ` 사이(문서 머리)만 남기고 코드 펜스를 뺀다.

    본문에 예시로 적힌 `<!-- relations` 블록을 실제 관계로 오해하지 않게 한다.
    """
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.startswith("## "):
            break
        out.append(line)
    return "\n".join(out)


def extract_relations(text: str) -> tuple[list[dict], str | None]:
    """문서에서 relations 목록을 꺼낸다. (목록, 오류문자열)"""
    lines = text.splitlines()

    # (B) 표준 frontmatter
    if lines and lines[0].strip() == "---":
        end = None
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                end = i
                break
        if end is not None:
            block = "\n".join(lines[1:end])
            if re.search(r"^relations\s*:", block, re.MULTILINE):
                try:
                    return parse_relations_yaml(block), None
                except ValueError as exc:
                    return [], f"frontmatter relations 파싱 실패: {exc}"
            return [], None

    # (A) HTML 주석 블록 — 문서 머리(H1 ~ 첫 `## `) 안에 있는 것만 인정한다
    match = re.search(r"<!--\s*relations\b(.*?)-->", header_text(text), re.DOTALL)
    if match:
        try:
            return parse_relations_yaml(match.group(1)), None
        except ValueError as exc:
            return [], f"'<!-- relations' 블록 파싱 실패: {exc}"

    return [], None


# --------------------------------------------------------------------------- #
# 문서 메타데이터
# --------------------------------------------------------------------------- #

def doc_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def doc_date(text: str) -> str:
    m = re.search(r"\*\*날짜\*\*\s*([^`·\n]+)", text)
    return m.group(1).strip() if m else ""


def doc_tags(text: str) -> list[str]:
    for line in text.splitlines():
        if line.startswith("**날짜**"):
            return re.findall(r"`([^`]+)`", line)
    return []


def doc_summary(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("**한 줄**"):
            body = line[len("**한 줄**"):].strip()
            body = body.split("· **읽을 때**")[0].strip()
            return body
    return ""


# --------------------------------------------------------------------------- #
# 그래프 계산
# --------------------------------------------------------------------------- #

class Doc:
    __slots__ = ("id", "path", "category", "title", "date", "tags", "summary", "text", "relations")

    def __init__(self, root: Path, path: Path):
        self.path = path
        self.id = path.relative_to(root).as_posix()
        self.category = path.parent.name
        self.text = path.read_text(encoding="utf-8")
        self.title = doc_title(self.text, path.stem)
        self.date = doc_date(self.text)
        self.tags = doc_tags(self.text)
        self.summary = doc_summary(self.text)
        self.relations = []


def iter_docs(root: Path) -> list[Doc]:
    docs = []
    for child in sorted(root.iterdir(), key=lambda p: p.name):
        if not (child.is_dir() and CATEGORY_RE.match(child.name)):
            continue
        for md in sorted(child.rglob("*.md")):
            docs.append(Doc(root, md))
    return docs


def load_graph(root: Path):
    docs = iter_docs(root)
    by_id = {d.id: d for d in docs}
    errors: list[str] = []

    for doc in docs:
        rels, err = extract_relations(doc.text)
        if err:
            errors.append(f"{doc.id}: {err}")
            continue
        seen = set()
        for idx, rel in enumerate(rels, 1):
            where = f"{doc.id} relations[{idx}]"
            rtype = (rel.get("type") or "").strip()
            target = (rel.get("target") or "").strip()
            weight_raw = (rel.get("weight") or "").strip()

            if not rtype:
                errors.append(f"{where}: type 누락")
                continue
            if rtype not in TYPE_SPEC:
                errors.append(f"{where}: 알 수 없는 type {rtype!r} "
                              f"(가능: {', '.join(TYPE_ORDER)})")
                continue
            if not target:
                errors.append(f"{where}: target 누락")
                continue
            if not target.endswith(".md"):
                errors.append(f"{where}: target은 .md 문서여야 합니다: {target!r}")
                continue

            weight = TYPE_SPEC[rtype]["default_weight"]
            if weight_raw:
                try:
                    weight = float(weight_raw)
                except ValueError:
                    errors.append(f"{where}: weight가 숫자가 아닙니다: {weight_raw!r}")
                    continue
                if not (0.0 <= weight <= 1.0):
                    errors.append(f"{where}: weight는 0.0~1.0이어야 합니다: {weight}")

            resolved = (doc.path.parent / target).resolve()
            try:
                rel_id = resolved.relative_to(root.resolve()).as_posix()
            except ValueError:
                errors.append(f"{where}: target이 저장소 밖을 가리킵니다: {target}")
                continue
            if rel_id == doc.id:
                errors.append(f"{where}: 자기 자신을 참조합니다: {target}")
                continue
            if rel_id not in by_id:
                errors.append(f"{where}: target 문서가 없습니다: {target} → {rel_id}")
                continue

            key = (rtype, rel_id)
            if key in seen:
                errors.append(f"{where}: 같은 대상·같은 타입이 중복됩니다: {target}")
                continue
            seen.add(key)

            doc.relations.append({
                "type": rtype,
                "target": rel_id,
                "weight": round(weight, 2),
                "note": rel.get("note", "").strip(),
            })

    edges = []
    for doc in docs:
        for rel in doc.relations:
            edges.append({
                "source": doc.id,
                "target": rel["target"],
                "type": rel["type"],
                "weight": rel["weight"],
                "note": rel["note"],
            })
    return docs, by_id, edges, errors


def reverse_edges(edges: list[dict]) -> list[dict]:
    out = []
    for e in edges:
        out.append({
            "source": e["target"],
            "target": e["source"],
            "type": e["type"],
            "weight": e["weight"],
            "note": e["note"],
        })
    return out


# --------------------------------------------------------------------------- #
# GRAPH_LINKS 블록 렌더링
# --------------------------------------------------------------------------- #

def _fmt_weight(weight: float) -> str:
    return f"{weight:.1f}"


def render_block(doc: Doc, by_id: dict, outgoing: list[dict], incoming: list[dict]) -> str:
    def link_to(doc_id: str) -> str:
        target = by_id[doc_id]
        rel = os.path.relpath(target.path, doc.path.parent).replace(os.sep, "/")
        return f"[{target.title}]({rel})"

    lines = [
        START_MARK,
        "## 🔗 문서 관계 (자동 생성)",
        "",
        "> 이 구역은 `python3 scripts/build_graph.py`가 만듭니다. 직접 고치지 말고 문서 상단의 "
        "`relations`를 고친 뒤 스크립트를 다시 실행하세요. "
        "표시: 🔗 필수 선행 · ⛔ 대체 · 🛡️ 안전장치 · 🤝 함께 쓰기 · ↔️ 비교/대안 "
        "(괄호 안 숫자는 관계 강도, 1.0에 가까울수록 강함).",
        "",
    ]

    if not outgoing and not incoming:
        lines += [
            "아직 다른 문서와 연결되지 않았습니다. 다른 문서와 관계가 생기면 문서 상단 "
            "`relations`에 `- type: synergy` / `target: ../카테고리/문서.md`를 추가하고 "
            "`python3 scripts/build_graph.py`를 실행하세요.",
            "",
        ]
        lines.append(END_MARK)
        return "\n".join(lines) + "\n"

    if outgoing:
        lines.append("**이 문서를 읽을 때 함께 볼 문서**")
        lines.append("")
        for rel in sorted(outgoing, key=lambda r: (-r["weight"], TYPE_ORDER.index(r["type"]), r["target"])):
            spec = TYPE_SPEC[rel["type"]]
            note = f" — {rel['note']}" if rel["note"] else ""
            if rel["type"] == "replaces":
                lines.append(f"- ⛔ 대체함 ({_fmt_weight(rel['weight'])}): {link_to(rel['target'])}"
                             f" — 이 문서의 방식은 그 문서를 대체합니다(그 문서는 더 이상 최신이 아님){note}")
            else:
                lines.append(f"- {spec['emoji']} {spec['label']} ({_fmt_weight(rel['weight'])}): "
                             f"{link_to(rel['target'])}{note}")
        lines.append("")

    if incoming:
        lines.append("**이 문서를 참조하는 문서 (역참조)**")
        lines.append("")
        for rel in sorted(incoming, key=lambda r: (-r["weight"], TYPE_ORDER.index(r["type"]), r["source"])):
            spec = TYPE_SPEC[rel["type"]]
            note = f" — {rel['note']}" if rel["note"] else ""
            if rel["type"] == "replaces":
                lines.append(f"- ⛔ 대체됨: 이 방식은 {link_to(rel['source'])}로 대체되었습니다.{note}")
            elif rel["type"] == "depends_on":
                lines.append(f"- 🔗 이 문서를 선행 조건으로 참조함 ({_fmt_weight(rel['weight'])}): "
                             f"{link_to(rel['source'])}{note}")
            else:
                lines.append(f"- {spec['reverse']} ({_fmt_weight(rel['weight'])}): "
                             f"{link_to(rel['source'])}{note}")
        lines.append("")

    lines.append(END_MARK)
    return "\n".join(lines) + "\n"


def apply_block(text: str, block: str) -> str:
    if BLOCK_RE.search(text):
        return BLOCK_RE.sub(lambda _m: block.rstrip("\n"), text, count=1)
    return text.rstrip("\n") + "\n\n" + block


def strip_block(text: str) -> str:
    """관계 블록을 뺀 본문 — 순수 문서 diff를 위해."""
    return BLOCK_RE.sub("", text)


# --------------------------------------------------------------------------- #
# GRAPH.json
# --------------------------------------------------------------------------- #

def build_json(docs: list[Doc], by_id: dict, edges: list[dict]) -> dict:
    backlinks = reverse_edges(edges)
    out_deg = {d.id: 0 for d in docs}
    in_deg = {d.id: 0 for d in docs}
    for e in edges:
        out_deg[e["source"]] += 1
        in_deg[e["target"]] += 1

    by_type: dict[str, int] = {}
    for e in edges:
        by_type[e["type"]] = by_type.get(e["type"], 0) + 1

    nodes = []
    for doc in sorted(docs, key=lambda d: d.id):
        nodes.append({
            "id": doc.id,
            "category": doc.category,
            "title": doc.title,
            "date": doc.date,
            "summary": doc.summary,
            "tags": doc.tags,
            "out_degree": out_deg[doc.id],
            "in_degree": in_deg[doc.id],
        })

    return {
        "schema": "tech-archive-graph/v1",
        "generated_by": "scripts/build_graph.py",
        "counts": {
            "documents": len(docs),
            "edges": len(edges),
            "not_connected": sum(1 for d in docs if out_deg[d.id] == 0 and in_deg[d.id] == 0),
            "by_type": by_type,
        },
        "types": {
            name: {"emoji": spec["emoji"], "label": spec["label"],
                   "default_weight": spec["default_weight"]}
            for name, spec in TYPE_SPEC.items()
        },
        "nodes": nodes,
        "edges": sorted(edges, key=lambda e: (e["source"], e["target"], e["type"])),
        "backlinks": sorted(backlinks, key=lambda e: (e["source"], e["target"], e["type"])),
    }


def dumps_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------- #
# 링크 검사
# --------------------------------------------------------------------------- #

LINK_RE = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


def check_links(root: Path, docs: list[Doc]) -> list[str]:
    errors = []
    root_resolved = root.resolve()
    for doc in docs:
        body = FENCE_RE.sub("", strip_block(doc.text))
        for raw in LINK_RE.findall(body):
            target = raw.strip()
            if target.startswith(("#", "http://", "https://", "mailto:", "tel:")):
                continue
            if "://" in target:
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            clean = clean.replace("%20", " ")
            resolved = (doc.path.parent / clean).resolve()
            try:
                resolved.relative_to(root_resolved)
            except ValueError:
                errors.append(f"{doc.id}: 저장소 밖 상대 링크: {target}")
                continue
            if not resolved.exists():
                errors.append(f"{doc.id}: 깨진 상대 링크: {target}")
    return errors


# --------------------------------------------------------------------------- #
# 동작
# --------------------------------------------------------------------------- #

def run(root: Path, check: bool, stats_only: bool) -> int:
    docs, by_id, edges, errors = load_graph(root)

    if errors:
        print("❌ relations 검증 실패:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    counts = build_json(docs, by_id, edges)["counts"]
    summary = (f"문서 {counts['documents']}개 · 관계 {counts['edges']}개 · "
               f"미연결 {counts['not_connected']}개 · 타입별 " +
               ", ".join(f"{k} {v}" for k, v in sorted(counts["by_type"].items())))

    if stats_only and not check:
        print(summary)
        return 0

    outgoing = {d.id: [] for d in docs}
    incoming = {d.id: [] for d in docs}
    for d in docs:
        for rel in d.relations:
            outgoing[d.id].append({**rel, "source": d.id})
            incoming[rel["target"]].append({**rel, "source": d.id})

    graph_json = dumps_json(build_json(docs, by_id, edges))
    json_path = root / GRAPH_JSON_NAME

    problems: list[str] = []
    changed: list[str] = []
    for doc in docs:
        block = render_block(doc, by_id, outgoing[doc.id], incoming[doc.id])
        expected = apply_block(doc.text, block)
        if check:
            if expected != doc.text:
                problems.append(f"{doc.id}: GRAPH_LINKS 블록이 최신이 아닙니다")
        else:
            if expected != doc.text:
                doc.path.write_text(expected, encoding="utf-8")
                changed.append(doc.id)

    if check:
        if not json_path.exists():
            problems.append(f"{GRAPH_JSON_NAME}: 파일이 없습니다")
        elif json_path.read_text(encoding="utf-8") != graph_json:
            problems.append(f"{GRAPH_JSON_NAME}: 최신이 아닙니다")
    else:
        if not json_path.exists() or json_path.read_text(encoding="utf-8") != graph_json:
            json_path.write_text(graph_json, encoding="utf-8")
            changed.append(GRAPH_JSON_NAME)

    problems += check_links(root, docs)

    if check:
        if problems:
            print("❌ 검사 실패:", file=sys.stderr)
            for p in problems:
                print(f"  - {p}", file=sys.stderr)
            print("\n해결: `python3 scripts/build_graph.py` 실행 후 다시 검사하세요.", file=sys.stderr)
            return 1
        print(f"✅ 검사 통과 — {summary}")
        print("   · relations 스키마(타입·가중치·대상 경로·자기참조) 이상 없음")
        print("   · GRAPH_LINKS 블록·GRAPH.json 최신")
        print("   · 본문 상대 링크 깨짐 0건")
        return 0

    print(f"✅ 그래프 생성 완료 — {summary}")
    detail = ": " + ", ".join(changed[:5]) + (" …" if len(changed) > 5 else "") if changed else ""
    print(f"   · 갱신된 파일 {len(changed)}개{detail}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="tech-archive 지식 그래프(relations) 빌더")
    parser.add_argument("--check", action="store_true", help="고치지 않고 검증만 하고, 문제가 있으면 exit 1")
    parser.add_argument("--stats", action="store_true", help="요약만 출력")
    parser.add_argument("--root", default=None, help="저장소 루트 (기본: 이 스크립트의 부모 폴더)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    if not root.is_dir():
        print(f"❌ 저장소 루트가 없습니다: {root}", file=sys.stderr)
        return 2
    return run(root, check=args.check, stats_only=args.stats)


if __name__ == "__main__":
    sys.exit(main())
