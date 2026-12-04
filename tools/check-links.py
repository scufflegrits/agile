#!/usr/bin/env python3
"""Check relative links in the project's Markdown files.

Finds [text](target) links in every .md file (outside private/ and .git/),
skips web links, and reports targets that don't exist and #anchors that don't
match a heading in the target file.

Usage: python3 tools/check-links.py [ROOT]
Exit status: 0 when every link resolves, 1 otherwise.
"""
import os
import re
import sys

SKIP_DIRS = {".git", "private", "__pycache__"}


def anchor(heading):
    """GitHub-style anchor for a heading."""
    text = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return text.replace(" ", "-")


def headings(path):
    with open(path, encoding="utf-8") as fh:
        return {anchor(h) for h in re.findall(r"^#+ (.+)$", fh.read(), re.M)}


def main(argv):
    root = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    broken = checked = 0
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith(".md"):
                continue
            source = os.path.join(folder, name)
            with open(source, encoding="utf-8") as fh:
                text = fh.read()
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if re.match(r"[a-z]+:", target):
                    continue
                checked += 1
                path, _, frag = target.partition("#")
                resolved = os.path.normpath(os.path.join(folder, path)) if path else source
                problem = None
                if not os.path.exists(resolved):
                    problem = "missing file"
                elif frag and resolved.endswith(".md") and frag not in headings(resolved):
                    problem = f"no heading for #{frag}"
                if problem:
                    broken += 1
                    print(f"{os.path.relpath(source, root)}: {target}: {problem}")
    print(f"{checked} link(s) checked, {broken} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
