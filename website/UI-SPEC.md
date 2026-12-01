# UI spec: study-018

## Audience and job

Kyle Chard and his group, and readers who know model unlearning. In under a minute they should see the question (does BalancedSubnet's accuracy lead over Subnet grow with longer training?), the answer with its denominator (58 of 63 eligible units), the control's own result (Subnet's accuracy change), and one saved unit they can open. Then they can pick any of the 58 units, read its evidence, compare it with another unit and export a case note that a bundled checker accepts.

## Research object

The object is one trained-model family, which the protocol calls a unit: a task, a depth, a backdoor dataset size and a seed. Each unit has two numbers that matter, the BalancedSubnet minus Subnet accuracy gap after training for 50 epochs and after training for 500 epochs. The visual follows that object: a line from the epoch 50 gap to the epoch 500 gap, one line per unit.

## Type pairing

- Schibsted Grotesk 400 and 500 for headings and text (a news grotesk with open counters that holds up at 200 % and 250 % text).
- DM Mono 400 for unit ids, epochs and every figure, with tabular numbers so columns line up.
- Scale: 15, 17, 20, 25, 32 px (1.25 ratio). Headings at weight 500, never above.

## Palette with contrast

Warm paper neutral ramp, one magenta accent for the chosen unit and the primary action (the colour of a highlighted trigger token). Every pair is in palette.json and checked.

| Role | Light | Dark | Contrast (light / dark) |
|---|---|---|---|
| Page | #f6f4ef | #161615 | |
| Raised surface | #ffffff | #22211f | |
| Text | #1d1c1a | #ebe8e1 | 15.49 / 14.8 |
| Muted text | #57534c | #aaa59b | 6.96 / 7.39 |
| Accent text and chosen line | #b000b0 | #e88ae2 | 5.5 / 7.9 |
| Other unit lines | #8c877e | #77726a | 3.25 / 3.79 (ui) |
| Hairline | 10 % of text | 12 % of text | decorative |

## Spacing

4 px base; steps 4, 8, 12, 16, 24, 32, 48. Panels pad 20; page edges 24 to 32. Space inside a group is smaller than space between groups.

## Layout archetype

Split first screen: question, finding, control and the action on the left; one saved unit's two-epoch gap on the right. Then a full-width unit bench: setting switch (7 settings), unit list, evidence sheet, compare picker, walk-through, the slope chart and the export. Closed disclosures follow for the paper, the reproduction, our extension, the methods and limits, the evidence and the sources and licenses.

## Signature visualisation

Two-epoch gap slope. For the chosen setting, each unit is a line from its gap at epoch 50 (left axis) to its gap at epoch 500 (right axis). Lines that rise mean BalancedSubnet's lead grew. The chosen unit is drawn in the accent, the compared unit in text colour with a dash, the rest in the neutral line colour. A zero line is marked. This is the one measured chart.

## Control states

Buttons and the select are 44 px tall. Default: raised surface with a hairline. Hover: surface one step darker. Pressed or selected: `aria-pressed="true"`, accent left rule and accent text. Focus: 2 px accent outline with 2 px offset. Disabled: muted text, no hover.

## Motion

One user-started walk-through steps through the units of the current setting, 900 ms per step, finite, with a Pause button; it pauses when the tab is hidden. Under reduced motion the Play and Pause buttons are hidden and nothing moves. No load animation.

## Copy tone

Plain, specific, sentence case. Every number carries its denominator or unit and comes from claims.json. Labels name the setting they describe. No exclamation marks, no hype.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs.md: decided one accent used for one thing, sentence case labels, no glows or gradients, and the single measured chart.
2. The paper's Figure 3 scatter of memorization against accuracy: decided to keep the comparison per setting rather than pooled, since our question is about epochs.
3. Slope graphs in Tufte's Visual Display of Quantitative Information: decided the two-axis line per unit for a two-time-point change.
4. An earlier site layout from the toolkit: decided the bench structure (case list, evidence sheet, compare, export), while the type, palette and signature are new here.
