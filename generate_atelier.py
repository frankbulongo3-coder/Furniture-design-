#!/usr/bin/env python3
"""
Complete rework: presentation-grade, SELF-CONTAINED shoe-rack PRO package.
Reuses verified geometry/drawings from generate_pro_shoe.py.
Outputs: shoe-rack-pro.html (single file, photo embedded), shoe-rack-pro.pdf (5 pp).
Corrected hardware counts: 64 euro screws carcass, 34 back screws, ~8.4 m banding.
"""
import base64
import os

import generate_pro_shoe as P

cm = P.cm
WALNUT, WALNUT_E = P.WALNUT, P.WALNUT_E


# ---------------------------------------------------------------- joint detail
def joint_svg():
    """Plan view (top) of shelf-to-side joint, cm units (schematic break on shelf)."""
    out = ['<svg viewBox="-2 -7 52 48" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="Plan detail of shelf to side joint with euro screws, centimetres" '
           'style="width:100%;height:auto;display:block;background:#fff">']
    out.append('<text x="24" y="-3" text-anchor="middle" font-family="Georgia" font-size="3.4" font-weight="bold" fill="#2b2118">PLAN — SHELF TO SIDE JOINT</text>')
    # side panel (vertical in plan: thickness x 2..3.8, depth y 0..33)
    out.append('<rect x="2" y="0" width="1.8" height="33" fill="#a9743f" stroke="#5f3d22" stroke-width="0.45"/>')
    # shelf (front inset 3 -> y 3..33), length shown to break line at x=30..33.8
    out.append('<rect x="3.8" y="3" width="26.2" height="30" fill="#c99a63" fill-opacity="0.75" stroke="#5f3d22" stroke-width="0.45"/>')
    out.append('<polyline points="30,3 31.4,7 29.6,11 31.4,15 29.6,19 31.4,23 29.6,27 31.4,33" fill="none" stroke="#5f3d22" stroke-width="0.4"/>')
    # glue line on butt joint
    out.append('<line x1="3.8" y1="3" x2="3.8" y2="33" stroke="#4a6fa5" stroke-width="0.7"/>')
    # 3 euro screws: dashed centrelines + heads on outer face of side
    for dy in (6, 18, 29):
        out.append(f'<line x1="0.4" y1="{dy}" x2="9.5" y2="{dy}" stroke="#333" stroke-width="0.35" stroke-dasharray="1.6 1.1"/>')
        out.append(f'<rect x="1.1" y="{dy-0.55}" width="0.9" height="1.1" fill="#333"/>')
        out.append(f'<polygon points="9.5,{dy-0.5} 9.5,{dy+0.5} 11,{dy}" fill="#333"/>')
    # labels with leaders
    out.append('<line x1="5" y1="18" x2="13" y2="24.5" stroke="#333" stroke-width="0.35"/>'
               '<text x="13.5" y="25.8" font-family="Arial" font-size="3" font-weight="bold" fill="#222">3× euro screws 0.7×5</text>')
    out.append('<line x1="3.8" y1="27" x2="13" y2="31" stroke="#4a6fa5" stroke-width="0.35"/>'
               '<text x="13.5" y="32.3" font-family="Arial" font-size="3" fill="#4a6fa5">glue line</text>')
    # depth dim right
    out.append('<line x1="35.5" y1="0" x2="35.5" y2="33" stroke="#333" stroke-width="0.4"/>'
               '<line x1="34.6" y1="0" x2="36.4" y2="0" stroke="#333" stroke-width="0.4"/>'
               '<line x1="34.6" y1="33" x2="36.4" y2="33" stroke="#333" stroke-width="0.4"/>'
               '<text x="37.2" y="17.5" text-anchor="middle" font-family="Arial" font-size="3.2" font-weight="bold" fill="#222" '
               'transform="rotate(-90 37.2 16.5)">33 deep</text>')
    # front inset dim top
    out.append('<line x1="3.8" y1="-1.6" x2="3.8" y2="3" stroke="#999" stroke-width="0.3" stroke-dasharray="1.2 1"/>'
               '<text x="5.2" y="1.8" font-family="Arial" font-size="2.8" fill="#666">shelf front −3 from side front</text>')
    out.append('<text x="24" y="37" text-anchor="middle" font-family="Arial" font-size="2.6" fill="#666">screws at 6 \u00b7 18 \u00b7 29 cm from front</text>'
               '<text x="24" y="39.8" text-anchor="middle" font-family="Arial" font-size="2.6" fill="#666">same detail mirrored at the divider</text>')
    out.append('</svg>')
    return "\n".join(out)


