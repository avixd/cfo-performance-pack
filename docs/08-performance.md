# Performance: baseline and what changed

Measured on 4 December 2026 in Power BI Desktop (November 2026 release) on the author's PC, Overview page, using
Performance Analyzer (Optimize → Performance analyzer → Refresh visuals) and DAX query timings with server traces.
Timings depend on the machine; compare them only with each other.

## What was slow, and why

| Finding | Evidence |
|---|---|
| The DAX is not the bottleneck | Warm: the three heaviest text measures (`PS Overview`, `Sub Revenue Mix`, `Insight Text`) take 0.39 s together; a colour measure takes 10 ms |
| Cold start has a fixed cost | After a cache clear, the first query takes about 0.7 s before it reads any data (493 measures and a calculation group to prepare) |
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

