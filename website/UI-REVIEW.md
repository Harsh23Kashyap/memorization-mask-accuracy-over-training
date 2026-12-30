# UI review

**Audited:** 2026-12-30

**Baseline:** `website/UI-SPEC.md`

**Screenshots:** local desktop and phone captures in `qa/screenshots/refresh-2026-12-30/`; updated hosted captures in the session evidence folder

## Pillar scores

| Pillar | Score | Key finding |
|---|---:|---|
| Copywriting | 4/4 | The question, comparison, denominator, interval, control and exception are stated in plain, specific language. |
| Visuals | 3/4 | The two-epoch slope is the focal graphic and selection is clear; the long unit bench still takes scrolling on a phone. |
| Color | 4/4 | The palette follows the design contract. Manual contrast ratios pass for text and chart marks. |
| Typography | 4/4 | Schibsted Grotesk and DM Mono separate prose from measurements and retain a clear hierarchy. |
| Spacing | 3/4 | The split result panel and bench are orderly; the full phone view remains tall because it preserves all 58 units and the study disclosures. |
| Experience design | 3/4 | Loading, failure, retry, selection, playback, reduced motion and export are covered; native VoiceOver was not tested. |

**Overall: 21/24**

## Top three follow-up items

1. **Run a native spoken-reader pass.** Browser accessibility checks found no WCAG 2.1 A/AA violations, but VoiceOver was not used.
2. **Keep the unit bench easy to reach.** The phone jump link appears below the title and the bench comes before the background. The complete case list still makes the page long.
3. **Keep checking chart colors when the palette changes.** Axe cannot determine the SVG's background, so its contrast result remains incomplete even though the current token pairs were measured.

## Detailed findings

### Pillar 1: Copywriting (4/4)

The opening asks one question, gives the finding with its denominator and interval, and separates the control result from the caveat (`website/index.html:26-34`). The bench instruction names the controls and the quantity shown (`website/index.html:43-46`). The paper and extension explanation remain available below the bench (`website/index.html:74-113`). Labels such as “Compare with” and “Export case note” name their actions. The failure message tells readers to check the connection before retrying (`website/index.html:20-23`).

### Pillar 2: Visuals (3/4)

The opening uses a text-and-chart split, with the selected unit in magenta and neutral lines for the other units (`website/index.html:36-40`, `website/src/site.css:70-80`). The live bench keeps settings, unit choice, comparison, facts and chart in one workspace (`website/index.html:43-70`). The chart's vertical label now starts inside the plot (`website/src/draw.ts`). At 320, 390, 768, 1024 and 1440 CSS pixels, the page has no horizontal overflow. At 320 and 390 pixels, the page also remains within the viewport at 200% and 250% root text size in light and dark modes. The long unit list still creates a tall phone page, though the mobile jump link and earlier bench placement make the main task reachable.

### Pillar 3: Color (4/4)

The page uses the warm neutral ramp and one magenta action/data accent defined in `website/palette.json` and `website/UI-SPEC.md`. Independent calculations give 15.49:1 for main text, 6.96:1 for muted text, and 5.50:1 for the light accent on the page. The neutral data line measures 3.25:1, above the 3:1 non-text graphical threshold. Dark-mode pairs are also defined in the palette. Axe left 16 SVG contrast checks incomplete because it could not determine the chart background. No automated contrast violations were reported.

### Pillar 4: Typography (4/4)

Schibsted Grotesk carries headings and prose. DM Mono is reserved for ids and measurements. The declared scale and weight limits are in `website/UI-SPEC.md`. The setting labels wrap at high text sizes, and no horizontal overflow occurred at the tested narrow widths.

### Pillar 5: Spacing (3/4)

The 4px-based spacing steps, panel padding and page gutters are declared in `website/UI-SPEC.md` and used in `website/src/site.css`. The narrow layout reduces page gutters and panel padding (`website/src/site.css:100-114`). The long phone view is driven by the full unit bench and disclosures, not by a compressed horizontal layout. Background material is kept closed until requested.

### Pillar 6: Experience design (3/4)

Loading status, a connection-specific failure message and Retry action are present (`website/index.html:20-23`; `website/src/main.ts`, `start`). Setting buttons expose pressed state, the unit list and comparison selector update the chart, and case-note export is checked against the saved data (`website/src/main.ts`, `renderSettings`, `select`, `renderSheet`, `wire`). Playback is user-started, pauses when the tab is hidden, and is hidden when reduced motion is requested (`website/src/playback.ts`). Local tests exercised all seven settings, unit and comparison selection, play/pause, six disclosures and export. The saved export passed `website/tools/check_export.py`. Fresh axe runs at five widths reported zero WCAG 2.1 A/AA violations in both the local and hosted page. VoiceOver was not run.

## Performance and release

Local Lighthouse lab scores were 100 performance, 100 accessibility and 96 best practices on mobile and desktop. SEO was 54 because the existing `noindex` directive remains. Mobile LCP was 1.5 seconds and desktop LCP was 0.4 seconds. CLS and TBT were zero in both runs. These are lab results, not field data.

The GitHub Pages artifact, local build and anonymous hosted responses match for all 13 served files. The exact-head deployment completed successfully. `npx vite build` and `npm run check` passed. `npm run build` still needs the pinned upstream CSV omitted from the public checkout. No scientific result, dataset or protocol changed. The existing sent-email state was preserved, and no email was sent.

## Files audited

- `website/index.html`
- `website/src/draw.ts`
- `website/src/site.css`
- `website/src/main.ts`
- `website/src/playback.ts`
- `website/palette.json`
- `website/UI-SPEC.md`
- `website/README.md`
- `README.md`
- `website/UNSLOP_REVIEW.md`
