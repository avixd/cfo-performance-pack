# Methodology of the hidden analysis pages

Three pages are hidden from report readers and exist to show technique. This document states how each is modelled, what it assumes, and where the method is strong or weak. The same notes appear in short form on pages H2 and H3.

## H1 · Revenue Flow (Sankey)

**Model.** One measure, `SVG Sankey`, returns an SVG image as text (data category *Image URL*) and is shown in an Image visual.
- Flows are taken from existing measures: `Revenue`, `Gross Profit`, `EBITDA`, `Net Income`, and revenue by `Entity[Region]`. Costs are stored negative, so each cost flow is a difference (cost of sales = revenue - gross profit).
- One scale for the whole chart: net revenue is 330 units high and every other band uses the same factor, so widths are comparable.
- Colours come from the theme measures, so the chart follows the Light/Dark toggle.

| | |
|---|---|
| **Assumptions** | Three regions (North America, Europe, Pacific); five levels (regions, net revenue, gross profit, EBITDA, net income). Items below EBITDA are one band. |
| **Strengths** | No custom visual to install, certify or keep updated; works in Publish to web; follows every slicer; fully reviewable as DAX. |
| **Weaknesses** | It is a picture: no tooltips, drill or cross-highlighting. Nodes are fixed in the measure, so a new region needs a code change. Long labels can overlap when a band is very thin. |
| **Considerations** | A Sankey cannot show negative flows; the measure returns a message when revenue or a profit level is negative for the selection. For interactive use, a certified custom Sankey visual is the alternative, at the cost of a dependency. |

## H2 · Income Statement Explorer (after Goodly, "How to create a Dynamic Profit and Loss Statement in Power BI")

**Components replicated.** Title with date range; six KPI cards with PY, change and % change; summary bullets for a selected KPI; CY vs PY monthly line; Thousand/Absolute toggle; statement matrix with expandable heads and the columns CY, CY % Rev, PY, PY % Rev, Δ PY, Δ% PY and Δ % Rev (bps).

**Model.**
- **Rows are data.** `Report Line` holds sections and lines; `Report Line Map` lists the accounts of each line. Measures apply the account list with `TREATAS`. A section header is the union of the distinct accounts of its lines, so no subtotal is hard-coded and nothing is double-counted. Lines flagged `MatrixRow = No` are subtotals that the section header already shows.
- **Periods.** CY = the Period slicer (YTD by default) ending at the selected month; PY = the same months one year earlier.
- **Units.** `Display Unit` is a disconnected table; it selects the format string, so the value never changes.
- **Focus.** `PL Focus` is a disconnected table that maps six headline names to report lines; the summary and trend read it. Cost of sales is flipped to a positive size for the trend only.
- **Summary bullets** are rules, not text generation: direction (average of the last three months vs the three before, ±2% counts as steady), peak month, year to date vs prior year with the count of months that beat prior year, and volatility (coefficient of variation above 20% is "volatile").

| | |
|---|---|
| **Assumptions** | Costs are negative, so a positive change is favourable on every row. % Rev uses net revenue of the same year. Change % is blank when signs differ or the change exceeds 1,000%. |
| **Strengths** | Adding, renaming or re-ordering a line is a data change. Cards, trend and matrix share one definition. The summary is explainable: each bullet has a stated rule. |
| **Weaknesses** | Prior-year comparison only (budget is on tab 3). Rule-based bullets cannot explain *why*. The matrix needs one click to expand a section. |
| **Considerations** | New entities inflate growth versus prior year; read organic and North American growth on tab 1. Basis points move with revenue mix even when a cost is flat. |
| **Differences from the reference** | Year/Quarter slicers are replaced by the report's Fiscal year, Month and Period filters. Clickable cards are replaced by a Focus slicer, because a card cannot filter other visuals without bookmarks. The reference uses a calendar year; this model uses an April to March fiscal year. |

## H3 · Rolling Forecast (after Goodly, "The Budget vs Actual Dashboard Every CFO Asks For")

