#!/usr/bin/env python3
"""Build the illustrative confluence roadmap as SVG and standalone HTML.

The example below is fictional. Edit the groups and sprint captions here, then
run `python3 visuals/concepts/confluence/confluence.py` from the project root. No packages needed.
"""

from html import escape
from pathlib import Path


HERE = Path(__file__).resolve().parent

# The common sprint positions, example SOW references, and convergence are
# deliberately illustrative; this is not a representation of a project plan.
GROUPS = [
    {
        "name": "GROUP A", "product": "Access", "ref": "EX-01",
        "requirement": "Permissions", "color": "#15776f", "water": "#c0e4da",
        "pale": "#edf7f2", "y": 350,
        "work": ["Map roles", "Build access", "Test policies", "Review controls", "Harden | innovate & plan"],
    },
    {
        "name": "GROUP B", "product": "Insights", "ref": "EX-02",
        "requirement": "Delivery signals", "color": "#a46a1f", "water": "#f3dcb5",
        "pale": "#fbf4e7", "y": 535,
        "work": ["Define signals", "Build measures", "Test dashboard", "Review insights", "Harden | innovate & plan"],
    },
    {
        "name": "GROUP C", "product": "Experience", "ref": "EX-03",
        "requirement": "Usable workflow", "color": "#765693", "water": "#dfd4ec",
        "pale": "#f5f0fa", "y": 720,
        "work": ["Sketch journeys", "Build screens", "Test journeys", "Review input", "Harden | innovate & plan"],
    },
]
POSITIONS = [320, 474, 628, 782, 936]
STAGES = ["PLAN", "BUILD", "TEST", "REVIEW", "HIP"]


def e(value):
    return escape(str(value), quote=True)


def water_path(y):
    """Three equal-cadence streams meet at a single integration point."""
    return (
        f"M 212 {y} C 246 {y}, 278 {y - 15}, 320 {y} "
        f"C 369 {y + 15}, 425 {y + 15}, 474 {y} "
        f"C 526 {y - 15}, 576 {y - 15}, 628 {y} "
        f"C 680 {y + 15}, 730 {y + 15}, 782 {y} "
        f"C 832 {y - 15}, 886 {y - 15}, 936 {y} "
        f"C 1035 {y + 14}, 1044 535, 1158 535"
    )


