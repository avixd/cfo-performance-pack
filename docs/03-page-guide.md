# Page guide (one section per tab)

Tab numbers match the report. Tabs 1 to 9 are visible; H1 to H3 are hidden analysis pages (visible in Power BI Desktop, hidden from report readers). D1 is a drillthrough page, reached by right-click from other pages, not from the navigation.
Each section is written so it can be read out as a walkthrough: what the page is for, what is on it, and what to click.

Every page shares one frame: sidebar (page navigator, filters, Reset all filters), header (dynamic title, one-line summary, current-filter chips, greeting, Report an issue / Request support, Light/Dark toggle, refresh stamp) and a footer with numbered notes. Filters in the sidebar apply to every page. *Reset all filters* returns every filter and selector on the page to its default: lists to All, period to YTD, currency to CAD, and the page's own selectors to their first choice (metric and focus to Revenue, amounts in to Thousand, actuals until to the latest closed month). Light / dark stays as it is. Because the sidebar filters are shared, the other pages follow. On 1 Overview and 2 Executive the header also carries a data-checks status (for example "⚠ 2 data checks open in the source data · explained on Data Quality ›", green "✓ All data checks pass" when none are open); clicking it opens 7 Data Quality. If the selected months are not closed yet, that warning takes its place. A viewer whose account may see no entity reads "⚠ No data: use Request support for access" there, on every page that has this line.

| Tab | Name | Question it answers |
|---|---|---|
| 1 | Overview | Who is the group and what changed this year? |
| 2 | Executive | Are we on plan, and is the headline as good as it looks? |
| 3 | Budget vs Actual | Where are the variances and where will the year land? |
| 4 | P&L | How did each line perform? |
| 5 | Balance Sheet | Is growth turning into cash? |
| 6 | Cash Flow | How much cash did we generate, and what is working capital doing? |
| 7 | Data Quality | Can the numbers be trusted? |
| 8 | Data Dictionary | What is in the model and how is it calculated? |
| 9 | Notes | What do the numbers assume? |
| H1 | Revenue Flow (Sankey) | Where does each dollar of revenue go? |
| H2 | Income Statement Explorer | How does this year compare with last year, line by line? |
| H3 | Rolling Forecast | Will we reach the target? |
| D1 | Ledger detail (drillthrough) | Which ledger rows make up this number? |

---

## Filters on each page (reviewed 16 Nov 2026)

A sidebar slicer appears only where it changes the answer correctly. Synced slicers carry one selection across the pages that have them; a page without a slicer is not filtered by it.

| Page | Fiscal year | Month | Period | Currency | Region | Entity | Department | Own slicers |
|---|---|---|---|---|---|---|---|---|
| 1 Overview, 2 Executive, 4 P&L, H1, H2 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | H2: focus line, Thousand / Absolute |
| 3 Budget vs Actual | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Metric |
| 5 Balance Sheet, 6 Cash Flow | ✓ | ✓ | | ✓ | ✓ | ✓ | | |
| H3 Rolling Forecast | ✓ | | | ✓ | ✓ | ✓ | | Actuals until, Metric |
| 7 Data Quality, 9 Notes | | | | | | | | |
| 8 Data Dictionary | | | | | | | | Object type, table, folder, name (type to search) |

Why:
- **Department** only on Budget vs Actual: the ledger books all revenue in one department and cash in another, so a department filter blanks revenue, margins and the balance sheet on every other page. It is valid for operating expenses and headcount, which page 3 shows by department.
- **Period** (YTD / QTD / MTD) is not offered where it cannot change anything: a balance sheet is a point in time, a cash-flow statement is always fiscal year to date, and the rolling forecast is always full year.
- **Month** is not offered on the rolling forecast: its own *Actuals until* slicer sets the cut-off month.
- **Data Quality, Data Dictionary, Notes** describe the load and the model, not the business.

