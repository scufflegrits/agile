# Build 5.1 trail relief study

Open [trail-study.png](trail-study.png) for the still frame. It shows three selected waypoints from the [existing trail concept](../visuals/concepts/trail/README.md). The terrain and the spacing between stops are illustrative.

To inspect the fixed camera scene, run `python3 -m http.server --bind 127.0.0.1 --directory threejs-study 8875` from the project root and open `http://127.0.0.1:8875/`. This uses the local Three.js 0.183.2 modules in `vendor/`, with their MIT license. The preview displays the saved image if WebGL is unavailable.

To regenerate the PNG, run `python3 threejs-study/render.py` in an environment with Python Playwright and Chromium. Use `--browser` if Chromium is installed somewhere other than `/usr/bin/chromium`. The script serves the preview on a temporary loopback port, captures the WebGL scene, and checks the image fallback.
