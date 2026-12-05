/* Roadmap Explorer: read-only views of one snapshot.
   Data comes from tools/serve.py (/api/data); facts and signals are worked out
   there (tools/roadmap.py), wording and layout here. Plain JS, no build step.
   Routes: #build/<id>[/list], #feature/<id>[/list], #validation. */
"use strict";

// A static export (tools/serve.py --export) bakes one snapshot in: no server, no imports.
const STATIC = window.ROADMAP_STATIC || null;
const S = { data: null, snapshots: [], selected: null, expanded: new Set(), compare: null, unpaired: new Set() };
const $ = sel => document.querySelector(sel);
const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const day = iso => { const [y, m, d] = iso.split("-").map(Number); return {y, m, d}; };
const fmtDate = iso => { if (!iso) return "unknown"; const t = day(iso); return `${MONTHS[t.m - 1]} ${t.d}, ${t.y}`; };
const fmtShort = iso => { const t = day(iso); return `${MONTHS[t.m - 1]} ${t.d}`; };
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + "s")}`;
const orList = xs => xs.length < 2 ? xs.join("") : xs.slice(0, -1).join(", ") + " or " + xs[xs.length - 1];
const hash = (...parts) => "#" + parts.map(encodeURIComponent).join("/");

// ---- Lookups -------------------------------------------------------------
let IDX = {};
function index(d) {
  const rank = {}; d.sprints.forEach((s, i) => { rank[s.id] = i; });
  IDX = {
    rank, sprint: Object.fromEntries(d.sprints.map(s => [s.id, s])),
    build: Object.fromEntries(d.builds.map(b => [b.id, b])),
    feature: Object.fromEntries(d.features.map(f => [f.id, f])),
    item: Object.fromEntries(d.items.map(i => [i.id, i])),
  };
}
const sprintDates = id => { const s = IDX.sprint[id]; return s ? `${fmtShort(s.start)} – ${fmtShort(s.end)}` : "dates unknown"; };
const featureName = id => (IDX.feature[id] || {}).name || "";
const buildName = id => (IDX.build[id] || {}).name || "";

function stepsText(n) {
  if (n == null) return "sprints before target: unknown";
  if (n === 0) return "in the target sprint · 0 sprints before target";
  if (n > 0) return `${plural(n, "sprint")} before target`;
  return `${plural(-n, "sprint")} after target`;
}
function weeksText(w) {
  if (w == null) return "";
  if (w < 0) return `${plural(-w, "week")} ago`;
  if (w <= 104) return `${plural(w, "week")} away`;
  const months = Math.round(w * 7 / 30.44), y = Math.floor(months / 12), m = months % 12;
  return `${plural(y, "year")}${m ? " " + plural(m, "month") : ""} away`;
}
const STATUS_CLASS = {Past: "st-past", Current: "st-cur", Planned: "st-plan", Proposed: "st-prop", Unknown: "st-unk"};
const statusMark = s => `<span class="st ${STATUS_CLASS[s] || "st-unk"}" aria-hidden="true"></span>`;
const STATUS_WHY = {
  Past: "Past: its sprint has ended. This does not mean the work was done.",
  Current: "Current: its sprint includes the snapshot's as-of date.",
  Planned: "Planned: a future sprint, for a build that is Planned or In progress.",
  Proposed: "Proposed: a future sprint for a Proposed build, or no sprint yet.",
  Unknown: "Unknown: the build document gives no status for its build, so Planned or Proposed can't be told.",
};

// ---- Loading and routing -------------------------------------------------
async function load(snapshotId, compareId) {
  const params = new URLSearchParams();
  if (snapshotId) params.set("snapshot", snapshotId);
  if (compareId != null) params.set("compare", compareId);
  S.compare = compareId == null ? null : compareId; S.unpaired = new Set();
  const q = params.toString() ? "?" + params : "";
  const [data, snaps] = STATIC ? [STATIC.data, STATIC.snapshots] : await Promise.all([fetch("/api/data" + q).then(r => r.json()), fetch("/api/snapshots").then(r => r.json())]);
  if (data.error) throw new Error(data.error);
  data.import_problems = data.import_problems || [];
  S.data = data; S.snapshots = snaps; index(data);
  render();
}

function route() {
  const parts = location.hash.replace(/^#/, "").split("/").map(decodeURIComponent);
  const view = ["build", "feature", "changes", "validation"].includes(parts[0]) ? parts[0] : "build";
  let id = parts[1];
  if (view === "build" && !IDX.build[id]) id = defaultBuild();
  if (view === "feature" && !IDX.feature[id]) id = S.data.features[0] && S.data.features[0].id;
  return {view, id, list: parts[2] === "list"};
}
function defaultBuild() {
  const asOf = S.data.today.date;
  const next = S.data.builds.find(b => b.status !== "Released" && b.target_date && b.target_date >= asOf);
  return (next || S.data.builds[0] || {}).id;
}

function render() {
  const r = route(), d = S.data;
  S.route = r;
  renderTop(r);
  const root = $("#root");
  if (r.view === "validation") { root.innerHTML = validationView(); return; }
  if (r.view === "changes") { root.innerHTML = changesView(r); wireChanges(); return; }
  const side = r.view === "build" ? buildPicker(r.id) : featurePicker(r.id);
  const main = r.view === "build" ? buildView(IDX.build[r.id], r.list) : featureView(IDX.feature[r.id], r.list);
  root.innerHTML = `<div class="layout"><aside class="side">${side}</aside><main class="view">${main}</main></div>`;
  wire(r);
  document.title = `${r.view === "build" ? r.id : r.id + " " + featureName(r.id)} · Roadmap Explorer`;
}

function renderTop(r) {
  const d = S.data, snap = d.snapshot;
  const opts = S.snapshots.map(s => `<option value="${esc(s.id)}"${s.id === snap.id ? " selected" : ""}>${esc(s.imported_at)}</option>`).join("");
  $("#snap").innerHTML = `Snapshot: <b style="color:#1A1D23">${esc(snap.source_file)}</b> · statuses as of ${esc(fmtDate(snap.as_of))} · read-only
    ${STATIC ? `· imported ${esc(snap.imported_at)} · <b style="color:#1A1D23">static export of ${esc(STATIC.exported_at)}</b>` : `<label>· imported <select id="snapsel" aria-label="Snapshot">${opts}</select></label>`}`;
  const exp = $("#export");
  if (exp) {
    const q = new URLSearchParams({snapshot: snap.id, compare: d.compared ? d.compared.id : ""});
    exp.href = "/api/export?" + q;
    exp.setAttribute("download", `roadmap-${snap.id}.html`);
  }
  const problems = d.excluded.length + d.import_problems.filter(i => i.level === "error").length + d.issues.filter(i => i.level === "error").length;
  const tab = (v, label, href) => `<a class="tab" href="${href}"${r.view === v ? ' aria-current="page"' : ""}>${label}</a>`;
  $("#tabs").innerHTML = tab("build", "Build", hash("build", r.view === "build" ? r.id : defaultBuild()))
    + tab("feature", "Feature", r.view === "feature" ? hash("feature", r.id) : "#feature")
    + tab("changes", `Changes${d.compared && d.compared.changes.length ? ` <span class="badge badge-n">${d.compared.changes.length + S.unpaired.size}</span>` : ""}`, "#changes")
    + tab("validation", `Validation${problems ? ` <span class="badge">${problems}</span>` : ""}`, "#validation");
}

// ---- Pickers -------------------------------------------------------------
function buildPicker(current) {
  return `<label>Find a build<input type="search" placeholder="Version or name…" data-filter></label>` +
    S.data.builds.map(b => {
      const marks = [b.marks.possible_excluded ? `<span class="flag">⚠ ${plural(b.marks.possible_excluded, "possible excluded cell")}</span>` : "",
                     b.marks.named_excluded ? `<span class="flag">⚠ ${plural(b.marks.named_excluded, "excluded cell")}</span>` : "",
                     b.marks.to_review ? `<span class="review">◇ ${b.marks.to_review} to review</span>` : ""].filter(Boolean);
      return `<a class="pick" href="${hash("build", b.id)}"${b.id === current ? ' aria-current="page"' : ""} data-name="${esc(b.id + " " + b.name)}">
        <span><b>${esc(b.id)}</b> ${esc(b.name)}</span>
        <span class="sub">Target ${b.target_date ? esc(fmtDate(b.target_date)) : "unknown"} · ${esc(b.status || "status unknown")}${marks.length ? " · " + marks.join(" · ") : ""}</span></a>`;
    }).join("");
}
function featurePicker(current) {
  const byProject = {};
  S.data.features.forEach(f => { (byProject[f.project] = byProject[f.project] || []).push(f); });
  return `<label>Find a feature<input type="search" placeholder="Name, ID, team…" data-filter></label>` +
    Object.keys(byProject).sort().map(p => `<div class="grp">${esc(p)}</div>` + byProject[p].map(f => {
      const marks = [f.marks.excluded ? `<span class="flag">⚠ ${plural(f.marks.excluded, "cell")} excluded</span>` : "",
                     f.marks.to_review ? `<span class="review">◇ ${f.marks.to_review} to review</span>` : ""].filter(Boolean);
      return `<a class="pick" href="${hash("feature", f.id)}"${f.id === current ? ' aria-current="page"' : ""} data-name="${esc(f.id + " " + f.name + " " + f.team)}">
        <span><span class="id">${esc(f.id)}</span> ${esc(f.name)}</span>
        <span class="sub">${esc(f.team)} · ${f.builds.map(b => esc(b.build.replace("Build ", ""))).join(", ") ? "Builds " + f.builds.map(b => esc(b.build.replace("Build ", ""))).join(", ") : "no builds"}${marks.length ? " · " + marks.join(" · ") : ""}</span></a>`;
    }).join("")).join("");
}

// ---- Shared pieces -------------------------------------------------------
function factsSource() {
  return `<div class="source">Schedule facts from the imported spreadsheet and the build document. Neither records progress, so the <b style="color:#1A1D23">delivery outlook is unknown</b> here.</div>`;
}
const CHECK_OK = {
  "excluded": "No cells were excluded from this import for it.",
  "missing-data": "The target date, target sprint and status are known.",
  "after-target": "No work scheduled after the target.",
  "scoped-no-work": "Every scoped slice has scheduled work.",
  "unscheduled": "No unscheduled work.",
  "long-gap": "No long gaps between its items.",
  "moved-into-target": "No item moved into or past its target sprint since the compared import.",
  "other-changes": "No other changes since the compared import.",
};
const CHECK_NOT = {
  "after-target": "Work scheduled after the target",
  "moved-into-target": "Moves into the target sprint since the last import",
};
const RULE = {
  "excluded": "cells in this import that couldn't be read are missing from the view until fixed.",
  "missing-data": "a target date, build status or sprint dates are unknown, so checks that need them can't run. Data completeness, not a forecast.",
  "after-target": "scheduled work ends after its build's target date.",
  "scoped-no-work": "a scoped slice has no scheduled work. Marked “to review”, not as a problem.",
  "unscheduled": "work with no sprint yet.",
  "moved-into-target": "since the compared import, an item moved into its build's target sprint or later.",
  "other-changes": "items moved, edited, added, or removed since the compared import that don't meet the rules above.",
  "long-gap": "6 or more sprints in a row with no work for a feature, between two of its scheduled items. Sprints after its last item aren't counted.",
};
const KIND = {"excluded": "Excluded cells", "missing-data": "Missing data", "after-target": "Work after target",
  "scoped-no-work": "Scoped, no work", "unscheduled": "Unscheduled", "long-gap": "Long gap",
  "moved-into-target": "Moved into target", "other-changes": "Other changes"};
const itemRef = id => { const i = IDX.item[id]; return `<button type="button" class="linkbtn id" data-item="${esc(id)}">${esc(id)}</button> (${esc(i.feature)}): ${esc(i.description)}`; };

function signalBody(s, owner) {
  switch (s.kind) {
    case "excluded": return [s.cells.length ? `${plural(s.cells.length, "cell")} (${s.cells.map(c => `row ${c.row}, ${esc(c.column)}`).join("; ")})${owner === "build" ? ", a possible match" : ""}` : "",
                             (s.named || []).length ? `${plural(s.named.length, "cell")} naming ${esc(S.route.id)} (${s.named.map(c => `row ${c.row}, ${esc(c.column)}`).join("; ")})` : ""].filter(Boolean).join("; ") + "; see the notice above.";
    case "missing-data": if (s.builds) return s.builds.map(m => `<a href="${hash("build", m.build)}">${esc(m.build)}</a>: no ${esc(orList(m.missing))} in the build document, so checks that need ${m.missing.length === 1 ? "it" : "them"} couldn't run for it.`).join("<br>") + " Add them and re-import.";
      return `No ${esc(orList(s.missing))} in the build document, so checks that need ${s.missing.length === 1 ? "it" : "them"} couldn't run. Add ${s.missing.length === 1 ? "it" : "them"} and re-import.`;
    case "after-target": return s.items.map(itemRef).join("<br>");
    case "scoped-no-work": return owner === "build" ? s.features.map(f => `<a href="${hash("feature", f)}">${esc(f)}</a> ${esc(featureName(f))}`).join(", ") + "; see the notice above."
                                                    : s.builds.map(b => `<a href="${hash("build", b)}">${esc(b)}</a>`).join(", ") + ": scoped, with no scheduled work.";
    case "unscheduled": return s.items.map(itemRef).join("<br>") + " No sprint yet.";
    case "moved-into-target": return s.changes.map(c => `${c.id ? itemRef(c.id) : esc(c.description)}<br><b>${esc(consequence(c))}</b>`).join("<br>") + ` <a href="${hash("changes")}">See Changes</a>`;
    case "other-changes": return `${plural(s.count, "change")} since the ${esc(comparedLabel())} import: ${Object.entries(s.by_kind).filter(([, n]) => n).map(([k, n]) => `${n} ${k}`).join(", ")}. <a href="${hash("changes", S.route.id)}">See them in Changes</a>`;
    case "long-gap": return s.gaps.map(g => `${g.feature ? esc(g.feature) + ": " : ""}<b>${plural(g.length, "sprint")}</b> with no ${esc(g.feature || "")} work, ${esc(g.from)} to ${esc(g.to)}${g.after_builds && g.after_builds.join() !== g.before_builds.join() ? `, between ${esc(g.after_builds.join(", "))} and ${esc(g.before_builds.join(", "))} work` : ""}.`).join("<br>");
  }
  return "";
}

