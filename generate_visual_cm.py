#!/usr/bin/env python3
"""
Visual-first cutting plan in CENTIMETRES with minimal text.
Reuses the verified one-board data from generate_cutting_plan.py.
Outputs: detailed-cuts-cm.html, detailed-cuts-cm.pdf, assets/cm-*.svg
"""
import os
import re

import generate_cutting_plan as g

T = g.T18  # 18 mm


def cm(mm):
    """mm -> cm string without trailing zeros (964 -> '96.4', 600 -> '60')."""
    return ("%g" % (mm / 10.0))


def size_cm(code):
    """Catalogue size label in mm -> (length_cm, width_cm) floats."""
    label = g.PARTS[code][2]
    a, b = [int(x) for x in re.findall(r"\d+", label)][:2]
    return a / 10.0, b / 10.0


COL = {"Shoe rack": "#a9743f", "Bedside table": "#e6d3ab"}
EDGE = {"Shoe rack": "#5f3d22", "Bedside table": "#8a7350"}


# ----------------------------------------------------------------------------
# 1) Board diagram (to scale, cm)
# ----------------------------------------------------------------------------
def sheet_cm_svg():
    pl = g.SHEETS_BUILT[0]["placements"]
    out = ['<svg viewBox="-16 -9 276 140" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="One board cutting layout in centimetres" '
           'style="width:100%;height:auto;display:block;background:#f3efe8">']
    # strip separators + labels
    for st in g.SHEETS_BUILT[0]["strips"]:
        y = st["y"] / 10.0
        out.append(f'<line x1="0" y1="{y:.1f}" x2="244" y2="{y:.1f}" stroke="#b9ac93" stroke-width="0.35" stroke-dasharray="2 1.4"/>')
        out.append(f'<text x="-2" y="{y + st["width"]/20:.1f}" text-anchor="middle" font-family="Arial" font-size="3.4" '
                   f'font-weight="bold" fill="#6b5b3e" transform="rotate(-90 -2 {y + st["width"]/20:.1f})">{cm(st["width"])}</text>')
    out.append('<rect x="0" y="0" width="244" height="122" fill="#efe8d8" stroke="#4a4234" stroke-width="0.7"/>')
    out.append('<rect x="0.5" y="0.5" width="243" height="121" fill="none" stroke="#a99a7f" stroke-width="0.35" stroke-dasharray="2 1.2"/>')
    for p in pl:
        x, y, w, h = p["x"]/10, p["y"]/10, p["dx"]/10, p["dy"]/10
        furn = p["furniture"]
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{COL[furn]}" '
                   f'fill-opacity="0.9" stroke="#3c3428" stroke-width="0.45"/>')
        cx, cy = x + w/2, y + h/2
        if h < 12:  # thin strip (BD-05 guard): one combined line, dark text centered in the strip
            out.append(f'<text x="{cx:.1f}" y="{cy+0.9:.1f}" text-anchor="middle" font-family="Arial" font-size="2.6" '
                       f'font-weight="bold" fill="#5d4a2e">{p["code"]} · {cm(p["dx"])}×{cm(p["dy"])}</text>')
        else:
            fs = 3.4 if h >= 14 else 2.7
            tcol = "#fff" if furn == "Shoe rack" else "#5d4a2e"
            out.append(f'<text x="{cx:.1f}" y="{cy-0.4:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs}" '
                       f'font-weight="bold" fill="{tcol}">{p["code"]}</text>')
            out.append(f'<text x="{cx:.1f}" y="{cy+2.6:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs-0.5:.1f}" '
                       f'fill="{tcol}">{cm(p["dx"])}×{cm(p["dy"])}</text>')
    # overall dims
    out.append(f'<line x1="0" y1="127" x2="244" y2="127" stroke="#4a4234" stroke-width="0.5"/>'
               f'<text x="122" y="131.5" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333">244 cm</text>')
    out.append(f'<line x1="-8" y1="0" x2="-8" y2="122" stroke="#4a4234" stroke-width="0.5"/>'
               f'<text x="-11" y="61" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333" '
               f'transform="rotate(-90 -11 61)">122 cm</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 2) Detailed cut tiles (one per part type, cm dimension lines)
# ----------------------------------------------------------------------------
def part_tile_svg(code):
    furn, name, _label, _th, _note = g.PARTS[code]
    w, h = size_cm(code)
    mx, my = 7.5, 6.5
    W, H = w + 2*mx + 4, h + 2*my + 3.2
    x0, y0 = mx + 2, my
    out = [f'<svg viewBox="0 0 {W:.1f} {H:.1f}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="{code} {name} {cm(g.T18)} cm thick" style="width:100%;height:auto;display:block">']
    # rectangle
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{COL[furn]}" '
               f'fill-opacity="0.88" stroke="{EDGE[furn]}" stroke-width="0.55"/>')
    # top dimension (length)
    dy = y0 - 2.2
    out.append(f'<line x1="{x0:.1f}" y1="{dy:.1f}" x2="{x0+w:.1f}" y2="{dy:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{x0:.1f}" y1="{dy-1.2:.1f}" x2="{x0:.1f}" y2="{dy+1.2:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{x0+w:.1f}" y1="{dy-1.2:.1f}" x2="{x0+w:.1f}" y2="{dy+1.2:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<text x="{x0+w/2:.1f}" y="{dy-1:.1f}" text-anchor="middle" font-family="Arial" font-size="{max(2.6, min(4.2, w/9)):.1f}" font-weight="bold" fill="#222">{cm(int(round(w*10)))} cm</text>')
    # left dimension (width)
    dx = x0 - 2.2
    out.append(f'<line x1="{dx:.1f}" y1="{y0:.1f}" x2="{dx:.1f}" y2="{y0+h:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{dx-1.2:.1f}" y1="{y0:.1f}" x2="{dx+1.2:.1f}" y2="{y0:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{dx-1.2:.1f}" y1="{y0+h:.1f}" x2="{dx+1.2:.1f}" y2="{y0+h:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<text x="{dx-1.2:.1f}" y="{y0+h/2:.1f}" text-anchor="middle" font-family="Arial" font-size="{max(2.6, min(4.2, h/9)):.1f}" font-weight="bold" fill="#222" '
               f'transform="rotate(-90 {dx-1.2:.1f} {y0+h/2:.1f})">{cm(int(round(h*10)))} cm</text>')
    # code + qty inside/below
    fs = max(2.8, min(4.6, min(w, h*2.2)/8))
    txt_col = "#fff" if furn == "Shoe rack" else "#5d4a2e"
    out.append(f'<text x="{x0+w/2:.1f}" y="{y0+h/2+fs*0.38:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs:.1f}" '
               f'font-weight="bold" fill="{txt_col}">{code} ×{g.QTY[code]}</text>')
    # right dimension (length again, bottom) for wide parts clarity is enough; add rotated-on-board marker for BD-08
    if code == "BD-08":
        out.append(f'<text x="{x0+w+2.2:.1f}" y="{y0+h/2:.1f}" text-anchor="middle" font-family="Arial" font-size="2.6" fill="#6b5b3e" '
                   f'transform="rotate(-90 {x0+w+2.2:.1f} {y0+h/2:.1f})">rotated on board</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 3) Furniture hero figures with cm dims (reuse outcome painters)
# ----------------------------------------------------------------------------
def shoe_fig_svg():
    def draw(out):
        ox, oy, s = 45, 560, 0.58
        # Same walnut rack as g._draw_shoe_rack, but NO shoes on the top surface.
        g._shadow(out, ox, oy, s, g.SHOE_W, g.SHOE_D)
        g._extrude(out, ox, oy, s, g.SHOE_W, g.SHOE_D, 0, g.SHOE_H, "#a06a42", "#7f4f30",
                   top_lines_x=(18, g.SHOE_W - 18))
        g._front_rect(out, ox, oy, s, 0, 0, g.SHOE_W, g.SHOE_H, "#8f5c36", "#5f3d22")
        g._front_rect(out, ox, oy, s, 18, g.SH_BOTTOM_Z0 + g.T18, g.SH_IN_W,
                      g.SH_TIER1 + g.SH_TIER2 + g.T18, "#ead9bd", "#b09a76")
        g._front_rect(out, ox, oy, s, 18, 0, g.SH_IN_W, g.SH_BOTTOM_Z0, "#e2d2b2", "#b09a76")
        pair_cols = ("#40506b", "#b3543f", "#77815c", "#8a6a45")
        for base_z in (g.SH_BOTTOM_Z0 + g.T18, g.SH_MID_Z0 + g.T18):   # bottom shelf + middle shelf only
            for cx, col in zip((160, 390, 620, 850), pair_cols):
                g._shoe_pair(out, ox, oy, s, cx, base_z, col)
        g._front_rect(out, ox, oy, s, 0, 0, 18, g.SHOE_H, "#7f4f30", "#5f3d22")
        g._front_rect(out, ox, oy, s, g.SHOE_W - 18, 0, 18, g.SHOE_H, "#7f4f30", "#5f3d22")
        for z0 in (g.SH_BOTTOM_Z0, g.SH_MID_Z0, g.SHOE_H - g.T18):
            g._front_rect(out, ox, oy, s, 18, z0, g.SH_IN_W, 18, "#a06a42", "#5f3d22")
            for dz in (6, 12):
                a = g._scr(18, 0, z0 + dz, ox, oy, s); b = g._scr(g.SHOE_W - 18, 0, z0 + dz, ox, oy, s)
                out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7d522e" stroke-width="1.2" opacity="0.7"/>')
        # overall dims
        a = g._scr(0, 0, 0, ox, oy, s); b = g._scr(g.SHOE_W, 0, 0, ox, oy, s)
        out.append(g.dim_h(a[0], b[0], oy + 46, "100 cm"))
        t1 = g._scr(g.SHOE_W, g.SHOE_D, g.SHOE_H, ox, oy, s)
        out.append(g.dim_v(t1[1], oy, t1[0] + 58, "60 cm"))
        # shelf-size label in the empty band above the top-tier shoes, leader down the gap between pairs (x=505 mm)
        sx, sy = g._scr(505, 0, g.SH_MID_Z0 + g.T18, ox, oy, s)
        out.append(f'<line x1="{sx:.0f}" y1="{sy-4:.0f}" x2="{sx:.0f}" y2="{sy-72:.0f}" stroke="#5f3d22" stroke-width="2"/>')
        out.append(f'<circle cx="{sx:.0f}" cy="{sy-4:.0f}" r="4" fill="#5f3d22"/>')
        out.append(f'<text x="{sx:.0f}" y="{sy-78:.0f}" text-anchor="middle" font-family="Arial" font-size="24" font-weight="bold" fill="#5f3d22">'
                   f'shelf {cm(g.SH_IN_W)} × {cm(g.SH_SHELF_D)}</text>')
    return g.outcome_svg(815, 675, [draw], "Shoe rack 100 by 32 by 60 centimetres")


def bed_fig_svg():
    def draw(out):
        ox, oy, s = 50, 560, 0.72
        g._draw_bedside(out, ox, oy, s)
        a = g._scr(0, 0, 0, ox, oy, s); b = g._scr(g.BED_W, 0, 0, ox, oy, s)
        out.append(g.dim_h(a[0], b[0], oy + 46, "40 cm"))
        t1 = g._scr(g.BED_W, g.BED_D, g.BED_H, ox, oy, s)
        out.append(g.dim_v(t1[1], oy, t1[0] + 58, "50 cm"))
        # drawer front size inside the drawer front, right of knob
        dx, dy = g._scr(285, 0, 62, ox, oy, s)
        out.append(f'<text x="{dx:.0f}" y="{dy:.0f}" text-anchor="middle" font-family="Arial" font-size="19" font-weight="bold" fill="#7a5c2e">'
                   f'{cm(g.BD_FRONT_W)} × {cm(g.BD_FRONT_H)}</text>')
        # cubby label
        kx, ky = g._scr(302, 0, 326, ox, oy, s)
        out.append(f'<text x="{kx:.0f}" y="{ky:.0f}" text-anchor="middle" font-family="Arial" font-size="19" font-weight="bold" fill="#7a5c2e">cubby 18</text>')
    return g.outcome_svg(580, 690, [draw], "Bedside table 40 by 35 by 50 centimetres")


# ----------------------------------------------------------------------------
# 4) Shelf-position stack diagrams (cm)
# ----------------------------------------------------------------------------
def stack_svg(kind):
    if kind == "shoe":
        Wmm, Hmm = g.SHOE_W, g.SHOE_H
        zones = [(0, g.SH_BOTTOM_Z0, "12"), (g.SH_BOTTOM_Z0, g.SH_BOTTOM_Z0+18, "1.8"),
                 (g.SH_BOTTOM_Z0+18, g.SH_MID_Z0, "21.3"), (g.SH_MID_Z0, g.SH_MID_Z0+18, "1.8"),
                 (g.SH_MID_Z0+18, g.SHOE_H-g.T18, "21.3"), (g.SHOE_H-g.T18, g.SHOE_H, "1.8")]
        title = "SHOE SHELVES"
        fills = ["#efe6d4", "#a9743f", "#f3ead9", "#a9743f", "#f3ead9", "#a9743f"]
    else:
        Wmm, Hmm = g.BED_W, g.BED_H
        cf = g.T18 + g.BD_DRAW_CAV_H          # 218 cubby floor underside
        ts = cf + g.T18 + g.BD_CUBBY_H        # 416 top shelf underside
        zones = [(0, 18, "1.8"), (18, 18+g.BD_DRAW_CAV_H, "20 drawer"),
                 (cf, cf+18, "1.8"), (cf+18, ts, "18 cubby"),
                 (ts, ts+18, "1.8"), (ts+18, g.BED_H, "6.6 tray")]
        title = "BEDSIDE · CUBBY + DRAWER"
        fills = ["#c99a63", "#e8d3a8", "#c99a63", "#f3ead9", "#c99a63", "#e2d0ac"]
    w_cm, h_cm = Wmm/10, Hmm/10
    vx, vy = w_cm + 26, h_cm + 14
    out = [f'<svg viewBox="-3 -8 {vx:.0f} {vy:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title} centimetre heights" '
           f'style="width:100%;height:auto;display:block;background:#fff">']
    out.append(f'<text x="{w_cm/2:.1f}" y="-3.5" text-anchor="middle" font-family="Arial" font-size="4.4" font-weight="bold" fill="#333">{title}</text>')
    for (z0, z1, label), fill in zip(zones, fills):
        y_top = h_cm - z1/10
        hh = (z1-z0)/10
        out.append(f'<rect x="0" y="{y_top:.1f}" width="{w_cm:.1f}" height="{hh:.1f}" fill="{fill}" stroke="#8a7350" stroke-width="0.45"/>')
        if hh >= 5:
            out.append(f'<text x="{w_cm/2:.1f}" y="{y_top+hh/2+1.4:.1f}" text-anchor="middle" font-family="Arial" font-size="3.6" font-weight="bold" fill="#5d4a2e">{label}</text>')
        # cumulative height tick on right
        out.append(f'<line x1="{w_cm+1.2:.1f}" y1="{y_top:.1f}" x2="{w_cm+3.4:.1f}" y2="{y_top:.1f}" stroke="#333" stroke-width="0.4"/>')
        out.append(f'<text x="{w_cm+4.2:.1f}" y="{y_top+1.3:.1f}" font-family="Arial" font-size="3.2" fill="#333">{cm(z1)}</text>')
    out.append(f'<rect x="0" y="0" width="{w_cm:.1f}" height="{h_cm:.1f}" fill="none" stroke="#4a4234" stroke-width="0.7"/>')
    out.append(f'<text x="{w_cm/2:.1f}" y="{h_cm+5.2:.1f}" text-anchor="middle" font-family="Arial" font-size="3.8" font-weight="bold" fill="#333">{cm(Wmm)} cm wide</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# HTML (visual-first, minimal text)
# ----------------------------------------------------------------------------
CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0 auto;max-width:1150px;padding:20px 22px 36px;color:#222;background:#faf7f0}
h1{font-size:26px;margin:2px 0 4px;letter-spacing:.4px}
h2{font-size:19px;margin:30px 0 10px;border-bottom:3px solid #a9743f;padding-bottom:5px}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 4px}
.chip{background:#fff;border:2px solid #a9743f;border-radius:999px;padding:7px 16px;font-weight:bold;font-size:16px}
.grid2{display:grid;grid-template-columns:1.35fr 1fr;gap:18px;align-items:start}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.card{background:#fff;border:1px solid #ddd2bd;border-radius:12px;padding:12px}
.cap{text-align:center;font-weight:bold;font-size:15px;margin-top:8px}
.small{font-size:13px;color:#666;text-align:center;margin-top:6px}
@media(max-width:820px){.grid2,.grid3,.grid4{grid-template-columns:1fr 1fr}}
@media print{body{background:#fff} .card{break-inside:avoid}}
"""


def build_html(svg_sheet, svg_shoe_fig, svg_bed_fig, tiles, svg_stack_shoe, svg_stack_bed):
    tile_html = "".join(
        f'<div class="card">{tile}</div>' for code, tile in tiles)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>One Board — Detailed Cuts (cm)</title><style>{CSS}</style></head><body>
<h1>🪚 ONE BOARD · 244 × 122 × 1.8 cm</h1>
<div class="chips">
<span class="chip">👟 Shoe rack · 100 × 32 × 60 cm</span>
<span class="chip">🛏️ Bedside · 40 × 35 × 50 cm</span>
<span class="chip">🧱 All parts 1.8 cm thick</span>
</div>

<h2>👟 SHOE RACK — 100 × 32 × 60 cm</h2>
<div class="card">{svg_shoe_fig}</div>

<h2>🛏️ BEDSIDE — 40 × 35 × 50 cm</h2>
<div class="card">{svg_bed_fig}</div>

<h2>🧱 BOARD — 244 × 122 cm</h2>
<div class="card">{svg_sheet}</div>
<div class="small">① 32 &nbsp; ② 29 &nbsp; ③ 35 &nbsp; ④ 19.4 cm strips</div>

<h2>✂️ DETAILED CUTS — cm</h2>
<div class="grid3">{tile_html}</div>

<h2>📐 HEIGHTS — cm</h2>
<div class="grid2">
<div class="card">{svg_stack_shoe}</div>
<div class="card">{svg_stack_bed}</div>
</div>

<p class="small">300 mm slides · 1 knob · full written plan: <a href="cutting-plan.html">cutting-plan.html</a></p>
</body></html>"""


# ----------------------------------------------------------------------------
# PDF (landscape, minimal text, cm labels)
# ----------------------------------------------------------------------------
def build_pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.pdfgen import canvas as pdfcanvas

    W, H = landscape(A4)
    c = pdfcanvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle("One Board - Detailed Cuts (cm)")
    BROWN = HexColor("#a9743f"); DBROWN = HexColor("#5f3d22")
    LIGHT = HexColor("#e6d3ab"); DLIGHT = HexColor("#8a7350")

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

    def shoe_front(x, yb, s):
        # s = pt per cm; overall 100x60
        rect(x, yb, 100*s, 60*s, "#8f5c36", DBROWN, 1.4)
        rect(x, yb+120/10*s, 100*s, (600-120)/10*s, "#ead9bd", "#b09a76", 0.8)  # open interior + slipper gap bg
        for z0 in (120, 351, 582):
            rect(x+18/10*s, yb+z0/10*s, 964/10*s, 18/10*s, "#a06a42", DBROWN, 1)
        rect(x, yb, 18/10*s, 60*s, "#7f4f30", DBROWN, 1)
        rect(x+982/10*s, yb, 18/10*s, 60*s, "#7f4f30", DBROWN, 1)
        # shoe pairs (toe fronts) - on the two shelves only, none on top
        cols = ["#40506b", "#b3543f", "#77815c", "#8a6a45"]
        for base in (138, 369):
            for i, cx in enumerate((160, 390, 620, 850)):
                for dx in (-52, 52):
                    sx = x + (cx+dx-46)/10*s; sy = yb + base/10*s
                    c.setFillColor(HexColor(cols[i % 4])); c.setStrokeColor(DBROWN)
                    c.roundRect(sx, sy, 92/10*s, 108/10*s, 3*s, stroke=1, fill=1)
                    c.setFillColor(white); c.rect(sx, sy, 92/10*s, 16/10*s, stroke=0, fill=1)
                    c.setFillColor(black)
        dim_h(x, x+100*s, yb-16, "100 cm")
        dim_v(x+100*s+22, yb, yb+60*s, "60 cm")
        # shelf-size label in the empty band above the top-tier shoes; leader down the gap between pairs (505 mm)
        c.setStrokeColor(DBROWN); c.setLineWidth(0.9)
        c.line(x+50.5*s, yb+36.9*s, x+50.5*s, yb+49*s)
        c.circle(x+50.5*s, yb+36.9*s, 1.6, stroke=1, fill=1)
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(x+50*s, yb+52.3*s, "shelf 96.4 × 29 cm")
        c.setFillColor(black)

    def bed_front(x, yb, s):
        rect(x, yb, 40*s, 50*s, "#eadfc6", DLIGHT, 1.4)
        rect(x+18/10*s, yb+434/10*s, 364/10*s, 66/10*s, "#e2d0ac", "#a98f5f", 0.8)   # tray guard zone
        rect(x+18/10*s, yb+236/10*s, 364/10*s, 180/10*s, "#eee3cb", "#b09a76", 0.8)   # cubby
        for z0 in (0, 218, 416):
            rect(x+18/10*s, yb+z0/10*s, 364/10*s, 18/10*s, "#f4ecd8", DLIGHT, 1)
        rect(x, yb, 18/10*s, 50*s, "#e0cda6", DLIGHT, 1)
        rect(x+382/10*s, yb, 18/10*s, 50*s, "#e0cda6", DLIGHT, 1)
        # books in cubby
        for bx, bw, col in ((44, 34, "#40506b"), (84, 27, "#b3543f"), (117, 31, "#77815c")):
            rect(x+bx/10*s, yb+236/10*s, bw/10*s, 150/10*s, col, black, 0.7)
        # inset drawer front + knob/lock
        rect(x+21/10*s, yb+21/10*s, 358/10*s, 194/10*s, "#e6d3ab", DLIGHT, 1.4)
        c.setFillColor(white); c.setStrokeColor(DBROWN)
        c.circle(x+20*s, yb+105/10*s, 17/10*s, stroke=1, fill=1)
        c.setFillColor(HexColor("#b8b0a0")); c.circle(x+20*s, yb+165/10*s, 11/10*s, stroke=1, fill=1)
        c.setFillColor(black); c.setFont("Helvetica-Bold", 9); c.setFillColor(HexColor("#7a5c2e"))
        c.drawCentredString(x+20*s, yb+52/10*s, "35.8 × 19.4")
        c.setFillColor(black)
        dim_h(x, x+40*s, yb-16, "40 cm")
        dim_v(x+40*s+22, yb, yb+50*s, "50 cm")
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(x+20*s, yb+52*s, "BEDSIDE  ·  cubby 18 cm")
        c.setFillColor(black)

    # ---- page 1: furniture fronts
    c.setFont("Helvetica-Bold", 20); c.drawString(36, H-36, "ONE BOARD · 244 × 122 × 1.8 cm")
    shoe_front(50, 150, 3.4)
    bed_front(520, 150, 3.4)
    c.setFont("Helvetica", 10); c.drawCentredString(W/2, 52, "BOTH from ONE 18 mm board · 300 mm slides · 1 knob")
    c.showPage()

    # ---- page 2: board diagram
    c.setFont("Helvetica-Bold", 15); c.drawString(36, H-32, "BOARD — 244 × 122 cm")
    x0, ytop = 52, H-58
    s = (W-110) / 244.0
    y0 = ytop - 122*s
    rect(x0, y0, 244*s, 122*s, "#efe8d8", black, 1.2)
    for st in g.SHEETS_BUILT[0]["strips"]:
        yy = y0 + (122 - (st["y"]+st["width"])/10)*s
        c.setStrokeColor(HexColor("#b9ac93")); c.setDash(4, 3); c.line(x0, yy, x0+244*s, yy); c.setDash()
        c.saveState(); c.translate(x0-14, yy+st["width"]/20*s); c.rotate(90)
        c.setFont("Helvetica-Bold", 11); c.setFillColor(HexColor("#6b5b3e"))
        c.drawCentredString(0, 0, cm(st["width"])); c.restoreState(); c.setFillColor(black)
    for pl_ in g.SHEETS_BUILT[0]["placements"]:
        px = x0 + pl_["x"]/10*s
        py = y0 + (122 - (pl_["y"]+pl_["dy"])/10)*s
        pw, ph = pl_["dx"]/10*s, pl_["dy"]/10*s
        rect(px, py, pw, ph, "#a9743f" if pl_["furniture"] == "Shoe rack" else "#e6d3ab",
             DBROWN if pl_["furniture"] == "Shoe rack" else DLIGHT, 1)
        if pw > 30 and ph > 16:
            c.setFillColor(white if pl_["furniture"] == "Shoe rack" else HexColor("#5d4a2e"))
            if ph < 28:  # thin strip (BD-05 guard): one combined line
                c.setFont("Helvetica-Bold", 9)
                c.drawCentredString(px+pw/2, py+ph/2-3, f'{pl_["code"]} \u00b7 {cm(pl_["dx"])}\u00d7{cm(pl_["dy"])}')
            else:
                c.setFont("Helvetica-Bold", 10)
                c.drawCentredString(px+pw/2, py+ph/2+8, pl_["code"])
                c.setFont("Helvetica", 9)
                c.drawCentredString(px+pw/2, py+ph/2-6, f'{cm(pl_["dx"])}\u00d7{cm(pl_["dy"])}')
            c.setFillColor(black)
    dim_h(x0, x0+244*s, y0-20, "244 cm")
    dim_v(x0-30, y0, y0+122*s, "122 cm")
    c.showPage()

    # ---- page 3: detailed cuts gallery
    c.setFont("Helvetica-Bold", 15); c.drawString(36, H-32, "DETAILED CUTS — cm  ·  all 1.8 cm thick")
    codes = list(g.PARTS.keys())
    cols, cell_w, cell_h = 4, (W-80)/4, 158
    y_top = H-58
    for i, code in enumerate(codes):
        col, row = i % cols, i // cols
        cx0 = 40 + col*cell_w; cy_top = y_top - row*cell_h
        w_cm, h_cm = size_cm(code)
        maxw, maxh = cell_w-46, cell_h-58
        sc = min(maxw/w_cm, maxh/h_cm)
        pw, ph = w_cm*sc, h_cm*sc
        px = cx0 + (cell_w-pw)/2; py = cy_top - 30 - ph
        furn = g.PARTS[code][0]
        rect(px, py, pw, ph, "#a9743f" if furn == "Shoe rack" else "#e6d3ab",
             DBROWN if furn == "Shoe rack" else DLIGHT, 1.2)
        dim_h(px, px+pw, py+ph+8, f"{cm(int(round(w_cm*10)))} cm")
        # vertical dim on left
        lx = px-12
        c.setStrokeColor(black); c.setLineWidth(0.7)
        c.line(lx, py, lx, py+ph); c.line(lx-3, py, lx+3, py); c.line(lx-3, py+ph, lx+3, py+ph)
        c.saveState(); c.translate(lx-9, py+ph/2); c.rotate(90)
        c.setFont("Helvetica-Bold", 9); c.drawCentredString(0, 0, f"{cm(int(round(h_cm*10)))} cm"); c.restoreState()
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(white if furn == "Shoe rack" else HexColor("#5d4a2e"))
        if ph > 22:
            c.drawCentredString(px+pw/2, py+ph/2-4, f"{code} ×{g.QTY[code]}")
        c.setFillColor(black)
    c.showPage()
    c.save()


def main():
    os.makedirs("assets", exist_ok=True)
    svg_sheet = sheet_cm_svg()
    svg_shoe_fig = shoe_fig_svg()
    svg_bed_fig = bed_fig_svg()
    tiles = [(code, part_tile_svg(code)) for code in g.PARTS]
    stack_shoe = stack_svg("shoe")
    stack_bed = stack_svg("bed")
    assets = {"cm-sheet.svg": svg_sheet, "cm-shoe-rack.svg": svg_shoe_fig,
              "cm-bedside.svg": svg_bed_fig, "cm-stack-shoe.svg": stack_shoe,
              "cm-stack-bed.svg": stack_bed}
    for code, tile in tiles:
        assets[f"cm-part-{code}.svg"] = tile
    for name, svg in assets.items():
        with open(os.path.join("assets", name), "w") as f:
            f.write(svg)
    with open("detailed-cuts-cm.html", "w") as f:
        f.write(build_html(svg_sheet, svg_shoe_fig, svg_bed_fig, tiles, stack_shoe, stack_bed))
    build_pdf("detailed-cuts-cm.pdf")
    print("Wrote detailed-cuts-cm.html, detailed-cuts-cm.pdf, assets/cm-*.svg")


if __name__ == "__main__":
    main()
