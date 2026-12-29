#!/usr/bin/env python3
"""
Shoe-only 4-tier rack, visual-first plan in CENTIMETRES (bedside dropped).
Rack: 110 W x 32 D x 100 H cm, 18 mm MDF, ONE board 244 x 122 cm.
Structure: sides to floor + raised bottom shelf (10 cm slipper gap)
+ 3 middle shelves + top panel = 4 shoe rows (16 pairs).
Outputs: shoe4-cuts-cm.html, shoe4-cuts-cm.pdf, assets/sh4-*.svg
"""
import os

import generate_cutting_plan as g

T = 18
W, D, H = 1100, 320, 1000          # mm
IN_W = W - 2 * T                   # 1064 interior width
SHELF_D = 290                      # shelf depth (30 mm front inset, open back)
GAP = 100                          # slipper gap under bottom shelf
TIER = (H - GAP - 5 * T) / 4       # 202.5 mm clear per tier
BOARD_Z0 = [GAP + i * (T + TIER) for i in range(5)]   # undersides: bottom, s2, s3, s4, top

# code -> (name, length mm, width mm, qty)
PARTS4 = {
    "SH4-01": ("Side", 1000, 320, 2),
    "SH4-02": ("Top", 1064, 320, 1),
    "SH4-03": ("Shelf", 1064, 290, 4),
}

# Board layout: rip columns along the 2440 length, every piece rotated 90 deg.
# (column width, piece length, code) ; 5 mm trim, 4 mm kerf between columns.
COLUMNS = [(320, 1000, "SH4-01"), (320, 1000, "SH4-01"),
           (290, 1064, "SH4-03"), (290, 1064, "SH4-03"),
           (290, 1064, "SH4-03"), (290, 1064, "SH4-03"),
           (320, 1064, "SH4-02")]


def cm(mm):
    return "%g" % (mm / 10.0)


def placements():
    pl, x = [], 5
    for wdt, leng, code in COLUMNS:
        pl.append({"code": code, "x": x, "y": 5, "w": wdt, "h": leng})
        x += wdt + 4
    return pl


PLACEMENTS = placements()
WALNUT, WALNUT_E = "#a9743f", "#5f3d22"


