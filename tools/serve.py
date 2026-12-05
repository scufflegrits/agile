#!/usr/bin/env python3
"""Serve the Roadmap Explorer read-only views on this machine.

Imports the sprint grid into a snapshot folder (snapshots/<timestamp>/ holding
the snapshot tables, a copy of the build document and of the source CSV), then
serves the page in app/ and the snapshot data it shows. Bound to 127.0.0.1
only: snapshots hold real planning data.

Usage:
  python3 tools/serve.py [--grid GRID.csv] [--build FILE] [--sprints FILE]
                         [--snapshots DIR] [--as-of YYYY-MM-DD] [--port 8000]
                         [--import-now] [--export PAGE.html [--snapshot ID] [--compare ID]]

Defaults: the project's sample grid, build document and sprint plan (its
Sprints table is the sprint calendar), snapshots/ in the project root, and
today. A snapshot is imported at start if there is none yet; the page's
"Re-import spreadsheet" button imports the grid again.

Endpoints: GET / (the page), GET /api/snapshots,
GET /api/data?snapshot=ID&compare=ID (compare defaults to the import before
it; compare= with no ID for none), GET /api/export?snapshot=ID&compare=ID (the
static page), POST /api/import.

Static export: --export PAGE.html [--snapshot ID] [--compare ID] writes one
self-contained page (views, comparison and validation report baked in) that
works opened from disk, then stops.
"""
import argparse
import datetime as dt
import http.server
import importlib.util
import json
import os
import re
import shutil
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
APP = os.path.join(ROOT, "app")
STATIC = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/app.css": ("app.css", "text/css")}
RE_COUNTS = re.compile(r"^- \*\*Items:\*\* (\d+) read; (\d+) cell", re.M)
RE_ID = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}$")


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


importer = _load("import_grid", "import-grid.py")
roadmap = _load("roadmap", "roadmap.py")


