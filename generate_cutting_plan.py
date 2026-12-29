#!/usr/bin/env python3
"""
Generate a complete MDF cutting plan for:
  * a big open shoe rack like the reference photo (1000 W x 320 D x 600 H mm, walnut-style, raised bottom shelf, open back)
  * a bedside table like the reference photo (400 W x 350 D x 500 H mm = 40x35x50 cm, inset bottom drawer + cubby + tray top)

Materials (standard sheet 2440 x 1220 mm):
  ONE board only - 18 mm MDF 2440x1220 : BOTH pieces (all parts, incl. drawer box) from a single sheet

All main parts are rectangles.  Layouts use a simple strip (guillotine)
method a panel-saw / track-saw operator can follow:
5 mm edge trim + 4 mm saw kerf between cuts are already allowed for.
"""
import html
import os
from collections import OrderedDict

# ----------------------------------------------------------------------------
# Design constants (finished furniture dimensions, mm)
# ----------------------------------------------------------------------------
T18 = 18          # carcass thickness
T12 = 12          # back / drawer-box thickness
SHEET_L, SHEET_W = 2440, 1220
TRIM, KERF = 5, 4

SHOE_W, SHOE_D, SHOE_H = 1000, 320, 600
BED_W, BED_D, BED_CAB_H, LEG_H = 400, 350, 500, 0   # photo style: sides to the floor, no legs
BED_H = BED_CAB_H + LEG_H                     # 500 overall

# derived shoe-rack dimensions (open back, like the reference photo)
SH_IN_W = SHOE_W - 2 * T18                    # 964 between sides
SH_SHELF_D = SHOE_D - 30                      # 290 (front flush, 30 inset at open back)
SH_BOTTOM_Z0 = 120                            # underside of raised bottom shelf (slipper gap below)
SH_MID_Z0 = 351                               # underside of middle shelf
SH_TIER1 = SH_MID_Z0 - (SH_BOTTOM_Z0 + T18)   # 213 clear above bottom shelf
SH_TIER2 = (SHOE_H - T18) - (SH_MID_Z0 + T18) # 213 clear above middle shelf (under top panel)

# derived bedside dimensions
BD_IN_W = BED_W - 2 * T18                     # 414 between sides
BD_SHELF_D = BED_D - 20                     # 330 (open back; top shelf is full 350 deep)
BD_GUARD_H = 66                               # tray guard above the top shelf (side tops extend this much)
BD_CUBBY_H = 180                              # open cubby clear height
BD_DRAW_CAV_H = 200                           # drawer cavity clear height (bottom drawer, like the photo)
# vertical check: 18 bottom + 200 drawer + 18 cubby floor + 180 cubby + 18 top shelf + 66 tray = 500
assert T18 + BD_DRAW_CAV_H + T18 + BD_CUBBY_H + T18 + BD_GUARD_H == BED_CAB_H
assert (SH_TIER1, SH_TIER2) == (213, 213)

BD_FRONT_W = BD_IN_W - 2 * 3                  # 408  inset front between the sides (3 mm gaps)
BD_FRONT_H = BD_DRAW_CAV_H - 2 * 3            # 214  (3 mm gaps top/bottom)
DR_BW = BD_IN_W - 2 * 13                      # 388 drawer box outer width (13/side for slide)
DR_BD = 300                                   # drawer box depth (front-to-back), 300 mm slides
DR_BH = 150                                   # drawer box side height (deep bottom drawer)
DR_FB_W = DR_BW - 2 * T18                     # 352 box front/back width between 18 mm box sides

# ----------------------------------------------------------------------------
# Part catalogue  (size label = finished cut size as presented to the cutter)
# ----------------------------------------------------------------------------
PARTS = OrderedDict([
    # code        furniture     name                          size label      sheet   notes
    ("SH-01", ("Shoe rack",    "Side panel",                 "600 × 320",    18, "Height × depth, full height to floor")),
    ("SH-02", ("Shoe rack",    "Top panel",                  "964 × 320",    18, "Fits between sides at the top")),
    ("SH-03", ("Shoe rack",    "Raised bottom + middle shelf", "964 × 290", 18, "Both identical; bottom shelf raised 120 off floor")),
    ("BD-01", ("Bedside table", "Side panel",                "500 × 350",    18, "Height × depth, to the floor (photo style)")),
    ("BD-02", ("Bedside table", "Top shelf (tray floor)",    "364 × 350",    18, "Fits between sides, below side tops")),
    ("BD-03", ("Bedside table", "Bottom board + cubby floor", "364 × 330",   18, "Both identical")),
    ("BD-04", ("Bedside table", "Drawer front (inset)",      "358 × 194",    18, "Fits between sides, 3 mm gaps; knob + lock")),
    ("BD-05", ("Bedside table", "Back guard rail",           "364 × 66",     18, "Sits on top shelf at rear (tray back)")),
    ("BD-06", ("Bedside table", "Drawer box side",           "300 × 150",    18, "Depth × height")),
    ("BD-07", ("Bedside table", "Drawer box front / back",   "302 × 150",    18, "Width between drawer sides × height")),
    ("BD-08", ("Bedside table", "Drawer bottom",             "338 × 300",    18, "Sits under drawer box")),
])

# ----------------------------------------------------------------------------
# Strip layouts.  Each strip: (strip width across sheet, [ (code, dx along 2440, dy across 1220), ... ])
# dx/dy are the FINISHED piece sizes in sheet orientation.  Grain runs along the 2440 direction.
# ----------------------------------------------------------------------------
SHEETS = [
    {
        "id": "ONE", "thickness": 18, "title": "ONE BOARD — 18 mm MDF 2440 × 1220 (shoe rack + bedside table)",
        "strips": [
            (320, [("SH-01", 600, 320), ("SH-01", 600, 320), ("SH-02", 964, 320)]),
            (290, [("SH-03", 964, 290), ("SH-03", 964, 290)]),
            (350, [("BD-01", 500, 350), ("BD-01", 500, 350), ("BD-02", 364, 350),
                   ("BD-03", 364, 330), ("BD-03", 364, 330),
                   ("BD-08", 300, 338)]),   # drawer bottom, rotated on sheet (300 along x 338 across)
            (194, [("BD-04", 358, 194), ("BD-05", 364, 66),
                   ("BD-06", 300, 150), ("BD-06", 300, 150),
                   ("BD-07", 302, 150), ("BD-07", 302, 150)]),
        ],
    },
]


def build_placements():
    """Assign x/y coordinates strip by strip; validate fit, kerf and overlap."""
    sheets = []
    for sh in SHEETS:
        placements = []
        y = TRIM
        strip_meta = []
        for si, (swidth, pieces) in enumerate(sh["strips"]):
            if swidth is None:   # remainder strip up to top trim line
                swidth = (SHEET_W - TRIM) - y
            x = TRIM
            for code, dx, dy in pieces:
                assert dy <= swidth, f"{code} dy {dy} > strip {swidth}"
                assert x + dx <= SHEET_L - TRIM, f"{code} overruns sheet length at x={x}"
                placements.append(dict(code=code, x=x, y=y, dx=dx, dy=dy, strip=si + 1,
                                       furniture=PARTS[code][0]))
                x += dx + KERF
            strip_meta.append(dict(index=si + 1, y=y, width=swidth, end_x=x - KERF))
            y += swidth + KERF
        assert y - KERF <= SHEET_W - TRIM + 1, f"sheet {sh['id']} overruns width"
        # pairwise overlap check
        for i in range(len(placements)):
            for j in range(i + 1, len(placements)):
                a, b = placements[i], placements[j]
                ox = min(a["x"] + a["dx"], b["x"] + b["dx"]) - max(a["x"], b["x"])
                oy = min(a["y"] + a["dy"], b["y"] + b["dy"]) - max(a["y"], b["y"])
                assert not (ox > 0 and oy > 0), f"overlap {a} {b}"
        sheets.append(dict(meta=sh, placements=placements, strips=strip_meta))
    return sheets


SHEETS_BUILT = build_placements()
QTY = {}
for s in SHEETS_BUILT:
    for p in s["placements"]:
        QTY[p["code"]] = QTY.get(p["code"], 0) + 1

for code, (info) in PARTS.items():
    assert QTY.get(code, 0) >= 1, f"part {code} missing from layout"


def sheet_stats(sheet):
    area = sum(p["dx"] * p["dy"] for p in sheet["placements"])
    total = SHEET_L * SHEET_W
    return area, total, area / total * 100


# ----------------------------------------------------------------------------
# SVG helpers
# ----------------------------------------------------------------------------
COL = {"Shoe rack": "#3d7ea6", "Bedside table": "#c97b3d"}
COL_DARK = {"Shoe rack": "#2c5f7c", "Bedside table": "#a35d26"}


def esc(t):
    return html.escape(str(t))


