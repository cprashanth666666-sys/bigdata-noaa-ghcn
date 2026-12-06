# Design System: PARIS (Parametric Agri Risk Insurance System)

Built world: **Policy Certificate**, from banknote and insurance-certificate security printing. Chosen 2 Dec 2026 from the impeccable direction round (seed:5cf9d85e4d60eacd). Surface: `docs/dashboard/insights_dashboard.html`, a single offline file. Figma: the original reconstruction is in "PARIS - Parametric Agri Risk Insurance System (dashboard redesign)" (pages 01 Deconstruct, 02 Tokens + Logo, 03 Reconstruct). The plain-language rework, the deleted panels and the 5 Dec 2026 polish pass are in "PARIS dashboard: simplified views".

Revised 5 Dec 2026: written for first-time readers, specialist panels deleted (state and index rosettes, slope chart, station distance chart, county hex map, reserve runway, dumbbell, district size, crop loss and shortfall charts, mitigation cards), then a polish pass. The change register is `docs/dashboard/PARIS_Dashboard_Change_Specification.docx`.

## 1. Atmosphere
- A working risk dashboard dressed as a living security document: intaglio ink band, guilloché line work, microprint rules and four vivid security inks.
- Written for a first-time reader with no insurance, farming or statistics knowledge. Plain words first; terms are defined where they appear.
- Density is balanced (6/10) and variance is offset (5/10).
- Motion is slow and quiet, and the content itself stays still.
- Light theme ("Light paper") for lit rooms and projectors; dark theme ("Dark ink") for dim rooms. The toggle choice is remembered.

## 2. Colour roles

| Role | Light | Dark | Use |
|---|---|---|---|
| Certificate ground | #f3f5fa | #0e1433 | page |
| Panel surface | #ffffff | #161d45 | panels |
| Intaglio band | #16204a | #080c24 | sticky header, tooltips, definition popup |
| Ink text / muted | #16204a / #4d5888 | #eef1fb / #a9b2d9 | text; muted also for source lines |
| Faint | #6a74a3 | #8a93c4 | decoration and map outlines only, never body text (4.1:1 on the light ground) |
| Microprint rule | #c9cfe6 | #2e3870 | borders, tracks |
| Ultramarine | #2438a6 | #7b90ff | primary, selection, information |
| Emerald | #0f8f6a | #2fd3a0 | paid, hit, margin, good |
| Magenta | #c2367f | #ff6fb5 | missed loss, worst year, risk |
| Saffron | #b9770e | #ffbf3c | premium, cost, loading |

The ink meanings stay fixed on both tabs.
- Miss rates on the USA and India maps and in the ranked bars use emerald below 30%, saffron from 30% to under 50%, and magenta from 50%. A key always sits under the map.
- On the India map, a rain-fed state with no published figure has a dashed outline on ultramarine tint; states outside the six are plain land.
- The iris rule blends all four inks.
- Header pills use saffron #ffbf3c (audience) and emerald #2fd3a0 (region) on the band in both themes.

## 3. Typography
- Geist for text and Geist Mono for every figure, unit and source tag. Both are embedded as Latin subsets (SIL OFL 1.1).
- Verdict headline: `clamp(22px, 2.2vw, 30px)`, weight 650, tracking -0.02em, max 34ch.
- Section titles: 19px, weight 650.
- Body: 14.5-16px, max 68-76ch.
- Chart and map text renders at 10.5px or larger at every width.
- No eyebrow or kicker labels above headings.

