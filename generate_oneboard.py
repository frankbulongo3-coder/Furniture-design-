#!/usr/bin/env python3
"""
ONLY the one-board layout (18 mm): rip into 4 strips, then cross-cut.
Board 2440 x 1220 mm (244 x 122 cm), trim 5 mm, kerf 4 mm.
Data reused from verified generate_cutting_plan placements.
Outputs: one-board-layout-cm.html (self-contained), one-board-layout-cm.pdf (2 pp).
All dimensions in cm. Minimal text.
"""
import os
import re

import generate_cutting_plan as g

SHEET = g.SHEETS_BUILT[0]
STRIPS = SHEETS_STRIPS = [(s["y"], s["width"]) for s in SHEET["strips"]]  # mm
PLACEMENTS = SHEET["placements"]
COL = {"Shoe rack": "#a9743f", "Bedside table": "#e6d3ab"}
TCOL = {"Shoe rack": "#ffffff", "Bedside table": "#5d4a2e"}


def cm(mm):
    return "%g" % (mm / 10.0)


def finished(code):
    a, b = [int(x) for x in re.findall(r"\d+", g.PARTS[code][2])][:2]
    return f"{cm(a)}×{cm(b)}"


def strip_of(p):
    for i, (y0, w) in enumerate(STRIPS):
        if y0 - 5 <= p["y"] < y0 + w:
            return i
    return None


# ---------------------------------------------------------------- board diagram
def board_svg():
    out = ['<svg viewBox="-15 -8 274 142" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="One board layout: rip into four strips then cross-cut, centimetres" '
           'style="width:100%;height:auto;display:block;background:#f3efe8">']
    out.append('<defs><pattern id="hatchB" width="3.2" height="3.2" patternUnits="userSpaceOnUse">'
               '<rect width="3.2" height="3.2" fill="#efe8d8"/><path d="M0 3.2 L3.2 0" stroke="#c9b891" stroke-width="0.45"/></pattern></defs>')
    # strip bands + separators
    for i, (y0, w) in enumerate(STRIPS):
        out.append(f'<rect x="0" y="{y0/10:.1f}" width="244" height="{w/10:.1f}" fill="#f8f1de"/>')
        cy = (y0 + w/2) / 10
        out.append(f'<text x="-10.5" y="{cy:.1f}" text-anchor="middle" font-family="Arial" font-size="3.3" '
                   f'font-weight="bold" fill="#6b5b3e" transform="rotate(-90 -10.5 {cy:.1f})">{i+1} · {cm(w)}</text>')
    for yb in [STRIPS[0][0]] + [y0 + w for y0, w in STRIPS]:
        out.append(f'<line x1="0" y1="{yb/10:.1f}" x2="244" y2="{yb/10:.1f}" stroke="#b9ac93" stroke-width="0.35" stroke-dasharray="2 1.4"/>')
    out.append('<rect x="0" y="0" width="244" height="122" fill="none" stroke="#4a4234" stroke-width="0.7"/>')
    out.append('<rect x="0.5" y="0.5" width="243" height="121" fill="none" stroke="#a99a7f" stroke-width="0.35" stroke-dasharray="2 1.2"/>')
    # leftover end zones (hatched) per strip
    for i, (y0, w) in enumerate(STRIPS):
        ps = sorted([p for p in PLACEMENTS if strip_of(p) == i], key=lambda p: p["x"])
        end_mm = max(p["x"] + p["dx"] for p in ps)
        lx = end_mm / 10
        out.append(f'<rect x="{lx:.1f}" y="{y0/10:.1f}" width="{243.5-lx:.1f}" height="{w/10:.1f}" fill="#ece1c8"/>')
        left_cm = (2435 - end_mm) / 10
        if left_cm >= 12:
            out.append(f'<text x="{(lx+243.5)/2:.1f}" y="{y0/10 + w/20 + 1.1:.1f}" text-anchor="middle" font-family="Arial" '
                       f'font-size="3" fill="#8a7350">{cm(2435-end_mm)} left</text>')
    # pieces
    for p in PLACEMENTS:
        x, y, w, h = p["x"]/10, p["y"]/10, p["dx"]/10, p["dy"]/10
        furn = p["furniture"]
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{COL[furn]}" '
                   f'fill-opacity="0.94" stroke="#3c3428" stroke-width="0.45"/>')
        cx, cy = x + w/2, y + h/2
        tc = TCOL[furn]
        if h < 9:  # BD-05 thin piece: one combined line
            out.append(f'<text x="{cx:.1f}" y="{cy+0.95:.1f}" text-anchor="middle" font-family="Arial" font-size="2.55" '
                       f'font-weight="bold" fill="{tc}">{p["code"]} · {finished(p["code"])}</text>')
        else:
            fs = 3.3 if h >= 19 else 2.7
            out.append(f'<text x="{cx:.1f}" y="{cy-0.3:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs}" '
                       f'font-weight="bold" fill="{tc}">{p["code"]}</text>')
            out.append(f'<text x="{cx:.1f}" y="{cy+2.6:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs-0.45:.1f}" '
                       f'fill="{tc}">{finished(p["code"])}</text>')
    out.append('<line x1="0" y1="127" x2="244" y2="127" stroke="#4a4234" stroke-width="0.5"/>'
               '<text x="122" y="131.5" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333">244 cm</text>')
    out.append('<line x1="-8" y1="0" x2="-8" y2="122" stroke="#4a4234" stroke-width="0.5"/>'
               '<text x="-11.5" y="61" text-anchor="middle" font-family="Arial" font-size="4" font-weight="bold" fill="#333" '
               'transform="rotate(-90 -11.5 61)">122 cm</text>')
    out.append('</svg>')
    return "\n".join(out)


