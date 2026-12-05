# Trail roadmap sketch

Open `build-trail-map.html` in a desktop browser to view the static Build 5.1 trail-map sketch. It works from disk and has no editing or move controls. The work and sprint dates use the project's sample plan; the SOW connections are illustrative and are not present in the sample data.

- `trail-map-fragment.html` is the editable source for the visual.
- `build-trail-map.html` is the standalone copy of the sketch shown in the conversation.
- `build.py` can rebuild `build-trail-map.html` from the fragment using only Python's standard library. Its output uses a lightweight standalone wrapper, so it is visually equivalent but not byte-for-byte identical to the initial export.
- `preview.py` captures the visual at several viewport/theme combinations and reports basic overflow and item counts. It needs Playwright for Python and Chromium; it does not change the visual.

After editing the fragment, rebuild with:

```sh
python3 trail/build.py
```

To keep the existing `build-trail-map.html` while trying a rebuild, pass `--output`, for example `python3 trail/build.py --output /tmp/trail-map.html`. To capture screenshots, run `python3 trail/preview.py /tmp/trail-map-preview` (pass `--browser /path/to/chromium` if Chromium is not on `PATH`).
