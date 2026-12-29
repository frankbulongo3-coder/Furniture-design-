#!/usr/bin/env python3
"""
PROFESSIONAL shoe rack (4-tier, twin-bay), cm-first visual plan.
Engineered spec (mm internal):
  Carcass 1040 W x 330 D, sides to floor, top cap 1064x342 on top (12 mm overhangs).
  Overall incl. cap + 6 mm surface back: 1064 x 336 x 970.
  Twin-bay: centre divider halves shelf span to 493 mm (sag ~1/17 of full span).
  Vertical stack (mm): niche 90 | board 18 | boot row 230 | 18 | 190 | 18 | 190 | 18 | 180 | cap 18 = 970.
  Back panel 6 mm (separate sheet) = shear diaphragm (anti-racking). Anti-tip wall fixings mandatory.
  Sheet: ONE 18 mm MR-MDF 2440x1220, kerf 3.2, trim 5, MaxRects-nested (84.6% net).
Outputs: shoe4-cuts-cm.html (overwrite), shoe4-cuts-cm.pdf, assets/pro-*.svg
"""
import os

import generate_cutting_plan as g

T = 18
W, D = 1040, 330                    # carcass width/depth (mm)
H_SIDE = 952                        # side height; cap sits on top -> overall 970
CAP_W, CAP_D = 1064, 342
IN_W = W - 2 * T                    # 1004 between sides
BAY = (IN_W - T) // 2               # 493 shelf span per bay
SHELF_D = 300                       # front inset 30 behind side fronts
NICHE = 90
ROWS = [230, 190, 190, 180]         # boot row first
BOARD_Z0 = [NICHE]
for r in ROWS[:-1]:
    BOARD_Z0.append(BOARD_Z0[-1] + T + r)   # undersides: 90, 338, 546, 754
DIV_X = 18 + BAY                    # divider left face = 511
DIV_H = H_SIDE - (NICHE + T)        # 844, bottom-shelf top -> cap underside

# code -> (name, length mm, width mm, qty, thickness mm)
PARTS = {
    "SH4-01": ("Side", 952, 330, 2, 18),
    "SH4-02": ("Top cap", 1064, 342, 1, 18),
    "SH4-03": ("Shelf", 493, 300, 8, 18),
    "SH4-04": ("Divider", 844, 300, 1, 18),
    "SH4-05": ("Rear rail", 1004, 90, 1, 18),
    "SH4-06": ("Back panel", 1040, 952, 1, 6),
}
# Optimised nesting on 2440x1220 (usable 2430x1210 after 5 mm trim), x,y = usable coords.
PLACEMENTS = [
    ("SH4-01", 345, 0, 330, 952), ("SH4-01", 678, 0, 330, 952),
    ("SH4-02", 0, 0, 342, 1064),
    ("SH4-04", 1012, 0, 300, 844),
    ("SH4-03", 1315, 0, 300, 493), ("SH4-03", 1618, 0, 300, 493),
    ("SH4-03", 1921, 0, 493, 300), ("SH4-03", 1921, 303, 493, 300),
    ("SH4-03", 1315, 496, 493, 300), ("SH4-03", 1811, 606, 300, 493),
    ("SH4-03", 2114, 606, 300, 493), ("SH4-03", 1012, 847, 493, 300),
    ("SH4-05", 0, 1067, 1004, 90),
]
WALNUT, WALNUT_E = "#a9743f", "#5f3d22"
BACK_FILL = "#d8c49a"


def cm(mm):
    return "%g" % (mm / 10.0)


def check_placements():
    for i, a in enumerate(PLACEMENTS):
        assert a[1] + a[3] <= 2430 and a[2] + a[4] <= 1210, a
        for b in PLACEMENTS[i+1:]:
            overlap = not (a[1] >= b[1]+b[3] or b[1] >= a[1]+a[3] or
                           a[2] >= b[2]+b[4] or b[2] >= a[2]+a[4])
            assert not overlap, (a, b)
    print("nesting check OK: no overlaps, within trimmed sheet")


