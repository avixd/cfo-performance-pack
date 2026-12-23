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
- **Units.** `Display Unit` is a disconnected table; `Unit Divisor` divides amounts by 1,000 or 1.
- **Focus.** `PL Focus` is a disconnected table that maps six headline names to report lines; the summary and trend read it. Cost of sales is flipped to a positive size for the trend only.
- **Summary bullets** are rules, not text generation: direction (average of the last three months vs the three before, ±2% counts as steady), peak month, year to date vs prior year with the count of months that beat prior year, and volatility (coefficient of variation above 20% is "volatile").

| | |
|---|---|
| **Assumptions** | Costs are negative, so a positive change is favourable on every row. % Rev uses net revenue of the same year. Change % is blank when signs differ or the change exceeds 1,000%. |
| **Strengths** | Adding, renaming or re-ordering a line is a data change. Cards, trend and matrix share one definition. The summary is explainable: each bullet has a stated rule. |
| **Weaknesses** | Prior-year comparison only (budget is on tab 3). Rule-based bullets cannot explain *why*. The matrix needs one click to expand a section. |
| **Considerations** | New entities inflate growth versus prior year; read organic growth on tab 2. Basis points move with revenue mix even when a cost is flat. |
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

*What it replaced and why.* Until 23 Dec 2026 a budget counted as credible when the actual was within twice the budget. That judged a budget by the actuals it was measured against, and the label moved with the filter: in the October 2026 month view Southwest (2.3x budget that month, in the group since the first ledger month) was called weak and France (1.1x) credible. For FY2027 year to date both rules select the same entities, so the headline figures did not move: +351,637 on credible budgets, -0.2% with eliminations.

*Limits.* The rule needs the entity's first month, which the ledger gives, and assumes budgets are built on the prior year, which is true here by construction. In production the budget file should carry its own approval date and basis. Intercompany eliminations sit inside the credible figure (-0.2%; +1.3% without them), and the Executive bridge shows them as their own step so either reading can be checked.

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

**What it is.** Every money measure (136 of them) carries a second DAX expression, its *format string expression*, instead of a fixed format. The measure stays a number; the expression returns the format to use for the value in the current filter context. Pattern after [SQLBI: Introducing dynamic format strings for DAX measures](https://www.sqlbi.com/articles/introducing-dynamic-format-strings-for-dax-measures/).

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

**Why not `FORMAT()`.** `FORMAT()` returns text: the value can no longer be charted, sorted numerically or summed, and each tile needed a text copy of its measure. Moving to format string expressions removed 43 such copies (546 to 503 measures at the time). Narrative sentences still use `FORMAT()` through the same thresholds written inline in each narrative measure, because a sentence is text by nature.

**Assumptions and trade-offs.**
- One standard for the whole report: one decimal in millions, whole thousands, negatives in brackets. A statement keeps one unit per column (thousands) because mixed units in a column are hard to add up by eye.
- Cost: the engine evaluates the measure a second time to choose the format (`SELECTEDMEASURE()`), so the expression is kept trivial. It is only evaluated where the measure is shown directly, not where other measures reference it.
- A measure cannot have both a fixed format and a format string expression. In TMDL the expression (`formatStringDefinition`) must be written after the plain properties.
- Scaling commas must sit directly before the decimal point (`#,0,.` and `#,0,,.0`). `#,0,\K` scales in the engine's `FORMAT()` but Power BI visuals printed `$501,120K`; found and fixed on screen.
- A waterfall chart formats its own *Total* column from the neighbouring values, so a total below one million can still read `$0.7M` there while the title says `$675K`.
- Not available on a live connection to a remote model (report-level measures have no format string expression).
- Measures plotted against a value axis (the monthly and cumulative trend charts on pages 3 and 5) keep a fixed format: an axis has no single value to choose a format from, and with a dynamic format it printed `$0MK`.

**"n.m." above 999%.** A variance against a tiny base is noise (a new entity with a token budget showed +2,597%). The 23 variance, growth, attainment and progress percentages therefore carry `IF ( ABS ( SELECTEDMEASURE () ) > 9.99, """n.m.""", "0.0%;-0.0%;-" )`: the value is unchanged, only its display becomes the literal *n.m.* The same rule wraps every percentage that appears inside a sentence or card text. Trade-off: the size of an extreme variance is no longer visible on the page; it is still in the measure and in any export.

**Legend.** Footer note 2 on every page spells out the short forms: n.m. = not meaningful, K = thousands, M = millions, pts = percentage points, bps = basis points, x = times.

**Dark mode.** Every colour, including the text and background of the slicers inside the pages, is a theme measure switched by the Light / Dark slicer. The sidebar slicers stay light on the dark sidebar in both modes by design.
