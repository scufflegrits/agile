#!/usr/bin/env node
// Screenshot pages after running a little JavaScript on each (a click, opening
// a <details>, scrolling), for documentation images such as the briefing's.
// Drives headless Chromium over the DevTools protocol with Node's built-in
// WebSocket and fetch: no packages needed (Node 22+).
//
// Usage: node tools/shoot-pages.mjs SHOTS.json OUT_DIR
//
// SHOTS.json is a list of
//   {"name": "build-view", "url": "http://127.0.0.1:8000/#build/Build 5.1",
//    "width": 1360, "height": 1200,
//    "run": "document.querySelector('[data-item=W-015]').click()",   (optional)
//    "scrollTo": "#some-element",                                     (optional)
//    "wait": 600}                                                     (optional, ms)
// and writes OUT_DIR/<name>.png for each. Set CHROMIUM to pick the browser.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [shotsFile, outDir] = process.argv.slice(2);
if (!shotsFile || !outDir) {
  console.error("usage: node tools/shoot-pages.mjs SHOTS.json OUT_DIR");
  process.exit(2);
}
const shots = JSON.parse(readFileSync(shotsFile, "utf8"));
mkdirSync(outDir, { recursive: true });

const port = 9300 + Math.floor(Math.random() * 500);
const profile = mkdtempSync(join(tmpdir(), "shoot-pages-"));
const browser = spawn(process.env.CHROMIUM || "chromium", [
  "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
  `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "about:blank",
], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function target() {
  for (let i = 0; i < 50; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find(t => t.type === "page");
      if (page) return page.webSocketDebuggerUrl;
    } catch { /* not up yet */ }
    await sleep(200);
  }
  throw new Error("Chromium did not start");
}

const ws = new WebSocket(await target());
await new Promise(r => ws.addEventListener("open", r, { once: true }));
let nextId = 0;
const pending = new Map();
ws.addEventListener("message", e => {
  const msg = JSON.parse(e.data);
  if (msg.id && pending.has(msg.id)) {
    const { resolve, reject } = pending.get(msg.id);
    pending.delete(msg.id);
    msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
  }
});
const send = (method, params = {}) => new Promise((resolve, reject) => {
  const id = ++nextId;
  pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params }));
});
const evaluate = async expr => {
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};

let failed = 0;
try {
  await send("Page.enable");
  for (const s of shots) {
    try {
      await send("Emulation.setDeviceMetricsOverride", { width: s.width || 1360, height: s.height || 900, deviceScaleFactor: 1, mobile: false });
      await send("Page.navigate", { url: "about:blank" });
      await send("Page.navigate", { url: s.url });
      await sleep(1200);
      if (s.run) { await evaluate(s.run); await sleep(400); }
      if (s.scrollTo) await evaluate(`document.querySelector(${JSON.stringify(s.scrollTo)}).scrollIntoView({block: "start"})`);
      else await evaluate("window.scrollTo(0, 0)");
      await sleep(s.wait || 300);
      const { data } = await send("Page.captureScreenshot", { format: "png" });
      writeFileSync(join(outDir, `${s.name}.png`), Buffer.from(data, "base64"));
      console.log(`${s.name}.png`);
    } catch (err) {
      failed++;
      console.error(`${s.name}: ${err.message}`);
    }
  }
} finally {
  ws.close();
  browser.kill();
  await sleep(300);
  rmSync(profile, { recursive: true, force: true });
}
process.exit(failed ? 1 : 0);
