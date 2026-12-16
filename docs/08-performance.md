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