What responds to what (tested over the model, 16 Nov): Entity, Region and Fiscal year change every KPI card, matrix and the Sankey. Currency changes all money values; percentages and ratios stay the same by definition. Period changes the KPI values, their targets and the Sankey. Clicking a bar or row cross-filters the other visuals on the page, including the KPI cards.

The **Light / Dark** toggle (top right) is a button slicer synced across all pages: the lit icon shows the active mode.

## KPI cards (reviewed 17 Nov 2026)

Every page uses one card style (Power BI's new card visual, one visual per row of cards, so pages load faster):

| Part | What it shows |
|---|---|
| Label (top) | What the number is |
| Value | The measure, with the report's number format ($ one decimal M, whole K, brackets for negatives) |
| Accent bar (left edge) | Green favourable, red unfavourable, grey neutral |
| Line 1 | Comparison: vs budget and/or prior year, in the accent colour |

## Privacy mode and fictitious data

All company data is fictitious (Microsoft's AdventureWorksDW sample, seeded synthetic budgets); see [06-ai-safe-workflow.md](06-ai-safe-workflow.md) for the proof. When the model is pointed at another source, the **MaskData** and **MaskScale** parameters pseudonymise entity and department names and scale amounts while loading; every page footer then says *MASKED DATA* and the brand line reads *Masked group*.

## 1 · Overview
**Purpose.** The company, the four questions a CFO asks, and their answers beside them.
**On the page.** Story table (who we are, FY2025 to FY2027, the four questions, disclosure); four KPI cards (net revenue, organic growth, new-entity revenue, entities reporting); "The four answers" (growth, cost, outlook, funding) with the constant-currency effect; group perimeter table with ownership and budget status; each region's share of revenue by fiscal year, with one fixed colour per region.
**How to read it.** Start with the perimeter table: entities marked *No budget* or *Weak* (budget built on their start-up year) explain why a revenue beat can be a planning gap. Group Eliminations is the consolidation layer, not an entity, so its joined and budget columns show a dash; the regional share in the chart subtitle is measured before eliminations.
**Walkthrough.** 1) Read the four questions, then the four answers. 2) Show the amber budget statuses. 3) Point at the regional mix shift: outside North America went from 0% to 23% of revenue in two years. 4) Use the sidebar to move to tab 2.
**Key measures.** `Revenue`, `Organic Growth %`, `Revenue New Entities`, `Entity Budget Status`.

## 2 · Executive
**Purpose.** The ten-second page: the answer, why, and what to do, for the board.
**On the page.** One-sentence answer written by DAX; five KPI tiles (net revenue, EBITDA, net income, full-year net income outlook, cash), revenue judged on credible budgets with the reported variance in brackets, EBITDA, net income and the outlook judged on the core region (the reported variances are in the page subtitle), and each tile coloured by the figure it shows; amber when only weak budgets are in view, grey when there is none; revenue variance bridge by budget credibility (credible, weak, no budget; total = reported variance), each entity net of its own intercompany sales; EBITDA variance bridge by driver for the core region, because its budgets are the ones worth judging (the whole selection when the core region is filtered out); "The answer" table (what happened, why, what to do); "Decisions needed" (five decisions, each with an owning role and a date).
**How to read it.** *Reported* variance counts every entity; *credible-budget* variance counts only entities whose budget was not built on their start-up year, each net of its own intercompany sales. Red means unfavourable on the credible or core figure, whatever the reported one says; every coloured value also carries an arrow or a sign.
**Walkthrough.** 1) Read the answer: +21.9% reported, but 95% of the beat is from outside North America; +1.1% on credible budgets. 2) The revenue bridge shows the split: credible +$295K, weak budgets +$4.1M, no budget +$1.8M. 3) The EBITDA bridge, North America: revenue +$295K, cost of sales -$357K, opex -$808K, EBITDA -$870K. 4) Read the five decisions. 5) Pick Europe, then Australia, in the Entity filter: the answer, the tiles and "what to do" switch to "no credible budget" and "no budget" wording. 6) Toggle Dark.
**Key measures.** `Headline`, `Revenue Var Credible`, `Revenue Var Weak Budget`, `Revenue Var No Budget`, `EBITDA Var Core`, `Revenue Bridge Value`, `Exec What Happened`, `Exec Why`, `Exec What To Do`.
**Moved here from elsewhere / moved away.** The top-five variance table and the revenue variance by entity are now on 3 Budget vs Actual (16 Dec 2026 review: the executive page carries at most five KPIs, two charts and three sentences).

