#!/usr/bin/env python3
"""Screenshot the standalone prototype pages with headless Chromium.

Captures prototype/build.html, feature.html and changes.html at desktop width
(1360px), for a quick visual check
after running export-prototype.py. Needs `chromium` (or set CHROMIUM to the
browser's path). Screenshots go to OUT_DIR (default: a new temp directory),
which is printed at the end.

Usage: python3 tools/screenshot-prototype.py [OUT_DIR]
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.normpath(os.path.join(HERE, "..", "prototype"))
SHOTS = [  # (page, width, height, output name)
    ("build.html", 1360, 2000, "build.png"),
    ("feature.html", 1360, 2000, "feature.png"),
    ("changes.html", 1360, 1200, "changes.png"),
    ("list.html", 1360, 2000, "list.png"),
    ("feature-list.html", 1360, 2200, "feature-list.png"),
    ("states.html", 1360, 4600, "states.png"),
]


def main(argv):
    browser = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not browser:
        sys.exit("chromium not found; set CHROMIUM to the browser's path")
    out = argv[1] if len(argv) > 1 else tempfile.mkdtemp(prefix="prototype-shots-")
    os.makedirs(out, exist_ok=True)
    for page, width, height, name in SHOTS:
        target = os.path.join(out, name)
        subprocess.run([browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={width},{height}", f"--screenshot={target}",
                        "file://" + os.path.join(PROTO, page)],
                       check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"{page} at {width}px -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
