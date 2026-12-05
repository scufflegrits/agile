# The Confluence

An illustrative, static roadmap: three product streams run through four sprints and a shared HIP sprint, converge into an integrated build, and continue to delivery. The groups, work, and SOW references are invented for the concept; the visual does not represent the project's actual plan or report progress.

- `confluence.html` is the browser version, with a landscape poster and a readable layout for smaller screens. It works offline and contains no controls.
- `confluence.svg` is the scalable poster. `confluence.png` is a high-resolution image of the same poster for presentations.
- `confluence.py` contains the example content and generates the HTML and SVG using Python's standard library. Run `python3 visuals/concepts/confluence/confluence.py` from the project root after editing it. This replaces the generated HTML and SVG; it does not refresh the PNG.
- `preview.py` captures desktop and narrow-screen previews and checks the layout. It requires Playwright for Python and Chromium: `python3 visuals/concepts/confluence/preview.py /tmp/confluence-preview`. To refresh the PNG after rebuilding, copy the resulting `confluence-poster.png` into this directory as `confluence.png`.

The drawing is a fixed concept for three streams and five sprint positions, not a general-purpose renderer for arbitrary project data.