# ----------------------------------------------------------------------------
# 1) Board nesting diagram (18 mm) + 6 mm back sheet
# ----------------------------------------------------------------------------
def sheet_svg():
    out = ['<svg viewBox="-16 -9 276 140" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="Optimised nesting layout on one 18 mm board, centimetres" '
           'style="width:100%;height:auto;display:block;background:#f3efe8">']
    out.append('<rect x="0" y="0" width="244" height="122" fill="#efe8d8" stroke="#4a4234" stroke-width="0.7"/>')
    out.append('<rect x="0.5" y="0.5" width="243" height="121" fill="none" stroke="#a99a7f" stroke-width="0.35" stroke-dasharray="2 1.2"/>')
    for code, x, y, w, h in PLACEMENTS:
        X, Y, Wd, Ht = (x+5)/10, (y+5)/10, w/10, h/10
        _n, L, Wdt, _q, _t = PARTS[code]
        out.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" fill="{WALNUT}" '
                   f'fill-opacity="0.92" stroke="#3c3428" stroke-width="0.45"/>')
        cx, cy = X + Wd/2, Y + Ht/2
        fs = 3.4 if min(Wd, Ht) >= 29 else 2.7
        out.append(f'<text x="{cx:.1f}" y="{cy-0.4:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs}" '
                   f'font-weight="bold" fill="#fff">{code}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy+2.7:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs-0.4:.1f}" '
                   f'fill="#fff">{cm(L)}×{cm(Wdt)}</text>')
    out.append('<line x1="0" y1="127" x2="244" y2="127" stroke="#4a4234" stroke-width="0.5"/>'
               '<text x="122" y="131.5" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333">244 cm</text>')
    out.append('<line x1="-8" y1="0" x2="-8" y2="122" stroke="#4a4234" stroke-width="0.5"/>'
               '<text x="-11" y="61" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333" '
               'transform="rotate(-90 -11 61)">122 cm</text>')
    out.append('</svg>')
    return "\n".join(out)


