# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Single self-contained offline HTML file (fonts embedded, no external libraries or network calls), opened by double-click. Chosen by the user on 2 Dec 2026.

## Users

- **Course evaluators** (XIME faculty and panel) judging the T04 Big Data project. They need to see, quickly and credibly, what the pipeline produced and why it matters.
- **Insurer underwriters** pricing a weather-index (parametric) crop insurance product. They need the premium, the payment term, basis risk and the worst-year exposure.
- Secondary: farmers and farm advisors, served by the farmer tab (expected damage, what the cover pays, mitigation).

## Product Purpose

PARIS (Parametric Agri Risk Insurance System) is the presentation layer of the T04 project. It turns Gold tables built on Databricks into decisions for two audiences:
- an insurer tab: premium, term, basis risk, maximum risk
- a farmer tab: expected damage, payout, mitigation

Success: an evaluator or underwriter can state the price, the basis risk and the worst-year exposure after one pass, and every number traces to a repository source.

## Positioning

The figures come from the team's own pipeline: 476 million NOAA GHCN daily weather rows and 2.2 million USDA NASS county yields (US Corn Belt, 2000-2025), plus an India Kharif pilot (IMD grids, DES yields, 735 districts). The dashboard reports in-sample and held-out basis risk side by side instead of only the flattering number.

## Operating Context

- Shown on a laptop or projector during evaluation, or opened from the repository by a reviewer.
- It sits beside the CP4 report, the final report and the Databricks SQL dashboard in `docs/`.

## Capabilities and Constraints

- Region switch (US Corn Belt / India Kharif pilot), audience tabs (insurer / farmer), calculators, and pointwise insights with a source for each.
- Every number comes from `docs/report/results_24nov.md`, `docs/report/india_results_24nov.md`, `docs/final/research-notes.md`, `docs/final/sensitivity_holdout.json` or the assumptions in `databricks/13_pricing_portfolio.py` and `databricks/22_india_pricing.py`.
- Arithmetic on published figures is labelled "derived"; recommendations are labelled "judgement".
- The India pilot has no worst-year portfolio table yet. That stays an explicit gap, never an invented number.
- US dollar figures use illustrative prices and one insured acre per county.

## Brand Commitments

- Name: **PARIS**, expanded as "Parametric Agri Risk Insurance System"; the logo should be distinctive and ornate (user request).
- The user asked for vibrant colours, a highly interactive interface, and continuous micro-motion.
- No em-dashes in visible copy.

## Evidence on Hand

- Results and second-method checks: `docs/report/results_24nov.md`, `docs/report/india_results_24nov.md`.
- Held-out and 2016-2025 tests: `docs/final/sensitivity_holdout.json`, `docs/final/research-notes.md`.
- Pipeline validation: 46 of 46 checks passed (16 Nov 2026).
- No testimonials, customers or market quotes exist; none may be invented.

## Product Principles

1. Every number is traceable to a repository file; derived and judgement items are always labelled.
2. Show the honest basis risk (held-out and out-of-sample) beside the in-sample result.
3. Lead with the decision (price, term, risk), then the evidence.
4. One dashboard serves both audiences without mixing their questions.

## Accessibility & Inclusion

- Readable on a projector: AA contrast in both themes.
- Motion respects `prefers-reduced-motion`.
- Charts have a table view.
