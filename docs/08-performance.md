# Performance: baseline and what changed

Measured on 4 December 2026 in Power BI Desktop (November 2026 release) on the author's PC, Overview page, using
Performance Analyzer (Optimize → Performance analyzer → Refresh visuals) and DAX query timings with server traces.
Timings depend on the machine; compare them only with each other.

## What was slow, and why

| Finding | Evidence |
|---|---|
| The DAX is not the bottleneck | Warm: the three heaviest text measures (`PS Overview`, `Sub Revenue Mix`, `Insight Text`) take 0.39 s together; a colour measure takes 10 ms |
| Cold start has a fixed cost | After a cache clear, the first query takes about 0.7 s before it reads any data (493 measures at the time, and a calculation group, to prepare) |
| Too many visuals per page | 46 visuals on Overview; 27 were buttons (8 for navigation, about 16 used as text labels) |
| Every button sent a query | Each button's colours came from theme measures (light/dark toggle), so it sent a DAX query on every render: about 40 queries per page |
| The queries queued | Warm, one navigation button: query 1.8 s, drawing 1.7 s, waiting 4.9 s; the same query on its own runs in 10 ms |

## What changed (commit `d95e294`)

- **Navigation:** the eight page buttons are now one native page navigator. The current page is its selected state, and hidden pages are left out.
- **Sidebar colours are fixed values.** The sidebar is dark navy in both modes, so its brand text, tagline, "FILTERS" label, navigator and reset button use the palette's fixed colours and send no query.
- **Header filter chips:** these are now one SVG image per page (`Filter Chips` measures) instead of one button per chip.
- **Header and footer rules:** one fixed mid-grey that reads on both the light and dark page.
- **Unused measures retired:** `Brand`, `Tagline`, `Lbl Filters` and `Col Sidebar`.

Result: Overview has 36 visuals instead of 46, and about 20 fewer queries per render on every page. Light/dark mode works as before.

**16 Dec 2026:** the KPI cards no longer carry sparkline or attainment-bar images: 15 fewer image visuals and 16 fewer SVG measures (Executive 6, H1 4, Budget vs Actual 3, Overview 1, P&L 1). Overview now has 35 visuals. Page timings were not re-measured after this change.

## What is still slow, honestly

After the change, the slowest Overview visual still takes about 8–10 s warm in Desktop on this PC. The time is now mostly
drawing and queueing, not DAX. For example, the story table spends 0.34 s on its query, 3.4 s drawing its wrapped text and
4.1 s waiting. Next steps, in order of value:

1. Measure in the Power BI service, which renders faster than Desktop with Performance Analyzer open.
2. Shorten or paginate the text-heavy tables (story and "What the numbers say").
3. Merge the remaining measure-driven text lines (greeting, refreshed stamp, footer notes) into fewer visuals.

## Cash Flow statement: 57 s to 0.7 s (4 Dec 2026)

The first version of `CF Value` looked up each balance-sheet line with its own `CALCULATE`. Every lookup re-evaluated `[Selected Month]`, about 40 times per row. The statement visual (20 rows: current year, prior year and change) needed 57 s and 3,499 storage-engine queries.

The measure now computes every account's month-end and previous year-end balance once, in one table variable. It then sums that table by statement line. The same query takes 0.73 s with 83 storage-engine queries, and all 40 cells match the old version to the cent. The lesson for any statement built from balance movements: evaluate the expensive context (the selected month) once, then aggregate in memory.

## Re-measured 6 Dec 2026 (after the TMDL and best-practice changes)

Performance Analyzer, all 13 pages, first render after a full refresh. The times include queueing: every visual on a page sends its query at once.

| Page | Visuals | Slowest visual (render) | Slowest query (DAX) |
|---|---|---|---|
| 6 · Cash Flow | 33 | 25.0 s | 17.5 s |
| H2 · Income Statement Explorer | 42 | 23.8 s | 11.3 s |
| 2 · Executive | 43 | 14.9 s | 7.4 s |
| 5 · Balance Sheet | 34 | 14.7 s | 7.4 s |
| H3 · Rolling Forecast | 34 | 14.0 s | 11.7 s |
| D1 · Ledger detail | 22 | 12.8 s | 10.8 s |
| 1 · Overview | 36 | 12.1 s | 5.5 s |
| 3 · Budget vs Actual | 39 | 11.8 s | 4.8 s |
| H1 · Revenue Flow | 36 | 11.5 s | 6.6 s |
| 4 · P&L | 37 | 10.7 s | 2.3 s |
| 8 · Data Dictionary | 27 | 8.9 s | 0.1 s |
| 7 · Data Quality | 24 | 7.5 s | 0.5 s |
| 9 · Notes | 22 | 6.7 s | 0.1 s |