class Store:
    """Snapshot folders, newest last."""

    def __init__(self, folder, grid, build, sprints, as_of=None):
        self.folder, self.grid, self.build, self.sprints, self.as_of = folder, grid, build, sprints, as_of
        os.makedirs(folder, exist_ok=True)

    def ids(self):
        return sorted(d for d in os.listdir(self.folder)
                      if RE_ID.match(d) and os.path.isfile(os.path.join(self.folder, d, "snapshot.md")))

    def path(self, sid, name):
        if sid not in self.ids():
            raise KeyError(sid)
        return os.path.join(self.folder, sid, name)

    def import_grid(self):
        while True:  # one folder per second: wait out a second import in the same second
            now = dt.datetime.now()
            sid = now.strftime("%Y-%m-%dT%H-%M-%S")
            out = os.path.join(self.folder, sid)
            try:
                os.makedirs(out)
                break
            except FileExistsError:
                time.sleep(0.2)
        as_of = self.as_of or now.date()
        sprints, items, problems = importer.import_grid(self.grid, self.build, self.sprints, as_of)
        importer.write_snapshot(os.path.join(out, "snapshot.md"), self.grid, sprints, items, problems, as_of,
                                now.strftime("%Y-%m-%d %H:%M:%S"))
        shutil.copy(self.build, os.path.join(out, "build-plan.md"))
        shutil.copy(self.grid, os.path.join(out, "source.csv"))
        return {"id": sid, "items": len(items), "excluded": sum(1 for p in problems if p.cell)}

    def data(self, sid=None, against=None):
        """One snapshot's view data, compared with `against` (a snapshot ID, or
        "" for no comparison); by default with the import before it."""
        ids = self.ids()
        sid = sid or ids[-1]
        if against is None:
            k = ids.index(sid) if sid in ids else 0
            against = ids[k - 1] if k > 0 else ""
        previous = self.path(against, "snapshot.md") if against else None
        data = roadmap.load(self.path(sid, "snapshot.md"), self.path(sid, "build-plan.md"), previous)
        data["snapshot"]["id"] = sid
        if data["compared"]:
            data["compared"]["id"] = against
        return data

    def export(self, sid=None, against=None):
        """One self-contained page for a snapshot (and its comparison), with
        the views and validation report baked in. Works opened from disk."""
        data = self.data(sid, against)
        shown = {data["snapshot"]["id"], (data["compared"] or {}).get("id")}
        payload = {"data": data, "snapshots": [s for s in self.listing() if s["id"] in shown],
                   "exported_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
        # "<" escaped so no text in the data can close the script element.
        blob = json.dumps(payload).replace("<", "\\u003c")
        page = _read(os.path.join(APP, "index.html"))
        page = page.replace('<link rel="stylesheet" href="/app.css">', "<style>\n" + _read(os.path.join(APP, "app.css")) + "</style>")
        page = page.replace('<script src="/app.js"></script>',
                            f"<script>window.ROADMAP_STATIC = {blob};</script>\n<script>\n"
                            + _read(os.path.join(APP, "app.js")).replace("</script", "<\\/script") + "</script>")
        return page.replace("<title>Roadmap Explorer</title>",
                            f"<title>Roadmap Explorer · {data['snapshot']['imported_at']} import</title>\n"
                            '<meta name="robots" content="noindex">')

    def listing(self):
        out = []
        for sid in reversed(self.ids()):
            with open(os.path.join(self.folder, sid, "snapshot.md"), encoding="utf-8") as fh:
                text = fh.read()
            meta = dict(roadmap.RE_META.findall(text))
            counts = RE_COUNTS.search(text)
            out.append({"id": sid, "source_file": meta.get("Source file", ""),
                        "imported_at": meta.get("Imported at", ""), "as_of": meta.get("As of", ""),
                        "items": int(counts.group(1)) if counts else None,
                        "excluded": int(counts.group(2)) if counts else None})
        return out


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def make_handler(store, log=True):
    class Handler(http.server.BaseHTTPRequestHandler):
        def send(self, status, body, ctype="application/json"):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{ctype}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urllib.parse.urlparse(self.path)
            if url.path in STATIC:
                name, ctype = STATIC[url.path]
                with open(os.path.join(APP, name), "rb") as fh:
                    return self.send(200, fh.read(), ctype)
            if url.path == "/api/snapshots":
                return self.send(200, store.listing())
            if url.path == "/api/export":
                q = urllib.parse.parse_qs(url.query, keep_blank_values=True)
                try:
                    page = store.export(q.get("snapshot", [None])[0], q.get("compare", [None])[0])
                except (KeyError, IndexError):
                    return self.send(404, {"error": "no such snapshot"})
                return self.send(200, page.encode("utf-8"), "text/html")
            if url.path == "/api/data":
                q = urllib.parse.parse_qs(url.query, keep_blank_values=True)
                try:
                    return self.send(200, store.data(q.get("snapshot", [None])[0], q.get("compare", [None])[0]))
                except (KeyError, IndexError):
                    return self.send(404, {"error": "no such snapshot"})
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/api/import":
                return self.send(404, {"error": "not found"})
            # Same-origin only: a page elsewhere must not trigger imports here.
            origin = self.headers.get("Origin")
            if origin and urllib.parse.urlparse(origin).netloc != self.headers.get("Host"):
                return self.send(403, {"error": "cross-origin request refused"})
            try:
                self.send(200, store.import_grid())
            except OSError as e:
                self.send(500, {"error": f"cannot import: {e.strerror}"})

        def log_message(self, fmt, *args):
            if log:
                sys.stderr.write("%s\n" % (fmt % args))

    return Handler


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--grid", default=os.path.join(ROOT, "sample-sprint-grid.csv"))
    ap.add_argument("--build", default=os.path.join(ROOT, "sample-build-plan.md"))
    ap.add_argument("--sprints", default=os.path.join(ROOT, "sample-sprint-plan.md"))
    ap.add_argument("--snapshots", default=os.path.join(ROOT, "snapshots"))
    ap.add_argument("--as-of", type=dt.date.fromisoformat, help="date statuses are derived for (default: today)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--export", metavar="PAGE.html", help="write a static page for a snapshot and stop")
    ap.add_argument("--snapshot", help="with --export: the snapshot ID (default: the latest)")
    ap.add_argument("--compare", help="with --export: the snapshot to compare with (default: the one before; '' for none)")
    ap.add_argument("--import-now", action="store_true", help="import the grid at start even if there are snapshots")
    args = ap.parse_args(argv)
    store = Store(args.snapshots, args.grid, args.build, args.sprints, args.as_of)
    if args.import_now or not store.ids():
        made = store.import_grid()
        print(f"imported {os.path.relpath(args.grid)}: {made['items']} items, {made['excluded']} cell line(s) excluded")
    if args.export:
        with open(args.export, "w", encoding="utf-8") as fh:
            fh.write(store.export(args.snapshot, args.compare))
        print(f"wrote {args.export}: a static page; it holds real planning data, so share it only with access control")
        return 0
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store))
    print(f"Roadmap Explorer on http://127.0.0.1:{server.server_port}/  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
