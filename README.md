# Furniture-design-

MDF furniture cutting plans for standard **2440 × 1220 mm** sheets (all sizes in mm).

## Shoe rack + bedside table with drawer

- **Shoe rack (big):** 100 W × 32 D × 60 H cm — open rack like the reference photo (`assets/reference-photo-shoe-rack.jpg`), raised bottom shelf, tiers 213 mm clear + top surface, open back
- **Bedside table (photo style):** 40 W × 35 D × 50 cm — inset bottom drawer + open cubby + tray top, sides to the floor (`assets/reference-photo-bedside.jpg`)

**Materials: ONE board only** — 1 × 18 mm MDF 2440 × 1220 for both pieces incl. the drawer box (78.8% used, 4-strip layout).
The previous bigger sizes (110 cm rack + 45 cm bedside = 96% of a sheet before kerf) could not fit one board, so both pieces were resized slightly to make one board work.

### Files

| File | Contents |
|---|---|
| [`cutting-plan.pdf`](cutting-plan.pdf) | Printable plan for the cutter: one-board cut list, sheet layout, finished sizes |
| [`cutting-plan.html`](cutting-plan.html) | Same plan in the browser, with dimensioned elevation drawings |
| [`cutting-plan.md`](cutting-plan.md) | Cut list + strip-cross-cut order in plain text |
| [`assets/`](assets/) | Individual diagrams (sheet A/B layouts, elevations, drawer detail, finished-design outcome views) as SVG, plus the photorealistic bigger-rack photo (`design-outcome-shoe-rack-photo.jpg`) and the one-board sheet layout (`one-board-18mm.svg`) |
| [`generate_cutting_plan.py`](generate_cutting_plan.py) | Generator: part sizes, strip layouts, overlap/kerf validation, HTML/Markdown/PDF/SVG output (`python3 generate_cutting_plan.py`, needs `reportlab` for the PDF) |

All main parts are rectangles — strip (guillotine) layouts with 5 mm trim
and 4 mm saw kerf already allowed for. See the PDF/HTML for the full
cut list, hardware list and assembly notes.