def sheet_svg(sheet, width_px=980):
    h_px = width_px * SHEET_W / SHEET_L
    sx = width_px / SHEET_L
    sy = h_px / SHEET_W
    meta = sheet["meta"]
    out = [f'<svg viewBox="-90 0 {SHEET_L+90} {SHEET_W+95}" xmlns="http://www.w3.org/2000/svg" '
           f'role="img" aria-label="{esc(meta["title"])} sheet layout" '
           f'style="width:100%;height:auto;display:block;background:#f3efe8">']
    out.append(f'<defs><pattern id="hatch{meta["id"]}" width="42" height="42" patternUnits="userSpaceOnUse" '
               f'patternTransform="rotate(45)"><rect width="42" height="42" fill="#eee9dd"/>'
               f'<line x1="0" y1="0" x2="0" y2="42" stroke="#d8d0bf" stroke-width="10"/></pattern></defs>')
    out.append(f'<rect x="0" y="0" width="{SHEET_L}" height="{SHEET_W}" fill="url(#hatch{meta["id"]})" stroke="#333" stroke-width="6"/>')
    out.append(f'<rect x="{TRIM}" y="{TRIM}" width="{SHEET_L-2*TRIM}" height="{SHEET_W-2*TRIM}" fill="none" '
               f'stroke="#999" stroke-width="3" stroke-dasharray="18 12"/>')
    # strip separator lines
    for st in sheet["strips"]:
        y0 = st["y"]
        out.append(f'<line x1="{TRIM}" y1="{y0}" x2="{SHEET_L-TRIM}" y2="{y0}" stroke="#bbb" stroke-width="2" stroke-dasharray="10 8"/>')
    for p in sheet["placements"]:
        c = COL[p["furniture"]]
        out.append(f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["dx"]}" height="{p["dy"]}" fill="{c}" '
                   f'fill-opacity="0.82" stroke="#222" stroke-width="3"/>')
        cx, cy = p["x"] + p["dx"] / 2, p["y"] + p["dy"] / 2
        fs = 34 if p["dy"] >= 150 else 27
        out.append(f'<text x="{cx}" y="{cy-8}" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" '
                   f'font-size="{fs}" font-weight="bold" fill="#fff">{esc(p["code"])}</text>')
        out.append(f'<text x="{cx}" y="{cy+34}" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" '
                   f'font-size="{fs-4}" fill="#fff">{p["dx"]} × {p["dy"]}</text>')
    # dimension annotations
    out.append(f'<text x="{SHEET_L/2}" y="{SHEET_W+58}" text-anchor="middle" font-family="Arial" font-size="36" fill="#333">'
               f'2440 mm along sheet (grain direction) →</text>')
    out.append(f'<text x="-42" y="{SHEET_W/2}" text-anchor="middle" font-family="Arial" font-size="36" fill="#333" '
               f'transform="rotate(-90 -42 {SHEET_W/2})">1220 mm</text>')
    out.append('</svg>')
    return "\n".join(out)


def dim_h(x1, x2, y, label, ext=26, fs=30, anchor="middle", lx=None):
    lx = (x1 + x2) / 2 if lx is None else lx
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#333" stroke-width="2.5"/>'
            f'<line x1="{x1}" y1="{y-ext}" x2="{x1}" y2="{y+ext}" stroke="#333" stroke-width="2.5"/>'
            f'<line x1="{x2}" y1="{y-ext}" x2="{x2}" y2="{y+ext}" stroke="#333" stroke-width="2.5"/>'
            f'<text x="{lx}" y="{y-10}" text-anchor="{anchor}" font-family="Arial" font-size="{fs}" '
            f'font-weight="bold" fill="#222">{esc(label)}</text>')


def dim_v(y1, y2, x, label, ext=26, fs=30):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#333" stroke-width="2.5"/>'
            f'<line x1="{x-ext}" y1="{y1}" x2="{x+ext}" y2="{y1}" stroke="#333" stroke-width="2.5"/>'
            f'<line x1="{x-ext}" y1="{y2}" x2="{x+ext}" y2="{y2}" stroke="#333" stroke-width="2.5"/>'
            f'<text x="{x-14}" y="{(y1+y2)/2}" text-anchor="middle" font-family="Arial" font-size="{fs}" '
            f'font-weight="bold" fill="#222" transform="rotate(-90 {x-14} {(y1+y2)/2})">{esc(label)}</text>')


def panel_svg(x, y, w, h, fill="#dfe9f0", stroke="#2c5f7c", sw=3, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}/>')


def shoe_elevations_svg():
    """Front (1000x600) and side (320x600) views, open back like the reference photo."""
    W, H = 1180, 740
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Shoe rack elevations" style="width:100%;height:auto;display:block;background:#fff">']
    ox, oy, s = 60, 60, 0.72
    X = lambda mm: ox + mm * s
    Y = lambda z: oy + (SHOE_H - z) * s
    out.append(f'<text x="{X(SHOE_W/2)}" y="36" text-anchor="middle" font-family="Arial" font-size="30" font-weight="bold">FRONT — {SHOE_W} wide × {SHOE_H} high</text>')
    out.append(panel_svg(X(18), Y(SHOE_H-T18), SH_IN_W * s, (SHOE_H-T18-(SH_BOTTOM_Z0+T18)) * s, "#f3ead9", "#b09a76", 2))
    out.append(panel_svg(X(18), Y(SH_BOTTOM_Z0), SH_IN_W * s, SH_BOTTOM_Z0 * s, "#efe6d4", "#b09a76", 2))
    out.append(panel_svg(X(0), Y(SHOE_H), 18 * s, SHOE_H * s, "#c99a63", "#7d5a33"))
    out.append(panel_svg(X(SHOE_W-18), Y(SHOE_H), 18 * s, SHOE_H * s, "#c99a63", "#7d5a33"))
    for z0 in (SH_BOTTOM_Z0, SH_MID_Z0, SHOE_H - T18):
        out.append(panel_svg(X(18), Y(z0 + 18), SH_IN_W * s, 18 * s, "#a9743f", "#7d5a33"))
    out.append(f'<text x="{X(SHOE_W/2)}" y="{Y(SH_BOTTOM_Z0+T18+SH_TIER1/2)}" text-anchor="middle" font-family="Arial" font-size="26" fill="#7d5a33">{SH_TIER1} clear</text>')
    out.append(f'<text x="{X(SHOE_W/2)}" y="{Y(SH_MID_Z0+T18+SH_TIER2/2)}" text-anchor="middle" font-family="Arial" font-size="26" fill="#7d5a33">{SH_TIER2} clear</text>')
    out.append(f'<text x="{X(SHOE_W/2)}" y="{Y(SH_BOTTOM_Z0/2)}" text-anchor="middle" font-family="Arial" font-size="22" fill="#555">{SH_BOTTOM_Z0} slipper gap</text>')
    out.append(dim_h(X(0), X(SHOE_W), Y(0) + 48, str(SHOE_W)))
    out.append(dim_v(Y(SHOE_H), Y(0), X(SHOE_W) + 52, str(SHOE_H)))
    out.append(f'<text x="{X(SHOE_W/2)}" y="{Y(0)+96}" text-anchor="middle" font-family="Arial" font-size="24" fill="#555">'
               f'2 tiers à {SH_TIER1} clear + top surface · interior {SH_IN_W} · shelves {SH_IN_W} × {SH_SHELF_D} · open back</text>')
    ox2 = 830
    X2 = lambda mm: ox2 + mm * s
    out.append(f'<text x="{X2(SHOE_D/2)}" y="36" text-anchor="middle" font-family="Arial" font-size="30" font-weight="bold">SIDE — {SHOE_D} deep × {SHOE_H} high</text>')
    out.append(panel_svg(X2(0), Y(SHOE_H), SHOE_D * s, SHOE_H * s, "#e8dcc4", "#7d5a33"))
    for z0 in (SH_BOTTOM_Z0, SH_MID_Z0):
        out.append(panel_svg(X2(0), Y(z0 + 18), SH_SHELF_D * s, 18 * s, "#a9743f", "#7d5a33"))
    out.append(panel_svg(X2(0), Y(SHOE_H), SHOE_D * s, 18 * s, "#a9743f", "#7d5a33"))
    out.append(dim_h(X2(0), X2(SHOE_D), Y(0) + 48, str(SHOE_D)))
    out.append(f'<text x="{X2(SHOE_D/2)}" y="{Y(0)+96}" text-anchor="middle" font-family="Arial" font-size="24" fill="#555">front ◀ shelves {SH_SHELF_D} deep · 30 open at back ▶</text>')
    out.append('</svg>')
    return "\n".join(out)


