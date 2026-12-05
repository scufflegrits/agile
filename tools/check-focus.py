#!/usr/bin/env python3
"""Check that keyboard focus keeps prototype timeline cards fully visible.

For each standalone prototype page with sideways-scrolling regions
(prototype/build.html, feature.html, list.html, feature-list.html, states.html), loads a temporary copy in headless
Chromium with a small script that focuses every focusable element inside the
scrolling region (timelines and the list) in Tab order, forward then backward, and records whether the element
is fully visible: inside the scroll region and, unless it is part of the sticky
lane label, clear of it.
Prints any element that isn't, and exits 1 if there are any.

Needs `chromium` (or set CHROMIUM). Desktop width only (1360px).

Usage: python3 tools/check-focus.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.normpath(os.path.join(HERE, "..", "prototype"))
PAGES = ["build.html", "feature.html", "list.html", "feature-list.html", "states.html"]
WIDTH, HEIGHT = 1360, 1000

PROBE = """
<script>
window.addEventListener('load', () => {
  const bad = [];
  let checked = 0;
  for (const region of document.querySelectorAll('.scroll')) {
    const lane = region.querySelector('.lane');
    const items = [...region.querySelectorAll('button, a[href], [tabindex="0"]')]
      .filter(el => el !== region);
    checked += items.length;
    const check = (el, pass) => {
      el.focus();
      const r = el.getBoundingClientRect(), g = region.getBoundingClientRect();
      // Elements in the sticky lane itself (or regions with no lane) only need to be inside the region.
      const laneRight = (!lane || el.closest('.lane')) ? g.left : lane.getBoundingClientRect().right;
      if (r.left < laneRight - 0.5 || r.right > g.right + 0.5) {
        bad.push({pass, label: (el.getAttribute('aria-label') || el.textContent).trim().slice(0, 60),
                  left: Math.round(r.left), right: Math.round(r.right),
                  visibleFrom: Math.round(laneRight), visibleTo: Math.round(g.right)});
      }
    };
    items.forEach(el => check(el, 'forward'));
    [...items].reverse().forEach(el => check(el, 'backward'));
  }
  const out = document.createElement('pre');
  out.id = 'focus-result';
  out.textContent = JSON.stringify({checked, bad});
  document.body.appendChild(out);
});
</script>
"""


def main():
    browser = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not browser:
        sys.exit("chromium not found; set CHROMIUM to the browser's path")
    failures = 0
    with tempfile.TemporaryDirectory(prefix="focus-check-") as tmp:
        for page in PAGES:
            with open(os.path.join(PROTO, page), encoding="utf-8") as fh:
                html = fh.read().replace("</body>", PROBE + "</body>")
            probe_path = os.path.join(tmp, page)
            with open(probe_path, "w", encoding="utf-8") as fh:
                fh.write(html)
            dom = subprocess.run([browser, "--headless=new", "--no-sandbox", "--disable-gpu",
                                  f"--window-size={WIDTH},{HEIGHT}", "--virtual-time-budget=5000",
                                  "--dump-dom", "file://" + probe_path],
                                 capture_output=True, text=True, timeout=90).stdout
            match = re.search(r'<pre id="focus-result">(.*?)</pre>', dom, re.S)
            if not match:
                print(f"{page}: no result (did the page load?)")
                failures += 1
                continue
            result = json.loads(match.group(1).replace("&quot;", '"').replace("&amp;", "&"))
            print(f"{page}: {result['checked']} focusable elements, {len(result['bad'])} not fully visible when focused")
            for b in result["bad"]:
                print(f"  {b['pass']}: {b['label']!r} spans x={b['left']}-{b['right']}, "
                      f"visible area x={b['visibleFrom']}-{b['visibleTo']}")
            failures += len(result["bad"])
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
