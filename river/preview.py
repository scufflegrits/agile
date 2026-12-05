#!/usr/bin/env python3
"""Capture and check the river map at several desktop and zoom widths.

Requires Playwright for Python and a Chromium executable. The output directory
is supplied by the caller; no screenshots are written to the project by default.
"""

import argparse
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for screenshots")
    parser.add_argument("--html", type=Path, default=HERE / "index.html", help="standalone HTML to preview")
    parser.add_argument("--browser", help="path to Chromium (otherwise look on PATH)")
    args = parser.parse_args()
    browser_path = args.browser or shutil.which("chromium") or shutil.which("chromium-browser")
    if not browser_path:
        parser.error("Chromium was not found; pass --browser with its path")
    args.output.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, executable_path=browser_path, args=["--no-sandbox"]
        )
        try:
            for width, theme in ((736, "light"), (360, "light"), (736, "dark")):
                page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
                page.goto(args.html.resolve().as_uri(), wait_until="load")
                # The exported version uses an iframe; the lightweight build does not.
                view = page.frames[1] if len(page.frames) > 1 else page.main_frame
                result = view.evaluate("""() => {
                  const root = document.getElementById('build-river-map');
                  if (!root) throw new Error('River map was not found');
                  return {
                    viewport: innerWidth,
                    documentWidth: document.documentElement.scrollWidth,
                    height: root.scrollHeight,
                    sprints: root.querySelectorAll('.reach').length,
                    workItems: root.querySelectorAll('.work').length,
                    itemOverflow: [...root.querySelectorAll('.work')]
                      .some(item => item.scrollWidth > item.clientWidth)
                  };
                }""")
                page.screenshot(path=str(args.output / f"river-{width}-{theme}-top.png"))
                view.locator(".gulf").scroll_into_view_if_needed()
                page.screenshot(path=str(args.output / f"river-{width}-{theme}-bottom.png"))
                print(json.dumps({"width": width, "theme": theme, **result}))
                page.close()
        finally:
            browser.close()


if __name__ == "__main__":
    main()