def bed_elevations_svg():
    """Front (400x500) and side (350x500) views — photo style: inset bottom drawer, cubby, tray top."""
    W, H = 1180, 720
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Bedside table elevations" style="width:100%;height:auto;display:block;background:#fff">']
    s = 0.85
    ox, oy = 90, 60
    X = lambda mm: ox + mm * s
    Y = lambda z: oy + (BED_H - z) * s
    cubby_floor_top = T18 + BD_DRAW_CAV_H + T18          # 236
    top_shelf_top = cubby_floor_top + BD_CUBBY_H + T18   # 434
    out.append(f'<text x="{X(BED_W/2)}" y="34" text-anchor="middle" font-family="Arial" font-size="30" font-weight="bold">FRONT — {BED_W} wide × {BED_H} high (40 × 50 cm)</text>')
    out.append(panel_svg(X(18), Y(BED_H), BD_IN_W * s, BD_GUARD_H * s, "#e2d0ac", "#a98f5f", 2))
    out.append(panel_svg(X(18), Y(cubby_floor_top + BD_CUBBY_H), BD_IN_W * s, BD_CUBBY_H * s, "#f3ead9", "#b09a76", 2))
    out.append(panel_svg(X(0), Y(BED_H), 18 * s, BED_H * s, "#e0cda6", "#8a7350"))
    out.append(panel_svg(X(BED_W-18), Y(BED_H), 18 * s, BED_H * s, "#e0cda6", "#8a7350"))
    for z0 in (0, T18 + BD_DRAW_CAV_H, top_shelf_top - T18):
        out.append(panel_svg(X(18), Y(z0 + 18), BD_IN_W * s, 18 * s, "#c99a63", "#8a7350"))
    out.append(panel_svg(X(21), Y(21 + BD_FRONT_H), BD_FRONT_W * s, BD_FRONT_H * s, "#e8d3a8", "#8a7350", 3))
    out.append(f'<circle cx="{X(BED_W/2)}" cy="{Y(105)}" r="10" fill="#f8f3e8" stroke="#6b5836" stroke-width="3"/>')
    out.append(f'<circle cx="{X(BED_W/2)}" cy="{Y(165)}" r="7" fill="#b8b0a0" stroke="#6b5836" stroke-width="2.5"/>')
    out.append(f'<text x="{X(BED_W/2)}" y="{Y(118)}" text-anchor="middle" font-family="Arial" font-size="27" font-weight="bold" fill="#7a5c2e">DRAWER FRONT {BD_FRONT_W} × {BD_FRONT_H}</text>')
    out.append(f'<text x="{X(BED_W/2)}" y="{Y(cubby_floor_top + BD_CUBBY_H/2)}" text-anchor="middle" font-family="Arial" font-size="26" fill="#2c5f7c">OPEN CUBBY {BD_CUBBY_H} high</text>')
    out.append(f'<text x="{X(BED_W/2)}" y="{Y(top_shelf_top + BD_GUARD_H/2)}" text-anchor="middle" font-family="Arial" font-size="22" fill="#555">tray top — guard {BD_GUARD_H} above shelf</text>')
    out.append(dim_h(X(0), X(BED_W), Y(0) + 44, str(BED_W)))
    out.append(dim_v(Y(BED_H), Y(0), X(BED_W) + 54, str(BED_H)))
    out.append(f'<text x="{X(BED_W/2)}" y="{Y(0)+92}" text-anchor="middle" font-family="Arial" font-size="24" fill="#555">overall {BED_W} × {BED_D} × {BED_H} mm = 40 × 35 × 50 cm · sides to floor · drawer cavity {BD_DRAW_CAV_H} · open back</text>')
    ox2 = 640
    X2 = lambda mm: ox2 + mm * s
    out.append(f'<text x="{X2(BED_D/2)}" y="34" text-anchor="middle" font-family="Arial" font-size="30" font-weight="bold">SIDE — {BED_D} deep × {BED_H} high</text>')
    out.append(panel_svg(X2(0), Y(BED_H), BED_D * s, BED_H * s, "#e8dcc4", "#8a7350"))
    out.append(panel_svg(X2(BED_D-18), Y(BED_H), 18 * s, BD_GUARD_H * s, "#c99a63", "#8a7350", 2))
    out.append(panel_svg(X2(0), Y(21 + BD_FRONT_H), 18 * s, BD_FRONT_H * s, "#e8d3a8", "#8a7350", 2))
    for z0, dd in ((0, BD_SHELF_D), (T18 + BD_DRAW_CAV_H, BD_SHELF_D), (top_shelf_top - T18, BED_D)):
        out.append(panel_svg(X2(0), Y(z0 + 18), dd * s, 18 * s, "#c99a63", "#8a7350"))
    out.append(dim_h(X2(0), X2(BED_D), Y(0) + 44, str(BED_D)))
    out.append(f'<text x="{X2(BED_D/2)}" y="{Y(0)+92}" text-anchor="middle" font-family="Arial" font-size="24" fill="#555">front ◀ boards {BD_SHELF_D} deep (top shelf {BED_D}) ▶ open back</text>')
    out.append('</svg>')
    return "\n".join(out)


def drawer_svg():
    W, H = 1180, 520
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="Drawer box detail" style="width:100%;height:auto;display:block;background:#fff">']
    s = 0.95
    ox, oy = 110, 60
    X = lambda mm: ox + mm * s
    Y = lambda mm: oy + (DR_BD - mm) * s  # plan: y = depth from front
    out.append(f'<text x="{X(DR_BW/2)+260}" y="38" text-anchor="middle" font-family="Arial" font-size="30" font-weight="bold">DRAWER BOX — PLAN VIEW ({DR_BW} wide × {DR_BD} deep × {DR_BH} high, {T18} mm thick)</text>')
    out.append(panel_svg(X(0), Y(DR_BD), DR_BW * s, DR_BD * s, "#f7ead9", "#a35d26", 3))
    # inner cavity
    out.append(panel_svg(X(T18), Y(DR_BD - T18), (DR_BW - 2*T18) * s, (DR_BD - 2*T18) * s, "#fff", "#bbb", 2))
    out.append(f'<text x="{X(DR_BW/2)}" y="{Y(175)}" text-anchor="middle" font-family="Arial" font-size="27" fill="#7a4310">BD-08 drawer bottom 388 × 350 × 12</text>')
    out.append(f'<text x="{X(DR_BW/2)}" y="{Y(160)}" text-anchor="middle" font-family="Arial" font-size="24" fill="#555">(sits UNDER the box sides)</text>')
    out.append(f'<text x="{X(DR_BW/2)}" y="{Y(DR_BD)+24}" text-anchor="middle" font-family="Arial" font-size="25" font-weight="bold" fill="#333">BD-07 box front {DR_FB_W} × {DR_BH}</text>')
    out.append(f'<text x="{X(DR_BW/2)}" y="{Y(0)-26}" text-anchor="middle" font-family="Arial" font-size="25" font-weight="bold" fill="#333">BD-07 box back {DR_FB_W} × {DR_BH}</text>')
    out.append(f'<text x="{X(0)-16}" y="{Y(175)}" text-anchor="middle" font-family="Arial" font-size="25" font-weight="bold" fill="#333" transform="rotate(-90 {X(0)-16} {Y(175)})">BD-06 side {DR_BD} × {DR_BH}</text>')
    out.append(dim_h(X(0), X(DR_BW), Y(0) + 58, f"{DR_BW} outer = {BD_IN_W} opening − 2 × 13 for slides"))
    out.append(dim_v(Y(DR_BD), Y(0), X(DR_BW) + 92, "350 deep"))
    out.append(f'<text x="{X(DR_BW)+92}" y="{Y(175)-16}" font-family="Arial" font-size="24" fill="#555">interior depth {BD_SHELF_D}</text>')
    out.append(f'<text x="{X(DR_BW)+92}" y="{Y(175)+16}" font-family="Arial" font-size="24" fill="#555">{BD_SHELF_D-DR_BD} clear behind box</text>')
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------
# Design outcome illustrations (oblique views drawn to the exact dimensions)
# ----------------------------------------------------------------------------
def _scr(x, y, z, ox, oy, s):
    """Cabinet projection: x=width, y=depth (0=front), z=height (0=floor)."""
    return (ox + (x + 0.48 * y) * s, oy - (z + 0.24 * y) * s)


def _poly_scr(pts, fill, stroke="#7d6f5c", sw=2.2):
    points = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return (f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round"/>')


def _front_rect(out, ox, oy, s, x, z, w, h, fill, stroke="#7d6f5c", sw=2.2, rx=0):
    X, Y = _scr(x, 0, z + h, ox, oy, s)
    out.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{w*s:.1f}" height="{h*s:.1f}" rx="{rx*s:.1f}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def _extrude(out, ox, oy, s, width, depth, z0, z1, top_fill, side_fill, top_lines_x=()):
    # right side face (x = width plane)
    out.append(_poly_scr([_scr(width, 0, z0, ox, oy, s), _scr(width, depth, z0, ox, oy, s),
                          _scr(width, depth, z1, ox, oy, s), _scr(width, 0, z1, ox, oy, s)], side_fill))
    # top face (z = z1 plane)
    out.append(_poly_scr([_scr(0, 0, z1, ox, oy, s), _scr(width, 0, z1, ox, oy, s),
                          _scr(width, depth, z1, ox, oy, s), _scr(0, depth, z1, ox, oy, s)], top_fill))
    for lx in top_lines_x:  # edges of the top panel sitting between the sides
        a = _scr(lx, 0, z1, ox, oy, s); b = _scr(lx, depth, z1, ox, oy, s)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7d6f5c" stroke-width="1.8"/>')


def _shadow(out, ox, oy, s, width, depth):
    cx, cy = _scr(width / 2, depth / 2, 0, ox, oy, s)
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy+16*s:.0f}" rx="{(width/2+0.48*depth)*s:.0f}" '
               f'ry="{(0.24*depth+110)*s*0.5:.0f}" fill="#3a3227" opacity="0.10"/>')


