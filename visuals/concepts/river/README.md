# River roadmap sketch

Open `index.html` in a desktop browser to view the static Build 5.1 river-map sketch. It works from disk and has no editing or move controls. The work and sprint dates use the project's sample plan; the SOW connections are illustrative and are not present in the sample data.

- `fragment.html` is the editable source for the visual.
- `index.html` is the standalone page, built from the fragment.
- `build.py` can rebuild `index.html` from the fragment using only Python's standard library. Its output uses a lightweight standalone wrapper, so it is visually equivalent but not byte-for-byte identical to the initial export.
- `preview.py` captures the visual at three viewport/theme combinations and reports basic overflow and item counts. It needs Playwright for Python and Chromium; it does not change the visual.

After editing the fragment, rebuild with:

```sh
python3 visuals/concepts/river/build.py
```

To keep the existing `index.html` while trying a rebuild, pass `--output`, for example `python3 visuals/concepts/river/build.py --output /tmp/river-map.html`. To capture screenshots, run `python3 visuals/concepts/river/preview.py /tmp/river-map-preview` (pass `--browser /path/to/chromium` if Chromium is not on `PATH`).
