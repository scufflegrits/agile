#!/usr/bin/env python3
"""Check that the prototype pages reflow under desktop browser zoom.

Browser zoom shrinks the CSS viewport: a 1360 x 900 window at 200% behaves
like 680 x 450. WCAG conformance isn't a project goal, so this is a layout
sanity check, not a conformance test. For each standalone page in prototype/
at 100% and 200%, this
loads a temporary copy in headless Chromium and reports:

- page-level horizontal scrolling (the document is wider than the viewport);
- elements whose content spills out of their box sideways (text painted over
  neighbours), outside the regions allowed to scroll in two dimensions: the
  timeline (.scroll) and the scope table. Screen-reader-only text (.sr) is
  skipped, since it is clipped on purpose;
- in the to-scale strips, visible year labels cut off by their strip, and
  gap labels that cover an item dot, target tick or today line, or run
  outside the strip.

Exits 1 if anything is found. Needs `chromium` (or set CHROMIUM).

Usage: python3 tools/check-reflow.py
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
PAGES = ["build.html", "feature.html", "changes.html", "list.html", "feature-list.html", "states.html"]
SIZES = [("100%", 1360, 900), ("200%", 680, 450)]

PROBE = """
<script>
window.addEventListener('load', () => {
  document.querySelectorAll('details').forEach(d => d.open = true);
  const allowed = el => el.closest('.scroll, #scope, select, .sr');
  const doc = document.documentElement;
  const spill = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (allowed(el) || el.matches('.sr, script, style, option')) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'inline' || cs.display === 'contents' || cs.overflowX !== 'visible') continue;
    if (el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0) {
      spill.push((el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : el.tagName.toLowerCase())
                 + ': ' + (el.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 50)
                 + ' (content ' + el.scrollWidth + 'px in ' + el.clientWidth + 'px)');
    }
  }
  // To-scale strips: a visible year label must fit inside its track, and a
  // gap label must not cover any item dot, target tick or today line.
  const box = el => el.getBoundingClientRect();
  const hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  for (const y of document.querySelectorAll('.yr')) {
    const cs = getComputedStyle(y);
    if (cs.display === 'none' || cs.color === 'rgba(0, 0, 0, 0)') continue;
    const t = box(y.parentElement), r = box(y);
    if (r.right > t.right + 1) spill.push('.yr: year label "' + y.textContent.trim() + '" clipped by its strip (' + Math.round(r.right - t.right) + 'px cut off)');
  }
  for (const l of document.querySelectorAll('.span-lbl')) {
    const r = box(l);
    for (const m of l.parentElement.querySelectorAll('.dot, .tick, .now'))
      if (hit(r, box(m))) { spill.push('.span-lbl: gap label "' + l.textContent.trim() + '" covers a ' + m.className.split(' ')[0]); break; }
    const t = box(l.parentElement.parentElement);
    if (r.left < t.left - 1 || r.right > t.right + 1) spill.push('.span-lbl: gap label "' + l.textContent.trim() + '" runs outside the strip');
  }
  parent.postMessage(JSON.stringify({viewport: innerWidth, page: doc.scrollWidth, spill: spill.slice(0, 12), more: Math.max(0, spill.length - 12)}), '*');
});
</script>
"""


# Headless Chromium won't make a window narrower than 500px, so each page is
# loaded in an iframe of the exact CSS size; it reports back by postMessage.
WRAPPER = """<!doctype html><html><body style="margin:0">
<iframe src="{page}" width="{width}" height="{height}" style="border:0;display:block"></iframe>
<script>
addEventListener('message', e => {{
  const out = document.createElement('pre');
  out.id = 'reflow-result';
  out.textContent = e.data;
  document.body.appendChild(out);
}});
</script></body></html>
"""


def main():
    browser = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not browser:
        sys.exit("chromium not found; set CHROMIUM to the browser's path")
    problems = 0
    with tempfile.TemporaryDirectory(prefix="reflow-check-") as tmp:
        for page in PAGES:
            with open(os.path.join(PROTO, page), encoding="utf-8") as fh:
                html = fh.read().replace("</body>", PROBE + "</body>")
            path = os.path.join(tmp, page)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(html)
            for zoom, width, height in SIZES:
                wrapper = os.path.join(tmp, f"wrap-{width}-{page}")
                with open(wrapper, "w", encoding="utf-8") as fh:
                    fh.write(WRAPPER.format(page=page, width=width, height=height))
                dom = subprocess.run([browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                                      "--window-size=1400,1000", "--virtual-time-budget=5000",
                                      "--dump-dom", "file://" + wrapper],
                                     capture_output=True, text=True, timeout=90).stdout
                m = re.search(r'<pre id="reflow-result">(.*?)</pre>', dom, re.S)
                if not m:
                    print(f"{page} at {zoom}: no result")
                    problems += 1
                    continue
                r = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
                wide = r["page"] > r["viewport"] + 1
                n = len(r["spill"]) + r["more"]
                status = "ok" if not wide and not n else "PROBLEMS"
                print(f"{page} at {zoom} ({width}px): {status}"
                      + (f"; page scrolls sideways ({r['page']}px in {r['viewport']}px)" if wide else "")
                      + (f"; {n} element(s) spill" if n else ""))
                for s in r["spill"]:
                    print(f"    {s}")
                if r["more"]:
                    print(f"    ... and {r['more']} more")
                problems += wide + n
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