def _shoe_pair(out, ox, oy, s, cx, base_z, colour):
    for dx, fill in ((-52, colour), (52, colour)):
        x = cx + dx
        upper = [(-46, 14), (-43, 52), (-31, 88), (-15, 104), (1, 108), (17, 101), (31, 83), (43, 49), (46, 14)]
        pts = [_scr(x + a, 0, base_z + b, ox, oy, s) for a, b in upper]
        out.append(_poly_scr(pts, fill, stroke="#4c4438", sw=2))
        _front_rect(out, ox, oy, s, x - 48, base_z, 96, 16, "#f6f1e6", "#4c4438", 1.8)  # sole
        for lz in (58, 74):  # laces
            a = _scr(x - 14, 0, base_z + lz, ox, oy, s); b = _scr(x + 16, 0, base_z + lz - 4, ox, oy, s)
            out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#f6f1e6" stroke-width="2.4"/>')


def _draw_shoe_rack(out, ox, oy, s):
    """Walnut open shoe rack (photo style): raised bottom shelf, open back."""
    _shadow(out, ox, oy, s, SHOE_W, SHOE_D)
    _extrude(out, ox, oy, s, SHOE_W, SHOE_D, 0, SHOE_H, "#a06a42", "#7f4f30", top_lines_x=(18, SHOE_W-18))
    _front_rect(out, ox, oy, s, 0, 0, SHOE_W, SHOE_H, "#8f5c36", "#5f3d22")                    # walnut carcass front
    _front_rect(out, ox, oy, s, 18, SH_BOTTOM_Z0 + T18, SH_IN_W, SH_TIER1 + SH_TIER2 + T18,
                "#ead9bd", "#b09a76")                                                          # wall seen through open back
    _front_rect(out, ox, oy, s, 18, 0, SH_IN_W, SH_BOTTOM_Z0, "#e2d2b2", "#b09a76")             # slipper gap to wall/floor
    pair_cols = ("#40506b", "#b3543f", "#77815c", "#8a6a45")
    for base_z in (SH_BOTTOM_Z0 + T18, SH_MID_Z0 + T18):                                       # on bottom shelf, on middle shelf
        for cx, col in zip((160, 390, 620, 850), pair_cols):
            _shoe_pair(out, ox, oy, s, cx, base_z, col)
    for cx, col in zip((280, 500, 720), pair_cols[:3]):                                        # pairs on the top surface
        _shoe_pair(out, ox, oy, s, cx, SHOE_H, col)
    _front_rect(out, ox, oy, s, 0, 0, 18, SHOE_H, "#7f4f30", "#5f3d22")                        # side front edges
    _front_rect(out, ox, oy, s, SHOE_W-18, 0, 18, SHOE_H, "#7f4f30", "#5f3d22")
    for z0 in (SH_BOTTOM_Z0, SH_MID_Z0, SHOE_H - T18):                                         # board front edges
        _front_rect(out, ox, oy, s, 18, z0, SH_IN_W, 18, "#a06a42", "#5f3d22")
        for dz in (6, 12):                                                                     # wood-grain lines
            a = _scr(18, 0, z0 + dz, ox, oy, s); b = _scr(SHOE_W-18, 0, z0 + dz, ox, oy, s)
            out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7d522e" stroke-width="1.2" opacity="0.7"/>')


def _draw_bedside(out, ox, oy, s):
    """Photo-style bedside: light wood, sides to floor, inset bottom drawer, cubby, tray top."""
    _shadow(out, ox, oy, s, BED_W, BED_D)
    cubby_floor_top = T18 + BD_DRAW_CAV_H + T18          # 236
    top_shelf_top = cubby_floor_top + BD_CUBBY_H + T18   # 434
    # right side face (open tray top — no top cap)
    out.append(_poly_scr([_scr(BED_W, 0, 0, ox, oy, s), _scr(BED_W, BED_D, 0, ox, oy, s),
                          _scr(BED_W, BED_D, BED_H, ox, oy, s), _scr(BED_W, 0, BED_H, ox, oy, s)], "#dcc7a2", "#8a7350"))
    # top edges: both side panels + back guard rail (tray rim)
    for (x1, x2, y1, y2) in ((BED_W-18, BED_W, 0, BED_D), (0, 18, 0, BED_D), (18, BED_W-18, BED_D-18, BED_D)):
        out.append(_poly_scr([_scr(x1, y1, BED_H, ox, oy, s), _scr(x2, y1, BED_H, ox, oy, s),
                              _scr(x2, y2, BED_H, ox, oy, s), _scr(x1, y2, BED_H, ox, oy, s)], "#f2e7cf", "#8a7350"))
    # front elevation
    _front_rect(out, ox, oy, s, 0, 0, BED_W, BED_H, "#eadfc6", "#8a7350")                       # front face
    _front_rect(out, ox, oy, s, 18, top_shelf_top, BD_IN_W, BD_GUARD_H, "#e2d0ac", "#a98f5f")              # tray interior / guard face
    _front_rect(out, ox, oy, s, 18, cubby_floor_top, BD_IN_W, BD_CUBBY_H, "#eee3cb", "#b09a76")              # open cubby (wall behind)
    for bx, bw, col in ((44, 34, "#40506b"), (84, 27, "#b3543f"), (117, 31, "#77815c"), (154, 24, "#8a6a45")):
        _front_rect(out, ox, oy, s, bx, cubby_floor_top, bw, 150, col, "#3c3428", 1.6)                      # books in cubby
    _front_rect(out, ox, oy, s, 0, 0, 18, BED_H, "#e0cda6", "#8a7350")                           # side front edges
    _front_rect(out, ox, oy, s, BED_W-18, 0, 18, BED_H, "#e0cda6", "#8a7350")
    for z0 in (0, T18 + BD_DRAW_CAV_H, top_shelf_top - T18):                                                                     # bottom / cubby floor / top shelf bands
        _front_rect(out, ox, oy, s, 18, z0, BD_IN_W, 18, "#f4ecd8", "#8a7350")
    # inset drawer front (photo: round knob with lock above)
    _front_rect(out, ox, oy, s, 21, 21, BD_FRONT_W, BD_FRONT_H, "#e6d3ab", "#8a7350", 2.6)
    _front_rect(out, ox, oy, s, 33, 33, BD_FRONT_W - 24, BD_FRONT_H - 24, "none", "#f7efdb", 1.8)
    for (zz, rr, fill) in ((105, 17, "#f8f3e8"), (165, 11, "#b8b0a0")):                          # knob + lock
        cx, cy = _scr(BED_W/2, 0, zz, ox, oy, s)
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr*s:.0f}" fill="{fill}" stroke="#6b5836" stroke-width="2.4"/>')
    # props on the tray shelf: book stack, clock, vase with flowers
    _front_rect(out, ox, oy, s, 52, top_shelf_top, 138, 20, "#77815c", "#3c3428", 1.6)
    _front_rect(out, ox, oy, s, 66, top_shelf_top + 20, 112, 17, "#b3543f", "#3c3428", 1.6)
    cx, cy = _scr(300, 0, top_shelf_top + 34, ox, oy, s)
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{34*s:.0f}" fill="#40506b" stroke="#2c3547" stroke-width="2.4"/>')
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{25*s:.0f}" fill="#f6f1e6" stroke="none"/>')
    b = _scr(300, 0, top_shelf_top + 52, ox, oy, s); c2 = _scr(284, 0, top_shelf_top + 28, ox, oy, s)
    out.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#2c3547" stroke-width="2.6"/>')
    out.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{c2[0]:.1f}" y2="{c2[1]:.1f}" stroke="#2c3547" stroke-width="2.6"/>')
    out.append(_poly_scr([_scr(126, 0, top_shelf_top, ox, oy, s), _scr(174, 0, top_shelf_top, ox, oy, s),
                          _scr(166, 0, top_shelf_top + 68, ox, oy, s), _scr(134, 0, top_shelf_top + 68, ox, oy, s)], "#f8f3e8", "#9a8d76"))
    for (fx, fz) in ((108, top_shelf_top + 124), (150, top_shelf_top + 148), (188, top_shelf_top + 122)):
        a = _scr(150, 0, top_shelf_top + 66, ox, oy, s); fb = _scr(fx, 0, fz, ox, oy, s)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{fb[0]:.1f}" y2="{fb[1]:.1f}" stroke="#5c7a4a" stroke-width="2.2"/>')
        out.append(f'<circle cx="{fb[0]:.0f}" cy="{fb[1]:.0f}" r="{15*s:.0f}" fill="#d77fa1" stroke="#a85a78" stroke-width="1.6"/>')


def outcome_svg(w, h, draw_fns, title):
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(title)}" '
           f'style="width:100%;height:auto;display:block;background:#f7f3ec">']
    out.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="#f7f3ec"/>')
    for fn in draw_fns:
        fn(out)
    out.append('</svg>')
    return "\n".join(out)