def assembly_minis_pdf(c, x0, y0, w):
    """Three assembly step cartoons drawn directly (reportlab). Returns nothing."""
    from reportlab.lib.colors import HexColor, white, black
    DB = HexColor("#5f3d22"); BR = HexColor("#a9743f"); CR = HexColor("#ead9bd")
    bw, bh = w, w*0.62
    steps = []
    for i in range(3):
        bx = x0 + i*(bw+18); by = y0
        c.setStrokeColor(DB); c.setLineWidth(1.2); c.setFillColor(white)
        c.rect(bx, by, bw, bh, stroke=1, fill=1)
        steps.append((bx, by))
    # 1 carcass: sides + divider + shelves
    bx, by = steps[0]
    c.setStrokeColor(DB); c.setLineWidth(1)
    c.rect(bx+6, by+8, bw-12, bh-16, stroke=1, fill=0)
    c.line(bx+bw/2, by+8, bx+bw/2, by+bh-8)
    for f in (0.32, 0.55, 0.78):
        yy = by+8+(bh-16)*f
        c.line(bx+6, yy, bx+bw-6, yy)
    c.setFillColor(DB); c.setFont("Helvetica-Bold", 10)
    c.setFont("Helvetica-Bold", 9); c.drawCentredString(bx+bw/2, by-14, "1 · Carcass glue + 64")
    # 2 back panel
    bx, by = steps[1]
    c.setStrokeColor(DB); c.setLineWidth(1); c.setFillColor(CR)
    c.rect(bx+10, by+6, bw-20, bh-12, stroke=1, fill=1)
    c.setFillColor(black)
    for fx in (0.12, 0.38, 0.62, 0.88):
        for fy in (0.12, 0.5, 0.88):
            c.circle(bx+10+(bw-20)*fx, by+6+(bh-12)*fy, 1.6, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 10)
    c.setFont("Helvetica-Bold", 9); c.drawCentredString(bx+bw/2, by-14, "2 · Back — 34 screws")
    # 3 cap + wall strap
    bx, by = steps[2]
    c.setStrokeColor(DB); c.setLineWidth(1)
    c.setFillColor(BR); c.rect(bx+4, by+bh-14, bw-8, 6, stroke=1, fill=1)
    c.setFillColor(white); c.rect(bx+8, by+8, bw-16, bh-22, stroke=1, fill=0)
    c.setStrokeColor(HexColor("#b3543f")); c.setLineWidth(2)
    c.setStrokeColor(DB)
    c.line(bx+bw/2-14, by+8, bx+bw/2-14, by-2); c.line(bx+bw/2+14, by+8, bx+bw/2+14, by-2)
    c.setFillColor(DB); c.setFont("Helvetica-Bold", 10)
    c.setFont("Helvetica-Bold", 9); c.drawCentredString(bx+bw/2, by-14, "3 · Cap + anti-tip ×2")