## 3 · Budget vs Actual
**Purpose.** Locate the variance and project the year.
**On the page.** Metric selector (Revenue, Gross Profit, Operating Expenses, EBITDA, Net Income); three cards (actual, judged like the Executive tiles: revenue on credible budgets, the other metrics on the core region, with the reported variance in brackets; prior year; full-year outlook with the count of credible-budget entities on track); monthly actual / outlook / budget / prior year; cumulative outlook vs budget; variance by entity; the five largest entity x P&L-line variances (moved from the Executive page); operating-expense variance by department.
**How to read it.** Amber marks an entity whose budget is weak or missing: its variance is a planning gap, so it is neither green nor red. Outlook = actual to the close + budget for the remaining months. Forecast methods and the upside case are on H3 Rolling Forecast, so this page shows one outlook figure.
**Walkthrough.** 1) Pick EBITDA in the selector and watch every visual change. 2) Show the amber bars: the three entities whose budget is weak or missing. 3) Click a bar: the other visuals follow. 4) Show the department overrun.
**Key measures.** `Metric Actual`, `Metric Headline Text`, `Metric Outlook FY`, `Entity Budget Status`.

## 4 · P&L
**Purpose.** Line-by-line management P&L.
**On the page.** Statement table (actual, budget, variance, variance %, prior year, growth, % of revenue, full-year outlook and budget); five tiles (gross margin, EBITDA margin, opex ratio, salary cost per head, net income attributable to the group and the minority (NCI) share).
**How to read it.** Costs are negative, so a positive variance is favourable on every row. Subtotals are shaded.
**Walkthrough.** 1) Largest favourable and unfavourable lines are named in the subtitle. 2) Salaries drive the opex overrun: compare the Salaries & Benefits row with the salary-cost-per-head tile. 3) Point at the minority-interest share on the last tile.
**Key measures.** `Line Actual`, `Line Var vs Budget`, `Salary Cost per Head`, `Net Income Attributable to Group`.

## 5 · Balance Sheet
**Purpose.** Liquidity, working capital and where the cash went.
**On the page.** Balance sheet at the close vs the March year end; eight tiles with change since year end (cash, current ratio, debt to equity, cash cycle, receivable, inventory and payable days, balance check); cash bridge; cash and trade working capital by month.
**How to read it.** In the cash bridge, green is a source of cash and red a use; the steps add up exactly to the change in cash.
**Walkthrough.** 1) Cash is down while profit is up: the subtitle says why (operations, equity movements, capex). 2) In the bridge, receivables are the largest working-capital use; the Equity step is profit less what left. 3) Receivable days confirm the first point.
**Key measures.** `Cash Bridge Value`, `DSO (days)`, `Current Ratio`, `Balance Check Text`.

