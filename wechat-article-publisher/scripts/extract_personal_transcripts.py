#!/usr/bin/env python3
"""Extract user-authored personal-thinking transcript segments.

The script isolates roles and source text. It does not decide whether a user
segment is a personal viewpoint or a pure operational instruction; the caller
must apply that semantic boundary after extraction.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


EXCLUDED_DIRS = {"公众号文章", "历史文章", "assets", "__pycache__"}


@dataclass
class Segment:
    source: Path
    kind: str
    label: str
    text: str


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    parts = text.split("---\n", 2)
    return parts[2] if len(parts) == 3 else text


def extract_getnote(path: Path, text: str) -> list[Segment]:
    match = re.search(r"(?m)^## 逐字稿\s*$", text)
    if not match:
        return []
    body = text[match.end() :].strip()
    if not body:
        return []
    return [Segment(path, "getnote_transcript", "逐字稿", body)]


def extract_dialogue(path: Path, text: str) -> list[Segment]:
    pattern = re.compile(
        r"(?ms)^## (用户原话[^\n]*)\n+(.*?)(?=^## |\Z)"
    )
    segments = []
    for label, body in pattern.findall(text):
        clean = body.strip()
        if clean:
            segments.append(Segment(path, "dialogue_user", label.strip(), clean))
    return segments


def discover(root: Path) -> list[Path]:
    files = []
    for path in root.rglob("*.md"):
        if path.name == "README.md":
            continue
        if any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts):
            continue
        files.append(path)
    return sorted(files)


def extract(root: Path) -> list[Segment]:
    segments: list[Segment] = []
    for path in discover(root):
        text = strip_frontmatter(path.read_text(encoding="utf-8"))
        if "对话逐字稿" in path.parts:
            segments.extend(extract_dialogue(path, text))
        else:
            segments.extend(extract_getnote(path, text))
    return segments


def render(root: Path, segments: list[Segment]) -> str:
    chars = sum(len(item.text) for item in segments)
    lines = [
        "# 个人思考用户原话语料",
        "",
        f"- 语料根目录：`{root}`",
        f"- 来源段数：{len(segments)}",
        f"- 用户原话字符数：{chars}",
        "- 边界：已排除公众号文章、历史文章、README 与助手段落；纯操作指令仍需人工排除。",
        "",
    ]
    for index, item in enumerate(segments, 1):
        rel = item.source.relative_to(root)
        lines.extend(
            [
                f"## S{index:03d}｜{item.label}",
                "",
                f"- source: `{rel}`",
                f"- kind: `{item.kind}`",
                "",
                item.text,
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="Path to the 个人思考 directory")
    parser.add_argument("--output", help="Output Markdown path; stdout when omitted")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a directory: {root}")
    segments = extract(root)
    output = render(root, segments)

    if args.output:
        target = Path(args.output).expanduser().resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(output, encoding="utf-8")
        print(target)
    else:
        sys.stdout.write(output)


if __name__ == "__main__":
    main()
