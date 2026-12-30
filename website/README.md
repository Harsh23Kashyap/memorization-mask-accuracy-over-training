# website

Static site for this study: a unit bench over 58 units from the authors' released backdoor results, built with Vite and TypeScript.

- Live site: https://harsh23kashyap.github.io/memorization-mask-accuracy-over-training/
- Source: https://github.com/Harsh23Kashyap/memorization-mask-accuracy-over-training

- `npm ci` and `npx vite build` build the public site from the checked-in `public/data.json` projection.
- `npm run check` checks the built projection against the included cohort and result files.
- `npm run build` regenerates the projection and validates its inputs. That step also needs the pinned upstream CSV at `private/upstream/memorization/figs/csv/math_bd_localization.csv`, which is not included in this public repository. See the root README for the upstream checkout details.
- `npm run preview` serves the built site locally.
- `SITE_BASE` sets the base path (default `./`).
- `tools/check_export.py <case-note.json>` checks an exported case note against `data.json`.
- Design notes: UI-SPEC.md, palette.json, UNSLOP_REVIEW.md.