**Components replicated.** "Actuals Until" selector; month matrix with actual cells (blue) up to the selected month and budget cells (red tint) after it; total column. Added on top: the target test the page exists for.

**Model.**
- `Actuals Until` is a disconnected table of closed months. `RF Cutoff` is the picked month, or the reporting month when nothing is picked.
- `RF Value` returns, per fiscal month, actual when the month is on or before the cut-off and budget otherwise. Summed over twelve months it is the rolling forecast (`RF Total`).
- Target = full-year budget of the cut-off's fiscal year (`RF Target`). `RF Gap` = forecast - target.
- `RF Required per Month` = (target - actual to date) / months left. Compare it with `RF Average per Month`.
- **Forecast methods and backtest (added 4 Dec 2026).** Five full-year methods are evaluated at the cut-off (`FC Forecast`, table `Forecast Method`):

  | # | Method | Remaining months |
  |---|---|---|
  | 1 | Budget only | the plan, ignoring actuals |
  | 2 | Actual + remaining budget | budget (the outlook used across the report) |
  | 3 | Budget-phased run rate | remaining budget x year-to-date attainment (actual / budget) |
  | 4 | Prior-year seasonal | prior year's remaining months x year-to-date growth (actual / prior year) |
  | 5 | Average month | the year-to-date average month |

  Each method is built bottom-up per entity. An entity without a same-sign budget (3) or prior year (4) runs at its own average month, so an acquisition cannot distort the others' ratios. Each method is **backtested** on the last complete fiscal year: it is replayed at all 11 month-end cut-offs and its full-year forecast is compared with that year's actual. `FC Backtest MAPE` is the mean absolute % error and `FC Backtest Bias` the mean signed % error. The method with the lowest MAPE is shown as the upside reforecast (`FC Recommended Forecast`).

  **Result for revenue, backtest FY2026 (checked on the model, 4 Dec 2026; unchanged on 17 Dec 2026):**

  | Method | MAPE | Bias |
  |---|---|---|
  | Budget only | 33.7% | -33.7% |
  | Actual + remaining budget | 11.6% | -11.6% |
  | Budget-phased run rate | 39.0% | +38.9% |
  | Prior-year seasonal | 41.0% | +40.9% |
  | Average month | **10.0%** | +9.8% |

  Why the seasonal methods lose: in this sample, monthly actuals do not follow the prior year's or the budget's monthly shape. For example, Northwest Division's April FY2026 was 511K against a 173K budget and 162K prior year. Ratios taken after a few months therefore amplify noise. The budget was built as about 1.07x the prior year's months, so it was systematically low (bias -11.6%).

**Planning basis (decided 16 Dec 2026).** Plan the year on *actual + remaining budget* (FY2027 revenue: CAD 52.0M against a CAD 45.8M target), and show the lowest-error method as the upside (average month: CAD 58.9M). Reasons a CFO would accept: the planning method was low at every FY2026 cut-off (bias -11.6%), so it is the conservative case and it ties to the budget the targets come from; average month is more accurate by 1.6 points on one backtest year, which is not enough evidence to plan on a figure CAD 6.9M higher. The Rolling Forecast cards say "Plan on" and "Upside", and the group on-track count uses only entities with a credible budget (2 of 6 in October 2026).

**Budget credibility: the rule (changed 23 Dec 2026).** Every synthetic budget is the prior year's actual plus growth, so a budget is only as good as the year it was built on. A budget is *weak* when that base year was the entity's first in the group (France and Germany: joined April 2025, budgeted from a start-up year); an entity that joined after the budget was set has *no budget* (Australia); every other budget is *credible*. The rule (`Budget Is Credible`) uses only facts known when the budget was set, so it never changes with the period, the currency or the result.