# ---------------------------------------------------------------- strip sequences
def bars_svg():
    out = ['<svg viewBox="-14 -6 272 108" xmlns="http://www.w3.org/2000/svg" role="img" '
           'aria-label="Cross-cut sequence for each of the four strips, centimetres" '
           'style="width:100%;height:auto;display:block;background:#fff">']
    out.append('<defs><pattern id="hatchS" width="2.6" height="2.6" patternUnits="userSpaceOnUse">'
               '<rect width="2.6" height="2.6" fill="#efe8d8"/><path d="M0 2.6 L2.6 0" stroke="#c9b891" stroke-width="0.4"/></pattern></defs>')
    for i, (y0, w) in enumerate(STRIPS):
        top = 4 + i * 24
        out.append(f'<text x="0" y="{top-1.4:.1f}" font-family="Arial" font-size="3.4" font-weight="bold" fill="#2b2118">'
                   f'STRIP {i+1} — {cm(w)} cm wide</text>')
        out.append(f'<rect x="0" y="{top}" width="244" height="13" fill="#f8f1de" stroke="#a99a7f" stroke-width="0.35"/>')
        ps = sorted([p for p in PLACEMENTS if strip_of(p) == i], key=lambda p: p["x"])
        end_mm = max(p["x"] + p["dx"] for p in ps)
        out.append(f'<rect x="{end_mm/10:.1f}" y="{top}" width="{243.5-end_mm/10:.1f}" height="13" fill="#ece1c8"/>')
        if (2435 - end_mm) / 10 >= 12:
            out.append(f'<text x="{(end_mm/10+243.5)/2:.1f}" y="{top+8}" text-anchor="middle" font-family="Arial" '
                       f'font-size="2.9" fill="#8a7350">{cm(2435-end_mm)} left</text>')
        for p in ps:
            x, wcm = p["x"]/10, p["dx"]/10
            tc = TCOL[p["furniture"]]
            out.append(f'<rect x="{x:.1f}" y="{top}" width="{wcm:.1f}" height="13" fill="{COL[p["furniture"]]}" '
                       f'fill-opacity="0.94" stroke="#3c3428" stroke-width="0.4"/>')
            fs = 2.9 if wcm >= 24 else 2.4
            out.append(f'<text x="{x+wcm/2:.1f}" y="{top+5.6:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs}" '
                       f'font-weight="bold" fill="{tc}">{p["code"]}</text>')
            out.append(f'<text x="{x+wcm/2:.1f}" y="{top+9.3:.1f}" text-anchor="middle" font-family="Arial" font-size="{fs-0.3:.1f}" '
                       f'fill="{tc}">{cm(p["dx"])}</text>')
            # cumulative end tick + label
            ex = (p["x"] + p["dx"]) / 10
            out.append(f'<line x1="{ex:.1f}" y1="{top+13}" x2="{ex:.1f}" y2="{top+14.6}" stroke="#333" stroke-width="0.4"/>')
            out.append(f'<text x="{ex:.1f}" y="{top+18.6}" text-anchor="middle" font-family="Arial" font-size="2.5" fill="#333">{cm(p["x"]+p["dx"])}</text>')
    out.append('<text x="0" y="99" font-family="Arial" font-size="2.7" fill="#666">numbers under ticks = cumulative cm from left edge (incl. 0.5 trim · 0.4 kerf between cuts)</text>')
    out.append('</svg>')
    return "\n".join(out)