def outcome_combined_svg():
    s, oy = 0.52, 545
    def both(out):
        _draw_shoe_rack(out, 50, oy, s)
        _draw_bedside(out, 760, oy, s)
        out.append(f'<text x="{50+SHOE_W/2*s:.0f}" y="{oy+62}" text-anchor="middle" font-family="Arial" font-size="27" font-weight="bold" fill="#3a3428">SHOE RACK (BIG)</text>')
        out.append(f'<text x="{50+SHOE_W/2*s:.0f}" y="{oy+92}" text-anchor="middle" font-family="Arial" font-size="21" fill="#6b6257">1000 × 320 × 600 · tiers 213 + top</text>')
        out.append(f'<text x="{760+BED_W/2*s:.0f}" y="{oy+62}" text-anchor="middle" font-family="Arial" font-size="27" font-weight="bold" fill="#3a3428">BEDSIDE TABLE</text>')
        out.append(f'<text x="{760+BED_W/2*s:.0f}" y="{oy+92}" text-anchor="middle" font-family="Arial" font-size="21" fill="#6b6257">400 × 350 × 500 · inset drawer + cubby + tray</text>')
    return outcome_svg(1240, 685, [both], "Design outcome: big walnut shoe rack and bedside table")


def outcome_shoe_svg():
    def one(out):
        _draw_shoe_rack(out, 45, 545, 0.58)
        out.append(f'<text x="{45+SHOE_W/2*0.58:.0f}" y="607" text-anchor="middle" font-family="Arial" font-size="27" font-weight="bold" fill="#3a3428">SHOE RACK (BIG) — 1000 × 320 × 600</text>')
        out.append(f'<text x="{45+SHOE_W/2*0.58:.0f}" y="637" text-anchor="middle" font-family="Arial" font-size="21" fill="#6b6257">walnut style · raised bottom shelf · open back · 4 pairs per tier</text>')
    return outcome_svg(815, 675, [one], "Design outcome: big walnut shoe rack")