*What it replaced and why.* Until 23 Dec 2026 a budget counted as credible when the actual was within twice the budget. That judged a budget by the actuals it was measured against, and the label moved with the filter: in the October 2026 month view Southwest (2.3x budget that month, in the group since the first ledger month) was called weak and France (1.1x) credible. For FY2027 year to date both rules select the same entities.

*Limits.* The rule needs the entity's first month, which the ledger gives, and assumes budgets are built on the prior year, which is true here by construction. In production the budget file should carry its own approval date and basis. 

**Eliminations follow the seller (corrected 23 Dec 2026).** A consolidated variance includes the elimination of intercompany sales. Those eliminations used to be charged to the credible entities as a block, which gave -0.2%. A review showed that 86% of the elimination variance (CAD 349K of 406K) comes from sales booked by France, Germany and Australia, so it does not belong to the credible entities. The ledger now keeps the selling entity on every elimination row (`GL[SellerKey]`), and each entity is judged net of its own intercompany sales: credible +CAD 294,685 (+1.1%), weak +4,076,994, no budget +1,791,664; the three still add up to the reported +6,163,343. `tests/slicer_reference.py` now recomputes the credible figure independently, which it did not before.

The three levels in the reference video and how they map here:

| Level | Question | Here |
|---|---|---|
| 1 | Compare actuals to budget | Tab 3 and the target table on this page. |
| 2 | Budget and actuals at different grains | Not needed: both are stored by month, entity, department and account. If a budget arrives yearly or by region, allocate it to months with a seasonality key (for example prior-year share) in Power Query before it reaches the model. |
| 3 | Actuals vs rolling budget | The matrix: actual to the cut-off, budget after it. |

| | |
|---|---|
| **Assumptions** | Remaining months land exactly on budget. The target is the original budget, not a reforecast. Cost metrics are negative, so a positive gap is always "on track". |
| **Strengths** | Simple and auditable; no statistical model to maintain. Replayable: move the selector to see what the forecast said at any month end. The choice of method is backed by evidence (a backtest), not by preference, and it updates as the data does. |
| **Weaknesses** | One backtest year only (the sample has two complete years), so the error estimates are indicative. MAPE weights early cut-offs, where every method is weakest, the same as late ones. No confidence interval. Entities without a budget have no target and show blank. |
| **Considerations** | With more history, add more backtest years and weight recent cut-offs. In this data three entities have no or a non-credible budget, so the table marks them "Weak budget" or "No target" instead of on track, and the count uses only entities with a credible budget (2 of 6 on track in October 2026). A driver-based forecast (volume x price, headcount x cost) is the next step if more accuracy is needed. |

## Number formatting: dynamic format strings