function signalsPanel(entity, owner) {
  const sigs = entity.signals;
  const not = entity.checks.filter(c => c.state === "not-checked");
  const ok = entity.checks.filter(c => c.state === "ok");
  return `<section aria-labelledby="sig-title" class="panel">
    <div class="sig-hd"><h2 id="sig-title">Plan signals · ${sigs.length}</h2><span class="rule">Worth a look, most important first, each with the rule that raised it. Not risks by themselves.</span></div>
    ${sigs.map(s => `<div class="sig"><span class="sig-k">${KIND[s.kind]}</span><span>${signalBody(s, owner)}<br><span class="rule">Rule: ${RULE[s.kind]}</span></span></div>`).join("")}
    ${not.length ? `<div class="checks open"><b>${plural(not.length, "check")} not checked</b><ul>${not.map(c => `<li>${CHECK_NOT[c.check] || c.check}: not checked (needs ${esc(c.needs)}).</li>`).join("")}</ul></div>` : ""}
    ${ok.length ? `<details class="checks"><summary>${plural(ok.length, "check")}: no findings</summary><ul>${ok.map(c => `<li>${CHECK_OK[c.check]}</li>`).join("")}</ul></details>` : ""}
  </section>`;
}

function switchNav(kind, id, list, label) {
  return `<nav class="switch" aria-label="Show ${esc(label)}'s work as"><a href="${hash(kind, id)}"${list ? "" : ' aria-current="page"'}>Timeline</a><a href="${hash(kind, id, "list")}"${list ? ' aria-current="page"' : ""}>List</a></nav>`;
}
function legend() {
  return ["Past", "Current", "Planned", "Proposed"].map(s => `<span>${statusMark(s)}${s === "Current" ? "Current sprint" : s}</span>`).join("")
    + `<span><span style="display:inline-block;height:12px;border-left:3px dashed #1A1D23;vertical-align:-2px;margin-right:5px"></span>Target (end of sprint)</span><span>Status is from the schedule, not progress.</span>`;
}