def back_sheet_svg():
    # 6 mm sheet 122x122 (half sheet), panel 104x95.2
    out = ['<svg viewBox="-8 -8 138 138" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="6 mm back panel cut from a 122 by 122 sheet, centimetres" '
           'style="width:100%;height:auto;display:block;background:#f3efe8">']
    out.append('<rect x="0" y="0" width="122" height="122" fill="#efe8d8" stroke="#4a4234" stroke-width="0.7"/>')
    out.append(f'<rect x="9" y="13.4" width="104" height="95.2" fill="{BACK_FILL}" stroke="#8a7350" stroke-width="0.6"/>')
    out.append('<text x="61" y="58" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#5d4a2e">SH4-06</text>')
    out.append('<text x="61" y="64.5" text-anchor="middle" font-family="Arial" font-size="3.4" fill="#5d4a2e">104 × 95.2 × 0.6</text>')
    out.append('<text x="61" y="130" text-anchor="middle" font-family="Arial" font-size="3.6" font-weight="bold" fill="#333">6 mm sheet 122 × 122</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 2) Cut tiles (cm dimension lines; back panel hatched = 6 mm)
# ----------------------------------------------------------------------------
def tile_svg(code):
    name, Lmm, Wmm, qty, th = PARTS[code]
    w, h = Lmm/10, Wmm/10
    mx, my = 7.5, 6.5
    Wd, Ht = w + 2*mx + 4, h + 2*my + 3.2
    x0, y0 = mx + 2, my
    is_back = code == "SH4-06"
    fill = BACK_FILL if is_back else WALNUT
    dash = ' stroke-dasharray="2.2 1.4"' if is_back else ""
    tcol = "#5d4a2e" if is_back else "#fff"
    out = [f'<svg viewBox="0 0 {Wd:.1f} {Ht:.1f}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="{code} {name} {cm(th)} cm thick" style="width:100%;height:auto;display:block">']
    if is_back:
        out.append('<defs><pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse">'
                   '<path d="M0 4 L4 0" stroke="#b39a68" stroke-width="0.5"/></pattern></defs>')
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" '
               f'fill-opacity="0.92" stroke="{WALNUT_E}" stroke-width="0.55"{dash}/>')
    if is_back:
        out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#hatch)"/>')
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
    fs = max(2.6, min(4.4, min(w, h*2.2)/8))
    out.append(f'<text x="{x0+w/2:.1f}" y="{y0+h/2+fs*0.38:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs:.1f}" '
               f'font-weight="bold" fill="{tcol}">{code} ×{qty}</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 3) Illustrated twin-bay rack (oblique, to scale)
# ----------------------------------------------------------------------------
def rack_fig_svg():
    def draw(out):
        ox, oy, s = 50, 665, 0.52
        g._shadow(out, ox, oy, s, W, D)
        g._extrude(out, ox, oy, s, W, D, 0, H_SIDE, "#a06a42", "#7f4f30", top_lines_x=(18, W-18))
        g._front_rect(out, ox, oy, s, 0, 0, W, H_SIDE, "#8f5c36", "#5f3d22")
        g._front_rect(out, ox, oy, s, 18, NICHE+T, IN_W, H_SIDE-(NICHE+T), "#ead9bd", "#b09a76")
        g._front_rect(out, ox, oy, s, 18, 0, IN_W, NICHE, "#e2d2b2", "#b09a76")            # slipper niche
        pair_cols = ("#40506b", "#b3543f", "#77815c", "#8a6a45")
        for b in range(4):
            for cx, col in zip((150, 395, 650, 895), pair_cols):                          # 2 pairs per bay
                g._shoe_pair(out, ox, oy, s, cx, BOARD_Z0[b] + T, col)
        for cx in (300, 800):                                                             # slippers
            for dx in (-52, 52):
                g._front_rect(out, ox, oy, s, cx+dx-48, 0, 96, 44, "#d9c6a8", "#8a7350", 2.2, rx=20)
                g._front_rect(out, ox, oy, s, cx+dx-48, 0, 96, 16, "#f6f1e6", "#8a7350", 1.8)
        g._front_rect(out, ox, oy, s, DIV_X, NICHE+T, T, DIV_H, "#7f4f30", "#5f3d22")      # divider front edge
        g._front_rect(out, ox, oy, s, 0, 0, 18, H_SIDE, "#7f4f30", "#5f3d22")              # side front edges
        g._front_rect(out, ox, oy, s, W-18, 0, 18, H_SIDE, "#7f4f30", "#5f3d22")
        for z0 in BOARD_Z0:                                                               # shelf front edges (per bay)
            for bx in (18, DIV_X+T):
                g._front_rect(out, ox, oy, s, bx, z0, BAY, 18, "#a06a42", "#5f3d22")
        # top cap with 12 mm overhangs: extrude shifted by (-12,-12)mm so its front/sides overhang
        g._extrude(out, ox-17.76*s, oy-2.88*s, s, CAP_W, CAP_D, H_SIDE, H_SIDE+T, "#a06a42", "#7f4f30")
        g._front_rect(out, ox, oy, s, -12, H_SIDE, CAP_W, T, "#8f5c36", "#5f3d22")
        a = g._scr(-12, 0, 0, ox, oy, s); b = g._scr(W+12, 0, 0, ox, oy, s)
        out.append(g.dim_h(a[0], b[0], oy + 48, "106.4 cm"))
        t1 = g._scr(W+12, D, H_SIDE+T, ox, oy, s)
        out.append(g.dim_v(t1[1], oy, t1[0] + 58, "97 cm"))
        # shelf label: shelf 3, left bay gap between pairs (x=272 mm)
        sx, sy = g._scr(272, 0, BOARD_Z0[2] + T, ox, oy, s)
        out.append(f'<line x1="{sx:.0f}" y1="{sy-4:.0f}" x2="{sx:.0f}" y2="{sy-72:.0f}" stroke="#5f3d22" stroke-width="2"/>')
        out.append(f'<circle cx="{sx:.0f}" cy="{sy-4:.0f}" r="4" fill="#5f3d22"/>')
        out.append(f'<text x="{sx:.0f}" y="{sy-78:.0f}" text-anchor="middle" font-family="Arial" font-size="24" font-weight="bold" fill="#5f3d22">'
                   f'shelf {cm(BAY)} × {cm(SHELF_D)}</text>')
    return g.outcome_svg(880, 785, [draw], "Twin bay four tier shoe rack 106.4 by 33.6 by 97 centimetres")


# ----------------------------------------------------------------------------
# 4) Side section (depth x height, cm)
# ----------------------------------------------------------------------------
def section_svg():
    H = 97.0
    def Y(z): return H - z
    out = ['<svg viewBox="-7 -4 59 112" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="Side section of shoe rack in centimetres" style="width:100%;height:auto;display:block;background:#fff">']
    # cap (front overhang 1.2 at left)
    out.append(f'<rect x="-1.2" y="{Y(97):.1f}" width="34.2" height="1.8" fill="#a06a42" stroke="#5f3d22" stroke-width="0.45"/>')
    # back panel 0.6 surface mounted (x 33..33.6), z 0..95.2 (below cap)
    out.append(f'<rect x="33" y="{Y(95.2):.1f}" width="0.6" height="95.2" fill="#b08d5f" stroke="#8a7350" stroke-width="0.3"/>')
    # shelf boards z0 undersides: 9, 33.8, 54.6, 75.4 ; front inset 3 -> x 3..33
    for z0 in (9, 33.8, 54.6, 75.4):
        out.append(f'<rect x="3" y="{Y(z0+1.8):.1f}" width="30" height="1.8" fill="#a06a42" stroke="#5f3d22" stroke-width="0.4"/>')
    # rear rail block at back under bottom shelf (x 31.2..33, z 0..9)
    out.append(f'<rect x="31.2" y="{Y(9):.1f}" width="1.8" height="9" fill="#7f4f30" stroke="#5f3d22" stroke-width="0.4"/>')
    # shoes (side profile wedges) on each shelf top + slippers in niche
    def shoe(zbase, boot=False):
        prof = [(4.5, 0), (30, 0), (30, 4 if boot else 2.5), (24, 10 if boot else 6), (16, 13 if boot else 7.5),
                (8, 9 if boot else 6), (4.5, 6 if boot else 4)]
        pts = " ".join(f"{x:.1f},{Y(zbase+dz):.1f}" for x, dz in prof)
        return f'<polygon points="{pts}" fill="#d9c6a8" stroke="#8a7350" stroke-width="0.45"/>'
    out.append(shoe(10.8, boot=True))
    out.append(shoe(35.6)); out.append(shoe(56.4)); out.append(shoe(77.2))
    sl = [(5, 0), (21, 0), (21, 1.8), (17, 4.2), (9, 4.6), (5, 3)]
    out.append('<polygon points="' + " ".join(f"{x:.1f},{Y(dz):.1f}" for x, dz in sl) + '" fill="#e6d9c2" stroke="#8a7350" stroke-width="0.45"/>')
    # overall height dim (left)
    out.append(f'<line x1="-4.5" y1="0" x2="-4.5" y2="97" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="-5.7" y1="0" x2="-3.3" y2="0" stroke="#333" stroke-width="0.4"/>'
               f'<line x1="-5.7" y1="97" x2="-3.3" y2="97" stroke="#333" stroke-width="0.4"/>'
               f'<text x="-5.8" y="48.5" text-anchor="middle" font-family="Arial" font-size="3.4" font-weight="bold" fill="#222" '
               f'transform="rotate(-90 -5.8 48.5)">97 cm</text>')
    # depth dim (bottom)
    out.append(f'<line x1="0" y1="101" x2="33.6" y2="101" stroke="#333" stroke-width="0.4"/>'
               f'<text x="16.8" y="105.5" text-anchor="middle" font-family="Arial" font-size="3.2" font-weight="bold" fill="#222">33 + back 0.6</text>')
    # right-hand layer labels with leaders
    labels = [(96.1, "cap 1.8"), (86.2, "18"), (65.9, "19"), (45.1, "19"), (22.3, "23 boot"), (4.5, "niche 9")]
    for z, txt in labels:
        y = Y(z)
        out.append(f'<line x1="34" y1="{y:.1f}" x2="36.2" y2="{y:.1f}" stroke="#333" stroke-width="0.35"/>'
                   f'<text x="36.8" y="{y+1.2:.1f}" font-family="Arial" font-size="3.4" font-weight="bold" fill="#333">{txt}</text>')
    out.append(f'<text x="16.5" y="-1.5" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333">SECTION</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# 5) Height stack (cm)
# ----------------------------------------------------------------------------
def stack_svg():
    zones = [(0, NICHE, "9 niche"), (NICHE, NICHE+T, "1.8")]
    for i, r in enumerate(ROWS):
        z0 = BOARD_Z0[i] + T
        zones.append((z0, z0 + r, f"{cm(r)}" + (" boot" if i == 0 else "")))
        if i < 3:
            zones.append((z0 + r, z0 + r + T, "1.8"))
    zones.append((952, 970, "1.8 cap"))
    w_cm, h_cm = 106.4, 97.0
    vx, vy = w_cm + 30, h_cm + 15
    out = [f'<svg viewBox="-3 -8 {vx:.0f} {vy:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Shoe rack heights in centimetres" style="width:100%;height:auto;display:block;background:#fff">']
    out.append(f'<text x="{w_cm/2:.1f}" y="-3.5" text-anchor="middle" font-family="Arial" font-size="4.4" font-weight="bold" fill="#333">HEIGHTS</text>')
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
    out.append(f'<text x="{w_cm/2:.1f}" y="{h_cm+5.2:.1f}" text-anchor="middle" font-family="Arial" font-size="3.8" font-weight="bold" fill="#333">106.4 cm wide</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0 auto;max-width:1150px;padding:20px 22px 36px;color:#222;background:#faf7f0}
h1{font-size:26px;margin:2px 0 4px;letter-spacing:.4px}
h2{font-size:19px;margin:30px 0 10px;border-bottom:3px solid #a9743f;padding-bottom:5px}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 4px}
.chip{background:#fff;border:2px solid #a9743f;border-radius:999px;padding:7px 16px;font-weight:bold;font-size:16px}
.grid2{display:grid;grid-template-columns:1fr 1.35fr;gap:18px;align-items:start}
.grid2b{display:grid;grid-template-columns:1.5fr 1fr;gap:18px;align-items:start}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.card{background:#fff;border:1px solid #ddd2bd;border-radius:12px;padding:12px}
.spec{background:#3a2a1a;color:#f3e9d7;border-radius:12px;padding:14px 16px}
.spec b{display:block;font-size:20px;color:#fff;margin-bottom:2px}
.spec span{font-size:13px;color:#d8c6a8}
.small{font-size:13px;color:#666;text-align:center;margin-top:6px}
@media(max-width:820px){.grid2,.grid3,.grid2b{grid-template-columns:1fr}}
@media print{body{background:#fff} .card{break-inside:avoid}}
"""


def build_html(svg_sheet, svg_back, svg_fig, svg_section, tiles, svg_stack):
    tile_html = "".join(f'<div class="card">{t}</div>' for _c, t in tiles)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shoe Rack 4-Tier PRO — Detailed Cuts (cm)</title><style>{CSS}</style></head><body>
<h1>👟 SHOE RACK 4-TIER · PRO</h1>
<div class="chips">
<span class="chip">📐 106.4 × 33.6 × 97 cm</span>
<span class="chip">🧱 ONE 18 mm board 244 × 122</span>
<span class="chip">👥 Twin-bay · 16 pairs + boots</span>
</div>

<h2>🎨 DESIGN</h2>
<div class="grid2">
<div class="card"><img src="assets/proposal-shoe4.jpg" alt="Chosen walnut 4-tier shoe rack" style="width:100%;border-radius:8px;display:block"></div>
<div class="card">{svg_fig}</div>
</div>

<h2>📐 SECTION + HEIGHTS</h2>
<div class="grid2">
<div class="card">{svg_section}</div>
<div class="card">{svg_stack}</div>
</div>

<h2>🧱 BOARD — optimised nesting</h2>
<div class="grid2b">
<div class="card">{svg_sheet}</div>
<div class="card">{svg_back}</div>
</div>
<div class="small">18 mm MR-MDF · saw kerf 0.32 · trim 0.5 · net 84.6% · back panel from separate 6 mm sheet</div>

<h2>✂️ DETAILED CUTS — cm</h2>
<div class="grid3">{tile_html}</div>

<h2>🔩 PRO SPEC</h2>
<div class="grid3">
<div class="spec"><b>49.3 span</b><span>centre divider → shelf sag &lt; 0.1 cm (span⁴ law, ~17× stiffer)</span></div>
<div class="spec"><b>70× euro screws</b><span>0.7 × 5 cm + wood glue · 3 per joint · shelves fixed, not loose</span></div>
<div class="spec"><b>6 mm back</b><span>full shear diaphragm → zero racking · ≈40 screws 0.4 × 3 cm</span></div>
<div class="spec"><b>⚠️ Anti-tip ×2</b><span>97 tall vs 33.6 deep (ratio 2.9) → strap/screw to wall, mandatory</span></div>
<div class="spec"><b>≈9 m edge band</b><span>2 mm ABS walnut on all exposed front edges (shelf depth incl. band)</span></div>
<div class="spec"><b>MR-MDF + seal</b><span>moisture-resistant board · sand 120→180 · sealer · stain · 2× lacquer · felt pads ×4</span></div>
</div>

<p class="small">Open back panel screwed on · shelf fronts set back 3 cm · cap overhangs 1.2 cm · boot row 23 cm · slipper niche 9 cm</p>
</body></html>"""


# ----------------------------------------------------------------------------
# PDF (4 pages landscape)
# ----------------------------------------------------------------------------
def build_pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas as pdfcanvas

    Wp, Hp = landscape(A4)
    c = pdfcanvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle("Shoe Rack 4-Tier PRO - Detailed Cuts (cm)")
    BROWN = HexColor("#a9743f"); DBROWN = HexColor("#5f3d22"); LGREY = HexColor("#b09a76")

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
        # cap (overhang 1.2 sides + front)
        rect(x-1.2*s, yb+95.2*s, 106.4*s, 1.8*s, "#a06a42", DBROWN, 1.2)
        rect(x, yb, 104*s, 95.2*s, "#8f5c36", DBROWN, 1.4)
        rect(x+1.8*s, yb+10.8*s, 100.4*s, 84.4*s, "#ead9bd", LGREY, 0.8)       # interior
        rect(x+1.8*s, yb, 100.4*s, 9*s, "#e2d2b2", LGREY, 0.8)                  # slipper niche
        rect(x+51.1*s, yb+10.8*s, 1.8*s, 84.4*s, "#7f4f30", DBROWN, 1)          # divider edge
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

    # ---- page 1
    c.setFont("Helvetica-Bold", 18)
    c.drawString(36, Hp-34, "SHOE RACK 4-TIER PRO · 106.4 × 33.6 × 97 cm · ONE 18 mm board")
    rack_front(46, 112, 3.35)
    try:
        img = ImageReader("assets/proposal-shoe4.jpg")
        iw, ih = img.getSize()
        sc = min(270/iw, 360/ih); pw, ph = iw*sc, ih*sc
        c.drawImage(img, 560+(270-pw)/2, 96+(360-ph)/2, pw, ph, preserveAspectRatio=True, mask='auto')
        c.setFont("Helvetica-Bold", 10); c.setFillColor(DBROWN)
        c.drawCentredString(695, 74, "your pick"); c.setFillColor(black)
    except Exception:
        pass
    c.setFont("Helvetica", 10)
    c.drawCentredString(Wp/2, 44, "twin-bay · boot row 23 cm · slipper niche 9 cm · anti-tip to wall")
    c.showPage()

    # ---- page 2: section + heights
    c.setFont("Helvetica-Bold", 15); c.drawString(36, Hp-32, "SECTION + HEIGHTS — cm")
    x0, zb, s = 90, 78, 4.1
    def X(dcm): return x0 + dcm*s
    def Z(zcm): return zb + zcm*s
    rect(X(-1.2), Z(95.2), 34.2*s, 1.8*s, "#a06a42", DBROWN, 1)                     # cap
    rect(X(33), Z(0), 0.6*s, 95.2*s, "#b08d5f", HexColor("#8a7350"), 0.7)            # back 0.6
    for z0 in (9, 33.8, 54.6, 75.4):
        rect(X(3), Z(z0), 30*s, 1.8*s, "#a06a42", DBROWN, 0.9)                      # shelves
    rect(X(31.2), Z(0), 1.8*s, 9*s, "#7f4f30", DBROWN, 0.9)                         # rear rail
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
        c.line(X(34.2), Z(z), X(36.5), Z(z))
        c.drawString(X(37.5), Z(z)-3, txt)
    # heights stack (right)
    zx, zw = 430, 300
    zones = [(0, 9, "9 niche"), (9, 10.8, "1.8"), (10.8, 33.8, "23 boot"), (33.8, 35.6, "1.8"),
             (35.6, 54.6, "19"), (54.6, 56.4, "1.8"), (56.4, 75.4, "19"), (75.4, 77.2, "1.8"),
             (77.2, 95.2, "18"), (95.2, 97, "cap")]
    fills = ["#efe6d4", "#a9743f"] * 5
    for (z0, z1, lab), fl in zip(zones, fills):
        rect(zx, zb+z0*s*0.97, zw, (z1-z0)*s*0.97, fl, HexColor("#8a7350"), 0.8)
        if z1-z0 >= 5:
            dark = fl == "#a9743f"
            c.setFillColor(white if dark else HexColor("#5d4a2e"))
            c.setFont("Helvetica-Bold", 11)
            c.drawCentredString(zx+zw/2, zb+(z0+z1)/2*s*0.97-4, lab)
            c.setFillColor(black)
        c.setFont("Helvetica", 9); c.drawString(zx+zw+8, zb+z1*s*0.97-3, cm(z1*10))
    rect(zx, zb, zw, 97*s*0.97, None, black, 1.1)
    c.setFont("Helvetica", 10)
    c.drawCentredString(Wp/2, 44, "shelf fronts set back 3 cm · cap overhang 1.2 cm · rear rail ties sides under bottom shelf")
    c.showPage()

    # ---- page 3: nesting
    c.setFont("Helvetica-Bold", 15); c.drawString(36, Hp-32, "BOARD — 244 × 122 cm · optimised nesting (84.6%)")
    x0, ytop = 52, Hp-58
    s = (Wp-110) / 244.0
    y0 = ytop - 122*s
    rect(x0, y0, 244*s, 122*s, "#efe8d8", black, 1.2)
    for code, px_, py_, pw_, ph_ in PLACEMENTS:
        Xp = x0 + (px_+5)/10*s; Yp = y0 + (122 - (py_+5+ph_)/10)*s
        Pw, Pht = pw_/10*s, ph_/10*s
        rect(Xp, Yp, Pw, Pht, "#a9743f", DBROWN, 1)
        _n, L, Wd2, _q, _t = PARTS[code]
        if Pw > 34 and Pht > 20:
            c.setFont("Helvetica-Bold", 9); c.setFillColor(white)
            c.drawCentredString(Xp+Pw/2, Yp+Pht/2+7, code)
            c.setFont("Helvetica", 8)
            c.drawCentredString(Xp+Pw/2, Yp+Pht/2-5, f"{cm(L)}×{cm(Wd2)}")
            c.setFillColor(black)
    dim_h(x0, x0+244*s, y0-20, "244 cm")
    dim_v(x0-30, y0, y0+122*s, "122 cm")
    # back panel mini sheet bottom-right
    bx, by, bs = 660, 6, 1.05
    rect(bx, by, 122*bs, 122*bs, "#efe8d8", black, 1)
    rect(bx+9*bs, by+(122-13.4-95.2)*bs, 104*bs, 95.2*bs, "#d8c49a", HexColor("#8a7350"), 1)
    c.setFont("Helvetica-Bold", 9); c.setFillColor(HexColor("#5d4a2e"))
    c.drawCentredString(bx+61*bs, by+58*bs, "SH4-06 back")
    c.setFont("Helvetica", 8)
    c.drawCentredString(bx+61*bs, by+48*bs, "104 × 95.2 × 0.6")
    c.setFillColor(black)
    c.showPage()

    # ---- page 4: cut tiles + spec strip
    c.setFont("Helvetica-Bold", 15); c.drawString(36, Hp-32, "DETAILED CUTS — cm · 18 mm MR-MDF (back panel 6 mm)")
    codes = list(PARTS.keys())
    cols, cell_w, cell_h = 3, (Wp-80)/3, 205
    y_top = Hp-66
    for i, code in enumerate(codes):
        _nm, Lmm, Wmm, qty, th = PARTS[code]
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
    sy = 86
    c.setFont("Helvetica-Bold", 11); c.setFillColor(DBROWN)
    c.drawString(40, sy+26, "PRO SPEC")
    c.setFillColor(black); c.setFont("Helvetica", 10)
    c.drawString(40, sy+10, "70× euro screws 0.7×5 + glue (3/joint) · back ≈40 screws 0.4×3 · ABS edge band ≈9 m · cap screwed down")
    c.drawString(40, sy-6, "Anti-tip ×2 to wall (mandatory) · finish: sand 120→180, sealer, walnut stain, 2× matte lacquer · felt pads ×4")
    c.showPage()
    c.save()


def main():
    check_placements()
    os.makedirs("assets", exist_ok=True)
    svg_sheet = sheet_svg()
    svg_back = back_sheet_svg()
    svg_fig = rack_fig_svg()
    svg_section = section_svg()
    tiles = [(code, tile_svg(code)) for code in PARTS]
    svg_stack = stack_svg()
    assets = {"pro-sheet18.svg": svg_sheet, "pro-back6.svg": svg_back, "pro-rack.svg": svg_fig,
              "pro-section.svg": svg_section, "pro-stack.svg": svg_stack}
    for code, tile in tiles:
        assets[f"pro-part-{code}.svg"] = tile
    for name, svg in assets.items():
        with open(os.path.join("assets", name), "w") as f:
            f.write(svg)
    with open("shoe4-cuts-cm.html", "w") as f:
        f.write(build_html(svg_sheet, svg_back, svg_fig, svg_section, tiles, svg_stack))
    build_pdf("shoe4-cuts-cm.pdf")
    net = sum(PARTS[c][1]*PARTS[c][2]*PARTS[c][3] for c in PARTS if PARTS[c][4] == 18)
    print(f"Wrote shoe4-cuts-cm.html/.pdf, assets/pro-*.svg | 18mm net {net/1e6:.3f} m2 ({net/(2440*1220)*100:.1f}%)")


if __name__ == "__main__":
    main()