# ---------------------------------------------------------------- HTML (single file)
CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0;background:#f3eee3;color:#2b2118}
.wrap{max-width:1180px;margin:0 auto;padding:34px 26px 56px}
.rule{height:3px;background:#7a4a28;margin-bottom:22px}
.eyebrow{letter-spacing:3px;font-size:12px;color:#a07c4f;font-weight:bold}
h1{font-family:Georgia,'Times New Roman',serif;font-size:42px;margin:6px 0 4px;font-weight:normal}
.sub{color:#6b5b3e;font-size:16px}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 4px}
.chip{background:#2b2118;color:#f3e9d7;border-radius:999px;padding:8px 18px;font-weight:bold;font-size:15px}
.chip.alt{background:#fff;color:#7a4a28;border:2px solid #7a4a28}
.sec{display:flex;align-items:baseline;gap:14px;margin:34px 0 12px;border-bottom:2px solid #7a4a28;padding-bottom:6px}
.sec .no{font-family:Georgia,serif;font-size:26px;color:#b08d57}
.sec h2{font-family:Georgia,serif;font-weight:normal;font-size:24px;margin:0}
.card{background:#fff;border:1px solid #ddd2bd;border-radius:14px;padding:16px;box-shadow:0 2px 10px rgba(60,40,20,.06)}
.cap{font-family:Georgia,serif;text-align:center;color:#6b5b3e;margin-top:10px;font-size:15px}
.snapshot{font-size:13px;color:#666;text-align:center;margin-top:10px}
@media print{body{background:#fff}}
"""


def build_html():
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>One-Board Layout — 18 mm (cm)</title><style>{CSS}</style></head><body>
<div class="wrap">
<div class="rule"></div>
<div class="eyebrow">ONE BOARD · 18 mm · CUTTING LAYOUT</div>
<h1>One-Board Layout</h1>
<div class="sub">244 × 122 cm — rip into 4 strips, then cross-cut. Every size in centimetres.</div>
<div class="chips">
<span class="chip">17 pieces · net 78.8%</span>
<span class="chip alt">Strips 32 · 29 · 35 · 19.4 cm</span>
<span class="chip alt">Kerf 0.4 · trim 0.5</span>
</div>

<div class="sec"><span class="no">01</span><h2>Board — 244 × 122 cm</h2></div>
<div class="card">{board_svg()}<div class="cap">Brown = shoe rack parts · pale = bedside parts · hatched = leftover</div></div>

<div class="sec"><span class="no">02</span><h2>Cross-Cut Sequences</h2></div>
<div class="card">{bars_svg()}<div class="cap">Cut each strip left → right · tick numbers = cm from left edge</div></div>

<p class="snapshot">Secondary rips: BD-03 boards 35 → 33 cm · BD-05 guard 19.4 → 6.6 cm · BD-06/07 segments 19.4 → 15 cm · BD-08 drawer bottom cut rotated (30 along × 33.8 across, finished 33.8 × 30)</p>
</div>
</body></html>"""


# ---------------------------------------------------------------- PDF (2 pages)
def build_pdf(path):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.pdfgen import canvas as pdfcanvas

    Wp, Hp = landscape(A4)
    c = pdfcanvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle("One-Board Layout 18 mm (cm)")
    DBROWN = HexColor("#5f3d22"); LGREY = HexColor("#b09a76")
    SERIFB = "Times-Bold"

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
        if stroke: c.setStrokeColor(stroke)
        c.setLineWidth(lw)
        c.rect(x, y, w, h, stroke=1, fill=1 if fill else 0)
        c.setFillColor(black)

    def header(title, sub=""):
        c.setStrokeColor(HexColor("#7a4a28")); c.setLineWidth(2.5)
        c.line(36, Hp-24, Wp-36, Hp-24)
        c.setFillColor(black); c.setFont(SERIFB, 21)
        c.drawString(36, Hp-48, title)
        if sub:
            c.setFont("Helvetica", 10); c.setFillColor(HexColor("#6b5b3e"))
            c.drawString(36, Hp-62, sub); c.setFillColor(black)

    # page 1 — board
    header("One-Board Layout — 18 mm", "244 x 122 cm · rip into 4 strips (32 / 29 / 35 / 19.4), then cross-cut · kerf 0.4 · trim 0.5")
    x0, ytop = 66, Hp-78
    s = (Wp-140) / 244.0
    y0 = ytop - 122*s
    rect(x0, y0, 244*s, 122*s, "#f8f1de", black, 1.2)
    for i, (sy, sw) in enumerate(STRIPS):
        yy = y0 + (122 - (sy+sw)/10)*s
        c.setStrokeColor(HexColor("#b9ac93")); c.setDash(4, 3)
        c.line(x0, yy, x0+244*s, yy); c.line(x0, yy+sw/10*s, x0+244*s, yy+sw/10*s); c.setDash()
        c.saveState(); c.translate(x0-16, yy+sw/20*s); c.rotate(90)
        c.setFont("Helvetica-Bold", 10); c.setFillColor(HexColor("#6b5b3e"))
        c.drawCentredString(0, 0, f"{i+1} · {cm(sw)}"); c.restoreState(); c.setFillColor(black)
        ps = sorted([p for p in PLACEMENTS if strip_of(p) == i], key=lambda p: p["x"])
        end_mm = max(p["x"] + p["dx"] for p in ps)
        lx = x0 + end_mm/10*s
        rect(lx, yy, (243.5-end_mm/10)*s, sw/10*s, "#efe8d8", None, 0)
        if (2435-end_mm)/10 >= 12:
            c.setFont("Helvetica", 9); c.setFillColor(HexColor("#8a7350"))
            c.drawCentredString((lx+x0+243.5*s)/2, yy+sw/20*s-3, f"{cm(2435-end_mm)} left")
            c.setFillColor(black)
    for p in PLACEMENTS:
        px = x0 + p["x"]/10*s
        py = y0 + (122 - (p["y"]+p["dy"])/10)*s
        pw, ph = p["dx"]/10*s, p["dy"]/10*s
        rect(px, py, pw, ph, COL[p["furniture"]], DBROWN, 1)
        c.setFillColor(white if p["furniture"] == "Shoe rack" else HexColor("#5d4a2e"))
        if ph < 26:
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(px+pw/2, py+ph/2-3, f'{p["code"]} {finished(p["code"])}')
        elif pw > 30:
            c.setFont("Helvetica-Bold", 9)
            c.drawCentredString(px+pw/2, py+ph/2+6, p["code"])
            c.setFont("Helvetica", 8)
            c.drawCentredString(px+pw/2, py+ph/2-5, finished(p["code"]))
        c.setFillColor(black)
    dim_h(x0, x0+244*s, y0-20, "244 cm")
    dim_v(x0-30, y0, y0+122*s, "122 cm")
    c.setFont("Helvetica", 10)
    c.drawCentredString(Wp/2, 40, "Brown = shoe rack parts · pale = bedside parts · 17 pieces, net 78.8%")
    c.showPage()

    # page 2 — cross-cut sequences
    header("Cross-Cut Sequences", "Cut each strip left to right · tick numbers = cumulative cm from left edge (incl. 0.5 trim, 0.4 kerf)")
    bx, bw_full = 52, Wp-104
    s = bw_full / 244.0
    bar_h = 40
    y = Hp - 108
    for i, (sy, sw) in enumerate(STRIPS):
        c.setFont("Helvetica-Bold", 12); c.setFillColor(black)
        c.drawString(bx, y+14, f"STRIP {i+1} — {cm(sw)} cm wide")
        ybar = y - bar_h
        rect(bx, ybar, bw_full, bar_h, "#f8f1de", HexColor("#a99a7f"), 0.8)
        ps = sorted([p for p in PLACEMENTS if strip_of(p) == i], key=lambda p: p["x"])
        end_mm = max(p["x"] + p["dx"] for p in ps)
        lx = bx + end_mm/10*s
        rect(lx, ybar, (243.5-end_mm/10)*s, bar_h, "#efe8d8", None, 0)
        if (2435-end_mm)/10 >= 12:
            c.setFont("Helvetica", 9); c.setFillColor(HexColor("#8a7350"))
            c.drawCentredString((lx+bx+243.5*s)/2, ybar+bar_h/2-3, f"{cm(2435-end_mm)} left")
            c.setFillColor(black)
        for p in ps:
            px = bx + p["x"]/10*s; pw = p["dx"]/10*s
            rect(px, ybar, pw, bar_h, COL[p["furniture"]], DBROWN, 0.9)
            c.setFillColor(white if p["furniture"] == "Shoe rack" else HexColor("#5d4a2e"))
            c.setFont("Helvetica-Bold", 10)
            c.drawCentredString(px+pw/2, ybar+bar_h/2+5, p["code"])
            c.setFont("Helvetica", 9)
            c.drawCentredString(px+pw/2, ybar+bar_h/2-8, cm(p["dx"]))
            c.setFillColor(black)
            ex = bx + (p["x"]+p["dx"])/10*s
            c.setStrokeColor(black); c.setLineWidth(0.7)
            c.line(ex, ybar-2, ex, ybar-7)
            c.setFont("Helvetica", 9)
            c.drawCentredString(ex, ybar-18, cm(p["x"]+p["dx"]))
        y -= 108
    c.setFont("Helvetica", 10)
    c.drawString(bx, 58, "Secondary rips: BD-03 boards 35 to 33 cm · BD-05 guard 19.4 to 6.6 cm · BD-06/07 segments 19.4 to 15 cm")
    c.drawString(bx, 42, "BD-08 drawer bottom cut rotated in strip 3 (30 along x 33.8 across) - finished 33.8 x 30 cm")
    c.showPage()
    c.save()


def main():
    # sanity: every placement inside board, strips cover y 5..1171
    for p in PLACEMENTS:
        assert p["x"] + p["dx"] <= 2435 and p["y"] + p["dy"] <= 1215, p
    with open("one-board-layout-cm.html", "w") as f:
        f.write(build_html())
    build_pdf("one-board-layout-cm.pdf")
    with open("index.html", "w") as f:
        f.write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                '<meta http-equiv="refresh" content="0; url=one-board-layout-cm.html">'
                '<title>One-Board Layout — 18 mm</title></head><body>'
                '<p>Opening <a href="one-board-layout-cm.html">the one-board layout</a>…</p></body></html>')
    net = sum(p["dx"] * p["dy"] for p in PLACEMENTS)
    print(f"Wrote one-board-layout-cm.html/.pdf | 17 pieces net {net/1e6:.3f} m2 ({net/2976800*100:.1f}%) | index -> one-board-layout-cm.html")


if __name__ == "__main__":
    main()