function card(i) {
  const sel = S.selected === i.id;
  const after = afterTarget(i);
  return `<button class="card" type="button" data-item="${esc(i.id)}" aria-pressed="${sel}" aria-label="${esc(`${i.id}, ${i.feature}, ${i.build}, ${i.sprint || "unscheduled"}, ${i.status}${after ? ", after target" : ""}: ${i.description}`)}">
    <span class="id">${statusMark(i.status)}${esc(i.id)} · ${esc(i.status)}</span><span class="blabel">${esc(i.build)}</span>${esc(i.description)}${after ? `<span class="flag" style="font-size:12px">⚠ Scheduled after target</span>` : ""}</button>`;
}
function itemSteps(i) {
  const t = (IDX.build[i.build] || {}).target_sprint;
  return t && i.sprint ? IDX.rank[t] - IDX.rank[i.sprint] : null;
}
const afterTarget = i => { const n = itemSteps(i); return n != null && n < 0; };

function detailPanel() {
  const i = IDX.item[S.selected];
  if (!i) return `<section class="panel detail" aria-label="Selected work item"><span class="rule">Select an item to see its sprint, build, status and the spreadsheet cell it came from.</span></section>`;
  const s = IDX.sprint[i.sprint], b = IDX.build[i.build] || {};
  return `<section class="panel detail" aria-label="Selected work item">
    <div class="id">${statusMark(i.status)}${esc(i.id)} · ${esc(i.status)}</div>
    <h2 style="margin:4px 0 10px;font-size:17px">${esc(i.description)}</h2>
    <dl>
      <dt>Sprint</dt><dd>${s ? `${esc(s.id)} · ${esc(fmtDate(s.start))} – ${esc(fmtDate(s.end))}${s.goal ? `<br><span class="rule">Goal: ${esc(s.goal)}</span>` : ""}` : "Unscheduled"}</dd>
      <dt>Feature</dt><dd><a href="${hash("feature", i.feature)}">${esc(i.feature)}</a> ${esc(featureName(i.feature))}</dd>
      <dt>Build</dt><dd><a href="${hash("build", i.build)}">${esc(i.build)}</a> ${esc(b.name || "")} · target ${b.target_date ? esc(fmtDate(b.target_date)) : "unknown"}${b.target_sprint ? ` (end of ${esc(b.target_sprint)})` : ""}${i.sprint ? ` · ${stepsText(itemSteps(i))}` : ""}</dd>
      <dt>Status</dt><dd>${esc(STATUS_WHY[i.status] || i.status)} From the schedule, not from progress.</dd>
      <dt>Source</dt><dd>Spreadsheet <b>row ${esc(i.row)}</b> (${esc(i.feature)}), column <b>${esc(i.column)}</b><br><span class="id">"${esc(i.cell)}"</span></dd>
    </dl></section>`;
}

// ---- Excluded cells on the schedule -------------------------------------
// An excluded cell's row and sprint are certain; its build may not be. It keeps a
// dashed placeholder where it would have been, never counted as an item.
function exclAssoc(e) {
  return e.possible_build ? `possibly ${e.possible_build}` : e.named_build ? `names ${e.named_build}` : "no build matched";
}
const exclReason = e => e.problem.replace(/; cell excluded.*$/, "").replace(/ \((possibly [^)]*|no close match)\)/, "");
function placeholder(e) {
  return `<a class="ph" href="#validation" aria-label="${esc(`Excluded cell, not counted: row ${e.row}, ${e.column}, ${exclAssoc(e)}: ${e.cell}. Opens Validation.`)}">
    <span class="flag">⚠ Excluded cell · not counted</span><span class="id">“${esc(e.cell)}”</span><span class="rule">${esc(exclAssoc(e))} · ${esc(exclReason(e))}</span></a>`;
}
function exclRow(e, cols) {
  // A list row for an excluded cell: the same columns as an item row.
  return `<td class="it">${placeholder(e)}</td>${cols.feature ? `<td>${e.feature ? `<a href="${hash("feature", e.feature)}">${esc(e.feature)}</a>` : "—"}</td>` : ""}<td>—</td><td>—</td>
    <td><span class="flag">Excluded, not counted</span> · <a href="#validation">Validation</a></td>`;
}
const changeOf = id => S.data.compared ? S.data.compared.changes.find(c => c.id === id && c.kind !== "removed") : null;
function rowSignals(i) {
  const out = [];
  if (afterTarget(i)) out.push('<span class="flag">Scheduled after target</span>');
  const c = changeOf(i.id);
  if (c) out.push(c.affects_target ? `<span class="flag">⚠ Moved into target sprint</span> (from ${esc(c.from_sprint || "Unscheduled")})`
    : c.kind === "moved" ? `Moved from ${esc(c.from_sprint || "Unscheduled")}` : c.kind === "edited" ? "Edited since the last import" : "Added since the last import");
  return out.join("<br>") || "—";
}

// ---- Timeline columns ----------------------------------------------------
// Columns run from today (or the first item) to one sprint past the last item
// or target. Runs of 2+ sprints with no work for the selection collapse.
function columns(items, targets, key) {
  const rank = IDX.rank, ranks = items.filter(i => i.sprint in rank).map(i => rank[i.sprint]);
  const tRanks = targets.filter(t => t in rank).map(t => rank[t]);
  const today = S.data.today.sprint in rank ? rank[S.data.today.sprint] : null;
  const all = ranks.concat(tRanks);
  if (!all.length) return [];
  let lo = Math.min(...all, today == null ? Infinity : today), hi = Math.min(Math.max(...all) + 1, S.data.sprints.length - 1);
  const busy = new Set(ranks), cols = [];
  let run = [];
  const flush = () => {
    if (run.length >= 2 && !S.expanded.has(`${key}:${run[0]}`)) cols.push({gap: true, from: run[0], to: run[run.length - 1], n: run.length});
    else run.forEach(r => cols.push({r}));
    run = [];
  };
  for (let r = lo; r <= hi; r++) {
    const keep = busy.has(r) || r === today || tRanks.includes(r) || r === hi;
    if (keep) { flush(); cols.push({r}); } else run.push(r);
  }
  flush();
  return cols;
}
const colRanks = c => c.gap ? Array.from({length: c.n}, (_, k) => c.from + k) : [c.r];

function header(c, label, targetOf, afterRank) {
  const sp = S.data.sprints;
  if (c.gap) return `<div class="hd gap" role="columnheader"><b>No ${esc(label)} work</b><br>${plural(c.n, "sprint")}<br>${esc(sp[c.from].label)}–${esc(sp[c.to].label)}
    <button type="button" class="linkbtn" data-expand="${c.from}" aria-label="Expand sprints ${esc(sp[c.from].id)} to ${esc(sp[c.to].id)}">Expand</button></div>`;
  const s = sp[c.r], isToday = s.id === S.data.today.sprint, tgt = targetOf(s.id);
  const cls = ["hd", isToday ? "today" : "", tgt.length ? "fin" : "", afterRank != null && c.r > afterRank ? "after" : ""].filter(Boolean).join(" ");
  return `<div class="${cls}" role="columnheader">${isToday ? `<b style="color:#1F4FBF">Today · ${esc(fmtShort(S.data.today.date))}</b><br>` : ""}<b>${esc(s.id)}</b>${tgt.length ? ` · ${esc(tgt.join(", "))} target` : ""}${afterRank != null && c.r > afterRank ? " · after target" : ""}<br>${esc(fmtShort(s.start))} – ${esc(fmtShort(s.end))}</div>`;
}
function cellClass(c, extra) {
  if (c.gap) return ["c gap", (extra || "").replace(/\b(fin|after)\b/g, "").trim()].filter(Boolean).join(" ");
  const s = S.data.sprints[c.r];
  return ["c", s.id === S.data.today.sprint ? "today" : "", extra || ""].filter(Boolean).join(" ");
}
function gridStyle(cols) {
  return `grid-template-columns:var(--lane,200px) ${cols.map(c => c.gap ? "104px" : "minmax(140px,1fr)").join(" ")}`;
}
function timeline(label, cols, lanes, extraRows, targetOf, afterRank) {
  return `<div><div class="scroll panel" role="region" tabindex="0" aria-label="Sprint timeline for ${esc(label)}. Scroll sideways for later sprints.">
    <div class="tl" role="table" aria-label="${esc(label)} work by sprint" style="${gridStyle(cols)}">
      <div class="r" role="row"><div class="hd lane" role="columnheader"><b>${lanes.title}</b></div>${cols.map(c => header(c, label, targetOf, afterRank)).join("")}</div>
      ${lanes.rows.join("")}${extraRows || ""}
    </div></div>
    <div class="edge"><span>Scroll sideways (Shift + mouse wheel, or focus the timeline and use the arrow keys).</span></div></div>`;
}