**What it is.** Every money measure (108 of them) carries a second DAX expression, its *format string expression*, instead of a fixed format. The measure stays a number; the expression returns the format to use for the value in the current filter context. Pattern after [SQLBI: Introducing dynamic format strings for DAX measures](https://www.sqlbi.com/articles/introducing-dynamic-format-strings-for-dax-measures/).

```dax
-- one shared function, called by every money measure as Fmt.MoneyFormat ( SELECTEDMEASURE () )
FUNCTION Fmt.MoneyFormat = ( x : NUMERIC ) =>
    SWITCH ( TRUE (),
        ABS ( x ) >= 1e6, "$#,0,,.0\M;($#,0,,.0\M);-",    -- $36.2M   ($2.6M)
        ABS ( x ) >= 1e3, "$#,0,.\K;($#,0,.\K);-",        -- $795K    ($34K)
        "$#,0;($#,0);-" )                                 -- $506     ($506)   zero shows as a dash
```

The statement explorer (H2) uses the second flavour: the *Thousand / Absolute* slicer picks the format string (`"#,0,;(#,0,);-"` or `"#,0;(#,0);-"`), so the toggle never changes the value, only how it is shown.

**Where it shows.** KPI tiles (card visuals bound to the measure), chart data labels, tooltips and the summary tables. Display units are set to *None* on those visuals; with *Auto* a visual re-abbreviates the number and ignores the format string.

**Why not `FORMAT()`.** `FORMAT()` returns text: the value can no longer be charted, sorted numerically or summed, and each tile needed a text copy of its measure. Moving to format string expressions removed 43 such copies (546 to 503 measures at the time). Narrative sentences still need text, so they call the shared functions `Fmt.Money`, `Fmt.MoneySigned` and `Fmt.MoneyArrow`, which hold the same thresholds once.

**Assumptions and trade-offs.**
- One standard for the whole report: one decimal in millions, whole thousands, negatives in brackets. A statement keeps one unit per column (thousands) because mixed units in a column are hard to add up by eye.
- Cost: the engine evaluates the measure a second time to choose the format (`SELECTEDMEASURE()`), so the expression is kept trivial. It is only evaluated where the measure is shown directly, not where other measures reference it.
- A measure cannot have both a fixed format and a format string expression. In TMDL the expression (`formatStringDefinition`) must be written after the plain properties.
- Scaling commas must sit directly before the decimal point (`#,0,.` and `#,0,,.0`). `#,0,\K` scales in the engine's `FORMAT()` but Power BI visuals printed `$501,120K`; found and fixed on screen.
- A waterfall chart formats its own *Total* column from the neighbouring values, so a total below one million can still read `$0.7M` there while the title says `$675K`.
- Not available on a live connection to a remote model (report-level measures have no format string expression).
- Measures plotted against a value axis (the monthly and cumulative trend charts on pages 3 and 5) keep a fixed format: an axis has no single value to choose a format from, and with a dynamic format it printed `$0MK`.

**"n.m." above 999%.** A variance against a tiny base is noise (a new entity with a token budget showed +2,597%). The 14 variance and growth percentages therefore use the shared function `Fmt.PctFormat`, which returns `"n.m."` above 999% and `0.0%;-0.0%;-` otherwise: the value is unchanged, only its display becomes the literal *n.m.* The same rule wraps every percentage that appears inside a sentence or card text. Trade-off: the size of an extreme variance is no longer visible on the page; it is still in the measure and in any export.

**Legend.** Footer note 2 on every page spells out the short forms: n.m. = not meaningful, K = thousands, M = millions, pts = percentage points, bps = basis points, x = times.

**Dark mode.** Every colour, including the text and background of the slicers inside the pages, is a theme measure switched by the Light / Dark slicer. The sidebar slicers stay light on the dark sidebar in both modes by design.

## Assumptions and policies in full

The Notes page in the report carries the 14 policies a reader needs before quoting a number, so that it fits one page. This is the full list.

| # | Topic | Policy |
|---:|---|---|
| 1 | Fiscal calendar | Fiscal year runs 1 April to 31 March and is named by the year it ends (FY2027 = Apr 2026 to Mar 2027). YTD, QTD and MTD are fiscal. |
| 2 | Close and as-of month | The reporting month is the latest month with an actuals file ("books closed"). Selecting a later month falls back to the close. |
| 3 | Sign convention | Revenue is positive and costs are negative, so subtotals add up. Every variance is actual minus budget: positive is favourable, on revenue and on cost lines. |
| 4 | Colour | Green = favourable, red = unfavourable, amber = caution (budget weak or missing), blue = actual, light blue = outlook, grey = budget or prior year. The revenue bridge uses blue tints because it shows composition, not performance. Arrows show direction only. |
| 5 | Number format | Cards, chart labels and summary tables: $ with millions to one decimal, thousands whole, negatives in brackets. One dynamic format string on each measure sets this, so the value stays a number. Statements: thousands. Percentages to one decimal. "n.m." = not meaningful: no base to compare with, actual and base of opposite sign, or a change above 999%. |
| 6 | Currency | Bank of Canada rates, CAD per unit. P&L at monthly average, balance sheet at month end, budget at the prior fiscal-year average. USD view translates the CAD result at the USD rate. |
| 7 | Currency effect | Constant currency = actuals translated at budget rates. The difference to reported actuals is translation, not trading. Rates after the last published month are carried forward. |
| 8 | Budget | FY2026 to FY2028 budgets are synthetic (prior-year actual x growth x seeded noise). Entities that joined after the budget was set have no budget and are flagged. |
| 9 | Budget credibility | Reported variance = all entities vs budget. Credible-budget variance = only entities whose budget was not built on their start-up year, net of their own intercompany sales; it is the one this pack judges performance on. No budget = the entity joined after the budget was set. Weak = budget built on the entity's first year in the group. Both leave a planning gap, not outperformance. The rule uses only facts known when the budget was set. |
| 10 | Outlook | Plan on the outlook = actuals to the close + budget for the remaining months: it was the conservative method in the FY2026 backtest (always low). The lowest-error method is shown as upside. One backtest year cannot separate errors this close, so the range matters more than the point. |
| 11 | Organic growth | Like-for-like revenue counts only entities that also traded in the same period last year. New-entity revenue is the rest. |
| 12 | Ownership | Entities are consolidated at 100%: the group controls every entity, including the 25-50% holdings, through board majority and operating agreements (fictional assumption; without control they would be equity-accounted). Effective ownership (multiplied down the hierarchy) splits net income between the group and non-controlling interests. |
| 13 | Cash bridge | Balance-sheet method: each step is the change in a balance since the year end, signed by cash effect, so the steps tie to the cash change. The full cash-flow statement (indirect method) is on the Cash Flow page. |
| 14 | Consolidation | Group figures eliminate intercompany sales (with an equal cost of sales, so profit is unchanged) and intercompany balances; the mismatch sits in a suspense account. Region and entity views are before eliminations. Credible-budget variances are net of each entity's own intercompany sales. Revenue and cost of sales post to one department. |
| 15 | Data is fictitious | Every company figure is fictitious: Microsoft's AdventureWorksDW sample (MIT licence), re-dated, plus seeded synthetic budgets and seeded source issues. Anyone can rebuild data/ byte for byte (scripts/build_data.py, seed 20261111; scripts/verify_data.py). FX rates are real public Bank of Canada rates. |
| 16 | Collections target | Receivable days are measured against a 45-day target (B2B net-30 terms plus slippage); the balance sheet shows the cash a return to target would release. |
| 17 | Departments | Departments are cost centres: operating expenses and headcount are booked to them, revenue and cash are not. The department filter is offered only on Budget vs Actual. |
| 18 | Access (RLS) | Row-level security roles restrict the data to one region (North America, Europe, Pacific) or show the whole Group. People are assigned to roles in the Power BI service. |
| 19 | Privacy mode | Parameters MaskData and MaskScale pseudonymise entity and department names and scale every amount while loading; ratios, % and trends are unchanged. Use them before pointing the model at a real source, sharing screenshots or working with an AI assistant. |
| 20 | Cash-flow statement | Indirect method, fiscal year to date: net income + D&A + balance-sheet movements since the year end, grouped into operating, investing and financing. It ties to the change in cash (check row = 0). Capex is derived (change in net PP&E + D&A). Equity movements other than profit (change in total equity less net income: capital, distributions, translation) are one financing row; the ledger does not say what they are, so the first decision asks. FY2025 is blank, because there is no March 2024 balance to start from. Not a statutory statement: FX translation is inside the movements. |
| 21 | Forecast accuracy | Five full-year forecasting methods are backtested on the last complete fiscal year: each is replayed at every month-end cut-off and scored by MAPE (mean absolute % error) and bias. The lowest-error method is the recommended reforecast on the Rolling Forecast page. Forecasts are built bottom-up per entity; an entity without a same-sign budget (or prior year) runs at its own average month, so acquisitions do not distort the ratios. |
| 22 | Audit trail | Right-click a statement line or an entity > Drill through > Ledger detail: the ledger rows behind the number with local amount, rate and source file; the total ties to the statement. |
