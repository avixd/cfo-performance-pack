# 11 · Reconciliation, row-level security and measure review

Evidence for three questions a reviewer asks before trusting a number: does the model agree with an independent calculation, does each role see only its own data, and is every measure earning its place. All figures below came from DAX queries run against the open model on 17 Dec 2026 (books closed Oct 2026, CAD unless stated). Data is fictional (AdventureWorksDW, re-dated).

## 1 · DAX vs an independent pandas recalculation

`tests/slicer_reference.py` recomputes the headline numbers straight from the CSV files in `data/` with pandas: its own cleaning, currency translation and fiscal-period logic, with no DAX and no Power Query. Only the report-line definition (which accounts make up net revenue, EBITDA, ...) is shared, because that is the accounting policy under test. The same 23 slicer selections were then queried from the live model.

**Result: 251 of 251 values match within $1** (largest difference under $0.01). Selected rows:

| Selection | Measure | pandas | DAX (model) | Difference |
|---|---|---:|---:|---:|
| Default (FY2027 YTD Oct) | Revenue | 34,366,250 | 34,366,250 | 0.00 |
| Default (FY2027 YTD Oct) | EBITDA | 10,487,355 | 10,487,355 | 0.00 |
| Default (FY2027 YTD Oct) | Net income | 7,794,375 | 7,794,375 | 0.00 |
| Default (FY2027 YTD Oct) | Cash (month end) | 3,702,215 | 3,702,215 | 0.00 |
| FY2026 (closed year) | Revenue | 43,169,057 | 43,169,057 | 0.00 |
| FY2026 (closed year) | EBITDA | 13,311,582 | 13,311,582 | 0.00 |
| FY2026 (closed year) | Net income | 9,190,779 | 9,190,779 | 0.00 |
| MTD (Oct 2026) | Revenue | 2,666,840 | 2,666,840 | 0.00 |
| MTD (Oct 2026) | EBITDA | -87,924 | -87,924 | 0.00 |
| USD reporting currency | Revenue | 24,684,710 | 24,684,710 | 0.00 |
| USD reporting currency | Net income | 5,614,293 | 5,614,293 | 0.00 |
| Region Europe | Revenue | 6,330,450 | 6,330,450 | 0.00 |
| Region Pacific | EBITDA | 30,766 | 30,766 | 0.00 |
| North America + USD | Cash (month end) | 2,277,690 | 2,277,690 | 0.00 |
| Entity France | Net income | 855,630 | 855,630 | 0.00 |

How to repeat: `python -I tests/slicer_reference.py`, run `tests/slicer_checks.dax` against the open model, save the result as JSON and run `python -I tests/slicer_reference.py --compare <file>`.

### Balance sheet and bridge integrity (live model)

| Check (`tests/live_checks.dax`) | Difference | Pass |
|---|---:|:---:|
| Assets = liabilities + equity | 0.0002 | ✓ |
| Cash-bridge steps = change in cash since year end | 0 | ✓ |
| Revenue bridge = revenue variance to budget | 0 | ✓ |
| EBITDA bridge = EBITDA variance to budget | 0 | ✓ |
| Rolling forecast = metric outlook (revenue) | 0 | ✓ |
| Every ledger row has an FX rate | 0 | ✓ |
| Every ledger account is in the chart of accounts | 0 | ✓ |
| Required per month × months left = target − actual to date | -0.0002 | ✓ |
| KPI attainment = revenue / budget (YTD and MTD) | 0 | ✓ |
| Privacy mode off in the shared file | 0 | ✓ |

The pandas EDA (`docs/eda`) also checks the balance sheet entity by entity: 231 entity-months, largest |assets − (liabilities + equity)| below 0.000001 in local currency.

**Why the EDA's FY2027 revenue ($36.19M) is not the report's ($34.37M):** the exploratory profile sums the reporting entities before intercompany eliminations. The $1.82M difference is the Group Eliminations line (−$1.8M on the Overview entity table). The reconciliation above, not the EDA total, is the like-for-like test.

### The revenue bridge on the Executive page ties out

The bridge splits the revenue variance to budget by budget credibility. Each step was queried; the four always add up to the reported variance (difference 0 in all six selections tested: group, MTD, USD, Europe, Australia, FY2026).