# ---------------------------------------------------------------- HTML (single file)
CSS = """
*{box-sizing:border-box}
body{font-family:Arial,Helvetica,sans-serif;margin:0;background:#f3eee3;color:#2b2118}
.wrap{max-width:1180px;margin:0 auto;padding:34px 26px 60px}
.rule{height:3px;background:#7a4a28;margin-bottom:22px}
.eyebrow{letter-spacing:3px;font-size:12px;color:#a07c4f;font-weight:bold}
h1{font-family:Georgia,'Times New Roman',serif;font-size:44px;margin:6px 0 4px;font-weight:normal}
.sub{color:#6b5b3e;font-size:16px;margin-bottom:18px}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 6px}
.chip{background:#2b2118;color:#f3e9d7;border-radius:999px;padding:8px 18px;font-weight:bold;font-size:15px}
.chip.alt{background:#fff;color:#7a4a28;border:2px solid #7a4a28}
.sec{display:flex;align-items:baseline;gap:14px;margin:38px 0 12px;border-bottom:2px solid #7a4a28;padding-bottom:6px}
.sec .no{font-family:Georgia,serif;font-size:26px;color:#b08d57}
.sec h2{font-family:Georgia,serif;font-weight:normal;font-size:24px;margin:0}
.grid2{display:grid;grid-template-columns:1fr 1.3fr;gap:20px;align-items:start}
.grid2b{display:grid;grid-template-columns:1.35fr 1fr;gap:20px;align-items:start}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.card{background:#fff;border:1px solid #ddd2bd;border-radius:14px;padding:16px;box-shadow:0 2px 10px rgba(60,40,20,.06)}
.card img{width:100%;border-radius:10px;display:block}
.cap{font-family:Georgia,serif;text-align:center;color:#6b5b3e;margin-top:10px;font-size:15px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #ddd2bd;border-radius:12px;overflow:hidden}
th{background:#2b2118;color:#f3e9d7;text-align:left;padding:11px 14px;font-size:14px;letter-spacing:.5px}
td{padding:10px 14px;border-top:1px solid #eee3cd;font-size:15px}
tr:nth-child(even) td{background:#faf6ec}
.spec{background:#2b2118;color:#f3e9d7;border-radius:14px;padding:18px}
.spec b{display:block;font-family:Georgia,serif;font-size:23px;font-weight:normal;color:#fff;margin-bottom:4px}
.spec span{font-size:13.5px;color:#d8c6a8;line-height:1.45;display:block}
.stepnum{font-family:Georgia,serif;font-size:30px;color:#b08d57}
.step b{font-size:16px}
.snapshot{font-size:13px;color:#666;text-align:center;margin-top:8px}
@media(max-width:860px){.grid2,.grid3,.grid2b{grid-template-columns:1fr} h1{font-size:34px}}
@media print{body{background:#fff} .card,.spec{break-inside:avoid}}
"""