## 6 · Cash Flow
**Purpose.** How much cash the business generated, where it went, and whether working capital is getting better or worse.
**On the page.** Cash-flow statement (indirect method), fiscal year to date to the selected month, next to the prior year to date. Four tiles: cash from operations, free cash flow, cash conversion (operating cash / EBITDA) and cash at month end with its change since the year end. Equity movements other than profit are one financing line, so the statement ties to the balance sheet without a balancing item; FY2025 is blank, because the ledger has no March 2024 balance. A working-capital bridge, and a drivers table with days at the year end, days now and the cash effect.
**How to read it.** The statement starts from net income, adds back D&A, then adds each balance-sheet movement by its cash effect. The last row checks the result against the balance-sheet change in cash and must show 0 (green). The bridge splits each trade balance's change into **activity** (sales or cost growth at the year-end days) and **days** (collection, stock and payment speed). Green releases cash and red ties it up. The steps add up exactly to the balance changes.
**Walkthrough.** 1) Operating cash is about 80% of EBITDA, which is healthy. 2) Inventory days fell sharply and released cash. Receivable days rose and tied some up again. 3) The answer to "where did the cash go?": operations brought in 8.4M and equity movements other than profit took 8.4M out. The Data Quality page flags the same figure and the first decision asks for the explanation.
**Limits.** This is not a statutory statement. Balances use month-end FX rates, so the movements include translation. Capex is derived (change in net PP&E + D&A) because the source has no fixed-asset register.
**Key measures.** `CF Value`, `Cash from Operations`, `Free Cash Flow`, `Cash Conversion %`, `WC Bridge Value`.

## 7 · Data Quality
**Purpose.** Evidence that the numbers can be trusted.
**On the page.** Eight tiles (ledger files loaded, duplicates removed, blank departments fixed, and five integrity checks: equity roll-forward, balance-sheet difference, rows missing an FX rate, unknown accounts, intercompany difference); injected vs detected issues; per-file profile with schema drift; findings from the independent analysis.
**Walkthrough.** 1) Every injected issue is detected: 30/30, 30/30, 1/1. 2) Three of the five checks pass. Two are flagged: equity moved by CAD 8.4M other than through profit, and intercompany receivables and payables disagree. The "Open checks" note under the tiles says what is known, the impact (the balance sheet still balances and the cash-flow check is 0) and the owner (group controller). 3) 75% of budget rows are synthetic, stated openly.
**Key measures.** `DQ Duplicates Removed`, `DQ Balance Sheet Difference`, `DQ Synthetic Budget Share`.

## 8 · Data Dictionary
**Purpose.** Explore the model without downloading it.
**On the page.** Counts of tables, columns, measures and relationships; four slicers (object type tiles and searchable Table, Folder and Name dropdowns; type in a dropdown to search); one table with type, table, name, description, expression and folder.
**How it works.** The calculated table `Data Dictionary` unions `INFO.VIEW.TABLES`, `COLUMNS`, `MEASURES` and `RELATIONSHIPS` (one variable per object type, as in the INFO.VIEW documentation technique), so it is rebuilt from the model on every refresh and cannot drift. Hidden objects are left out, and the table leaves itself out, so the counts on the page are lower than the model totals in the README: the helper measures behind titles, colours and format strings are hidden.
**Walkthrough.** 1) Click *Measure*. 2) Open *Name (type to search)* and type "cash". 3) Read the description and the DAX of `Cash Bridge Value`. 4) Click *Relationship* to see the star schema as rows.
**Key measures.** `DD Objects`, `DD Documented %`.

## 9 · Notes
**Purpose.** Assumptions, policies and definitions in one place.
**On the page.** The fourteen policies that change how a number is read (calendar, signs and colour, budget and its credibility, outlook, organic growth, ownership, consolidation, currency, cash flow, collections target, number format, audit trail, *data is fictitious*) and the metric definitions. The full policy list is in [04-methodology.md](04-methodology.md).
**Walkthrough.** Use it as the reference when a viewer asks "how is that calculated?".

## H1 · Revenue Flow (Sankey) (hidden)
**Purpose.** One picture of the income statement: revenue by region flows into net revenue, which splits into cost of sales, operating expenses, items below EBITDA and net income.
**How it is built.** Power BI has no built-in Sankey. The chart is one DAX measure (`SVG Sankey`) that returns an SVG image; band width is proportional to the amount. No custom visual has to be installed or trusted.
**Trade-offs.** It follows every slicer and the Light/Dark toggle, but it is an image: no tooltips or cross-highlighting, and the node list is fixed in the measure. A Sankey cannot draw negative flows, so the measure shows a message when a profit level is negative. For the same reason the region bands are drawn before intercompany eliminations and add up to more than net revenue; the subtitle says so.
**Walkthrough.** 1) Read the subtitle: of every $100 of revenue, how much reaches net income. 2) Filter to one region and watch the bands resize.

