# Attorneys of Pakistan (attorneys.com.pk)

Astro static site, zero client JavaScript. `npm install && npm run build` -> `dist/`. `python3 scripts/audit.py` audits the build.

- Hero (home): `src/data/hero.json`
- Site facts (WhatsApp number, head office, branches): `src/data/site.js`
- Pages: one file per page in `src/data/pages/`; reviewers are keyed in `src/data/site.js`
- Palette: CSS variables at the top of `src/styles/main.css`
- Images: `public/images/` (metadata in `images-meta.csv`)