def outcome_bed_svg():
    def one(out):
        _draw_bedside(out, 50, 560, 0.72)
        out.append(f'<text x="{50+BED_W/2*0.72:.0f}" y="622" text-anchor="middle" font-family="Arial" font-size="27" font-weight="bold" fill="#3a3428">BEDSIDE TABLE — 400 × 350 × 500 (40×35×50 cm)</text>')
        out.append(f'<text x="{50+BED_W/2*0.72:.0f}" y="652" text-anchor="middle" font-family="Arial" font-size="21" fill="#6b6257">inset drawer 358 × 194 · cubby 180 high · tray top</text>')
    return outcome_svg(580, 690, [one], "Design outcome: bedside table with drawer")


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0 auto;max-width:1080px;padding:24px;color:#222;line-height:1.45}
h1{font-size:30px;margin:0 0 6px} h2{font-size:22px;border-bottom:3px solid #2c5f7c;padding-bottom:5px;margin-top:34px}
h3{font-size:17px;margin:18px 0 6px} table{border-collapse:collapse;width:100%;margin:10px 0 18px;font-size:15px}
th,td{border:1px solid #bbb;padding:7px 9px;text-align:left} th{background:#2c5f7c;color:#fff}
tr:nth-child(even) td{background:#f4f7fa} .card{background:#eef4f8;border:1px solid #b9d2e2;border-radius:10px;padding:14px 18px;margin:12px 0}
.warn{background:#fdf3e3;border-color:#e3c58a} .ok{background:#eaf6ec;border-color:#9fcfa8}
code{background:#eee;padding:1px 5px;border-radius:4px} .small{font-size:13px;color:#555}
ul{margin:6px 0 12px} .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px} @media(max-width:760px){.grid{grid-template-columns:1fr}}
@media print{body{max-width:none} h2{page-break-after:avoid} svg{page-break-inside:avoid}}
"""


def cut_table_html(codes):
    rows = []
    for code in codes:
        furn, name, size, thick, note = PARTS[code]
        rows.append(f"<tr><td><code>{code}</code></td><td>{esc(furn)}</td><td>{esc(name)}</td>"
                    f"<td><b>{esc(size)}</b></td><td>{thick} mm</td><td>{QTY[code]}</td><td>{esc(note)}</td></tr>")
    return ("<table><tr><th>Code</th><th>Piece of furniture</th><th>Part</th><th>Cut size L × W (mm)</th>"
            f"<th>Thickness</th><th>Qty</th><th>Notes</th></tr>{''.join(rows)}</table>")


def strip_table_html(sheet):
    out = ["<table><tr><th>Strip</th><th>Order along the 2440 mm direction (cross-cut segments)</th><th>Offcut at end of strip</th></tr>"]
    for st, (sw, pieces) in zip(sheet["strips"], sheet["meta"]["strips"]):
        seq = " &nbsp;→&nbsp; ".join(
            f"<code>{c}</code> {dx}×{dy}" for c, dx, dy in pieces)
        leftover = (SHEET_L - TRIM) - st["end_x"]
        out.append(f"<tr><td><b>Strip {st['index']}</b><br>{st['width']} mm wide<br><span class='small'>from sheet edge: {st['y']} mm</span></td>"
                   f"<td>{seq}</td><td>{leftover} × {st['width']} mm</td></tr>")
    out.append("</table>")
    return "".join(out)


def build_html(svg_sheet, svg_shoe, svg_bed, svg_drawer, svg_outcome):
    a_area, a_tot, a_pct = sheet_stats(SHEETS_BUILT[0])
    sheet_codes = []
    for sh in SHEETS_BUILT:
        seen = [c for c in PARTS if any(pl["code"] == c for pl in sh["placements"])]
        sheet_codes.append(seen)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MDF Cutting Plan — Shoe Rack &amp; Bedside Table with Drawer</title><style>{CSS}</style></head><body>
<h1>MDF Cutting Plan — Shoe Holder &amp; Bedside Table with Drawer</h1>
<p>Standard sheet <b>2440 × 1220 mm</b> · All sizes in <b>millimetres</b> · Every main part is a <b>rectangle</b> (no curves needed)<br>
<span class="small">Layouts allow 5 mm edge trim + 4 mm saw kerf between cuts. Give the cutter pages “Cut list” + the two sheet diagrams.</span></p>

<div class="grid">
<div class="card"><h3>🥿 Shoe holder / rack</h3>
<b>100 W × 32 D × 60 H cm</b> — BIG open rack like your photo (open back)<br>
2 tiers: 213 mm clear each, plus top surface · raised bottom shelf (12 cm slipper gap) · interior width 96.4 cm<br>
Holds 4 pairs per tier comfortably (12+ pairs, plus slippers under the bottom shelf)</div>
<div class="card"><h3>🛏️ Bedside (bed) table with drawer</h3>
<b>40 W × 35 D × 50 H cm</b> — like your photo: sides to the floor<br>
Inset bottom drawer (35.8 × 19.4 cm) + open cubby (18 cm) + tray top shelf<br>
Drawer box 33.8 × 30 × 15 cm on 300 mm slides · all bedside sizes in cm below</div>
</div>

<h2>Design outcome — what the finished furniture looks like</h2>
{svg_outcome}
<p class="small">Drawn to the exact planned dimensions (both pieces at the same scale — bedside 50 cm high vs shoe rack 60 cm).
The big shoe rack follows your photo: walnut finish, sides to the floor, raised bottom shelf, open back.
The bedside is shown in light wood, like your photo (inset drawer with knob + lock, open cubby, tray top) — from the same single board, finished after cutting.
Shoes, books and clock are props only, to show scale — they are not part of the build.</p>
<img src="assets/design-outcome-shoe-rack-photo.jpg" alt="Photorealistic bigger version of the walnut shoe rack from the reference photo"
     style="width:100%;height:auto;border-radius:10px;margin-top:10px">
<p class="small">↑ Photorealistic version of your shoe-rack photo, scaled up to a bigger 100 × 32 × 60 cm rack (empty shelves, as in the photo).
Compare with your reference photo saved as <code>assets/reference-photo-shoe-rack.jpg</code>.</p>
<img src="assets/reference-photo-bedside.jpg" alt="Reference photo of the light-wood bedside table with inset drawer, open cubby and tray top"
     style="width:100%;height:auto;border-radius:10px;margin-top:10px">
<p class="small">↑ Your bedside photo — the new bedside design below follows it: light wood, inset bottom drawer with round knob + lock,
open cubby, and the top shelf set below the side tops to form a tray (7.6 cm guard at the back).</p>

<div class="card warn"><h3>✅ ONE BOARD FOR BOTH — with the resized dimensions in this plan</h3>
<p><b>With the previous bigger sizes (shoe rack 110 × 34 × 64 cm + bedside 45 × 40 × 55 cm) the answer was NO:</b>
all parts including the drawer box (18 mm) totalled 2.870 m² = 96.4% of one sheet <i>before</i> saw kerf and trim — physically impossible on one board.</p>
<p><b>Resized a little (shoe rack 100 × 32 × 60 cm, bedside 40 × 35 × 50 cm), the answer is YES:</b>
all 17 parts total {a_area/1e6:.3f} m² = {a_pct:.1f}% of one 2440 × 1220 sheet, and the 4-strip layout in §3 fits with room spare.</p>
<ul>
<li><b>Buy: 1 × MDF 2440 × 1220 × 18 mm — ONE board only.</b> No second sheet, no 12 mm sheet.</li>
</ul>
<p class="small">One board = one finish for both pieces: buy plain MDF and stain the shoe rack walnut / paint the bedside light wood after cutting, or keep both pieces in a single finish. The drawer box is also cut from this same 18 mm board.</p></div>

<h2>1. How the sizes were calculated</h2>
<table>
<tr><th>Derivation</th><th>Calculation</th><th>Result</th></tr>
<tr><td>Shoe rack interior width</td><td>1000 − 2 × 18 (sides)</td><td><b>964</b></td></tr>
<tr><td>Shoe shelf depth</td><td>320 depth − 30 open-back inset (front flush)</td><td><b>290</b></td></tr>
<tr><td>Shoe shelf positions (from floor)</td><td>raised bottom shelf underside 120 · middle shelf underside 351 · top underside 582</td><td><b>120 / 351 / 582</b></td></tr>
<tr><td>Shoe tier clear heights</td><td>351 − (120+18) above bottom shelf · 582 − (351+18) above middle shelf</td><td><b>213 / 213</b></td></tr>
<tr><td>Bedside interior width</td><td>450 − 2 × 18</td><td><b>414</b></td></tr>
<tr><td>Bedside board depth</td><td>350 − 20 open-back inset (top shelf full 350)</td><td><b>330</b> (top shelf 350)</td></tr>
<tr><td>Bedside back guard</td><td>500 − 434 (top of top shelf)</td><td><b>66</b> tray back</td></tr>
<tr><td>Bedside stack (mm, from floor)</td><td>18 bottom + 200 drawer + 18 cubby floor + 180 cubby + 18 top shelf + 66 tray</td><td><b>500</b></td></tr>
<tr><td>Drawer front (inset between sides)</td><td>364 − 2×3 mm gaps wide; 200 cavity − 2×3 high</td><td><b>358 × 194</b></td></tr>
<tr><td>Drawer box width</td><td>364 opening − 2 × 13 slide allowance</td><td><b>338</b></td></tr>
<tr><td>Drawer box front/back width</td><td>338 − 2 × 18 (18 mm box sides)</td><td><b>302</b></td></tr>
<tr><td>Drawer box height</td><td>200 cavity − 50 clearance (bottom drawer, like the photo)</td><td><b>150</b></td></tr>
</table>
<p class="small">General formulas if you resize: interior width = overall width − 2 × carcass thickness · shelf depth = overall depth − open-back inset · guard height = overall height − top-shelf top level · drawer box width = interior width − 2 × slide allowance (12.5 mm for a standard ball-bearing slide).</p>

<h2>2. Complete cut list — give this to the cutter</h2>
<h3>All parts — one 18 mm board (shoe rack + bedside)</h3>{cut_table_html(sheet_codes[0])}
<h3>Bedside dimensions in cm (from your photo)</h3>
<table>
<tr><th>Part</th><th>Size in cm (W × D × thickness)</th><th>Cut size in mm</th><th>Qty</th></tr>
<tr><td>Overall bedside</td><td><b>40 × 35 × 50 cm</b></td><td>400 × 350 × 500</td><td>1</td></tr>
<tr><td>BD-01 Side panel</td><td>50 high × 35 deep × 1.8</td><td>500 × 350 × 18</td><td>2</td></tr>
<tr><td>BD-02 Top shelf (tray floor)</td><td>36.4 × 35 × 1.8</td><td>364 × 350 × 18</td><td>1</td></tr>
<tr><td>BD-03 Bottom board + cubby floor</td><td>36.4 × 33 × 1.8</td><td>364 × 330 × 18</td><td>2</td></tr>
<tr><td>BD-04 Drawer front (inset)</td><td>35.8 × 19.4 × 1.8</td><td>358 × 194 × 18</td><td>1</td></tr>
<tr><td>BD-05 Back guard rail</td><td>36.4 × 6.6 × 1.8</td><td>364 × 66 × 18</td><td>1</td></tr>
<tr><td>BD-06 Drawer box side</td><td>30 deep × 15 high × 1.8</td><td>300 × 150 × 18</td><td>2</td></tr>
<tr><td>BD-07 Drawer box front/back</td><td>30.2 × 15 × 1.8</td><td>302 × 150 × 18</td><td>2</td></tr>
<tr><td>BD-08 Drawer bottom</td><td>33.8 × 30 × 1.8</td><td>338 × 300 × 18</td><td>1</td></tr>
<tr><td>Cubby clear height</td><td>18 cm</td><td>180</td><td>—</td></tr>
<tr><td>Board undersides from floor</td><td>bottom 0 · cubby floor 21.8 · top shelf 41.6 cm</td><td>0 / 218 / 416</td><td>—</td></tr>
</table>
<p class="small">“Cut size” = finished size after cutting allowances. Grain runs along the 2440 mm direction of the sheet (marked → on the diagrams); plain MDF has weak grain, but keep the drawer front grain horizontal as drawn. BD-08 drawer bottom is rotated in Strip 3 on the sheet (hidden under the box).</p>

<h2>3. One-board layout — 18 mm (rip into 4 strips, then cross-cut)</h2>
{svg_sheet}
{strip_table_html(SHEETS_BUILT[0])}
<ul>
<li>Rip Strips at <b>320</b> (shoe sides + top), <b>290</b> (shoe shelves), <b>350</b> (bedside sides/top shelf/boards + drawer bottom) and <b>194</b> wide (drawer front, guard, drawer-box parts) — 4 mm kerf between strips, 5 mm trim each outside edge.</li>
<li>Cross-cut each strip in the order shown left → right.</li>
<li>Secondary rips: <b>BD-03</b> boards 350 → 330 wide (20 mm sliver); <b>BD-05</b> guard segment 194 → 66 wide; <b>BD-06/07</b> drawer-box segments 194 → 150 wide. <b>BD-08</b> drawer bottom is cut rotated in Strip 3 (300 along × 338 across) — same finished rectangle 338 × 300.</li>
<li>Reusable offcuts: strip ends 258 × 320, 498 × 290, 484 × 194, the thin 18 × 350 end of Strip 3, the ±44 mm remainder strip, and the slivers above — about a fifth of the board in total.</li>
</ul>

<h2>4. Finished furniture dimensions (elevations)</h2>
<h3>Shoe rack (big, walnut photo style) — 1000 × 320 × 600</h3>{svg_shoe}
<h3>Bedside table (photo style) — 400 × 350 × 500, sides to floor</h3>{svg_bed}
<h3>Drawer box detail</h3>{svg_drawer}

<h2>5. Shapes — what to tell the cutter</h2>
<div class="card ok"><b>All 17 parts are simple rectangles.</b> No curves, angles or circles are needed for the sheet cutting.
Optional shaping after cutting (with a jigsaw / router, not on the panel saw):</div>
<ul>
<li><b>BD-04 drawer front:</b> optionally round/chamfer the front corners (e.g. R10) or fit a bevelled edge-band profile — purely decorative. Drill the handle hole(s) <i>after</i> choosing the handle (hole spacing depends on the handle you buy).</li>
<li><b>SH-01 shoe sides:</b> optionally round the top-front corner (R25 template) — purely decorative.</li>
<li><b>Bedside side tops (photo style):</b> the front-top corners of BD-01 sides are rounded in the photo (R~30 mm template) — optional shaping after sheet cutting.</li>
<li>No shaped offcuts are wasted by these options — check with a template before cutting.</li>
</ul>

<h2>6. Hardware &amp; consumables</h2>
<table>
<tr><th>Item</th><th>Qty / size</th><th>Notes</th></tr>
<tr><td>Drawer slides</td><td>1 pair, 300 mm ball-bearing side-mount</td><td>Box width 338 already allows 13 mm/side; box is 30 cm deep × 15 cm high. Confirm with the slide chart that a 300 box depth suits the slide you buy; if not, shorten BD-06/BD-08 depth only.</td></tr>
<tr><td>Drawer knob + lock</td><td>1 round knob (+ lock optional, as in the photo)</td><td>Drill BD-04 after purchase: lock hole above the knob, both centred horizontally.</td></tr>
<tr><td>Screws</td><td>±80 × 4 × 30 mm confirmat/wood screws</td><td>Pre-drill MDF near edges to avoid splitting. Glue + screws at every shelf joint.</td></tr>
<tr><td>Edge banding</td><td>±8 m of 18–22 mm (buy a 10 m roll)</td><td>Front edges only: shoe sides 2×600 + shoe boards 3×964 + bed sides 2×500 + bed boards 3×364 + drawer front perimeter ±1104 ≈ 7.3 m.</td></tr>
<tr><td>Anti-tip strap</td><td>1 (shoe rack to wall)</td><td>Recommended — a loaded tall rack can tip.</td></tr>
<tr><td>Glue, filler, sandpaper, paint/laminate finish</td><td>as needed</td><td>Sand cut edges before edge-banding/painting.</td></tr>
</table>

<h2>7. Assembly order (summary)</h2>
<ol>
<li>Edge-band all front edges. Dry-fit each carcass before gluing.</li>
<li><b>Shoe rack (big):</b> screw/glue the raised bottom shelf between the sides with its underside <b>120 mm</b> above the floor → middle shelf with underside at <b>351 mm</b> → top panel between sides at the top (underside 582) → square it up. Open back like the photo (shelves stop 30 mm short of the rear edge) → wall strap.</li>
<li><b>Bedside (photo style):</b> bottom board between the floor-length sides at floor level → cubby floor board (underside 218 mm) → top shelf (underside 416 mm) → back guard rail (364 × 66) screwed on top of the top shelf at the rear edge → assemble drawer box (18 mm sides/front/back, bottom underneath, glue + screws) → fit slides → screw the inset drawer front BD-04 (358 × 194) to the box front, centred in the opening with 3 mm gaps → drill + fit knob (and lock).</li>
<li>Check drawer slides run freely <i>before</i> final tightening; shim with thin cardboard if a runner binds (MDF flexes).</li>
</ol>

<h2>8. Before cutting — confirm these on site</h2>
<ul>
<li>☐ Tallest shoe ≤ <b>±190 mm</b> high fits the 213 tiers (most boots included). Check the 120 slipper gap suits flat shoes/slippers stored underneath.</li>
<li>☐ Shoe length ≤ ±290 mm fits the 320 depth / 290 shelf front-to-back (most adult shoes; large boots may overhang slightly at the open back).</li>
<li>☐ Bedside height 50 cm suits your mattress top (measure floor → top of mattress; 45–60 cm is the usual range). The cubby (18 cm clear) takes books/magazines up to ±17 cm tall.</li>
<li>☐ <b>One board only:</b> plain 18 mm MDF to stain (shoe rack walnut) / paint (bedside light) after cutting, or a single wood-grain melamine for both pieces. The previous two-finish sizes (110 cm rack + 45 cm bedside) do <b>not</b> fit one board — this plan is resized so they do.</li>
<li>☐ Drawer slide brand/length confirmed against the 300 mm box depth (300 mm slides).</li>
</ul>
<p class="small">Generated plan — sizes are finished dimensions. Keep this list with the offcuts; about a fifth of the one board remains in usable strips (see §3) for a small shelf, magazine rack or drawer organisers.</p>
</body></html>"""


def build_md():
    a_area, _, a_pct = sheet_stats(SHEETS_BUILT[0])
    lines = []
    lines.append("# MDF Cutting Plan — Shoe Holder & Bedside Table with Drawer\n")
    lines.append("Sheet size **2440 × 1220 mm**, all sizes in **mm**. Diagrams: see `cutting-plan.html` / `cutting-plan.pdf`.\n")
    lines.append("## Finished sizes\n")
    lines.append("- **Shoe rack (big, photo style):** 100 W × 32 D × 60 H cm (1000 × 320 × 600 mm), open back, raised bottom shelf (12 cm slipper gap), tiers 213 clear + top surface")
    lines.append("- **Bedside table (photo style, cm):** 40 W × 35 D × 50 H cm (400 × 350 × 500 mm), inset bottom drawer + open cubby + tray top, sides to the floor\n")
    lines.append("## Sheets to buy\n")
    lines.append(f"- **ONE board — 1 × 18 mm (2440 × 1220):** all parts (both pieces incl. drawer box) {a_area/1e6:.3f} m² ({a_pct:.1f}% of sheet)")
    lines.append("- **Previous bigger sizes on one board? NO** — shoe rack 110 × 34 × 64 cm + bedside 45 × 40 × 55 cm totalled 2.870 m² (96% of a sheet) before kerf/trim. **Resized (100 × 32 × 60 cm + 40 × 35 × 50 cm): YES** — see strip layout. One board = one finish; stain/paint after cutting. No second/thinner sheet needed.\n")
    for sheet in SHEETS_BUILT:
        meta = sheet["meta"]
        lines.append(f"## {meta['title']}\n")
        lines.append("| Code | Furniture | Part | Cut size L × W | Qty | Notes |")
        lines.append("|---|---|---|---|---|---|")
        seen = []
        for p in sheet["placements"]:
            if p["code"] in seen:
                continue
            seen.append(p["code"])
            furn, name, size, thick, note = PARTS[p["code"]]
            lines.append(f"| {p['code']} | {furn} | {name} | **{size}** | {QTY[p['code']]} | {note} |")
        lines.append("")
        lines.append("Strip cutting order (left → right along 2440):\n")
        for st, (sw, pieces) in zip(sheet["strips"], meta["strips"]):
            seq = " → ".join(f"{c} {dx}×{dy}" for c, dx, dy in pieces)
            leftover = (SHEET_L - TRIM) - st["end_x"]
            lines.append(f"- **Strip {st['index']}** ({st['width']} wide): {seq} · end offcut {leftover} × {st['width']}")
        lines.append("")
    lines.append("## Shapes\n")
    lines.append("All parts are rectangles. Optional after cutting: rounded drawer-front corners, rounded shoe-side top-front corner, rounded bedside side top-front corners (photo style), knob/lock holes in the drawer front.\n")
    lines.append("## Hardware\n")
    lines.append("- 1 pair 300 mm ball-bearing drawer slides; 1 round drawer knob (+ lock optional, photo style); ±80 × 4×30 screws; ±10 m edge banding; anti-tip wall strap for the shoe rack; wood glue. No legs (bedside sides to floor), no 12 mm sheet.\n")
    lines.append("## Key derivations\n")
    lines.append("- Shoe interior 964 = 1000 − 2×18; shelf depth 290 = 320 − 30 open-back inset; shelf undersides at 120 (raised bottom), 351 (middle), 582 (top); tiers 213/213 clear; no back panel.")
    lines.append("- Bedside (cm: 40 × 35 × 50): interior 36.4 = 40 − 2×1.8; boards 33 deep (top shelf 35), open back; stack 1.8 bottom + 20 drawer + 1.8 cubby floor + 18 cubby + 1.8 top shelf + 6.6 tray guard = 50; inset drawer front 35.8 × 19.4 (3 mm gaps); drawer box 33.8 × 30 × 15 cm, front/back 30.2 wide (all 18 mm, same one board).")
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------
# PDF (reportlab canvas, A4 portrait)
# ----------------------------------------------------------------------------
def build_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.pdfgen import canvas as pdfcanvas

    W, H = A4
    c = pdfcanvas.Canvas(path, pagesize=A4)
    c.setTitle("MDF Cutting Plan - Shoe Rack & Bedside Table")

    def text_lines(x, y, lines, size=11, leading=15, font="Helvetica"):
        c.setFont(font, size)
        for ln in lines:
            c.drawString(x, y, ln)
            y -= leading
        return y

    def wrap_table(x, y, col_w, rows, header=True, row_h=17, fs=9.5):
        # header
        if header:
            c.setFillColor(HexColor("#2c5f7c"))
            c.rect(x, y - row_h, sum(col_w), row_h, stroke=0, fill=1)
            c.setFillColor(white); c.setFont("Helvetica-Bold", fs)
            cx = x
            for j, cell in enumerate(rows[0]):
                c.drawString(cx + 5, y - row_h + 5, str(cell)); cx += col_w[j]
            c.setFillColor(black); y -= row_h
        c.setFont("Helvetica", fs)
        for r in rows[1:]:
            cx = x
            yy = y - row_h + 5
            for j, cell in enumerate(r):
                c.drawString(cx + 5, yy, str(cell)); cx += col_w[j]
            y -= row_h
            c.setStrokeColor(HexColor("#cccccc")); c.line(x, y, x + sum(col_w), y)
        return y

    def draw_sheet_pdf(sheet, x, y_top, width):
        meta = sheet["meta"]
        sx = width / SHEET_L
        h = SHEET_W * sx
        y0 = y_top - h
        c.setFillColor(HexColor("#f3efe8")); c.rect(x, y0, width, h, stroke=1, fill=1)
        c.setStrokeColor(HexColor("#999999")); c.setDash(4, 3)
        c.rect(x + TRIM * sx, y0 + TRIM * sx, (SHEET_L - 2 * TRIM) * sx, (SHEET_W - 2 * TRIM) * sx, stroke=1, fill=0)
        c.setDash()
        for p in sheet["placements"]:
            px = x + p["x"] * sx
            py = y0 + (SHEET_W - (p["y"] + p["dy"])) * sx
            pw, ph = p["dx"] * sx, p["dy"] * sx
            c.setFillColor(HexColor(COL[p["furniture"]])); c.setStrokeColor(black)
            c.rect(px, py, pw, ph, stroke=1, fill=1)
            if pw > 34 and ph > 11:
                c.setFillColor(white); c.setFont("Helvetica-Bold", min(8, ph * 0.4))
                c.drawCentredString(px + pw / 2, py + ph / 2 - 2, p["code"])
        c.setFillColor(black)
        return y0

    # --- page 1: title + summary + cut lists
    y = H - 48
    c.setFont("Helvetica-Bold", 22); c.drawString(40, y, "MDF Cutting Plan"); y -= 26
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "ONE BOARD: shoe holder (1000 x 320 x 600)  +  bedside (400 x 350 x 500 = 40x35x50 cm)"); y -= 20
    c.setFont("Helvetica", 11)
    y = text_lines(40, y, [
        "Sheet size 2440 x 1220 mm. All sizes in mm. All main parts are rectangles.",
        "Buy ONE board only: 1 x MDF 2440 x 1220 x 18 mm for BOTH pieces (incl. drawer box).",
        "Previous bigger sizes (110cm rack + 45cm bedside) were 96% of a sheet before kerf = NO. Resized below = YES.",
        "Layouts allow 5 mm edge trim + 4 mm saw kerf. Give the cutter this PDF (cut list + sheet diagrams).",
    ], leading=16)
    y -= 8
    a_area, _, a_pct = sheet_stats(SHEETS_BUILT[0])
    y = text_lines(40, y, [
        f"ONE BOARD (18 mm): all 17 parts for both pieces = {a_area/1e6:.3f} m2 = {a_pct:.1f}% of the sheet",
        "One board = one finish: stain shoe rack walnut / paint bedside light wood after cutting (or single finish).",
        "",
        "DERIVATIONS",
        "Shoe rack: interior 964 = 1000-2x18 | shelf depth 290 = 320-30 open-back inset | no back panel",
        "           shelf undersides 120 (raised bottom) / 351 (middle) / 582 (top) -> tiers 213 / 213 clear",
        "Bedside:   interior 364 = 400-2x18 | boards 330 deep (top shelf 350), open back | guard 66 above top shelf",
        "           stack (mm): 18 bottom + 200 drawer + 18 cubby floor + 180 cubby + 18 top shelf + 66 tray = 500",
        "           drawer front inset 358x194 (3 mm gaps) | box 338 wide = 364-2x13 slides, 300 deep, 150 high",
    ], leading=16)
    y -= 6
    for sheet, title in zip(SHEETS_BUILT, ("ONE BOARD - 18 mm CUT LIST (both pieces)",)):
        c.setFont("Helvetica-Bold", 13); c.drawString(40, y, title); y -= 6
        rows = [["Code", "Furniture", "Part", "Cut size", "Qty"]]
        for code, (furn, name, size, th, note) in PARTS.items():
            if any(pl["code"] == code for pl in sheet["placements"]):
                rows.append([code, furn.replace("Bedside table", "Bedside"), name, size, str(QTY[code])])
        y = wrap_table(40, y, [52, 92, 185, 95, 40], rows)
        y -= 18
    c.setFont("Helvetica", 9.5)
    y = text_lines(40, y, [
        "Notes: SH-03 x2 identical (raised bottom + middle shelf). BD-03 x2 identical (bottom board + cubby floor).",
        "BD-07 x2 = drawer box front + back. BD-08 drawer bottom sits under the box (rotated in Strip 3 on the sheet).",
        "All rectangles - no curves needed. Optional: rounded drawer-front corners, round the shoe",
        "side top-front corner (R25) and bedside side tops (photo style, R30); drill knob/lock holes after buying hardware.",
    ], leading=14)
    c.showPage()

    # --- page 2: one-board layout
    y = H - 44
    c.setFont("Helvetica-Bold", 16); c.drawString(40, y, "One-board layout - 18 mm MDF (both pieces)"); y -= 22
    c.setFont("Helvetica", 10.5)
    y = text_lines(40, y, ["Rip strips 320 / 290 / 350 / 194 wide. Cross-cut in order left to right, then rip segments down:",
                           "BD-03 boards 350->330; BD-05 guard 194->66; BD-06/07 box parts 194->150. BD-08 rotated in Strip 3."], leading=15)
    y = draw_sheet_pdf(SHEETS_BUILT[0], 40, y - 6, W - 80) - 10
    for st in SHEETS_BUILT[0]["strips"]:
        pieces = SHEETS_BUILT[0]["meta"]["strips"][st["index"] - 1][1]
        seq = "  ->  ".join(f"{cd} {dx}x{dy}" for cd, dx, dy in pieces)
        leftover = (SHEET_L - TRIM) - st["end_x"]
        c.setFont("Helvetica-Bold", 9.5); c.drawString(40, y, f"Strip {st['index']} ({st['width']} wide):"); y -= 12
        c.setFont("Helvetica", 8); c.drawString(52, y, seq); y -= 12
        c.setFont("Helvetica", 9.5); c.drawString(52, y, f"end offcut {leftover} x {st['width']}"); y -= 18
    c.showPage()

    # --- page 3: elevations (simple schematic boxes with dimensions)
    # --- page 4: elevations (simple schematic boxes with dimensions)
    y = H - 44
    c.setFont("Helvetica-Bold", 16); c.drawString(40, y, "Finished sizes - elevations"); y -= 20
    # shoe front schematic
    def box(x, yb, w_mm, h_mm, s, fill=None, label=None):
        c.setStrokeColor(black)
        if fill: c.setFillColor(HexColor(fill))
        c.rect(x, yb, w_mm * s, h_mm * s, stroke=1, fill=1 if fill else 0)
        if label:
            c.setFillColor(white if fill else black); c.setFont("Helvetica", 8)
            c.drawCentredString(x + w_mm * s / 2, yb + h_mm * s / 2 - 3, label)
        c.setFillColor(black)
    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Shoe rack FRONT 1000 W x 600 H (tiers 213 + top, open back)"); y -= 8
    s = 0.44; x0, yb = 40, y - 600 * s
    box(x0, yb, 1000, 600, s)
    for z0 in (120, 351):
        box(x0 + 18 * s, yb + z0 * s, 964, 18, s, "#c99a63")
    box(x0 + 18 * s, yb + 582 * s, 964, 18, s, "#c99a63")
    c.setFont("Helvetica", 10); c.drawString(x0 + 1010 * s + 8, yb + 290 * s, "600 H"); c.drawString(x0, yb - 18, "1000 W   |   interior 964   |   shelves 964x290   |   open back, bottom shelf raised 120")
    y = yb - 44
    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Bedside FRONT 400 W x 500 H (40x35x50 cm, sides to floor)"); y -= 8
    s = 0.62; x0, yb = 60, y - 500 * s
    box(x0, yb, 400, 500, s)
    box(x0 + 21 * s, yb + 21 * s, 358, 194, s, "#e8b07a", "inset drawer front 358x194")
    box(x0 + 18 * s, yb + 0 * s, 364, 18, s, "#c99a63"); box(x0 + 18 * s, yb + 218 * s, 364, 18, s, "#c99a63"); box(x0 + 18 * s, yb + 416 * s, 364, 18, s, "#c99a63")
    c.setFont("Helvetica", 10); c.drawString(x0, yb - 18, "400 W | cubby 180 high | tray 66 above top shelf | box 338x300x150 on 300 slides")
    y = yb - 52
    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Hardware: 1 pr 300 slides, 1 round knob (+lock), ~80 x 4x30 screws,"); y -= 16
    c.setFont("Helvetica", 11); c.drawString(40, y, "~10 m edge banding (front edges), anti-tip strap, glue. ONE 18 mm board total.")
    y -= 26
    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Confirm before cutting:"); y -= 17
    c.setFont("Helvetica", 11)
    y = text_lines(40, y, [
        "- Tallest shoe <= ~190 high fits 213 tiers. Slipper gap under raised bottom shelf: 120.",
        "- Shoe length <= ~290 fits 320 depth. Bedside/mattress height check (500 overall).",
        "- Slide maker's chart for box depth 300; knob/lock holes drilled after hardware chosen.",
        "- ONE board = one finish: plain 18 mm, stain walnut (shoe) / paint light (bedside) after cutting.",
    ], leading=16)
    c.showPage()
    c.save()


def main():
    os.makedirs("assets", exist_ok=True)
    svg_sheet = sheet_svg(SHEETS_BUILT[0])
    svg_shoe = shoe_elevations_svg(); svg_bed = bed_elevations_svg(); svg_drawer = drawer_svg()
    svg_outcome = outcome_combined_svg()
    for name, svg in (("one-board-18mm.svg", svg_sheet),
                      ("shoe-rack-elevations.svg", svg_shoe), ("bedside-elevations.svg", svg_bed),
                      ("drawer-detail.svg", svg_drawer),
                      ("design-outcome.svg", svg_outcome),
                      ("design-outcome-shoe-rack.svg", outcome_shoe_svg()),
                      ("design-outcome-bedside.svg", outcome_bed_svg())):
        with open(os.path.join("assets", name), "w") as f:
            f.write(svg)
    with open("cutting-plan.html", "w") as f:
        f.write(build_html(svg_sheet, svg_shoe, svg_bed, svg_drawer, svg_outcome))
    with open("cutting-plan.md", "w") as f:
        f.write(build_md())
    build_pdf("cutting-plan.pdf")
    # validation summary
    for s in SHEETS_BUILT:
        area, total, pct = sheet_stats(s)
        print(f"Sheet {s['meta']['id']}: {len(s['placements'])} pieces, net {area/1e6:.3f} m2 ({pct:.1f}%), "
              f"max x-end {max(p['x']+p['dx'] for p in s['placements'])}, max y-end {max(p['y']+p['dy'] for p in s['placements'])}")
    print("Quantities:", QTY)
    print("Wrote cutting-plan.html, cutting-plan.md, cutting-plan.pdf, assets/*.svg")


if __name__ == "__main__":
    main()