## 4. Components
- **Logo:** two counter-rotating guilloché rings (12-lobe and 8-lobe), one stroke per ink, saffron centre, set beside a wordmark at 0.38em tracking with the expansion in mono beneath.
- **Panels:** 14px radius, 1px rule border, a tinted soft shadow. Panels do not move on hover. Certificate panels add a double inner rule, a drifting microprint line and the only sheen sweep on the page (mouse hover).
- **Start here block:** plain description, a four-step picture (pay, weather recorded, compare with the trigger, paid or not), three key-number tiles and the next step to read.
- **At a glance cards:** 15 per view, right after Start here, in a 6-column bento (2x2 photo cards, 2-wide chart cards, 1x1 figure cards; 4 columns below 1080px, 2 below 640px). Each card holds one mono figure, a label under ten words and a pictogram drawn in the card's own ink: ten-dot rows, rings, mini bars with no tracks, season squares, a month strip or a range strip. Fills are solid inks: ultramarine #2438a6, magenta #c2367f, emerald #0b7457 (white text) and saffron #ffbf3c (ink text), plus paper and a dashed "not measured" card; all pass 4.5:1. Longer explanations sit in the card tooltip. Cards rise in once with a short stagger. Figma component: "Glance card" (Ink variants) in "PARIS dashboard: simplified views".
- **Photos:** four AI-generated illustrations made with Figma AI (Corn Belt field, 2012-type drought, Kharif monsoon farmland, weather station), embedded as WebP data so the file stays offline. They carry alt text, a bottom scrim for caption contrast, and a footer note that they are illustrations, not project data.
- **Pills:** an audience tablist and a region group, each with one sliding indicator. Arrow keys move between tabs.
- **Chips:** for crop, state and test choice; the pressed chip fills with ultramarine.
- **Maps:** inline SVG, offline. USA uses Albers equal-area (us-atlas outlines); India uses a cosine-corrected projection (geoBoundaries IND ADM1). States are buttons (click, tap, Enter or Space), each with a printed percentage so colour is never the only cue. A side panel shows ranked bars, an "about N in 10" row and a "What this tells you" line that follows the selection. The USA map leads with the held-out test; other tests sit under "Show another test".
- **Icon array:** 10x10 dots; the last filled dot pulses three times, then rests.
- **About N in 10:** ten dots beside a percentage; the exact figure stays printed.
- **Charts:** horizontal grouped bars with rounded data ends, the season-by-season payout bars, a season timeline, split bars, money bars and the county yield line with its hit and miss box. Every chart has an SVG title, tooltips, and either a table view or direct labels, plus a "How to read" or "What this tells you" line where the reading is not obvious.
- **County lookup (US farmer):** a search field beside the county card. No county map.
- **Definitions:** dotted words open a short definition by tap, click or keyboard; Escape or an outside click closes it. All definitions are also listed under "Words used on this page".
- **Calculators:** label above input, inline error text, outputs that count up, and a ten-season money chart.
- **Show details:** one button reveals file and table names on every source line.
- **Tags:** "derived" (saffron) and "judgement" (magenta).
- **Empty state:** dashed frame, a faint guilloché mark and a plain reason (India worst year: "Maximum risk is not measured yet").
- **Press feedback:** chips, pills, theme and Show details scale to 0.97 on press over 160ms.
- **Touch targets:** at least 44px tall on touch screens.

## 5. Layout
- 12-column grid, 1400px max width.
- Rows pair related panels: map 7 + comparison 5, county search 5 + county card 7, calculator 6 + insights 6 on the farmer views, calculator 5 + insights 7 on the US insurer view. A panel that is alone in its row spans all 12 columns, and its label and value lists are capped at 640px.
- Reading order on every view: Start here, At a glance cards, the certificate (price, term and headline), the map, then detail, money, insights, and Check yourself.
- Below 1080px everything stacks; below 640px the gutters tighten, the wordmark expansion is hidden, only the section links stay stuck, and the year chart scrolls sideways inside its panel.
- The sticky band holds the brand, tabs, region and theme, then the iris rule, then section jump links tracked with IntersectionObserver.
- View state lives in the URL hash: `#insurer/us/corn`, `#farmer/in/Soybean`.

## 6. Motion
- Continuous loops, all decorative and slow:
  - logo rings at 90s and 60s
  - iris rule flow at 14s
  - microprint drift at 40s
  - dashed reference lines march
- One-shot motion: bars grow from the baseline, lines draw, figures count up, dots fill in sequence and the highlighted dot pulses three times. These use `--ease: cubic-bezier(.16,1,.3,1)`.
- The pill indicator slides in 300ms on `--ease-io: cubic-bezier(.77,0,.175,1)`. The definition popup fades in over 160ms from its top-left corner.
- `prefers-reduced-motion` turns every loop and entrance off.

## 7. Bans
- No em or en dashes in visible copy.
- No invented figures: every number traces to the repository results files.
- No kicker labels, gradient text, glassmorphism or side-stripe borders.
- No colour without a label, legend or table backing it.
- No hover lift on containers that are not clickable.
