#!/usr/bin/env python3
"""Render the trail study with Playwright and Chromium."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="/usr/bin/chromium")
    args = parser.parse_args()

    handler = partial(SimpleHTTPRequestHandler, directory=HERE)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=args.browser,
                    args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
                )
                page = browser.new_page(
                    viewport={"width": 1600, "height": 900}, device_scale_factor=1
                )
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.locator('.sheet[data-render="webgl"]').wait_for(timeout=15_000)
                assert page.locator(".label").count() == 3
                page.locator(".sheet").screenshot(path=str(HERE / "trail-study.png"), scale="css")

                fallback = browser.new_page(
                    viewport={"width": 1360, "height": 765}
                )
                fallback.add_init_script("""
                    const getContext = HTMLCanvasElement.prototype.getContext;
                    HTMLCanvasElement.prototype.getContext = function(type, ...options) {
                        return type.startsWith('webgl') ? null : getContext.call(this, type, ...options);
                    };
                """)
                fallback.goto(f"http://127.0.0.1:{server.server_port}/")
                fallback.locator('.sheet[data-render="image"] #fallback').wait_for()
                fallback.locator("#fallback").evaluate("(img) => img.decode()")
                browser.close()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    main()