## H2 · Income Statement Explorer (hidden)
**Purpose.** Current year against prior year, by section and line. Same components as the Goodly dynamic P&L page, in this report's look.
**On the page.** Six cards (Revenue, COGS, Gross Profit, EBITDA, EBIT, Net Profit) each with the value and its change vs prior year (% and $); Focus selector; rule-based summary for the focus line; current vs prior year trend; Thousand/Absolute toggle; expandable matrix (CY, CY % Rev, PY, PY % Rev, Δ PY, Δ% PY, Δ % Rev in bps); method notes.
**Differences from the reference.** Year and Quarter slicers are the sidebar's Fiscal year, Month and Period; the reference's clickable cards are a Focus slicer here. See [04-methodology.md](04-methodology.md).
**Walkthrough.** 1) Pick EBITDA in Focus. 2) Read the four summary bullets. 3) Expand Operating Expenses in the matrix. 4) Switch to Absolute.

## H3 · Rolling Forecast (hidden)
**Purpose.** Will we reach the target? Same components as the Goodly Budget vs Actual page: an "Actuals Until" selector and a month matrix showing actuals up to that month and budget after it.
**On the page.** Actuals Until (it reads "Latest month" until you pick one, so the page always opens on the last close) and Metric selectors; four cards (*Plan on*: actual + remaining budget, with the on-track count and the gap to target; target; required per remaining month; *Upside*: the method with the lowest backtest error); entity by month matrix on the left (blue = actual, red tint = budget, Total = rolling forecast); on the right, the target table per entity (forecast, target, gap, need per remaining month, status in words, amber when the budget behind the target is weak; Group Eliminations shows a dash and is left out of the on-track count, which counts only entities with a credible budget) and the forecast-method table: five methods, their full-year forecast, gap to target, backtest error (MAPE) and bias on the last complete year, with the most accurate in green.
**Planning basis.** Plan on actual + remaining budget (CAD 52.0M vs a 45.8M target for FY2027 revenue): it was always low in the FY2026 backtest, so it is the conservative case. The lowest-error method (average month, 10.0% error, CAD 58.9M) is shown as upside. One backtest year cannot separate the methods with confidence.
**Walkthrough.** 1) Move Actuals Until back to June and watch blue months turn red. 2) Compare "required per month" with "average so far". 3) The table is sorted by gap, so the entities that will miss are at the top. 4) Read the method table: the most accurate method on last year's data is the one to trust, and its bias says whether the plan tends to run high or low.
**Method and limits.** See [04-methodology.md](04-methodology.md).

## D1 · Ledger detail (drillthrough)
**Purpose.** Audit trail: show the ledger rows behind any statement line or entity, so every number traces to a booked row and its source file.
**How to reach it.** Right-click a line on the P&L, Balance Sheet or another statement table, or an entity in any table or chart, then choose **Drill through > Ledger detail**. All filters on the source page (year, month, currency, region) carry over. **Back** (top left) returns you to the source page.
**On the page.** One row per month, entity, account and department, showing the local amount with the account sign applied, the rate to CAD, the amount in the reporting currency and the source file. The total ties to the statement line: period actual for P&L lines, month-end balance for balance-sheet lines. With only an entity in context it shows net income. The title names the line ("Ledger · Net Revenue"); the subtitle gives entity, period or as-at month, row count and total, so long line names fit.
**Key measures.** `Drill Amount`, `Drill Amount LC`, `Drill Rate`, `Drill Rows`.