| Step (FY2027 YTD Oct, CAD) | Variance to budget |
|---|---:|
| Credible budgets | +351,637 |
| Intercompany eliminations | −406,445 |
| Weak budgets (built on the entity's start-up year) | +4,335,322 |
| No budget | +1,882,828 |
| **Reported revenue variance** | **+6,163,343** |

The "credible budgets −0.2%" on the KPI tile is credible budgets plus eliminations (−54,807 in total). Excluding eliminations it would be +1.3%, the same as North America. The owner decided on 22 Dec 2026 to keep the eliminations inside the figure; the bridge shows them as their own step.

## 2 · Row-level security: one named scenario per role

Roles are defined in `CFO-Performance-Pack.SemanticModel/definition/roles`. The four static roles filter `Entity[Region]`; **Regional access** looks the signed-in user up in `User Access` (sample users are fictitious `example.com` addresses).

**How this was tested:** the modelling tool used here cannot open a role-restricted connection (a role hides the database list it starts from), so each role's exact filter expression was applied in a DAX query. This proves the filter logic and the numbers each role would see; it does not prove that the Service enforces the role. That last step is a Service "Test as role" check, listed as open in the change log.

| Scenario | Role / user | Entities visible | Revenue | EBITDA | Cash | Balance sheet balances | What the answer sentence says |
|---|---|---:|---:|---:|---:|:---:|---|
| Group CFO sees everything | Group | 15 (incl. eliminations) | 34,366,250 | 10,487,355 | 3,702,215 | ✓ | Revenue +21.9% vs budget, but 94% of the beat came from outside North America ... |
| North America controller | North America | 8 | 27,972,192 | 8,565,755 | 3,179,655 | ✓ | Revenue +1.3% vs budget, EBITDA −9.2%. On credible budgets revenue is +1.3%. |
| Europe controller | Europe | 3 | 6,330,450 | 1,890,834 | 386,619 | ✓ | Revenue +217.3% vs budget, EBITDA +402.3%. No entity in view has a credible budget. |
| Pacific controller | Pacific | 2 | 1,882,828 | 30,766 | 135,941 | ✓ | No revenue budget in this selection: revenue $1.9M, EBITDA $31K. |
| cfo@example.com | Regional access → All | 15 | 34,366,250 | 10,487,355 | | | |
| controller.na@example.com | Regional access → North America | 8 | 27,972,192 | 8,565,755 | | | |
| controller.eu@example.com | Regional access → Europe | 3 | 6,330,450 | 1,890,834 | | | |
| controller.apac@example.com | Regional access → Pacific | 2 | 1,882,828 | 30,766 | | | |
| fpa.analyst@example.com | Regional access → North America + Europe | 11 (no eliminations) | 34,302,643 | 10,456,590 | | | |

Cross-check: North America + Europe + Pacific = 36,185,471; minus eliminations (1,819,221) = the Group total, 34,366,250. *Entities visible* counts rows of the `Entity` table, which holds 15 rows: the 9 reporting entities, the eliminations entity and hierarchy nodes; the Overview's "9 reporting entities" counts only the first group.

**Known limitation (partial perimeter).** Eliminations are visible only to the Group role and "All" users. A user who sees two regions (the sample FP&A analyst) gets no eliminations, so their revenue includes intercompany sales between those two regions and is overstated by that amount. The fix in production is to tag each elimination row with both counterparty regions and keep it when both are visible; until then, a partial-perimeter view is a sum of regions, not a consolidation.

## 3 · Measure review (523 measures; 514 on main before this pass)

| Finding | Count | Action |
|---|---:|---|
| Measures bound to at least one visual | 355 | keep |
| Helper measures used only by other measures | 168 | keep: each is referenced at least once |
| Measures referenced nowhere (no visual, measure or test) | 0 | none to remove |
| Unused measures removed in this pass | 10 | Metric Outlook Run-Rate (a third run-rate figure on Budget vs Actual) and Budget YTD (used only by it), VT Exec Entity, PS Overview, RF Run-Rate Status, RF Run-Rate Gap, RF Run-Rate Total, Revenue vs Budget Text Short, RF Attainment % and Sub FC Methods (their column and subtitle left the Rolling Forecast page) |
| Measures added in this pass | 19 | Revenue vs Budget Credible Short (Overview tile), answer sentences (Answer Short, Exec What Happened / Why / What To Do), credible and core tile texts and colours, Net Income Var Core, page titles for the answer and decisions, three bridge components |
| Inline "money-text" blocks (amount → $1.2M / $345K text) | 95, spread over 50 text measures | **merge candidate:** one DAX user-defined function would replace them. Not done: DAX UDFs are still a preview feature, so it is listed as a recommendation, not a change |
| Colour measures (Good / Bad / Muted by rule) | 46 | could become one calculation group; not done because each has its own business rule and a test |

Method: every `measure` in `_Measures.tmdl` was searched for as `[Name]` in all TMDL, as a field reference in every PBIR visual, and in `tests/*.dax`.
