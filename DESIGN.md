# Design System: PARIS (Parametric Agri Risk Insurance System)

Built world: **Policy Certificate**, from banknote and insurance-certificate security printing. Chosen 2 Dec 2026 from the impeccable direction round (seed:5cf9d85e4d60eacd). Surface: `docs/dashboard/insights_dashboard.html`, a single offline file. The Figma reconstruction is in the file "PARIS - Parametric Agri Risk Insurance System (dashboard redesign)" (pages 01 Deconstruct, 02 Tokens + Logo, 03 Reconstruct).

## 1. Atmosphere
- A working risk dashboard dressed as a living security document: intaglio ink band, guilloché line work, microprint rules and four vivid security inks.
- Density is balanced (6/10) and variance is offset (5/10).
- Motion is continuous but slow and quiet.
- Light theme ("Light paper") for lit rooms and projectors; dark theme ("Dark ink") for dim rooms. The toggle choice is remembered.

## 2. Colour roles

| Role | Light | Dark | Use |
|---|---|---|---|
| Certificate ground | #f3f5fa | #0e1433 | page |
| Panel surface | #ffffff | #161d45 | panels |
| Intaglio band | #16204a | #080c24 | sticky header, tooltips |
| Ink text / muted | #16204a / #4d5888 | #eef1fb / #a9b2d9 | text |
| Microprint rule | #c9cfe6 | #2e3870 | borders, tracks |
| Ultramarine | #2438a6 | #7b90ff | primary, selection, information |
| Emerald | #0f8f6a | #2fd3a0 | paid, hit, margin, good |
| Magenta | #c2367f | #ff6fb5 | missed loss, worst year, risk |
| Saffron | #b9770e | #ffbf3c | premium, cost, loading |

The ink meanings stay fixed on both tabs.
- Rosette arcs use emerald below 30%, saffron from 30% to 50%, and magenta from 50%.
- The iris rule blends all four inks.
- Header pills use saffron #ffbf3c (audience) and emerald #2fd3a0 (region) on the band in both themes.

## 3. Typography
- Geist for text and Geist Mono for every figure, unit and source tag. Both are embedded as Latin subsets (SIL OFL 1.1).
- Verdict headline: `clamp(22px, 2.2vw, 30px)`, weight 650, tracking -0.02em, max 34ch.
- Section titles: 19px, weight 650.
- Body: 14.5-16px, max 68-70ch.
- No eyebrow or kicker labels above headings.

## 4. Components
- **Logo:** two counter-rotating guilloché rings (12-lobe and 8-lobe), one stroke per ink, saffron centre, set beside a wordmark at 0.38em tracking with the expansion in mono beneath.
- **Panels:** 14px radius, 1px rule border, a tinted soft shadow, a lift on hover and a single sheen sweep. Certificate panels add a double inner rule and a drifting microprint line.
- **Pills:** an audience tablist and a region group, each with one sliding indicator. Arrow keys move between tabs.
- **Chips:** for crop choice; the pressed chip fills with ultramarine.
- **Rosette gauge:** a guilloché core turning slowly inside a 7px arc of the share missed. It is a button with `aria-pressed`, and the selected one breathes.
- **Icon array:** 10x10 dots; the last filled dot pulses.
- **Charts:** grouped bars with rounded data ends, a slope chart with collision-free end labels, a reserve runway with a range slider, a dumbbell chart, a season timeline, a split bar and a range strip. Every chart has an SVG title, tooltips, and either a table view or direct labels.
- **Calculators:** label above input, inline error text, outputs that count up.
- **Tags:** "derived" (saffron) and "judgement" (magenta).
- **Empty state:** dashed frame, a faint guilloché mark and a plain reason (India worst year).

## 5. Layout
- 12-column grid, 1400px max width.
- Rows pair a 7-column panel with a 5-column one (6+6, or 12 for the full insight list).
- Below 1080px everything stacks; below 640px the gutters tighten and the wordmark expansion is hidden.
- The sticky band holds the brand, tabs, region and theme, then the iris rule, then section jump links tracked with IntersectionObserver.
- View state lives in the URL hash: `#insurer/us/corn`.

## 6. Motion
- Continuous loops:
  - logo rings at 90s and 60s
  - rosette cores at 40s
  - iris rule flow at 14s
  - microprint drift at 40s
  - selected rosette breathing at 3.6s
  - pulse on the last icon-array dot and on the premium-due marker
  - dashed reference lines march
- One-shot motion: bars grow from the baseline, arcs fill, lines draw, figures count up, dots fill in sequence, and the pill indicator slides. All use `cubic-bezier(.16,1,.3,1)`.
- `prefers-reduced-motion` turns every loop and entrance off.

## 7. Bans
- No em or en dashes in visible copy.
- No invented figures: every number traces to the repository results files.
- No kicker labels, gradient text, glassmorphism or side-stripe borders.
- No colour without a label, legend or table backing it.