def build_html():
    with open("assets/proposal-shoe4.jpg", "rb") as f:
        photo = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    svg_fig = P.rack_fig_svg()
    svg_section = P.section_svg()
    svg_stack = P.stack_svg()
    svg_sheet = P.sheet_svg()
    svg_back = P.back_sheet_svg()
    svg_joint = joint_svg()
    tiles = "".join(f'<div class="card">{P.tile_svg(c)}</div>' for c in P.PARTS)
    rows = ""
    for code, (name, L, Wd, qty, th) in P.PARTS.items():
        rows += (f"<tr><td><b>{code}</b></td><td>{name}</td><td>{cm(L)} × {cm(Wd)} × {cm(th)}</td>"
                 f"<td>{qty}</td></tr>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Four-Tier Shoe Rack — Workshop Drawing (cm)</title><style>{CSS}</style></head><body>
<div class="wrap">
<div class="rule"></div>
<div class="eyebrow">FURNITURE WORKSHOP · TECHNICAL DRAWING · REV PRO</div>
<h1>Four-Tier Shoe Rack</h1>
<div class="sub">Twin-bay walnut shoe rack — boot row + 3 shoe rows, slippers below. Every dimension in centimetres.</div>
<div class="chips">
<span class="chip">Overall 106.4 × 33.6 × 97 cm</span>
<span class="chip alt">One 18 mm board 244 × 122</span>
<span class="chip alt">Back panel 6 mm sheet</span>
<span class="chip alt">16 pairs + boots + slippers</span>
</div>

<div class="sec"><span class="no">01</span><h2>Design</h2></div>
<div class="grid2">
<div class="card"><img src="{photo}" alt="Chosen walnut four tier shoe rack"><div class="cap">Your chosen design</div></div>
<div class="card">{svg_fig}<div class="cap">Scale drawing — twin bays, top cap overhang 1.2 cm</div></div>
</div>

<div class="sec"><span class="no">02</span><h2>Section &amp; Heights</h2></div>
<div class="grid2">
<div class="card">{svg_section}<div class="cap">Side section — shelf fronts set back 3 cm, back 0.6 surface-mounted</div></div>
<div class="card">{svg_stack}<div class="cap">Vertical stack — boot row 23 cm clear</div></div>
</div>

<div class="sec"><span class="no">03</span><h2>Board Nesting</h2></div>
<div class="grid2b">
<div class="card">{svg_sheet}<div class="cap">One 18 mm MR-MDF board — optimised nesting, net 84.6%</div></div>
<div class="card">{svg_back}<div class="cap">Back panel from separate 6 mm sheet</div></div>
</div>
<div class="snapshot">Saw kerf 0.32 cm · trim 0.5 cm all edges · layout gives every part at finished size</div>

<div class="sec"><span class="no">04</span><h2>Cut List</h2></div>
<table><tr><th>Code</th><th>Part</th><th>Size (cm)</th><th>Qty</th></tr>{rows}</table>
<div class="grid3" style="margin-top:16px">{tiles}</div>
<div class="snapshot">Hatched tile = 6 mm back panel · shelf front edges take 0.2 ABS band (included in finished depth)</div>

<div class="sec"><span class="no">05</span><h2>Joint Detail</h2></div>
<div class="grid2">
<div class="card">{svg_joint}<div class="cap">Plan detail — every shelf end, mirrored at the divider</div></div>
<div>
<div class="card step"><span class="stepnum">1</span> <b>Carcass</b><div class="snapshot" style="text-align:left">Sides + divider + shelves + rear rail. Glue on every butt joint, then euro screws 3 per joint (64 total). Check diagonals equal before the back goes on.</div></div>
<div class="card step" style="margin-top:14px"><span class="stepnum">2</span> <b>Back panel</b><div class="snapshot" style="text-align:left">6 mm panel screwed to rear edges — sides, divider, all shelves (34 screws). This is the anti-racking diaphragm.</div></div>
<div class="card step" style="margin-top:14px"><span class="stepnum">3</span> <b>Cap + anchor</b><div class="snapshot" style="text-align:left">Cap screwed down through into sides + divider. Anti-tip straps ×2 to the wall — mandatory, height is 2.9× the depth.</div></div>
</div>
</div>

<div class="sec"><span class="no">06</span><h2>Specification</h2></div>
<div class="grid3">
<div class="spec"><b>49.3 cm span</b><span>Divider halves the span → sag under 0.1 cm loaded (span⁴ law: ~17× stiffer than full-width shelf)</span></div>
<div class="spec"><b>64 + 34 screws</b><span>Euro screws 0.7 × 5 cm carcass · back screws 0.4 × 3 cm · wood glue on all joints</span></div>
<div class="spec"><b>8.4 m edge band</b><span>2 mm ABS, walnut, all exposed front edges — order 9 m</span></div>
<div class="spec"><b>MR-MDF 1.8</b><span>Moisture-resistant board for entryways · bottom + rear edges get 2× sealer coats</span></div>
<div class="spec"><b>Finish</b><span>Sand 120 → 180 · sealer primer · walnut stain to match photo · 2× matte water-based lacquer</span></div>
<div class="spec"><b>Safety</b><span>Anti-tip ×2 to wall · felt pads ×4 under sides · no sharp front corners on cap (ease arrises 0.2)</span></div>
</div>

<p class="snapshot" style="margin-top:30px">Workshop drawing REV PRO · all furniture dimensions in cm · hardware sizes in cm as fractions of standard fixings</p>
</div>
</body></html>"""


# ---------------------------------------------------------------- PDF (5 pages)
def build_pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as pdfcanvas

    Wp, Hp = landscape(A4)
    c = pdfcanvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle("Four-Tier Shoe Rack PRO - Workshop Drawing (cm)")
    BROWN = HexColor("#a9743f"); DBROWN = HexColor("#5f3d22"); LGREY = HexColor("#b09a76")
    SERIF, SERIFB = "Times-Roman", "Times-Bold"

    def dim_h(x1, x2, y, label):
        c.setStrokeColor(black); c.setLineWidth(0.8)
        c.line(x1, y, x2, y); c.line(x1, y-4, x1, y+4); c.line(x2, y-4, x2, y+4)
        c.setFont("Helvetica-Bold", 10); c.drawCentredString((x1+x2)/2, y+6, label)

    def dim_v(x, y1, y2, label):
        c.setStrokeColor(black); c.setLineWidth(0.8)
        c.line(x, y1, x, y2); c.line(x-4, y1, x+4, y1); c.line(x-4, y2, x+4, y2)
        c.saveState(); c.translate(x-12, (y1+y2)/2); c.rotate(90)
        c.setFont("Helvetica-Bold", 10); c.drawCentredString(0, 0, label); c.restoreState()

    def rect(x, y, w, h, fill=None, stroke=black, lw=1):
        if fill: c.setFillColor(HexColor(fill))
        c.setStrokeColor(stroke); c.setLineWidth(lw)
        c.rect(x, y, w, h, stroke=1, fill=1 if fill else 0)
        c.setFillColor(black)

    def poly(pts, fill, stroke=DBROWN, lw=0.9):
        c.setFillColor(HexColor(fill)); c.setStrokeColor(stroke); c.setLineWidth(lw)
        p = c.beginPath(); p.moveTo(*pts[0])
        for pt in pts[1:]: p.lineTo(*pt)
        p.close(); c.drawPath(p, stroke=1, fill=1); c.setFillColor(black)

    def rack_front(x, yb, s):
        rect(x-1.2*s, yb+95.2*s, 106.4*s, 1.8*s, "#a06a42", DBROWN, 1.2)
        rect(x, yb, 104*s, 95.2*s, "#8f5c36", DBROWN, 1.4)
        rect(x+1.8*s, yb+10.8*s, 100.4*s, 84.4*s, "#ead9bd", LGREY, 0.8)
        rect(x+1.8*s, yb, 100.4*s, 9*s, "#e2d2b2", LGREY, 0.8)
        rect(x+51.1*s, yb+10.8*s, 1.8*s, 84.4*s, "#7f4f30", DBROWN, 1)
        for z0 in (9, 33.8, 54.6, 75.4):
            rect(x+1.8*s, yb+z0*s, 49.3*s, 1.8*s, "#a06a42", DBROWN, 1)
            rect(x+52.9*s, yb+z0*s, 49.3*s, 1.8*s, "#a06a42", DBROWN, 1)
        rect(x, yb, 1.8*s, 95.2*s, "#7f4f30", DBROWN, 1)
        rect(x+102.2*s, yb, 1.8*s, 95.2*s, "#7f4f30", DBROWN, 1)
        cols = ["#40506b", "#b3543f", "#77815c", "#8a6a45"]
        for base in (10.8, 35.6, 56.4, 77.2):
            for i, cxm in enumerate((150, 395, 650, 895)):
                for dx in (-52, 52):
                    sx = x + (cxm+dx-46)/10*s; sy = yb + base*s
                    c.setFillColor(HexColor(cols[i])); c.setStrokeColor(DBROWN)
                    c.roundRect(sx, sy, 9.2*s, 10.8*s, 0.9*s, stroke=1, fill=1)
                    c.setFillColor(white); c.rect(sx, sy, 9.2*s, 1.6*s, stroke=0, fill=1)
                    c.setFillColor(black)
        for cxm in (300, 800):
            for dx in (-52, 52):
                sx = x + (cxm+dx-48)/10*s
                c.setFillColor(HexColor("#d9c6a8")); c.setStrokeColor(HexColor("#8a7350"))
                c.roundRect(sx, yb, 9.6*s, 4.4*s, 1.2*s, stroke=1, fill=1)
                c.setFillColor(black)
        dim_h(x-1.2*s, x+105.2*s, yb-16, "106.4 cm")
        dim_v(x+106.4*s+22, yb, yb+97*s, "97 cm")
        c.setStrokeColor(DBROWN); c.setLineWidth(0.9)
        c.line(x+27.2*s, yb+56.4*s, x+27.2*s, yb+68*s)
        c.circle(x+27.2*s, yb+56.4*s, 1.6, stroke=1, fill=1)
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(x+27.2*s, yb+71*s, "shelf 49.3 × 30 cm")
        c.setFillColor(black)

    def header(title, sub=""):
        c.setStrokeColor(HexColor("#7a4a28")); c.setLineWidth(2.5)
        c.line(36, Hp-24, Wp-36, Hp-24)
        c.setFillColor(black); c.setFont(SERIFB, 21)
        c.drawString(36, Hp-48, title)
        if sub:
            c.setFont("Helvetica", 10); c.setFillColor(HexColor("#6b5b3e"))
            c.drawString(36, Hp-62, sub); c.setFillColor(black)

    # page 1 — design
    header("Four-Tier Shoe Rack — PRO", "Twin-bay walnut rack · overall 106.4 × 33.6 × 97 cm · all dimensions cm")
    rack_front(46, 112, 3.3)
    try:
        img = ImageReader("assets/proposal-shoe4.jpg")
        iw, ih = img.getSize()
        sc = min(270/iw, 360/ih); pw, ph = iw*sc, ih*sc
        c.drawImage(img, 560+(270-pw)/2, 96+(360-ph)/2, pw, ph, preserveAspectRatio=True, mask='auto')
        c.setFont(SERIF, 13); c.setFillColor(DBROWN)
        c.drawCentredString(695, 72, "Your chosen design"); c.setFillColor(black)
    except Exception:
        pass
    c.setFont("Helvetica", 10)
    c.drawCentredString(Wp/2, 42, "Boot row 23 cm · shoe rows 19 / 19 / 18 · slipper niche 9 cm · cap overhang 1.2 cm")
    c.showPage()

    # page 2 — section + heights
    header("Section + Heights", "Side section through a bay · shelf fronts set back 3 cm · back 0.6 surface-mounted")
    x0, zb, s = 90, 78, 4.1
    def X(dcm): return x0 + dcm*s
    def Z(zcm): return zb + zcm*s
    rect(X(-1.2), Z(95.2), 34.2*s, 1.8*s, "#a06a42", DBROWN, 1)
    rect(X(33), Z(0), 0.6*s, 95.2*s, "#b08d5f", HexColor("#8a7350"), 0.7)
    for z0 in (9, 33.8, 54.6, 75.4):
        rect(X(3), Z(z0), 30*s, 1.8*s, "#a06a42", DBROWN, 0.9)
    rect(X(31.2), Z(0), 1.8*s, 9*s, "#7f4f30", DBROWN, 0.9)
    def shoe(zbase, boot=False):
        prof = [(4.5, 0), (30, 0), (30, 4 if boot else 2.5), (24, 10 if boot else 6),
                (16, 13 if boot else 7.5), (8, 9 if boot else 6), (4.5, 6 if boot else 4)]
        poly([(X(px), Z(zbase+dz)) for px, dz in prof], "#d9c6a8", HexColor("#8a7350"), 0.8)
    shoe(10.8, True); shoe(35.6); shoe(56.4); shoe(77.2)
    poly([(X(px), Z(dz)) for px, dz in [(5,0),(21,0),(21,1.8),(17,4.2),(9,4.6),(5,3)]], "#e6d9c2", HexColor("#8a7350"), 0.8)
    dim_v(X(-1.2)-26, Z(0), Z(97), "97 cm")
    dim_h(X(0), X(33.6), Z(0)-18, "33 + back 0.6")
    c.setFont("Helvetica-Bold", 10)
    for z, txt in [(96.1, "cap 1.8"), (86.2, "18"), (65.9, "19"), (45.1, "19"), (22.3, "23 boot"), (4.5, "niche 9")]:
        c.line(X(34.2), Z(z), X(36.5), Z(z)); c.drawString(X(37.5), Z(z)-3, txt)
    zx, zw = 430, 300
    zones = [(0, 9, "9 niche"), (9, 10.8, "1.8"), (10.8, 33.8, "23 boot"), (33.8, 35.6, "1.8"),
             (35.6, 54.6, "19"), (54.6, 56.4, "1.8"), (56.4, 75.4, "19"), (75.4, 77.2, "1.8"),
             (77.2, 95.2, "18"), (95.2, 97, "cap")]
    fills = ["#efe6d4", "#a9743f"] * 5
    for (z0, z1, lab), fl in zip(zones, fills):
        rect(zx, zb+z0*s*0.97, zw, (z1-z0)*s*0.97, fl, HexColor("#8a7350"), 0.8)
        if z1-z0 >= 5:
            c.setFillColor(white if fl == "#a9743f" else HexColor("#5d4a2e"))
            c.setFont("Helvetica-Bold", 11)
            c.drawCentredString(zx+zw/2, zb+(z0+z1)/2*s*0.97-4, lab); c.setFillColor(black)
        c.setFont("Helvetica", 9); c.drawString(zx+zw+8, zb+z1*s*0.97-3, cm(z1*10))
    rect(zx, zb, zw, 97*s*0.97, None, black, 1.1)
    c.showPage()

    # page 3 — nesting
    header("Board Nesting", "One 18 mm MR-MDF board 244 x 122 cm · optimised, net 84.6% · kerf 0.32 · trim 0.5")
    x0, ytop = 52, Hp-78
    s = (Wp-110) / 244.0
    y0 = ytop - 122*s
    rect(x0, y0, 244*s, 122*s, "#efe8d8", black, 1.2)
    for code, px_, py_, pw_, ph_ in P.PLACEMENTS:
        Xp = x0 + (px_+5)/10*s; Yp = y0 + (122 - (py_+5+ph_)/10)*s
        Pw, Pht = pw_/10*s, ph_/10*s
        rect(Xp, Yp, Pw, Pht, "#a9743f", DBROWN, 1)
        _n, L, Wd2, _q, _t = P.PARTS[code]
        if Pw > 34 and Pht > 20:
            c.setFont("Helvetica-Bold", 9); c.setFillColor(white)
            c.drawCentredString(Xp+Pw/2, Yp+Pht/2+7, code)
            c.setFont("Helvetica", 8)
            c.drawCentredString(Xp+Pw/2, Yp+Pht/2-5, f"{cm(L)}×{cm(Wd2)}")
            c.setFillColor(black)
    dim_h(x0, x0+244*s, y0-20, "244 cm")
    dim_v(x0-30, y0, y0+122*s, "122 cm")
    bx, by, bs = 660, 6, 1.05
    rect(bx, by, 122*bs, 122*bs, "#efe8d8", black, 1)
    rect(bx+9*bs, by+(122-13.4-95.2)*bs, 104*bs, 95.2*bs, "#d8c49a", HexColor("#8a7350"), 1)
    c.setFont("Helvetica-Bold", 9); c.setFillColor(HexColor("#5d4a2e"))
    c.drawCentredString(bx+61*bs, by+58*bs, "SH4-06 back")
    c.setFont("Helvetica", 8)
    c.drawCentredString(bx+61*bs, by+48*bs, "104 × 95.2 × 0.6")
    c.setFillColor(black)
    c.showPage()

    # page 4 — cut tiles
    header("Detailed Cuts", "Finished sizes after cutting · back panel (pale) is 6 mm from a separate sheet")
    codes = list(P.PARTS.keys())
    cols, cell_w, cell_h = 3, (Wp-80)/3, 205
    y_top = Hp-86
    for i, code in enumerate(codes):
        _nm, Lmm, Wmm, qty, th = P.PARTS[code]
        col, row = i % cols, i // cols
        cx0 = 40 + col*cell_w; cy_top = y_top - row*cell_h
        opts = []
        for (w_cm, h_cm) in [(Lmm/10, Wmm/10), (Wmm/10, Lmm/10)]:
            sc2 = min((cell_w-56)/w_cm, (cell_h-64)/h_cm)
            opts.append((w_cm*sc2*h_cm*sc2, w_cm, h_cm, sc2))
        _a, w_cm, h_cm, sc2 = max(opts)
        pw, ph = w_cm*sc2, h_cm*sc2
        px = cx0 + (cell_w-pw)/2; py = cy_top - 34 - ph
        is_back = code == "SH4-06"
        rect(px, py, pw, ph, "#d8c49a" if is_back else "#a9743f", DBROWN, 1.2)
        dim_h(px, px+pw, py+ph+8, f"{cm(int(round(w_cm*10)))} cm")
        lx = px-12
        c.setStrokeColor(black); c.setLineWidth(0.7)
        c.line(lx, py, lx, py+ph); c.line(lx-3, py, lx+3, py); c.line(lx-3, py+ph, lx+3, py+ph)
        c.saveState(); c.translate(lx-9, py+ph/2); c.rotate(90)
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(0, 0, f"{cm(int(round(h_cm*10)))} cm"); c.restoreState()
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(HexColor("#5d4a2e") if is_back else white)
        c.drawCentredString(px+pw/2, py+ph/2-4, f"{code} ×{qty}")
        c.setFillColor(black)
    c.showPage()

    # page 5 — joint detail + assembly + spec
    header("Joint Detail + Assembly", "Plan view of one shelf joint — mirrored at divider · screws at 6 / 18 / 29 cm from front")
    jx, jy, js = 70, 150, 7.2
    def JX(u): return jx + u*js
    def JY(u): return jy + u*js
    rect(JX(2), JY(0), 1.8*js, 33*js, "#a9743f", DBROWN, 1)                       # side
    rect(JX(3.8), JY(3), 26.2*js, 30*js, "#c99a63", DBROWN, 1)                    # shelf
    c.setStrokeColor(HexColor("#4a6fa5")); c.setLineWidth(2)
    c.line(JX(3.8), JY(3), JX(3.8), JY(33))
    c.setStrokeColor(black); c.setLineWidth(1)
    for dy in (6, 18, 29):
        c.setDash(4, 3); c.line(JX(0.4), JY(dy), JX(9.5), JY(dy)); c.setDash()
        c.setFillColor(black); c.rect(JX(1.1), JY(dy)-4, 0.9*js, 8, stroke=0, fill=1)
        poly([(JX(9.5), JY(dy)-4), (JX(9.5), JY(dy)+4), (JX(11), JY(dy))], "#333333", black, 0.5)
    dim_v(JX(35.5)-8, JY(0), JY(33), "33 deep")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(JX(13), JY(20)+8, "3× euro screws 0.7×5 cm")
    c.setFillColor(HexColor("#4a6fa5")); c.setFont("Helvetica", 10)
    c.drawString(JX(13), JY(28)+8, "glue line (butt joint)")
    c.setFillColor(black)
    c.setFont("Helvetica", 10)
    c.drawString(JX(5), JY(35), "shelf front set back 3 cm from side front")
    # assembly steps right column
    assembly_minis_pdf(c, 412, 300, 118)
    c.setFont(SERIFB, 15); c.setFillColor(DBROWN)
    c.drawString(40, 128, "Specification")
    c.setFillColor(black); c.setFont("Helvetica", 11)
    lines = [
        "Carcass: 64× euro screws 0.7×5 cm + wood glue (3 per joint) - check diagonals before back panel.",
        "Back panel 6 mm: 34× screws 0.4×3 cm into sides / divider / shelf rear edges — anti-racking diaphragm.",
        "Edge banding: 2 mm ABS walnut on all exposed front edges, total 8.4 m (order 9 m).",
        "Finish: sand 120-180, sealer primer, walnut stain, 2× matte lacquer; bottom + rear edges 2× sealer.",
        "Safety: anti-tip straps ×2 screwed to wall (mandatory) - felt pads ×4 under sides - ease cap arrises 0.2 cm.",
        "Structure: divider halves shelf span to 49.3 cm - sag under 0.1 cm loaded. MR-MDF 18 mm throughout.",
    ]
    for i, ln in enumerate(lines):
        c.drawString(40, 108 - i*17, ln)
    c.showPage()
    c.save()


def main():
    P.check_placements()
    with open("shoe-rack-pro.html", "w") as f:
        f.write(build_html())
    build_pdf("shoe-rack-pro.pdf")
    # preview root must point at the NEW page
    with open("index.html", "w") as f:
        f.write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                '<meta http-equiv="refresh" content="0; url=shoe-rack-pro.html">'
                '<title>Four-Tier Shoe Rack PRO</title></head><body>'
                '<p>Opening <a href="shoe-rack-pro.html">the shoe rack PRO plan</a>…</p></body></html>')
    print("Wrote shoe-rack-pro.html (self-contained), shoe-rack-pro.pdf (5pp), index.html -> shoe-rack-pro.html")


if __name__ == "__main__":
    main()
