# Furniture-design-

ARAVU — a furniture design studio showcase website. A polished, single-page
static site: hero, filterable product collection, craft principles, studio
showroom band, testimonial, and enquiry form.

## Stack

- Plain HTML / CSS / vanilla JS — no build step, no dependencies
- Google Fonts: Cormorant Garamond + Jost
- All imagery lives in `site/assets/img/`

## Run locally

```bash
cd site
python3 -m http.server 8000
# open http://localhost:8000
```

Or serve `site/` with any static file server.

## Structure

```
site/
├── index.html        # single-page layout
├── css/style.css     # design system + components
├── js/main.js        # nav, filters, scroll reveal, parallax, form
└── assets/img/       # product & interior photography
```