Run alone with a cleared cache, the heaviest queries are smaller but still too slow:

| Query | Total | Storage engine | Storage-engine queries |
|---|---|---|---|
| Cash Flow statement (20 rows, CY / PY / change) | 4.1 s | 0.7 s | 342 |
| Rolling forecast entity table | 2.9 s | 0.7 s | 298 |

Both are formula-engine bound: the storage engine answers in 0.7 s and the rest is the formula engine walking hundreds of small results. The cash-flow statement measured 0.73 s with 83 storage-engine queries on 4 Dec, so it has regressed by a factor of about 5 since; the cause is not yet isolated (one candidate: the translated amounts became fixed decimal on 6 Dec). **Open item:** bring every page's slowest visual under 3 s on first render, starting with these two queries, and re-measure with the same method.

## Re-measured 16 Dec 2026: Desktop and the Power BI service, and the decision

**Desktop** (Performance Analyzer export, warm cache, all 13 pages; "page done" = the last visual finished; *Visuals* counts every row in the export, including the sidebar, header and footer items and the elements inside groups, so it is higher than the number of visual folders in the PBIR, for example Budget vs Actual 72 rows for 37 folders):

| Page | Visuals | Visuals that query | Page done | Slowest visual's query (under load) |
|---|---|---|---|---|
| 1 · Overview | 35 | 26 | 4.7 s | 2.8 s (insight table) |
| 2 · Executive | 38 | 10 | 7.1 s | 3.1 s (insight table) |
| 3 · Budget vs Actual | 72 | 36 | 12.1 s | 1.5 s |
| 4 · P&L | 37 | 26 | 6.6 s | 1.1 s |
| 5 · Balance Sheet | 35 | 25 | 9.5 s | 3.4 s (cash bridge) |
| 6 · Cash Flow | 34 | 22 | 8.4 s | 6.4 s (KPI cards) |
| 7 · Data Quality | 26 | 17 | 3.7 s | 0.3 s |
| 8 · Data Dictionary | 28 | 9 | 4.3 s | 0.1 s |
| 9 · Notes | 24 | 5 | 3.5 s | 0.1 s |
| H1 · Revenue Flow | 32 | 21 | 6.2 s | 2.1 s |
| H2 · Income Statement Explorer | 87 | 40 | 16.5 s | 1.6 s |
| H3 · Rolling Forecast | 36 | 25 | 10.4 s | 4.2 s |
| D1 · Ledger detail | 22 | 4 | 7.3 s | 5.0 s (50,687-row table) |

**Power BI service** (published to My workspace, shared capacity, measured in the browser): Overview 6.4 s (18 data requests), Executive 14.2 s (13 requests; the slowest single request 9.1 s), Cash Flow data 3.7 s after the first request (16 requests, each about 1.8–2.2 s).

**What drives it, measured:**

- *Load amplifies query time.* The Cash Flow KPI card's query takes 1.4 s on its own but 6.4 s while the page's other 21 queries run at the same time. A page's time is the total work on it, not one slow measure.
- *The pages have a render floor.* Notes runs almost no DAX (0.16 s in total) and still takes 3.5 s for 24 visuals.
- *Light/dark mode has a cost.* About 14 of the 22–26 queries on a page belong to frame visuals (title, summary, greeting, notes, theme track) whose text colour is a theme measure. Each costs a round trip in the service although its DAX takes about 0.07 s.
- *The narrative is spread out.* The insight table's five sentences take 0.34, 0.16, 0.16, 0.12 and 0.10 s on their own and send about 500 storage-engine queries together. No single sentence dominates.

**What was tried and not kept:**