# ----------------------------------------------------------------------------
# 1) Board diagram (to scale, cm)
# ----------------------------------------------------------------------------
def sheet_svg():
    out = ['<svg viewBox="-16 -9 276 140" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="One board cutting layout for the 4 tier shoe rack, centimetres" '
           'style="width:100%;height:auto;display:block;background:#f3efe8">']
    # column separators (dashed, at kerf centres)
    bounds = [5] + [p["x"] + p["w"] + 2 for p in PLACEMENTS[:-1]]
    for b in bounds:
        out.append(f'<line x1="{b/10:.1f}" y1="0" x2="{b/10:.1f}" y2="122" stroke="#b9ac93" stroke-width="0.35" stroke-dasharray="2 1.4"/>')
    out.append('<rect x="0" y="0" width="244" height="122" fill="#efe8d8" stroke="#4a4234" stroke-width="0.7"/>')
    out.append('<rect x="0.5" y="0.5" width="243" height="121" fill="none" stroke="#a99a7f" stroke-width="0.35" stroke-dasharray="2 1.2"/>')
    for p in PLACEMENTS:
        x, y, w, h = p["x"]/10, p["y"]/10, p["w"]/10, p["h"]/10
        _nm, L, Wd, _q = PARTS4[p["code"]]
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{WALNUT}" '
                   f'fill-opacity="0.92" stroke="#3c3428" stroke-width="0.45"/>')
        cx, cy = x + w/2, y + h/2
        out.append(f'<text x="{cx:.1f}" y="{cy-0.4:.1f}" text-anchor="middle" font-family="Arial" font-size="3.6" '
                   f'font-weight="bold" fill="#fff">{p["code"]}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy+2.8:.1f}" text-anchor="middle" font-family="Arial" font-size="3.1" '
                   f'fill="#fff">{cm(L)}×{cm(Wd)}</text>')
        # column width label in the free band under the piece
        out.append(f'<text x="{cx:.1f}" y="116" text-anchor="middle" font-family="Arial" font-size="3.2" '
                   f'font-weight="bold" fill="#6b5b3e">{cm(p["w"])}</text>')
    out.append(f'<line x1="0" y1="127" x2="244" y2="127" stroke="#4a4234" stroke-width="0.5"/>'
               f'<text x="122" y="131.5" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333">244 cm</text>')
    out.append(f'<line x1="-8" y1="0" x2="-8" y2="122" stroke="#4a4234" stroke-width="0.5"/>'
               f'<text x="-11" y="61" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333" '
               f'transform="rotate(-90 -11 61)">122 cm</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 2) Detailed cut tiles (cm dimension lines)
# ----------------------------------------------------------------------------
def part_tile_svg(code):
    name, Lmm, Wmm, qty = PARTS4[code]
    w, h = Lmm / 10.0, Wmm / 10.0
    mx, my = 7.5, 6.5
    Wd, Ht = w + 2*mx + 4, h + 2*my + 3.2
    x0, y0 = mx + 2, my
    out = [f'<svg viewBox="0 0 {Wd:.1f} {Ht:.1f}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="{code} {name} {cm(T)} cm thick" style="width:100%;height:auto;display:block">']
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{WALNUT}" '
               f'fill-opacity="0.9" stroke="{WALNUT_E}" stroke-width="0.55"/>')
    dy = y0 - 2.2
    out.append(f'<line x1="{x0:.1f}" y1="{dy:.1f}" x2="{x0+w:.1f}" y2="{dy:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{x0:.1f}" y1="{dy-1.2:.1f}" x2="{x0:.1f}" y2="{dy+1.2:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{x0+w:.1f}" y1="{dy-1.2:.1f}" x2="{x0+w:.1f}" y2="{dy+1.2:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<text x="{x0+w/2:.1f}" y="{dy-1:.1f}" text-anchor="middle" font-family="Arial" font-size="{max(2.6, min(4.2, w/9)):.1f}" font-weight="bold" fill="#222">{cm(Lmm)} cm</text>')
    dx = x0 - 2.2
    out.append(f'<line x1="{dx:.1f}" y1="{y0:.1f}" x2="{dx:.1f}" y2="{y0+h:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{dx-1.2:.1f}" y1="{y0:.1f}" x2="{dx+1.2:.1f}" y2="{y0:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="{dx-1.2:.1f}" y1="{y0+h:.1f}" x2="{dx+1.2:.1f}" y2="{y0+h:.1f}" stroke="#333" stroke-width="0.4"/>'
               f'<text x="{dx-1.2:.1f}" y="{y0+h/2:.1f}" text-anchor="middle" font-family="Arial" font-size="{max(2.6, min(4.2, h/9)):.1f}" font-weight="bold" fill="#222" '
               f'transform="rotate(-90 {dx-1.2:.1f} {y0+h/2:.1f})">{cm(Wmm)} cm</text>')
    fs = max(2.8, min(4.6, min(w, h*2.2)/8))
    out.append(f'<text x="{x0+w/2:.1f}" y="{y0+h/2+fs*0.38:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs:.1f}" '
               f'font-weight="bold" fill="#fff">{code} ×{qty}</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 3) Illustrated 4-tier rack (oblique, to scale, cm dims)
# ----------------------------------------------------------------------------
def rack_fig_svg():
    def draw(out):
        ox, oy, s = 50, 665, 0.52
        g._shadow(out, ox, oy, s, W, D)
        g._extrude(out, ox, oy, s, W, D, 0, H, "#a06a42", "#7f4f30", top_lines_x=(18, W-18))
        g._front_rect(out, ox, oy, s, 0, 0, W, H, "#8f5c36", "#5f3d22")                    # carcass front
        g._front_rect(out, ox, oy, s, 18, BOARD_Z0[0]+T, IN_W, BOARD_Z0[4]-(BOARD_Z0[0]+T),
                      "#ead9bd", "#b09a76")                                                  # wall through open back
        g._front_rect(out, ox, oy, s, 18, 0, IN_W, GAP, "#e2d2b2", "#b09a76")                # slipper gap
        pair_cols = ("#40506b", "#b3543f", "#77815c", "#8a6a45")
        for b in range(4):                                                                   # 4 rows of shoes
            for cx, col in zip((165, 435, 705, 975), pair_cols):
                g._shoe_pair(out, ox, oy, s, cx, BOARD_Z0[b] + T, col)
        for cx in (300, 800):                                                                # slippers in the gap
            for dx in (-52, 52):
                g._front_rect(out, ox, oy, s, cx+dx-48, 0, 96, 44, "#d9c6a8", "#8a7350", 2.2, rx=20)
                g._front_rect(out, ox, oy, s, cx+dx-48, 0, 96, 16, "#f6f1e6", "#8a7350", 1.8)
        g._front_rect(out, ox, oy, s, 0, 0, 18, H, "#7f4f30", "#5f3d22")                     # side front edges
        g._front_rect(out, ox, oy, s, W-18, 0, 18, H, "#7f4f30", "#5f3d22")
        for z0 in BOARD_Z0:                                                                  # board front edges
            g._front_rect(out, ox, oy, s, 18, z0, IN_W, 18, "#a06a42", "#5f3d22")
            for dz in (6, 12):
                a = g._scr(18, 0, z0+dz, ox, oy, s); b = g._scr(W-18, 0, z0+dz, ox, oy, s)
                out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7d522e" stroke-width="1.2" opacity="0.7"/>')
        a = g._scr(0, 0, 0, ox, oy, s); b = g._scr(W, 0, 0, ox, oy, s)
        out.append(g.dim_h(a[0], b[0], oy + 48, "110 cm"))
        t1 = g._scr(W, D, H, ox, oy, s)
        out.append(g.dim_v(t1[1], oy, t1[0] + 58, "100 cm"))
        # shelf label in tier above shelf 3, leader down the gap between pairs (x=572 mm)
        sx, sy = g._scr(572, 0, BOARD_Z0[2] + T, ox, oy, s)
        out.append(f'<line x1="{sx:.0f}" y1="{sy-4:.0f}" x2="{sx:.0f}" y2="{sy-72:.0f}" stroke="#5f3d22" stroke-width="2"/>')
        out.append(f'<circle cx="{sx:.0f}" cy="{sy-4:.0f}" r="4" fill="#5f3d22"/>')
        out.append(f'<text x="{sx:.0f}" y="{sy-78:.0f}" text-anchor="middle" font-family="Arial" font-size="24" font-weight="bold" fill="#5f3d22">'
                   f'shelf {cm(IN_W)} × {cm(SHELF_D)}</text>')
    return g.outcome_svg(880, 785, [draw], "Four tier shoe rack 110 by 32 by 100 centimetres")


# ----------------------------------------------------------------------------
# 4) Height stack (cm)
# ----------------------------------------------------------------------------
def stack_svg():
    zones = [(0, GAP, "10 slippers"), (GAP, GAP+T, "1.8")]
    z = GAP + T
    for _i in range(3):
        zones.append((z, z+TIER, cm(TIER)))
        zones.append((z+TIER, z+TIER+T, "1.8"))
        z += TIER + T
    zones.append((z, z+TIER, cm(TIER)))
    zones.append((z+TIER, H, "1.8 top"))
    w_cm, h_cm = W/10, H/10
    vx, vy = w_cm + 30, h_cm + 15
    out = [f'<svg viewBox="-3 -8 {vx:.0f} {vy:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Shoe rack tier heights in centimetres" style="width:100%;height:auto;display:block;background:#fff">']
    out.append(f'<text x="{w_cm/2:.1f}" y="-3.5" text-anchor="middle" font-family="Arial" font-size="4.4" font-weight="bold" fill="#333">4 TIERS</text>')
    fills = ["#efe6d4", "#a9743f"] * 5
    for (z0, z1, label), fill in zip(zones, fills):
        y_top = h_cm - z1/10
        hh = (z1-z0)/10
        out.append(f'<rect x="0" y="{y_top:.1f}" width="{w_cm:.1f}" height="{hh:.1f}" fill="{fill}" stroke="#8a7350" stroke-width="0.45"/>')
        if hh >= 5:
            out.append(f'<text x="{w_cm/2:.1f}" y="{y_top+hh/2+1.4:.1f}" text-anchor="middle" font-family="Arial" font-size="3.6" font-weight="bold" fill="#5d4a2e">{label}</text>')
        out.append(f'<line x1="{w_cm+1.2:.1f}" y1="{y_top:.1f}" x2="{w_cm+3.4:.1f}" y2="{y_top:.1f}" stroke="#333" stroke-width="0.4"/>')
        out.append(f'<text x="{w_cm+4.2:.1f}" y="{y_top+1.3:.1f}" font-family="Arial" font-size="3.2" fill="#333">{cm(z1)}</text>')
    out.append(f'<rect x="0" y="0" width="{w_cm:.1f}" height="{h_cm:.1f}" fill="none" stroke="#4a4234" stroke-width="0.7"/>')
    out.append(f'<text x="{w_cm/2:.1f}" y="{h_cm+5.2:.1f}" text-anchor="middle" font-family="Arial" font-size="3.8" font-weight="bold" fill="#333">{cm(W)} cm wide</text>')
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
.grid2{display:grid;grid-template-columns:1fr 1.35fr;gap:18px;align-items:start}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.card{background:#fff;border:1px solid #ddd2bd;border-radius:12px;padding:12px}
.big{font-size:44px;font-weight:bold;text-align:center;color:#5f3d22;margin:14px 0 2px}
.small{font-size:13px;color:#666;text-align:center;margin-top:6px}
@media(max-width:820px){.grid2,.grid3{grid-template-columns:1fr}}
@media print{body{background:#fff} .card{break-inside:avoid}}
"""


def build_html(svg_sheet, svg_fig, tiles, svg_stack):
    tile_html = "".join(f'<div class="card">{t}</div>' for _c, t in tiles)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shoe Rack 4-Tier — Detailed Cuts (cm)</title><style>{CSS}</style></head><body>
<h1>👟 SHOE RACK 4-TIER · 110 × 32 × 100 cm</h1>
<div class="chips">
<span class="chip">🧱 ONE board · 244 × 122 × 1.8 cm</span>
<span class="chip">👟 4 rows · 16 pairs + slippers</span>
<span class="chip">🛏️ Bedside dropped ✂️</span>
</div>

<h2>🎨 YOUR DESIGN</h2>
<div class="grid2">
<div class="card"><img src="assets/proposal-shoe4.jpg" alt="Chosen 4-tier walnut shoe rack design" style="width:100%;border-radius:8px;display:block"></div>
<div class="card">{svg_fig}</div>
</div>

<h2>🧱 BOARD — 244 × 122 cm</h2>
<div class="card">{svg_sheet}</div>
<div class="small">rip widths: 32 · 32 · 29 · 29 · 29 · 29 · 32 cm</div>

<h2>✂️ DETAILED CUTS — cm</h2>
<div class="grid3">{tile_html}</div>

<h2>📐 HEIGHTS — cm</h2>
<div class="grid2">
<div class="card">{svg_stack}</div>
<div class="card"><div class="big">16 pairs</div><div class="small">4 pairs × 4 rows</div>
<div class="big" style="margin-top:26px">10 cm</div><div class="small">slipper gap under bottom shelf</div>
<div class="big" style="margin-top:26px">20.25 cm</div><div class="small">clear height per row</div></div>
</div>

<p class="small">Open back · screws + glue · wall strap · all parts 1.8 cm thick</p>
</body></html>"""


# ----------------------------------------------------------------------------
# PDF (landscape, cm labels)
# ----------------------------------------------------------------------------
def build_pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as pdfcanvas

    Wp, Hp = landscape(A4)
    c = pdfcanvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle("Shoe Rack 4-Tier - Detailed Cuts (cm)")
    BROWN = HexColor("#a9743f"); DBROWN = HexColor("#5f3d22")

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

    def rack_front(x, yb, s):
        rect(x, yb, 110*s, 100*s, "#8f5c36", DBROWN, 1.4)
        rect(x+1.8*s, yb+10*s, 106.4*s, 88.2*s, "#ead9bd", HexColor("#b09a76"), 0.8)
        rect(x+1.8*s, yb, 106.4*s, 10*s, "#e2d2b2", HexColor("#b09a76"), 0.8)  # slipper gap
        for z0 in BOARD_Z0:
            rect(x+1.8*s, yb+z0/10*s, 106.4*s, 1.8*s, "#a06a42", DBROWN, 1)
        rect(x, yb, 1.8*s, 100*s, "#7f4f30", DBROWN, 1)
        rect(x+108.2*s, yb, 1.8*s, 100*s, "#7f4f30", DBROWN, 1)
        cols = ["#40506b", "#b3543f", "#77815c", "#8a6a45"]
        for b in range(4):
            base = (BOARD_Z0[b]+T)/10
            for i, cxm in enumerate((165, 435, 705, 975)):
                for dx in (-52, 52):
                    sx = x + (cxm+dx-46)/10*s; sy = yb + base*s
                    c.setFillColor(HexColor(cols[i])); c.setStrokeColor(DBROWN)
                    c.roundRect(sx, sy, 9.2*s, 10.8*s, 0.9*s, stroke=1, fill=1)
                    c.setFillColor(white); c.rect(sx, sy, 9.2*s, 1.6*s, stroke=0, fill=1)
                    c.setFillColor(black)
        for cxm in (300, 800):  # slippers
            for dx in (-52, 52):
                sx = x + (cxm+dx-48)/10*s
                c.setFillColor(HexColor("#d9c6a8")); c.setStrokeColor(HexColor("#8a7350"))
                c.roundRect(sx, yb, 9.6*s, 4.4*s, 1.2*s, stroke=1, fill=1)
                c.setFillColor(black)
        dim_h(x, x+110*s, yb-16, "110 cm")
        dim_v(x+110*s+22, yb, yb+100*s, "100 cm")
        # shelf label in top row's empty band; leader down gap between pairs (572 mm)
        c.setStrokeColor(DBROWN); c.setLineWidth(0.9)
        c.line(x+57.2*s, yb+(BOARD_Z0[3]+T)/10*s, x+57.2*s, yb+89*s)
        c.circle(x+57.2*s, yb+(BOARD_Z0[3]+T)/10*s, 1.6, stroke=1, fill=1)
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(x+55*s, yb+93.5*s, "shelf 106.4 × 29 cm")
        c.setFillColor(black)

    # page 1: design photo (your pick) + front drawing
    c.setFont("Helvetica-Bold", 18)
    c.drawString(36, Hp-34, "SHOE RACK 4-TIER · 110 × 32 × 100 cm · ONE board 244 × 122 × 1.8 cm")
    rack_front(46, 112, 3.35)
    try:
        img = ImageReader("assets/proposal-shoe4.jpg")
        iw, ih = img.getSize()
        sc = min(270/iw, 360/ih)
        pw, ph = iw*sc, ih*sc
        c.drawImage(img, 560+(270-pw)/2, 96+(360-ph)/2, pw, ph, preserveAspectRatio=True, mask='auto')
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(560+135, 74, "your pick")
        c.setFillColor(black)
    except Exception:
        pass
    c.setFont("Helvetica", 10); c.drawCentredString(Wp/2, 44, "16 pairs · slippers under bottom shelf · open back")
    c.showPage()

    # page 2: board diagram
    c.setFont("Helvetica-Bold", 15); c.drawString(36, Hp-32, "BOARD — 244 × 122 cm · shoe only")
    x0, ytop = 52, Hp-58
    s = (Wp-110) / 244.0
    y0 = ytop - 122*s
    rect(x0, y0, 244*s, 122*s, "#efe8d8", black, 1.2)
    for p in PLACEMENTS:
        px = x0 + p["x"]/10*s
        py = y0 + (122 - (p["y"]+p["h"])/10)*s
        pw, ph = p["w"]/10*s, p["h"]/10*s
        rect(px, py, pw, ph, "#a9743f", DBROWN, 1)
        _nm, L, Wd, _q = PARTS4[p["code"]]
        c.setFont("Helvetica-Bold", 10); c.setFillColor(white)
        c.drawCentredString(px+pw/2, py+ph/2+8, p["code"])
        c.setFont("Helvetica", 9)
        c.drawCentredString(px+pw/2, py+ph/2-6, f'{cm(L)}×{cm(Wd)}')
        c.setFillColor(black)
        c.setFont("Helvetica-Bold", 9); c.setFillColor(HexColor("#6b5b3e"))
        c.drawCentredString(px+pw/2, y0+8, cm(p["w"]))
        c.setFillColor(black)
    dim_h(x0, x0+244*s, y0-20, "244 cm")
    dim_v(x0-30, y0, y0+122*s, "122 cm")
    c.showPage()

    # page 3: detailed cuts
    c.setFont("Helvetica-Bold", 15); c.drawString(36, Hp-32, "DETAILED CUTS — cm  ·  all 1.8 cm thick")
    codes = list(PARTS4.keys())
    cols, cell_w, cell_h = 3, (Wp-80)/3, 400
    y_top = Hp-70
    for i, code in enumerate(codes):
        _nm, Lmm, Wmm, qty = PARTS4[code]
        w_cm, h_cm = Wmm/10, Lmm/10  # portrait tiles fill the page
        cx0 = 40 + i*cell_w; cy_top = y_top
        maxw, maxh = cell_w-60, cell_h-110
        sc = min(maxw/w_cm, maxh/h_cm)
        pw, ph = w_cm*sc, h_cm*sc
        px = cx0 + (cell_w-pw)/2; py = cy_top - 40 - ph
        rect(px, py, pw, ph, "#a9743f", DBROWN, 1.2)
        dim_h(px, px+pw, py+ph+8, f"{cm(Wmm)} cm")
        lx = px-12
        c.setStrokeColor(black); c.setLineWidth(0.7)
        c.line(lx, py, lx, py+ph); c.line(lx-3, py, lx+3, py); c.line(lx-3, py+ph, lx+3, py+ph)
        c.saveState(); c.translate(lx-9, py+ph/2); c.rotate(90)
        c.setFont("Helvetica-Bold", 9); c.drawCentredString(0, 0, f"{cm(Lmm)} cm"); c.restoreState()
        c.setFont("Helvetica-Bold", 12); c.setFillColor(white)
        c.drawCentredString(px+pw/2, py+ph/2-4, f"{code} ×{qty}")
        c.setFillColor(black)
    c.showPage()
    c.save()


def main():
    os.makedirs("assets", exist_ok=True)
    svg_sheet = sheet_svg()
    svg_fig = rack_fig_svg()
    tiles = [(code, part_tile_svg(code)) for code in PARTS4]
    svg_stack = stack_svg()
    assets = {"sh4-sheet.svg": svg_sheet, "sh4-rack.svg": svg_fig, "sh4-stack.svg": svg_stack}
    for code, tile in tiles:
        assets[f"sh4-part-{code}.svg"] = tile
    for name, svg in assets.items():
        with open(os.path.join("assets", name), "w") as f:
            f.write(svg)
    with open("shoe4-cuts-cm.html", "w") as f:
        f.write(build_html(svg_sheet, svg_fig, tiles, svg_stack))
    build_pdf("shoe4-cuts-cm.pdf")
    print("Wrote shoe4-cuts-cm.html, shoe4-cuts-cm.pdf, assets/sh4-*.svg")
    print("Board layout end x (last col):", PLACEMENTS[-1]["x"] + PLACEMENTS[-1]["w"], "mm of 2440")


if __name__ == "__main__":
    main()
