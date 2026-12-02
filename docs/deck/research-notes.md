# Deck research notes (CP4 presentation, 24 Nov 2026)

Every number on a slide must appear here with its source.

| Claim | Value | Source |
|---|---|---|
| Weather rows | 476,111,232 rows in ghcn_daily | SQL count, 24 Nov 2026 |
| Yield rows | 2,219,339 rows in nass_county_yields | SQL count, 24 Nov 2026 |
| Study area | 470 Corn Belt counties (IA, IL, IN, MN, NE), 2000-2025 | results_24nov.md (coverage row) |
| Pipeline checks | 46 of 46 passed | pipeline_validation; results_24nov.md |
| Corn losses | 977 of 10,768 county-years (9.1%) | results_24nov.md |
| Soy losses | 1,078 of 10,420 (10.3%) | results_24nov.md |
| 2012 | 65.4% of corn county-years were losses; 42.3% soy | results_24nov.md |
| Best trigger corn | IN heat>35 10.9%; IL heat>30 15.7%; NE season rain 27.6%; IA heat>35 31.7%; MN driest-30-days 54.8%; naive 69-74% | best_trigger_region query, 24 Nov |
| Best trigger soy | IN 17.0%; IA 23.3%; IL 24.1%; NE 34.8%; MN 50.4% | same |
| False-alarm cap | 25% | notebook 11 FA_CAP |
| Distance, corn, pay 1 in 5 | heat>35: 32.7/31.8/32.4%; season rain 53.1/50.6/63.9% (0-10/10-20/20-30 km) | results_24nov.md |
| Station correlation | rain 0.91 (0-10 km) -> 0.80 (30-40 km); heat 0.90 -> 0.89 | results_24nov.md |
| Premium | corn median 8.5%, USD 62.04/acre; soy 9.1%, USD 48.95/acre | results_24nov.md |
| Portfolio | loss ratio 0.785; 2012 corn payout USD 29,779 = 2.70x that year's premium (loss ratio), 2.92x the average annual premium (USD 10,210) | results_24nov.md; portfolio_summary |
| Coverage gap | 87 of 470 counties never have a usable station within 30 km | results_24nov.md |
| Progress | 70 of 78 points (90%); 8 left (7.2 report 5, 7.3 benchmark 3) | make_cp4_charts.py output |
| Dashboard | 4 pages, 25 widgets, published 24 Nov | build_dashboard.py |
| India | 735 districts, 26,460 district-years; best trigger per state misses 57% vs 73% naive; season rain 62% rain-fed vs 69% other; premium 8-9% of SI vs 2% farmer cap; pays 25-42% of shortfall | india_results_24nov.md |
| Team | Ashishshri10, cprashanth666666-sys, IshwaryaLaksh, Reva-Pradeep, shwetha123920 | TEAM_PROGRESS.md |

Images: docs/report/fig1_pipeline.png, fig2_distance.png, fig_burndown.png, fig_member_progress.png, xime_logo.png; dashboard captures in docs/deck/dash_hires/ (24 Nov 2026, corn filter).
