# Unslop review: study-018 site

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, every group read against the QA screenshots. Screenshots opened as images: 3 of 3 allowed (desktop-home, tablet-text-200, phone-text-250), from the QA run that passed 40 of 40 before this review.

## Signs found and fixed

- Spacing: label and value pairs in the saved example and the evidence sheet put long labels in a max-content column, so the values wrapped one character per line on desktop (desktop-home). Fixed: labels sit above values in one column; values are now 558 px wide at 200 % text on a 768 px tablet (measured in the page, not guessed).
- Type: the h1 word "BalancedSubnet's" overflowed a 390 px phone at 250 % text and made the page scroll sideways (QA failure, page width 628). Fixed: headings may break a word only when a line cannot hold it.
- Components: the compare view was a 3-column table that squeezed to a few characters per cell at 250 % text. Fixed: two stacked label and value blocks that sit side by side only when there is room.

## Signs checked and not present

- Surfaces and color: one warm neutral ramp, no gradients, glows, blobs or glass; the magenta accent marks only the chosen unit, the selected controls and the 2 primary actions.
- Type: headings at weight 500, sentence case labels, no tracked uppercase, figures in DM Mono with tabular numbers, one 2-decimal format with a true minus sign.
- Icons: none used; no emoji.
- Copy: no greeting, no exclamation marks, no hype words; every change states its span (epoch 50 to 500) and unit (points).
- Charts: one measured chart, one highlight colour, neutral lines for the other units, mono tick labels.
- Motion: no load animation; the only motion is the user-started walk-through, hidden under reduced motion.

## Left as is

- The phone page at 250 % text is 43732 px tall, because all copy and the 9-unit list stay on the page; QA's squeezed-column and overflow checks pass.

QA after the fixes: 40 passed, 0 failed (qa/qa-report.json); earlier failing runs are in qa/history/.
