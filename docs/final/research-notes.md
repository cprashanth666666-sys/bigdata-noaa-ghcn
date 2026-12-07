# Sources for every number in the final report and deck

Queried on 30 November 2026 against `workspace.default` on Databricks unless a date is given.

| Claim | Value | Source |
|---|---|---|
| Weather rows, years, station IDs | 476,111,232; 2000–2025; 79,944 | `ghcn_daily` |
| Rows with a NOAA quality flag; share passing | 1,242,172; 99.74% (474,869,060) | `ghcn_daily.q_flag`; null values 0 |
| NASS crops rows | 23,948,579 | `nass_crops_raw` |
| Annual county yield rows; non-numeric | 2,219,444; 105 | `nass_crops_raw`, filters of notebook 02 |
| Station-years; usable | 592,992; 148,222 (25.0%); 444,770 below 90% | `station_year_quality` |
| County-years; duplicates | 55,388; 0 | `county_year_station` |
| Trigger scores; count mismatches | 13,159; 0 | `trigger_eval_county` |
| Yield counties with a map centre | 99.73% (2019–2025) | join to `us_counties` |
| Pipeline checks | 46 of 46, 16 November | `pipeline_validation` (notebook 15) |
| Counties; none within 30 km; usable in under half the years; median distance | 470; 87; 155; 7.37 km | `county_coverage_gaps`, `county_year_station` |
| Miss by distance, corn, 20% pay rate | heat > 35 °C 33/32/32%; season rain 53/51/64% | `trigger_eval_dist_band` |
| Station correlation to 30–40 km | rain 0.91 to 0.80; heat about 0.89 | notebook 12 output |
| In-sample, held-out, without-2012 and 2016–2025 results | Appendix G | `sensitivity_holdout.py` and `.json` |
| 2012 share of loss county-years, corn | Illinois 52 of 140; Iowa 55 of 145 | same |
| Median premium, corn and soybeans | 8.5% (USD 62.04/acre); 9.1% (USD 48.95) | `premium_county`; prices 4.50 and 11.00 USD/bu are assumptions |
| Median corn premium, Iowa and Nebraska | 7.8% (USD 59.30); 8.5% (USD 59.24) | `premium_county` |
| 2012 payout over that year's premium; over the average annual premium; long-run loss ratio | corn 2.70, soybeans 2.51; corn 2.92 (29,779 / 10,210), soybeans 2.81 (21,777 / 7,762); 0.79 (set by the 25% loading) | `portfolio_summary` (worst_loss_ratio; worst_payout_usd / avg_annual_premium_usd) |
| India pilot | best trigger misses 57% (random 73%) | notebooks 19–22 outputs |
| Gap ratings and scores | report Section 3 and Appendix C | CP1 five-rater matrix, 27 October (provisional) |
| Job posting | Job ID 10582732, accessed 27 October | https://amazon.jobs/en/jobs/10582732/data-engineer-i (copied by hand at CP1; not re-fetched) |
| Licences, platform limits, scheme premium cap | as cited | NOAA registry, Databricks Free Edition limitations, PIB release 2304549, DPDP Act PDF on meity.gov.in |

## The 2016–2025 test, corrected on 30 November

County thresholds use 2000–2015. As in notebook 11, a county trigger that paid in more than 40% of those years is left out.

| Corn | Missed of losses | Random trigger | Without the 40% rule (wrong, first draft) |
|---|---|---|---|
| Iowa | 10 of 17 (59%) | 90% | 10 of 20 (50%), random 80% |
| Nebraska | 6 of 25 (24%) | 72% | 6 of 26 (23%), random 71% |
| Illinois | 6 of 7 (86%) | 92% | 6 of 7 |
| Indiana | 3 of 3 (100%) | 95% | 4 of 5 |
| Minnesota | 10 of 17 (59%) | 77% | 10 of 18 |

## Independent re-check

The corn 2016–2025 counts and the fixed-trigger leave-one-year-out rates were recomputed entirely in Databricks SQL (no NumPy or pandas) and matched the script for all five states. The nested leave-one-year-out rates and the soybean rows come from the script only. The script also reproduces all ten in-sample rows of `best_trigger_region`.

## Job runs, read in the Databricks UI on 2 December 2026

Run 39815730124059 (16 November): tasks nb06-nb15; nb14 failed; status Succeeded with failures. Run 995256526456964: tasks nb07, 08, 09, 11, 13, 14, 15; Succeeded. Screenshots: figs/ev_*.png.

## Course roles (user's form, 2 December 2026)

Ashish: Governance Guardian and developer. Prashanth: Project Captain. Ishwarya: Data Wrangler. Reva: Analyst. Shwetha: Storyteller. Team confirms every member can explain every line.

## Overall after-scores (reported by the user, 2 December 2026)

One score per member, reported as agreed unanimously by the team: Prashanth 3, Shwetha 3, Ashish 2.8, Reva 2.6, Ishwarya 2.6; mean 2.8. Not per-skill ratings; not used for gap scores.

## Per-skill after-ratings (team's own ratings, confirmed by the user, 7 December 2026)

Order A, P, S, I, R (Ashish, Prashanth, Shwetha, Ishwarya, Reva), scale 0–3, equal weight:
big data 2,3,3,2,3 (2.6); AWS 3,3,3,2,2 (2.6); test automation 3,3,3,3,2 (2.8); ETL pipelines 3 all; modelling 3 all; Python 3 all;
Hadoop/Hive/Spark/EMR 2,3,3,2,2 (2.4); ETL tool 3,3,3,2,2 (2.6); SQL 3 all; stakeholders 3 all.
Member means reproduce the overall scores above (2.8, 3.0, 3.0, 2.6, 2.6; mean 2.8). Gap after = importance × (3 − after avg):
big data 0.8, AWS 0.8, test automation 0.4, Hadoop/Spark 0.6, ETL tool 0.4, others 0. Used in 2026-12-07/T04_Final_Report_v4 (Tables 4, 6, 7),
T04_Final_Presentation_v4 (slides 10, A2) and the speaker notes v3. These replace the earlier "n/r" and the unrelated matrix that was in the speaker notes.
