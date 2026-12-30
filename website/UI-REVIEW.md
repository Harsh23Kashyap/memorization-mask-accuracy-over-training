# Website review

Review date: 2026-12-30

## What changed

- The opening now states the question and finding before the longer explanation.
- The unit bench appears before the paper background and analysis notes.
- Paper and study details remain available as closed disclosures.
- The vertical axis label sits inside the plot, and the narrow-screen lead no longer repeats the bench link.
- The side-by-side comparison is a named group in the accessibility tree.
- README files link to the live site and source repository.

## Checks

- Built the public projection with `npx vite build`. `npm run check` passed against the included cohort and result files. `npm run build` remains blocked in this public clone because the pinned private upstream CSV is absent.
- Checked 320, 390, 768, 1024, and 1440 CSS-pixel layouts. No horizontal overflow or browser script errors occurred.
- Interacted with all seven settings, changed the selected unit and comparison, started and paused playback, opened all six disclosures, and exported a case note. `website/tools/check_export.py` accepted the saved export.
- Fresh axe-core checks at all five widths reported zero WCAG 2.1 A/AA violations. Axe left chart contrast incomplete because it could not determine the SVG background. The charts have descriptive labels and captions. Visual inspection is still needed to establish contrast over the plot background.
- Reduced-motion media emulation was checked. Playback is hidden under reduced motion.
- Lighthouse lab scores were 100 performance, 100 accessibility, 96 best practices, and 54 SEO on desktop, and 100, 100, 96, and 54 on mobile. LCP was 0.4 seconds desktop and 1.5 seconds mobile. CLS and TBT were zero in both runs. These are lab results with no field data.
- Screenshots: `qa/screenshots/refresh-2026-12-30/desktop.png` and `qa/screenshots/refresh-2026-12-30/phone.png`.

## Scope and limits

These changes affect presentation and explanatory copy only. The data, claim values, uncertainty, and analysis protocol are unchanged. `npm run build` needs the pinned upstream CSV, which is intentionally absent from this public clone. `npx vite build` uses the checked-in public projection, and `npm run check` verifies that projection against the included cohort and results. VoiceOver and other native screen readers were not tested in this pass.
