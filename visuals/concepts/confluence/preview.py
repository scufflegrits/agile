#!/usr/bin/env python3
"""Capture desktop and narrow-screen previews of the confluence roadmap.

Requires Playwright for Python and Chromium. Example:
  python3 visuals/concepts/confluence/preview.py /tmp/confluence-preview
"""

import argparse
import json
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for screenshots")
    parser.add_argument("--browser", help="Chromium executable, if not on PATH")
    args = parser.parse_args()
    browser_path = args.browser or shutil.which("chromium") or shutil.which("chromium-browser")
    if not browser_path:
        parser.error("Chromium was not found; pass --browser with its path")
    args.output.mkdir(parents=True, exist_ok=True)
    visual = Path(__file__).resolve().with_name("confluence.html")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, executable_path=browser_path, args=["--no-sandbox"]
        )
        try:
            for width in (1640, 1150, 736, 360):
                page = browser.new_page(viewport={"width": width, "height": 1000}, device_scale_factor=2)
                page.goto(visual.as_uri(), wait_until="load")
                page.screenshot(path=str(args.output / f"confluence-{width}.png"), full_page=True)
                if width == 1640:
                    page.locator(".poster").screenshot(path=str(args.output / "confluence-poster.png"))
                data = page.evaluate("""() => ({
                    viewport: innerWidth,
                    documentWidth: document.documentElement.scrollWidth,
                    posterVisible: getComputedStyle(document.querySelector('.poster')).display !== 'none',
                    mobileVisible: getComputedStyle(document.querySelector('.mobile')).display !== 'none',
                    streams: document.querySelectorAll('.stream').length,
                    activities: document.querySelectorAll('.stream li').length,
                    overflow: [...document.querySelectorAll('.mobile li')].some(
                        element => element.scrollWidth > element.clientWidth),
                    svgTextOutsideCards: getComputedStyle(document.querySelector('.poster')).display === 'none'
                        ? [] : [...document.querySelectorAll('.poster g')].flatMap(group => {
                            const box = [...group.children].find(node => node.tagName === 'rect');
                            if (!box) return [];
                            const bounds = box.getBBox();
                            return [...group.children].filter(node => node.tagName === 'text')
                                .filter(node => {
                                    const text = node.getBBox();
                                    return text.x < bounds.x || text.x + text.width > bounds.x + bounds.width;
                                }).map(node => node.textContent.trim());
                        })
                })""")
                print(json.dumps(data))
                page.close()
        finally:
            browser.close()


if __name__ == "__main__":
    main()
