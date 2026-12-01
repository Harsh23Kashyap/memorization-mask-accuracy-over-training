# website

Static site for this study: a unit bench over the 58 cohort units, built with Vite and TypeScript.

- `npm ci`, `npm run build` (runs `build/project_data.py`, then writes `dist/`), `npm run check` (projection check), `npm run preview`.
- `SITE_BASE` sets the base path (default `./`).
- `tools/check_export.py <case-note.json>` checks an exported case note against `data.json`.
- Design notes: UI-SPEC.md, palette.json, UNSLOP_REVIEW.md.