// ---- Build view ----------------------------------------------------------
function buildView(b, list) {
  if (!b) return `<p class="msg">No builds in this snapshot.</p>`;
  const f = b.facts, items = S.data.items.filter(i => i.build === b.id);
  const possible = S.data.excluded.filter(e => e.possible_build === b.id);
  const named = S.data.excluded.filter(e => e.named_build === b.id);
  const phs = possible.concat(named).filter(e => e.sprint);
  const noWork = (b.signals.find(s => s.kind === "scoped-no-work") || {}).features || [];
  const sched = f.scheduled_by_target == null ? `<div class="v">Unknown</div>${f.items - f.unscheduled} items scheduled; no target to compare`
    : `<div class="v">${f.scheduled_by_target} of ${plural(f.items, "item")}</div>${plural(f.features, "feature")} · ${f.unscheduled} unscheduled${possible.length ? `<br><span class="flag">+ ${plural(possible.length, "excluded cell")}, possibly for ${esc(b.id)}, not counted</span>` : ""}${named.length ? `<br><span class="flag">+ ${plural(named.length, "excluded cell")} naming ${esc(b.id)}, not counted</span>` : ""}`;
  let out = `<div><div class="id" style="font-size:13px">${esc(b.id)} · ${esc(b.status || "status unknown")} · target sprint ${esc(b.target_sprint || "unknown")}</div>
    <h1 style="font-size:26px;margin-top:2px">${esc(b.id)} · ${esc(b.name)}</h1>${b.goal ? `<p style="margin:4px 0 0;font-size:14px;color:#3F4652">${esc(b.goal)}</p>` : ""}</div>
    <section class="panel" aria-label="${esc(b.id)} at a glance"><div class="facts">
      <div class="fact"><div class="k">Target</div><div class="v">${b.target_date ? esc(fmtDate(b.target_date)) : "Unknown"}</div>${b.target_sprint ? `End of ${esc(b.target_sprint)} · ${weeksText(f.weeks_away)}` : "Not in the build document"}</div>
      <div class="fact"><div class="k">Scheduled by target</div>${sched}</div>
      <div class="fact"><div class="k">Last scheduled work</div><div class="v">${esc(f.last_sprint || "None")}</div>${f.last_sprint ? stepsText(f.last_steps).replace(/^./, c => c.toUpperCase()) : "No scheduled work"}</div>
      <div class="fact"><div class="k">Changes since the compared import</div>${changesFact(f.changes, b.id)}</div>
    </div>
    ${possible.length ? `<div class="notice notice-x"><span class="ic flag" aria-hidden="true">⚠</span><span><b>${plural(possible.length, "cell")} excluded from this import may belong to ${esc(b.id)}.</b> ${possible.map(e => `Row ${e.row}${e.feature ? ` (${esc(e.feature)})` : ""}, column ${esc(e.column)}: <span class="id">“${esc(e.cell)}”</span>`).join("; ")}. The build name isn't recognised; it is shown here because it closely matches ${esc(b.id)}: a possible match, not an assignment. Not counted in the facts above or in the checks. Fix the cell in the spreadsheet and re-import. <a href="#validation">See it in Validation</a></span></div>` : ""}
    ${named.length ? `<div class="notice notice-x"><span class="ic flag" aria-hidden="true">⚠</span><span><b>${plural(named.length, "cell")} excluded from this import ${named.length === 1 ? "names" : "name"} ${esc(b.id)}.</b> ${named.map(e => `Row ${e.row}${e.feature ? ` (${esc(e.feature)})` : ""}, column ${esc(e.column)}: ${esc(exclReason(e))}`).join("; ")}. The build name is readable, but ${named.length === 1 ? "the cell was" : "the cells were"} left out for the reason given${named.some(e => !e.feature) ? "; cells in a row with no Feature ID aren't assigned to any feature" : ""}. Not counted in the facts above or in the checks. Fix the spreadsheet and re-import. <a href="#validation">See ${named.length === 1 ? "it" : "them"} in Validation</a></span></div>` : ""}
    ${noWork.length ? `<div class="notice notice-r"><span class="ic" aria-hidden="true">◇</span><span><b>${noWork.length} to review: ${noWork.map(x => `${esc(x)} ${esc(featureName(x))}`).join(", ")} ${noWork.length === 1 ? "is" : "are"} scoped in ${esc(b.id)}, but this import has no scheduled work for ${noWork.length === 1 ? "it" : "them"}.</b> Review the scope or the schedule: add the work, or confirm the slice is meant to stay empty for now. ${possible.length || named.length ? `Some cells for ${esc(b.id)} were excluded (see above), so the spreadsheet may hold this work where it couldn't be read.` : "Not an exclusion: no cell for this build was skipped."}</span></div>` : ""}
    ${factsSource()}</section>
    ${signalsPanel(b, "build")}
    ${overview(b.id)}
    <div class="bar-row">${switchNav("build", b.id, list, b.id)}${list ? "<span>Status is from the schedule, not progress. Other builds' work is context only, not a capacity measure.</span>" : legend()}</div>`;
  const lanesFeat = [...new Set(items.map(i => i.feature).concat(b.scoped, phs.filter(e => e.feature).map(e => e.feature)))].sort();
  const cols = columns(items.concat(phs), [b.target_sprint].filter(Boolean), "b:" + b.id);
  const tRank = b.target_sprint in IDX.rank ? IDX.rank[b.target_sprint] : null;
  const targetOf = sid => sid === b.target_sprint ? [b.id] : [];
  if (!cols.length) out += `<p class="unsched">No scheduled work for ${esc(b.id)} in this snapshot.</p>`;
  else if (list) out += buildList(b, items, cols, tRank, phs);
  else {
    const rows = lanesFeat.map(fid => `<div class="r" role="row"><div class="lane" role="rowheader"><a href="${hash("feature", fid)}" style="font-weight:700;font-size:13px">${esc(fid)}</a> ${esc(featureName(fid))}<br>${esc((IDX.feature[fid] || {}).team || "")} team${noWork.includes(fid) ? `<br><span class="review">◇ Scoped, no scheduled work</span>` : ""}</div>
      ${cols.map(c => `<div class="${cellClass(c, !c.gap && c.r === tRank ? "fin" : (tRank != null && !c.gap && c.r > tRank ? "after" : ""))}" role="cell">${c.gap ? "" : items.filter(i => i.feature === fid && IDX.rank[i.sprint] === c.r).map(card).join("") + phs.filter(e => e.feature === fid && IDX.rank[e.sprint] === c.r).map(placeholder).join("")}</div>`).join("")}</div>`);
    const orphans = phs.filter(e => !e.feature);
    if (orphans.length) rows.push(`<div class="r" role="row"><div class="lane" role="rowheader"><b class="flag">Excluded cells</b><br>Row has no Feature ID; not assigned to a feature</div>
      ${cols.map(c => `<div class="${cellClass(c, !c.gap && c.r === tRank ? "fin" : "")}" role="cell">${c.gap ? "" : orphans.filter(e => IDX.rank[e.sprint] === c.r).map(placeholder).join("")}</div>`).join("")}</div>`);
    const ctx = `<div class="r" role="row"><div class="lane lane-ctx" role="rowheader">Other builds' work in these sprints<br><span style="font-size:12px">Context only, not a capacity measure</span></div>
      ${cols.map(c => `<div class="${cellClass(c, (!c.gap && c.r === tRank ? "fin " : "") + "ctx-cell")}" role="cell">${otherBuilds(b.id, colRanks(c))}</div>`).join("")}</div>`;
    out += timeline(b.id, cols, {title: "Feature lane", rows}, ctx, targetOf, tRank);
  }
  out += detailPanel() + unscheduledArea(items.filter(i => !i.sprint), b.id) + scopeTable(b);
  return out;
}

function otherBuilds(bid, ranks, plain) {
  const by = {};
  S.data.items.filter(i => i.build !== bid && ranks.includes(IDX.rank[i.sprint])).forEach(i => {
    (by[i.build] = by[i.build] || new Set()).add(i.feature); by[i.build].n = (by[i.build].n || 0) + 1;
  });
  const keys = Object.keys(by).sort();
  if (!keys.length) return plain ? "None" : "";
  return keys.map(k => plain ? `${esc(k)} · ${plural(by[k].n, "item")} (${[...by[k]].sort().join(", ")})`
    : `<a href="${hash("build", k)}">${esc(k)} · ${plural(by[k].n, "item")}</a><br>${[...by[k]].sort().join(", ")}`).join(plain ? "; " : "<br>");
}

function buildList(b, items, cols, tRank, phs) {
  const sp = S.data.sprints;
  const rows = cols.map(c => {
    if (c.gap) return `<tr class="quiet"><th scope="row">${esc(sp[c.from].id)} to ${esc(sp[c.to].id)}<span class="sub">${esc(fmtShort(sp[c.from].start))} – ${esc(fmtShort(sp[c.to].end))}<br>${plural(c.n, "sprint")}</span></th><td colspan="5">No ${esc(b.id)} work. <button type="button" class="linkbtn" data-expand="${c.from}">Expand</button></td><td>${otherBuilds(b.id, colRanks(c), true)}</td><td class="src">—</td></tr>`;
    const s = sp[c.r], here = items.filter(i => IDX.rank[i.sprint] === c.r).sort((x, y) => x.feature.localeCompare(y.feature))
      .concat(phs.filter(e => IDX.rank[e.sprint] === c.r).map(e => ({excl: e})));
    const sub = `${esc(fmtShort(s.start))} – ${esc(fmtShort(s.end))}${s.id === S.data.today.sprint ? "<br>today" : ""}${c.r === tRank ? "<br><b>target sprint</b>" : ""}${tRank != null && c.r > tRank ? "<br>after target" : ""}`;

    if (!here.length) return `<tr class="quiet${c.r === tRank ? " tgt" : ""}"><th scope="row">${esc(s.id)}<span class="sub">${sub}</span></th><td colspan="5">No ${esc(b.id)} work.</td><td>${otherBuilds(b.id, [c.r], true)}</td><td class="src">—</td></tr>`;
    return here.map((i, k) => `<tr class="${[c.r === tRank && k === here.length - 1 ? "tgt" : "", S.selected === i.id ? "on" : ""].join(" ").trim()}">${k === 0 ? `<th scope="row" rowspan="${here.length}"${c.r === tRank ? ' class="tgt-span"' : ""}>${esc(s.id)}<span class="sub">${sub}</span></th>` : ""}
      ${i.excl ? exclRow(i.excl, {feature: true}) : `<td class="it">${itemButton(i)}</td><td><a href="${hash("feature", i.feature)}">${esc(i.feature)}</a></td><td>${statusMark(i.status)}${esc(i.status)}</td>
      <td>${esc(stepsText(itemSteps(i)).replace(" · 0 sprints before target", "").replace("in the target sprint", "0, in the target sprint"))}</td><td>${rowSignals(i)}</td>`}
      ${k === 0 ? `<td rowspan="${here.length}"${c.r === tRank ? ' class="tgt-span"' : ""}>${otherBuilds(b.id, [c.r], true)}</td>` : ""}<td class="src">Row ${esc(i.excl ? i.excl.row : i.row)} · ${esc(i.excl ? i.excl.column : i.column)}</td></tr>`).join("");
  }).join("");
  return `<div class="scroll panel" role="region" tabindex="0" aria-label="${esc(b.id)} work as a list. Scroll sideways for more columns." style="scroll-padding:0 16px">
    <table class="lt"><caption class="sr">${esc(b.id)} work by sprint, in time order, with other builds' work in each sprint as context</caption>
    <thead><tr><th scope="col">Sprint</th><th scope="col">Item</th><th scope="col">Feature</th><th scope="col">Status</th><th scope="col">Sprints before target</th><th scope="col">Signals and changes</th><th scope="col">Other builds' work</th><th scope="col">Source cell</th></tr></thead>
    <tbody>${rows}</tbody></table></div>
    <p class="rule" style="margin:-8px 0 0">“Sprints before target” counts sprint steps from an item's sprint to its build's target sprint: a schedule position, not an estimate of spare time. “Source cell” is the spreadsheet row and sprint column the item was read from. Select an item to see its details.</p>`;
}
function itemButton(i) {
  return `<button class="itm" type="button" data-item="${esc(i.id)}" aria-pressed="${S.selected === i.id}" aria-label="${esc(`${i.id}, ${i.feature}, ${i.build}, ${i.sprint || "unscheduled"}, ${i.status}: ${i.description} Opens its details.`)}"><span class="id">${esc(i.id)}</span> ${esc(i.description)}</button>`;
}

function unscheduledArea(items, owner) {
  return `<section class="unsched" aria-label="Unscheduled work"><b style="color:#1A1D23">Unscheduled</b> · ${items.length ? items.map(i => `${itemButton(i)} <span class="rule">(${esc(i.feature)}, ${esc(i.build)})</span>`).join("<br>") : `No unscheduled work for ${esc(owner)}.`}</section>`;
}

function scopeTable(b) {
  const rows = S.data.scope.filter(s => s.build === b.id).map(s => {
    const mine = S.data.items.filter(i => i.build === b.id && i.feature === s.feature && i.sprint);
    const last = mine.map(i => i.sprint).sort((x, y) => IDX.rank[x] - IDX.rank[y]).pop();
    const n = last && b.target_sprint ? IDX.rank[b.target_sprint] - IDX.rank[last] : null;
    return `<tr><td><span class="id">${esc(s.feature)}</span> ${esc(featureName(s.feature))}</td><td>${esc((IDX.feature[s.feature] || {}).team || "")}</td><td>${esc(s.scope)}</td><td>${mine.length}</td><td>${last ? `${esc(last)} · ${stepsText(n)}` : '<span class="review">◇ No scheduled work</span>'}</td></tr>`;
  }).join("");
  return `<section class="panel scroll" style="scroll-padding:0" aria-label="Scope in this build"><table class="lt"><caption style="text-align:left;padding:14px 12px 6px;font-weight:700;font-size:15px">Scope in ${esc(b.id)}</caption>
    <thead><tr><th scope="col">Feature</th><th scope="col">Team</th><th scope="col">Scope in this build</th><th scope="col">Items</th><th scope="col">Last scheduled work</th></tr></thead><tbody>${rows}</tbody></table></section>`;
}

// ---- All builds, to scale ------------------------------------------------
function overview(current) {
  const sp = S.data.sprints; if (!sp.length) return "";
  const t0 = Date.parse(sp[0].start), t1 = Date.parse(sp[sp.length - 1].end), pct = iso => ((Date.parse(iso) - t0) / (t1 - t0) * 100).toFixed(2) + "%";
  const now = pct(S.data.today.date);
  const years = []; for (let y = day(sp[0].start).y + 1; y <= day(sp[sp.length - 1].end).y; y++) years.push(y);
  const marked = S.data.builds.filter(b => b.marks.possible_excluded || b.marks.named_excluded || b.marks.to_review);
  const rows = S.data.builds.map(b => {
    const f = b.facts, first = IDX.sprint[f.first_sprint], last = IDX.sprint[f.last_sprint];
    const bar = first && last ? `<span class="bar${b.id === current ? " bar-sel" : b.status === "Proposed" ? " bar-prop" : ""}" style="left:${pct(first.start)};width:calc(${pct(last.end)} - ${pct(first.start)})"></span>` : "";
    const label = `${b.id}: ${first ? `work ${fmtShort(first.start)} ${day(first.start).y} to ${fmtShort(last.end)} ${day(last.end).y}` : "no scheduled work"}; target ${b.target_date ? fmtDate(b.target_date) : "unknown"}; ${b.status || "status unknown"}${b.marks.possible_excluded ? "; possibly " + plural(b.marks.possible_excluded, "excluded cell") : ""}${b.marks.named_excluded ? "; " + plural(b.marks.named_excluded, "excluded cell") : ""}${b.marks.to_review ? `; ${b.marks.to_review} to review` : ""}`;
    return `<a class="ov-name" href="${hash("build", b.id)}"${b.id === current ? ' aria-current="page"' : ""} aria-label="${esc(label)}">${esc(b.id)}${b.marks.possible_excluded || b.marks.named_excluded ? ' <span class="flag">⚠</span>' : ""}${b.marks.to_review ? " ◇" : ""}</a>
      <div class="ov-track" aria-hidden="true">${bar}${b.target_date ? `<span class="tick" style="left:${pct(b.target_date)}"></span>` : ""}<span class="now" style="left:${now}"></span></div>`;
  }).join("");
  return `<details class="panel" style="padding:10px 18px"><summary style="font-size:14px"><b>All builds, to scale</b> <span class="rule">· ${plural(S.data.builds.length, "build")}${marked.map(b => ` · ${b.marks.possible_excluded ? `<span class="flag">${esc(b.id)}: ${plural(b.marks.possible_excluded, "possible excluded cell")}</span>` : b.marks.named_excluded ? `<span class="flag">${esc(b.id)}: ${plural(b.marks.named_excluded, "excluded cell")}</span>` : `${esc(b.id)}: ${b.marks.to_review} to review`}`).join("")}</span></summary>
    <p class="rule" style="margin:8px 0 10px">Each bar runs from a build's first to its last scheduled work; there may be gaps inside it. The black tick is the target (always a sprint end); the blue line is today. Select a build name to open it.</p>
    <div class="ov"><span></span><div class="ov-track" style="height:18px;border-left:0;overflow:hidden" aria-hidden="true">${years.map((y, k) => `<span class="yr${k % 2 ? " yr-minor" : ""}" style="left:${pct(`${y}-01-01`)}">${y}</span>`).join("")}</div>${rows}</div></details>`;
}

// ---- Feature view --------------------------------------------------------
function featureView(f, list) {
  if (!f) return `<p class="msg">No features in this snapshot.</p>`;
  const items = S.data.items.filter(i => i.feature === f.id);
  const cells = S.data.excluded.filter(e => e.feature === f.id);
  const phs = cells.filter(e => e.sprint);
  const fBuilds = f.builds.map(p => p.build);
  const laneOf = e => [e.possible_build, e.named_build].find(x => x && fBuilds.includes(x)) || "";
  const noWork = f.builds.filter(p => p.items === p.unscheduled).map(p => p.build);
  let out = `<div><div class="id" style="font-size:13px">${esc(f.id)} · ${esc(f.project)} project · ${esc(f.team)} team</div>
    <h1 style="font-size:26px;margin-top:2px">${esc(f.name)}</h1>
    <p style="margin:4px 0 0;font-size:14px;color:#3F4652">${esc(f.summary)}<br>${plural(items.length, "work item")} across ${plural(f.builds.length, "build")} · ${items.filter(i => !i.sprint).length} unscheduled${f.first_sprint ? ` · ${esc(f.first_sprint)} to ${esc(f.last_sprint)}` : ""}<br>${f.changes == null ? "Changes: not compared (no earlier import)" : `<a href="${hash("changes", f.id)}">${plural(f.changes, "change")} to ${esc(f.id)}</a> since the ${esc(comparedLabel())} import · ${S.data.compared.changes.length} across all features`}</p></div>
    <section class="panel" aria-label="${esc(f.id)}'s builds" style="overflow:hidden"><div class="tiles" style="padding:12px">
    ${f.builds.map(p => { const b = IDX.build[p.build] || {}; const x = cells.filter(e => e.possible_build === p.build).length;
      return `<a class="panel tile" href="${hash("build", p.build)}"${x ? ' style="border-color:#8A3B08"' : ""}><div class="t">${esc(p.build)} <span style="font-weight:400;color:#3F4652">${esc(b.name || "")}</span></div>
        <div style="margin:2px 0 4px">${esc(p.scope)}</div>
        <div style="color:#3F4652">Target ${b.target_date ? esc(fmtDate(b.target_date)) : "unknown"} · ${esc(b.status || "status unknown")}<br>
        ${p.scheduled_by_target == null ? `${plural(p.items, "item")}; no target to compare` : `${plural(p.items, "item")}: ${p.scheduled_by_target} scheduled by target${p.unscheduled ? `, ${p.unscheduled} unscheduled` : ""}`}${x ? ` <span class="flag">+ ${plural(x, "excluded cell")}, possibly for this build</span>` : ""}<br>
        ${p.last_sprint ? `${esc(f.id)}'s last work here: ${esc(p.last_sprint)}, ${stepsText(p.last_steps)}` : '<span class="review">◇ No scheduled work here</span>'}</div></a>`; }).join("")}</div>
    ${cells.length ? `<div class="notice notice-x"><span class="ic flag" aria-hidden="true">⚠</span><span><b>${plural(cells.length, "cell")} for ${esc(f.id)} excluded from this import.</b> ${cells.map(e => `Row ${e.row}, column ${esc(e.column)}: <span class="id">“${esc(e.cell)}”</span>${e.possible_build ? ` (possibly ${esc(e.possible_build)})` : " (no build could be matched)"}`).join("; ")}. Not counted in the tiles above or in the checks until fixed. <a href="#validation">See it in Validation</a></span></div>` : ""}
    ${noWork.length ? `<div class="notice notice-r"><span class="ic" aria-hidden="true">◇</span><span><b>${noWork.length} to review: ${esc(f.id)} is scoped in ${esc(noWork.join(", "))}, with no scheduled work there.</b> Review the scope or the schedule. ${cells.length ? `Some ${esc(f.id)} cells were excluded (see above), so the spreadsheet may hold this work where it couldn't be read.` : "Not an exclusion: no cell for this feature was skipped."}</span></div>` : ""}
    ${factsSource()}</section>
    ${signalsPanel(f, "feature")}
    <div class="bar-row">${switchNav("feature", f.id, list, f.id)}${list ? "<span>Status is from the schedule, not progress.</span>" : legend()}</div>`;
  const targets = f.builds.map(p => (IDX.build[p.build] || {}).target_sprint).filter(Boolean);
  const cols = columns(items.concat(phs), targets, "f:" + f.id);
  const targetOf = sid => f.builds.map(p => p.build).filter(bid => (IDX.build[bid] || {}).target_sprint === sid);
  if (!cols.length) out += `<p class="unsched">No scheduled work for ${esc(f.id)} in this snapshot.</p>`;
  else if (list) out += featureList(f, items, phs, laneOf);
  else {
    const rows = f.builds.map(p => { const b = IDX.build[p.build] || {}, tr = b.target_sprint in IDX.rank ? IDX.rank[b.target_sprint] : null;
      return `<div class="r" role="row"><div class="lane" role="rowheader"><a href="${hash("build", p.build)}" style="font-weight:700;font-size:13px">${esc(p.build)}</a> ${esc(b.name || "")}<br>Target ${b.target_date ? esc(fmtDate(b.target_date)) : "unknown"}</div>
        ${cols.map(c => `<div class="${cellClass(c, !c.gap && c.r === tr ? "fin" : "")}" role="cell">${c.gap ? "" : items.filter(i => i.build === p.build && IDX.rank[i.sprint] === c.r).map(card).join("") + phs.filter(e => laneOf(e) === p.build && IDX.rank[e.sprint] === c.r).map(placeholder).join("")}</div>`).join("")}</div>`; });
    const orphans = phs.filter(e => !laneOf(e));
    if (orphans.length) rows.push(`<div class="r" role="row"><div class="lane" role="rowheader"><b class="flag">Excluded cells</b><br>Build not recognised</div>
      ${cols.map(c => `<div class="${cellClass(c)}" role="cell">${c.gap ? "" : orphans.filter(e => IDX.rank[e.sprint] === c.r).map(placeholder).join("")}</div>`).join("")}</div>`);
    out += timeline(f.id, cols, {title: "Build lane", rows}, "", targetOf, null);
  }
  return out + detailPanel() + unscheduledArea(items.filter(i => !i.sprint), f.id);
}

function featureList(f, items, phs, laneOf) {
  const gaps = (f.signals.find(s => s.kind === "long-gap") || {}).gaps || [];
  const body = f.builds.map(p => {
    const b = IDX.build[p.build] || {}, mine = items.filter(i => i.build === p.build)
      .concat(phs.filter(e => laneOf(e) === p.build).map(e => ({excl: e, sprint: e.sprint})))
      .sort((x, y) => (IDX.rank[x.sprint] ?? 1e9) - (IDX.rank[y.sprint] ?? 1e9));
    const gap = gaps.find(g => g.after_builds.includes(p.build));
    return `<tbody><tr class="grp"><th scope="rowgroup" colspan="6">${esc(p.build)} ${esc(b.name || "")}<span class="sub">${esc(b.status || "status unknown")} · target ${b.target_date ? esc(fmtDate(b.target_date)) : "unknown"}${b.target_sprint ? ` (end of ${esc(b.target_sprint)})` : ""} · ${plural(p.items, "item")}</span></th></tr>
      ${mine.map(i => `<tr${i.sprint === b.target_sprint ? ' class="tgt"' : ""}><th scope="row">${esc(i.sprint || "Unscheduled")}<span class="sub">${i.sprint ? esc(sprintDates(i.sprint)) : "no sprint yet"}</span></th>
        ${i.excl ? exclRow(i.excl, {}) : `<td class="it">${itemButton(i)}</td><td>${statusMark(i.status)}${esc(i.status)}</td><td>${i.sprint ? esc(stepsText(itemSteps(i)).replace(" · 0 sprints before target", "").replace("in the target sprint", "0, in the target sprint")) : "—"}</td>
        <td>${rowSignals(i)}</td>`}<td class="src">Row ${esc(i.excl ? i.excl.row : i.row)} · ${esc(i.excl ? i.excl.column : i.column)}</td></tr>`).join("")}</tbody>
      ${gap ? `<tbody><tr class="quiet"><th scope="row">${esc(gap.from)} to ${esc(gap.to)}<span class="sub">${plural(gap.length, "sprint")}</span></th><td colspan="5"><b class="flag">Long gap:</b> ${plural(gap.length, "sprint")} with no ${esc(f.id)} work, between ${esc(gap.after_builds.join(", "))} and ${esc(gap.before_builds.join(", "))} work.</td></tr></tbody>` : ""}`;
  }).join("") + (() => {
    const orphans = phs.filter(e => !laneOf(e));
    return orphans.length ? `<tbody><tr class="grp"><th scope="rowgroup" colspan="6">Excluded cells<span class="sub">Build not recognised · not counted</span></th></tr>
      ${orphans.map(e => `<tr><th scope="row">${esc(e.sprint)}<span class="sub">${esc(sprintDates(e.sprint))}</span></th>${exclRow(e, {})}<td class="src">Row ${esc(e.row)} · ${esc(e.column)}</td></tr>`).join("")}</tbody>` : "";
  })();
  return `<div class="scroll panel" role="region" tabindex="0" aria-label="${esc(f.id)} work as a list. Scroll sideways for more columns." style="scroll-padding:0 16px">
    <table class="lt"><caption class="sr">${esc(f.id)} work grouped by build, in time order</caption>
    <thead><tr><th scope="col">Sprint</th><th scope="col">Item</th><th scope="col">Status</th><th scope="col">Sprints before target</th><th scope="col">Signals and changes</th><th scope="col">Source cell</th></tr></thead>${body}</table></div>`;
}

// ---- Changes -------------------------------------------------------------
const comparedLabel = () => S.data.compared ? S.data.compared.imported_at : "";
function changesFact(n, owner) {
  if (n == null) return `<div class="v">Not compared</div>No earlier import to compare with`;
  return `<div class="v"><a href="${hash("changes", owner)}">${plural(n, "change")}</a></div>to ${esc(owner)} · ${S.data.compared.changes.length} across all builds<br>since the ${esc(comparedLabel())} import`;
}
const WORDS = ["", "One", "Two", "Three", "Four", "Five", "Six"];
const count = n => (WORDS[n] || String(n));
function targetText(c, n) {
  if (n == null) return "unknown";
  return n >= 0 ? String(n) : `${plural(-n, "sprint")} after target`;
}
// The planning consequence first, then the detail.
function consequence(c) {
  const b = c.build;
  if (c.kind === "moved") {
    let lead;
    if (!c.to_sprint) lead = `Now unscheduled (was in ${c.from_sprint})`;
    else if (!c.from_sprint) lead = `Now scheduled in ${c.to_sprint}`;
    else lead = `${count(Math.abs(c.delta))} ${Math.abs(c.delta) === 1 ? "sprint" : "sprints"} ${c.delta > 0 ? "later" : "earlier"}`;
    const a = c.steps_after, w = c.steps_before;
    if (a != null && a === 0 && c.affects_target) return `${lead}; now in ${b}'s target sprint (sprints before target: ${targetText(c, w)} → 0).`;
    if (a != null && a < 0) return `${lead}; now after ${b}'s target (sprints before target: ${targetText(c, w)} → ${targetText(c, a)}).`;
    if (a != null && w != null) return `${lead}; ${plural(a, "sprint")} before ${b}'s target (was ${w}).`;
    return lead + ".";
  }
  if (c.kind === "edited") return "Wording changed; same feature, build, and sprint.";
  if (c.kind === "added") return `New work for ${b}${c.to_sprint ? ` in ${c.to_sprint}` : ", unscheduled"}${c.steps_after != null && c.steps_after < 0 ? `, after ${b}'s target` : ""}.`;
  return `${b} has one less item for ${c.feature}.`;
}
function changesList(r) {
  const all = S.data.compared.changes;
  // An edited pair the reader says isn't the same item is shown as removed plus added.
  const shown = [];
  all.forEach((c, k) => {
    if (c.kind === "edited" && S.unpaired.has(k)) {
      shown.push({c: Object.assign({}, c, {kind: "removed", description: c.old_description, to_sprint: null}), k, split: true});
      shown.push({c: Object.assign({}, c, {kind: "added", from_sprint: null}), k, split: true});
    } else shown.push({c, k});
  });
  const scope = r.id && (IDX.build[r.id] || IDX.feature[r.id]) ? r.id : null;
  const target = r.list === true;
  const pick = shown.filter(({c}) => (!scope || c.build === scope || c.feature === scope) && (!target || c.affects_target));
  return {shown, pick, scope, target};
}
function changesView(r) {
  const d = S.data, snaps = S.snapshots, cur = d.snapshot.id;
  const imports = `<section class="panel detail" aria-labelledby="imp-h"><h2 id="imp-h" style="font-size:15px">Imports</h2>
    <p class="rule" style="margin:4px 0 8px">Each re-import of the spreadsheet is kept as a snapshot. Nothing is written back to the spreadsheet.</p>
    <ul style="margin:0;padding-left:18px;line-height:1.7">${snaps.map(s => `<li>${esc(s.imported_at)}${s.id === cur ? " · <b>shown</b>" : ""}${d.compared && s.id === d.compared.id ? (S.compare == null && !STATIC ? " · <b>compared with: the previous import (default)</b>" : " · <b>compared with</b>") : ""} · ${esc(s.source_file)}${s.items != null ? ` · ${plural(s.items, "item")} read · ${plural(s.excluded, "cell")} excluded` : ""}</li>`).join("")}</ul>
    ${STATIC ? `<p class="rule" style="margin:8px 0 0">A static export: the comparison was chosen when it was exported.</p>` : `<label style="display:inline-flex;gap:8px;align-items:center;margin-top:10px;font-weight:600">Compare with
      <select id="cmpsel" class="btn" style="min-height:36px;padding:4px 8px">${snaps.filter(s => s.id < cur).map(s => `<option value="${esc(s.id)}"${d.compared && s.id === d.compared.id ? " selected" : ""}>${esc(s.imported_at)} import</option>`).join("")}<option value=""${d.compared ? "" : " selected"}>Nothing (no comparison)</option></select></label>`}</section>`;
  if (!d.compared) return `<div class="layout"><main class="view"><h1 style="font-size:26px">Changes</h1>${imports}
    <p class="unsched">${snaps.length < 2 ? "There is only one import so far. Re-import the spreadsheet after it changes to see what moved, was edited, added, or removed." : "Choose an earlier import to compare with."}</p></main></div>`;
  const {shown, pick, scope, target} = changesList(r);
  const n = k => shown.filter(x => x.c.kind === k).length;
  const into = shown.filter(x => x.c.affects_target).length;
  const filt = (label, href, on) => `<a href="${href}"${on ? ' aria-current="page"' : ""}>${label}</a>`;
  const rows = pick.map(({c, k, split}) => `<article class="chg"><div class="chg-k ${c.affects_target ? "flag" : ""}">${c.affects_target ? "⚠ " : ""}${esc(c.kind[0].toUpperCase() + c.kind.slice(1))}</div><div>
      <b>${esc(consequence(c))}</b><br>
      ${c.id && c.kind !== "removed" ? `<span class="id">${esc(c.id)}</span> ` : ""}${esc(c.description)}<br>
      <span class="rule"><a href="${hash("feature", c.feature)}">${esc(c.feature)}</a> · <a href="${hash("build", c.build)}">${esc(c.build)}</a> · ${
        c.kind === "moved" ? `${esc(c.from_sprint || "Unscheduled")} → ${esc(c.to_sprint || "Unscheduled")}` : c.kind === "removed" ? `was in ${esc(c.from_sprint || "Unscheduled")} (${esc(c.from_source)})` : esc(c.to_sprint || "Unscheduled")}${c.to_source && c.kind !== "removed" ? ` · now ${esc(c.to_source)}` : ""}</span>
      ${c.kind === "edited" ? `<div class="was"><span class="rule">Was:</span> “${esc(c.old_description)}”<br><span class="rule">Now:</span> “${esc(c.description)}”<br><span class="rule">Paired by closest text.</span> <button type="button" class="linkbtn" data-unpair="${k}">Not the same item? Show as removed and added</button></div>` : ""}
      ${split && c.kind === "added" ? `<button type="button" class="linkbtn" data-repair="${k}">Pair them again as one edited item</button>` : ""}
    </div></article>`).join("");
  return `<div class="layout"><main class="view">
    <div><h1 style="font-size:26px">Changes</h1><p style="margin:4px 0 0;font-size:14px;color:#3F4652">What changed between the ${esc(d.compared.imported_at)} import and the ${esc(d.snapshot.imported_at)} import.</p></div>
    ${imports}
    <section class="panel" aria-labelledby="chg-h"><div class="sig-hd"><h2 id="chg-h">${shown.length ? `${n("moved")} moved · ${n("edited")} edited · ${n("added")} added · ${n("removed")} removed` : "No changes"}</h2>
      <span class="rule">Each change leads with what it means for the plan.</span></div>
      <p class="rule" style="margin:0 18px 10px">Items are matched by ID when the data has one (such as a Jira key). This spreadsheet has none, so they are matched by feature, build, and description. A changed description in the same sprint is paired by closest text and shown as Edited; check the pairing.</p>
      <div style="padding:0 18px 12px" class="bar-row"><nav class="switch" aria-label="Filter changes">${filt(`All · ${shown.length}`, hash("changes"), !scope && !target)}${filt(`Affects a build target · ${into}`, hash("changes", "", "list"), target)}${scope ? filt(`${esc(scope)} · ${pick.length}`, hash("changes", scope), true) : ""}</nav></div>
      ${rows || `<p class="chg">${shown.length ? "No changes match this filter." : "Nothing moved, was edited, added, or removed."}</p>`}</section>
  </main></div>`;
}
function wireChanges() {
  const sel = document.getElementById("cmpsel");
  if (sel) sel.addEventListener("change", () => load(S.data.snapshot.id, sel.value).catch(fail));
  document.querySelectorAll("[data-unpair]").forEach(el => el.addEventListener("click", () => { S.unpaired.add(Number(el.dataset.unpair)); render(); }));
  document.querySelectorAll("[data-repair]").forEach(el => el.addEventListener("click", () => { S.unpaired.delete(Number(el.dataset.repair)); render(); }));
}

// ---- Validation ----------------------------------------------------------
function validationView() {
  const d = S.data, errors = d.issues.filter(i => i.level === "error"), warnings = d.issues.filter(i => i.level !== "error");
  const ex = d.excluded.map(e => `<tr><td>${esc(e.row)}</td><td>${esc(e.column)}</td><td>${e.feature ? `<a href="${hash("feature", e.feature)}">${esc(e.feature)}</a>` : "—"}</td><td><span class="id">${esc(e.cell)}</span></td><td>${esc(e.problem)}</td><td>${e.possible_build ? `possibly <a href="${hash("build", e.possible_build)}">${esc(e.possible_build)}</a>` : "none"}</td></tr>`).join("");
  const ip = d.import_problems.map(p => `<tr><td>${p.level === "error" ? '<span class="flag">Error</span>' : "Warning"}</td><td>${esc(p.row || "—")}</td><td>${esc(p.column || "—")}</td><td class="id">${esc(p.rule)}</td><td>${esc(p.message)}</td></tr>`).join("");
  const is = d.issues.map(i => `<tr><td>${i.level === "error" ? '<span class="flag">Error</span>' : "Warning"}</td><td class="id">${esc(i.rule)}</td><td>${esc(i.message)}</td><td class="src">${esc(i.file)}${i.line ? ":" + esc(i.line) : ""}</td></tr>`).join("");
  return `<div class="layout"><main class="view">
    <div><h1 style="font-size:26px">Validation</h1><p style="margin:4px 0 0;font-size:14px;color:#3F4652">Problems found in this import of ${esc(d.snapshot.source_file)}: ${plural(d.excluded.length, "cell")} excluded, ${plural(d.import_problems.length, "import problem")}, and ${plural(errors.length, "error")} and ${plural(warnings.length, "warning")} from the checks. Each is also marked on the builds and features it affects.</p></div>
    <section class="panel scroll" style="scroll-padding:0" aria-label="Excluded cells"><table class="lt"><caption style="text-align:left;padding:14px 12px 6px;font-weight:700;font-size:15px">Excluded cells · ${d.excluded.length}</caption>
      <thead><tr><th scope="col">Row</th><th scope="col">Column</th><th scope="col">Feature</th><th scope="col">Cell text</th><th scope="col">Problem</th><th scope="col">Possible build</th></tr></thead>
      <tbody>${ex || '<tr><td colspan="6">Every cell was read.</td></tr>'}</tbody></table></section>
    <section class="panel scroll" style="scroll-padding:0" aria-label="Import problems"><table class="lt"><caption style="text-align:left;padding:14px 12px 6px;font-weight:700;font-size:15px">Import problems · ${d.import_problems.length}</caption>
      <thead><tr><th scope="col">Level</th><th scope="col">Row</th><th scope="col">Column</th><th scope="col">Rule</th><th scope="col">Problem</th></tr></thead>
      <tbody>${ip || '<tr><td colspan="5">None: every header and row was understood.</td></tr>'}</tbody></table></section>
    <section class="panel scroll" style="scroll-padding:0" aria-label="Checks of the snapshot"><table class="lt"><caption style="text-align:left;padding:14px 12px 6px;font-weight:700;font-size:15px">Checks of the snapshot · ${d.issues.length}</caption>
      <thead><tr><th scope="col">Level</th><th scope="col">Rule</th><th scope="col">Message</th><th scope="col">Where</th></tr></thead>
      <tbody>${is || '<tr><td colspan="4">No problems: the snapshot is consistent with the build document.</td></tr>'}</tbody></table></section>
  </main></div>`;
}

// ---- Events --------------------------------------------------------------
function wire(r) {
  document.querySelectorAll("[data-item]").forEach(el => el.addEventListener("click", () => {
    S.selected = S.selected === el.dataset.item ? null : el.dataset.item;
    render();
    const panel = document.querySelector('[aria-label="Selected work item"]');
    const again = document.querySelector(`[data-item="${CSS.escape(el.dataset.item)}"]`);
    if (again) again.focus(); if (panel && S.selected) $("#status").textContent = `Showing details for ${S.selected} below the timeline.`;
  }));
  document.querySelectorAll("[data-expand]").forEach(el => el.addEventListener("click", () => {
    S.expanded.add(`${r.view === "build" ? "b" : "f"}:${r.id}:${el.dataset.expand}`); render();
  }));
  const filter = document.querySelector("[data-filter]");
  if (filter) filter.addEventListener("input", () => {
    const q = filter.value.toLowerCase();
    document.querySelectorAll(".side .pick").forEach(a => { a.hidden = q && !a.dataset.name.toLowerCase().includes(q); });
  });
}

// Chromium leaves a partly visible element partly hidden when it gets focus;
// scroll the whole thing into view, clear of the sticky lane.
document.addEventListener("focusin", e => {
  const region = e.target.closest && e.target.closest(".scroll");
  if (region && e.target !== region && !e.target.closest(".lane")) e.target.scrollIntoView({block: "nearest", inline: "nearest"});
});
window.addEventListener("hashchange", () => { S.selected = null; render(); window.scrollTo(0, 0); });
document.addEventListener("change", e => { if (e.target.id === "snapsel") load(e.target.value).catch(fail); });
if (STATIC) { $("#reimport").remove(); $("#export").remove(); } else $("#reimport").addEventListener("click", async () => {
  const btn = $("#reimport"); btn.disabled = true; $("#status").textContent = "Importing the spreadsheet…";
  try {
    const res = await fetch("/api/import", {method: "POST"}).then(r => r.json());
    if (res.error) throw new Error(res.error);
    await load(res.id);
    $("#status").textContent = `Imported: ${plural(res.items, "item")}, ${plural(res.excluded, "cell line")} excluded.`;
  } catch (err) { fail(err); } finally { btn.disabled = false; }
});
function fail(err) { $("#root").innerHTML = `<p class="msg" role="alert">Couldn't load the snapshot: ${esc(err.message)}</p>`; }
load().catch(fail);