def render_map():
    a = []
    a.append('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 990" role="img" aria-labelledby="map-title map-desc">
<title id="map-title">The Confluence: an illustrative roadmap from source to sea</title>
<desc id="map-desc">One team has three example product groups: Access, Insights, and Experience. Each stream contains four numbered sprints and a fifth HIP sprint. Example SOW requirements connect to work in sprint two. The streams converge at integration into one build and continue to delivery. All groups, SOW references, and activities are invented; no dates, completion status, or actual dependencies are implied.</desc>
<defs>
  <linearGradient id="paper" x2="0" y2="1"><stop stop-color="#fffef9"/><stop offset="1" stop-color="#f9faf4"/></linearGradient>
  <linearGradient id="gulf" x2="1" y2="0"><stop stop-color="#d2ebe6"/><stop offset="1" stop-color="#e4f2ed"/></linearGradient>
  <style>
    text{font-family:Lato,"DejaVu Sans",Arial,sans-serif;fill:#173b42}
    .serif{font-family:Georgia,"DejaVu Serif",serif}
    .eyebrow{font-size:12px;letter-spacing:2.2px;font-weight:700}
    .muted{fill:#647c78}.small{font-size:13px}.micro{font-size:11px;letter-spacing:1.3px;font-weight:700}
    .activity{font-size:16px;font-weight:700}.card-label{font-size:10.5px;letter-spacing:1.1px;font-weight:700}
  </style>
</defs>
<rect width="1600" height="990" fill="#edece2"/>
<rect x="14" y="14" width="1572" height="962" rx="7" fill="url(#paper)" stroke="#d9e1d6"/>
<path d="M53 178 H1547" stroke="#dbe4d9"/>
<text x="56" y="54" class="eyebrow" fill="#397d70">A ROADMAP STUDY  /  FROM SOURCE TO SEA</text>
<text x="54" y="118" class="serif" font-size="58" font-weight="700" letter-spacing="-1.7">The Confluence<tspan fill="#ba8c4c">.</tspan></text>
<text x="58" y="153" font-size="19" fill="#526d69">One team. Three product streams. One shared destination.</text>
<g transform="translate(1260 48)">
  <rect width="284" height="90" rx="8" fill="#f2f6ee" stroke="#d9e6d9"/>
  <text x="18" y="25" class="micro" fill="#47786b">ILLUSTRATIVE CONCEPT</text>
  <text x="18" y="51" font-size="16" font-weight="700">4 sprints + 1 HIP sprint</text>
  <text x="18" y="72" class="small muted">Examples only · no dates or status</text>
</g>
<!-- Fine contour lines give the map a landscape without obscuring the data. -->
<g fill="none" stroke="#d4e1d4" stroke-width="1" opacity=".56">
  <path d="M34 271 C115 234 151 231 210 246 S264 270 296 257"/>
  <path d="M34 260 C108 220 159 220 219 235 S270 253 299 246"/>
  <path d="M34 249 C105 210 164 210 226 224 S272 239 302 235"/>
  <path d="M46 454 C96 437 155 441 210 454 S248 463 263 459"/>
  <path d="M46 465 C97 448 150 452 207 465 S245 474 261 470"/>
  <path d="M46 476 C97 459 149 463 204 476 S244 485 259 481"/>
  <path d="M46 643 C98 625 150 625 210 638 S246 646 260 643"/>
  <path d="M46 654 C99 636 151 636 207 649 S245 657 259 654"/>
  <path d="M46 665 C100 647 151 647 205 660 S242 668 258 665"/>
  <path d="M1014 787 C1110 751 1170 757 1229 783 S1357 811 1491 762"/>
  <path d="M1008 798 C1103 762 1169 768 1232 794 S1359 822 1498 773"/>
  <path d="M1002 809 C1100 773 1168 779 1235 805 S1361 833 1506 784"/>
</g>
<text x="58" y="211" class="micro muted">REQUIREMENTS / SOURCES</text>
<text x="264" y="211" class="micro muted">PARALLEL PRODUCT STREAMS  →</text>
<text x="1188" y="211" class="micro muted">ONE INTEGRATED DESTINATION</text>
<!-- Water and estuary are under the labels and route markers. -->
<ellipse cx="1432" cy="535" rx="124" ry="94" fill="url(#gulf)"/>
<g fill="none" stroke="#96c7be" opacity=".65">
  <ellipse cx="1432" cy="535" rx="112" ry="81"/>
  <ellipse cx="1432" cy="535" rx="98" ry="68"/>
  <ellipse cx="1432" cy="535" rx="84" ry="55"/>
</g>''')

    for group in GROUPS:
        path = water_path(group["y"])
        a.append(f'<path d="{path}" fill="none" stroke="{group["water"]}" stroke-width="34" stroke-linecap="round"/>')
        a.append(f'<path d="{path}" fill="none" stroke="{group["color"]}" stroke-opacity=".38" stroke-width="11" stroke-linecap="round"/>')
        for x in (247, 381, 535, 689, 842):
            y = group["y"]
            a.append(f'<path d="M{x} {y-7} q10 -3 20 0" fill="none" stroke="white" stroke-opacity=".8" stroke-width="2" stroke-linecap="round"/>')

    a.append('''<path d="M1150 535 C1211 535 1280 526 1350 535 C1391 540 1420 537 1445 535" fill="none" stroke="#afd7d2" stroke-width="43" stroke-linecap="round"/>
<path d="M1150 535 C1211 535 1280 526 1350 535 C1391 540 1420 537 1445 535" fill="none" stroke="#337e7d" stroke-opacity=".65" stroke-width="14" stroke-linecap="round"/>
<path d="M1203 530 C1242 528 1283 526 1321 529 M1231 542 C1264 539 1296 538 1325 541" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2" stroke-linecap="round"/>''')

    for group in GROUPS:
        y, color = group["y"], group["color"]
        a.append(f'''<g>
  <path d="M218 {y-17} C238 {y-17} 226 {y-130} 260 {y-130} H474 V{y-103}" fill="none" stroke="{color}" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="5 5"/>
  <circle cx="474" cy="{y-103}" r="3.5" fill="{color}"/>
  <rect x="42" y="{y-52}" width="177" height="98" rx="10" fill="{group['pale']}" stroke="{color}" stroke-opacity=".22"/>
  <rect x="42" y="{y-52}" width="5" height="98" rx="2.5" fill="{color}"/>
  <text x="57" y="{y-30}" class="card-label" style="fill:{color}">{e(group['name'])}  /  PRODUCT</text>
  <text x="57" y="{y-6}" font-size="19" font-weight="700">{e(group['product'])}</text>
  <text x="57" y="{y+16}" class="small muted">SOW {e(group['ref'])}</text>
  <text x="57" y="{y+34}" font-size="12" class="muted">{e(group['requirement'])}</text>
</g>''')

        for i, (x, work, stage) in enumerate(zip(POSITIONS, group["work"], STAGES)):
            hip = i == 4
            primary, *secondary = work.split(" | ")
            tag = f'<text x="{x-54}" y="{y-43}" font-size="11" font-weight="700" style="fill:{color}">SOW {e(group["ref"])}</text>' if i == 1 else ""
            if secondary:
                tag = f'<text x="{x-54}" y="{y-43}" font-size="13" style="fill:{color}">{e(secondary[0].capitalize())}</text>'
            label = "HIP / SPRINT 05" if hip else f"SPRINT 0{i+1} / {stage}"
            a.append(f'''<g>
  <line x1="{x}" y1="{y-34}" x2="{x}" y2="{y-18}" stroke="{color}" stroke-opacity=".5" stroke-width="1.5"/>
  <rect x="{x-67}" y="{y-103}" width="134" height="69" rx="8" fill="#fffefb" stroke="#d8e2d7"/>
  <text x="{x-54}" y="{y-82}" class="card-label" style="fill:{color}">{label}</text>
  <text x="{x-54}" y="{y-60}" class="activity">{e(primary)}</text>
  {tag}
  {f'<circle cx="{x}" cy="{y}" r="23" fill="none" stroke="{color}" stroke-width="2" opacity=".52"/>' if hip else ''}
  <circle cx="{x}" cy="{y}" r="16" fill="{color}" stroke="#fffefb" stroke-width="3"/>
  <text x="{x}" y="{y+5}" text-anchor="middle" fill="white" font-size="13" font-weight="700" style="fill:#fff">{'H' if hip else f'{i+1:02}'}</text>
</g>''')

    a.append('''<!-- The confluence and the gulf are separate milestones. -->
<g>
  <line x1="1158" y1="488" x2="1158" y2="515" stroke="#5d8d83" stroke-width="1.5"/>
  <rect x="1079" y="425" width="158" height="63" rx="8" fill="#fffefb" stroke="#d8e2d7"/>
  <text x="1093" y="447" class="card-label" fill="#467f75">CONFLUENCE</text>
  <text x="1093" y="471" font-size="16" font-weight="700">Integrated build</text>
  <circle cx="1158" cy="535" r="21" fill="#fffefb" stroke="#286d69" stroke-width="3"/>
  <path d="M1158 525 L1168 535 L1158 545 L1148 535 Z" fill="#286d69"/>
</g>
<g>
  <line x1="1440" y1="488" x2="1440" y2="511" stroke="#5d8d83" stroke-width="1.5"/>
  <rect x="1365" y="425" width="151" height="63" rx="8" fill="#fffefb" stroke="#d8e2d7"/>
  <text x="1379" y="447" class="card-label" fill="#467f75">THE GULF</text>
  <text x="1379" y="471" font-size="16" font-weight="700">Delivery</text>
  <circle cx="1440" cy="535" r="22" fill="#183f49" stroke="#fffefb" stroke-width="3"/>
  <path d="M1435 546 V524 M1436 525 H1448 L1444 530 L1448 535 H1436" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<text x="1290" y="644" text-anchor="middle" class="serif" font-style="italic" font-size="19" fill="#5b8179">One river, one build.</text>
<path d="M53 824 H1547" stroke="#dbe4d9"/>
<text x="58" y="861" class="micro muted">MAP KEY</text>
<circle cx="170" cy="856" r="9" fill="#397d70"/><text x="188" y="861" class="small">Sprint / work</text>
<circle cx="344" cy="856" r="12" fill="none" stroke="#397d70" stroke-width="2"/><circle cx="344" cy="856" r="7" fill="#397d70"/><text x="364" y="861" class="small">HIP sprint</text>
<line x1="510" y1="856" x2="545" y2="856" stroke="#397d70" stroke-width="2" stroke-dasharray="5 5"/><text x="555" y="861" class="small">Example SOW trace</text>
<path d="M771 848 L779 856 L771 864 L763 856 Z" fill="#286d69"/><text x="789" y="861" class="small">Integration</text>
<text x="58" y="905" class="small muted">HIP = Hardening, Innovation &amp; Planning. Matching example SOW IDs connect each source to its linked sprint work.</text>
<text x="58" y="930" class="small muted">Illustrative groups, requirements and activities. Routes show sequence and convergence; they do not claim progress or dependencies.</text>
<text x="1544" y="936" text-anchor="end" class="micro" fill="#8ca29a">01 / CONFLUENCE</text>
</svg>''')
    return "\n".join(line.rstrip() for line in "\n".join(a).splitlines()) + "\n"


def mobile_group(group):
    items = []
    for i, (work, stage) in enumerate(zip(group["work"], STAGES)):
        title = "HIP / SPRINT 05" if i == 4 else f"SPRINT 0{i+1} / {stage}"
        trace = f'<span class="trace">SOW {e(group["ref"])}</span>' if i == 1 else ""
        items.append(f'<li><span class="stage">{title}</span><strong>{e(work.replace(" | ", " · "))}</strong>{trace}</li>')
    return f'''<section class="stream" style="--stream:{group['color']};--tint:{group['pale']}">
  <header><span>{e(group['name'])} / PRODUCT</span><h3>{e(group['product'])}</h3><p>SOW {e(group['ref'])} · {e(group['requirement'])}</p></header>
  <ol>{''.join(items)}</ol>
</section>'''


def render_html(svg):
    groups = "\n".join(mobile_group(group) for group in GROUPS)
    accessible_groups = []
    for group in GROUPS:
        steps = "; ".join(
            f"{'HIP sprint 5' if i == 4 else f'sprint {i+1}'}: {e(work.replace(' | ', ', '))}"
            for i, work in enumerate(group["work"])
        )
        accessible_groups.append(
            f"<li>{e(group['name'])}, {e(group['product'])}; "
            f"example SOW {e(group['ref'])}, {e(group['requirement'])}, "
            f"linked to sprint 2. {steps}.</li>"
        )
    details = "\n".join(accessible_groups)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Confluence — illustrative build roadmap</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #edece2; color: #173b42; font-family: Lato, "DejaVu Sans", Arial, sans-serif; }}
  main {{ max-width: 1660px; margin: 0 auto; padding: 20px; }}
  .poster {{ width: 100%; height: auto; display: block; box-shadow: 0 8px 28px #1e3e3020; }}
  .poster-details {{ position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0; }}
  .mobile {{ display: none; }}
  @media (max-width: 1150px) {{
    main {{ padding: 12px; }}
    .poster {{ display: none; }}
    .poster-details {{ display: none; }}
    .mobile {{ display: block; background: #fffef9; border: 1px solid #d9e1d6; padding: 26px 20px; }}
    .kicker, .stage, .stream header span {{ font-size: 11px; letter-spacing: .1em; font-weight: 700; }}
    .kicker {{ color: #397d70; line-height: 1.5; }}
    h1 {{ font: bold clamp(34px, 8vw, 54px)/1.08 Georgia, serif; letter-spacing: -.04em; margin: 10px 0; }}
    h1 span {{ color: #ba8c4c; }}
    .intro {{ color: #526d69; line-height: 1.5; margin: 0; }}
    .example {{ background: #f2f6ee; padding: 12px 14px; border-radius: 8px; font-size: 13px; line-height: 1.5; margin: 18px 0; }}
    .section-label {{ margin: 25px 0 13px; font-size: 11px; letter-spacing: .1em; color: #647c78; }}
    .stream {{ border-left: 5px solid var(--stream); margin: 0 0 18px; padding: 0 0 0 12px; }}
    .stream header {{ border-radius: 8px; background: var(--tint); padding: 13px 14px; }}
    .stream header span, .stage, .trace {{ color: var(--stream); }}
    .stream h3 {{ font-size: 19px; margin: 5px 0; }}
    .stream p {{ font-size: 13px; margin: 0; color: #526d69; }}
    .stream ol {{ list-style: none; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; margin: 8px 0 0; padding: 0; }}
    .stream li {{ border: 1px solid #d8e2d7; border-radius: 7px; padding: 10px; min-width: 0; }}
    .stream li strong, .trace {{ display: block; margin-top: 4px; font-size: 14px; overflow-wrap: anywhere; }}
    .trace {{ font-size: 11px; font-weight: 700; }}
    .destination {{ border-left: 5px solid #337e7d; background: #e5f3ee; padding: 16px; border-radius: 0 8px 8px 0; }}
    .destination h3 {{ margin: 4px 0; font-size: 17px; }}
    .destination p {{ margin: 4px 0 13px; color: #526d69; font-size: 13px; line-height: 1.5; }}
    .destination p:last-child {{ margin-bottom: 0; }}
    .footnote {{ margin: 20px 0 0; font-size: 12px; line-height: 1.6; color: #526d69; }}
  }}
  @media print {{
    @page {{ size: landscape; margin: 0; }}
    body {{ background: white; }} main {{ max-width: none; padding: 0; }}
    .poster {{ display: block; box-shadow: none; }} .mobile {{ display: none; }}
  }}
</style>
</head>
<body>
<main>
{svg}
<section class="poster-details" aria-label="Roadmap details"><p>The three groups work in parallel, then converge into an integrated build and proceed to delivery.</p><ul>{details}</ul></section>
<article class="mobile">
  <p class="kicker">A ROADMAP STUDY / FROM SOURCE TO SEA</p>
  <h1>The Confluence<span>.</span></h1>
  <p class="intro">One team. Three product streams. One shared destination.</p>
  <p class="example"><strong>Illustrative concept.</strong> Four sprints and one HIP sprint. Example groups, requirements and activities; no dates or status.</p>
  <h2 class="section-label">PARALLEL PRODUCT STREAMS</h2>
  {groups}
  <h2 class="section-label">ONE INTEGRATED DESTINATION</h2>
  <section class="destination"><h3>◇ &nbsp; Integrated build</h3><p>All three streams converge.</p><h3>⚑ &nbsp; Delivery</h3><p>One shared destination.</p></section>
  <p class="footnote">HIP = Hardening, Innovation &amp; Planning. Matching example SOW IDs connect each source to its linked sprint work. Routes show sequence and convergence; they do not claim progress or dependencies.</p>
</article>
</main>
</body>
</html>
'''


def main():
    svg = render_map()
    # The class also lets the HTML switch to a readable narrow-screen layout.
    html_svg = svg.replace('<svg ', '<svg class="poster" ', 1)
    (HERE / "confluence.svg").write_text(svg, encoding="utf-8")
    (HERE / "confluence.html").write_text(render_html(html_svg), encoding="utf-8")
    print("Created visuals/concepts/confluence/confluence.svg and confluence.html")


if __name__ == "__main__":
    main()