| Change | Result | Kept? |
|---|---|---|
| `Actual (Period)` rewritten as one month window and one `CALCULATE` (same results on all 1,944 combinations of 36 months × 9 comparisons × 3 period views × 2 currencies) | Benchmark (insight table + Cash Flow card, cold cache): 2.06 and 2.08 s against 2.28 and 4.33 s for the original. It sends *more* storage-engine queries (806 vs 754), and run-to-run noise on this PC is about ±100 % | No: the gain is not proven, and 17 other measures depend on this one |
| The same with `DATESBETWEEN` | 3.70–6.19 s | No: slower |
| Merge the two footer notes into one button | Saves 1 query per page (about 4 %), but a button ignores the line break, so note 2 started mid-line | No |
| Merge title and subtitle | Would need a text box, and a text box cannot take a measure colour, so dark mode would break | Not attempted |

**Decision (16 Dec 2026, owner's call): accept and document.** The remaining levers all cost something the brief rules out: less content on the executive pages, no light/dark mode, or a dedicated capacity, which costs money. What a reader should expect: in Desktop, 4–12 s per page on a typical laptop (H2 16.5 s); in the service on shared capacity, about 6 s for Overview and up to about 14 s for Executive. Production would move the model to a dedicated capacity (Fabric F-SKU or Premium) and land the ledger in a lakehouse ([09-production-architecture.md](09-production-architecture.md)).

The open item above (every page's slowest visual under 3 s) is **not met**. It is kept as the target for a production deployment, not for this portfolio build.

**24 Dec 2026, one observation in the service:** going back to a page that was already opened in the session sends no query at all; the browser keeps the results. The first visit is what costs time. The pages were not timed again after the 17-23 Dec layout changes, so the table above and the one below describe the earlier layouts.

## Against the 2-second target (17 Dec 2026)

The 10-second review set a target of **2 s per page** (page done, warm cache) and asked for the misses to be reported, not optimised away (owner's decision, 16 Dec 2026: no further performance work in this build). The last measurement is the 16 Dec Desktop run above.

| Page | Page done (16 Dec) | Target | Result | Layout changed since the measurement? |
|---|---|---|---|---|
| 1 · Overview | 4.7 s | 2 s | **Miss** (2.7 s over) | Yes: chart and commentary heights, wider entity columns |
| 2 · Executive | 7.1 s | 2 s | **Miss** (5.1 s over) | Yes: redesigned (answer sentence, 5 KPIs, 2 bridges, 3 sentences, decisions); the top-5 table and entity bars moved to Budget vs Actual |
| 3 · Budget vs Actual | 12.1 s | 2 s | **Miss** (10.1 s over) | Yes: the top-5 table was added, so expect it to be slower, not faster |
| 4 · P&L | 6.6 s | 2 s | **Miss** (4.6 s over) | Fonts only |
| 5 · Balance Sheet | 9.5 s | 2 s | **Miss** (7.5 s over) | Column width only |
| 6 · Cash Flow | 8.4 s | 2 s | **Miss** (6.4 s over) | Tile label only |
| 7 · Data Quality | 3.7 s | 2 s | **Miss** (1.7 s over) | Yes: column widths and heights |
| 8 · Data Dictionary | 4.3 s | 2 s | **Miss** (2.3 s over) | No |
| 9 · Notes | 3.5 s | 2 s | **Miss** (1.5 s over) | No |
| H1 · Revenue Flow | 6.2 s | 2 s | **Miss** (4.2 s over) | No |
| H2 · Income Statement Explorer | 16.5 s | 2 s | **Miss** (14.5 s over) | No |
| H3 · Rolling Forecast | 10.4 s | 2 s | **Miss** (8.4 s over) | Yes: relaid out for the 9 pt minimum; the Attain % column was removed |
| D1 · Ledger detail | 7.3 s | 2 s | **Miss** (5.3 s over) | No |

**Result: 0 of 13 pages meet the 2 s target.** Even Notes, which runs almost no DAX (0.16 s in total), takes 3.5 s to draw 24 visuals, so the target cannot be met on this design in Power BI Desktop on this PC without removing visuals or the light/dark mode. The pages whose layout changed on 16–17 Dec have **not been re-measured**; their figures above are from the previous layout. Re-measuring them with the same method (Performance Analyzer, warm cache, all 13 pages) is listed as open in the change log.
