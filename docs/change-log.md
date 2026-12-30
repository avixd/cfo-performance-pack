# Change log

## 23-27 Dec 2026 · Close-out: rescore, three refactors, one rule corrected, two reviews

**Why.** The project was scored again against its own brief before closing. The self-review found one real defect (a budget rule that judged budgets by their own results), code that was hard to maintain, and pages that told the story in slightly different ways.

| Area | Before | After |
|---|---|---|
| Budget credibility | "Actual within twice the budget". In a single-month view it called Southwest (2.3x that month) weak and France (1.1x) credible | "Not built on the entity's start-up year": uses only facts known when the budget was set, so the label never moves with the period, the currency or the result. Year-to-date figures are unchanged ([04](04-methodology.md)) |
| Repeated DAX | The amount-to-text block, the fiscal-year formula and the account lookup were pasted about 390 times | Shared DAX user-defined functions (generally available since June 2026; model compatibility level 1702). DAX text is 29% shorter; 509 measures, down from 523 |
| Currency translation | Calculated columns with `LOOKUPVALUE` | Done once per row in Power Query, visible in the ledger drillthrough |
| Intercompany eliminations | Account keys hard-coded in Power Query | Read from `data/reference/EliminationMap.csv` |
| Overview | A regional amount chart that made seven months of FY2027 look like a fall; commentary on two topics | Share of revenue by region and year; the commentary answers the page's four questions in order. The constant-currency effect, a stated requirement that no page showed after 16 Dec, is back |
| KPI tiles | "122% of target" under a red credible-budget line; different texts for the same KPI on different pages | One comparison per tile, the same on every page |
| Budget vs Actual | Entity and department bars scrolled | All ten entities and seven departments visible |
| Rolling Forecast | Single entities with a weak budget showed "On track" in green | "Weak budget" in amber |
| Balance Sheet | Slanted step labels on the cash bridge, connectors drawn through the values | More height, horizontal labels |
| Notes page | 22 policies, scrolled | 14 that a reader needs before quoting a number; the full list is in [04](04-methodology.md) |
| Images, PDF, GIF, video | Captured with a warm screen tint | Captured again in true colours; the walkthrough is recorded in the Power BI service |

### What two independent reviews then found (23 Dec 2026, labelled self-reviews)

A sceptical CFO and a Power BI architect (separate AI reviewers, not told the author's scores) recomputed the headline figures from the source files and traced the DAX. The arithmetic tied everywhere; the interpretation did not. Each claim was checked against the ledger before anything was changed.

| Finding | Correction |
|---|---|
| **"-0.2% on credible budgets" was wrong.** Every intercompany elimination was charged to the credible entities, but 86% of that variance comes from sales by France, Germany and Australia | Eliminations now follow the seller (`GL[SellerKey]`): **+1.1%** (CAD +295K). 95%, not 94%, of the beat came from outside North America. The owner chose the corrected figure |
| **"The source never closes the year into retained earnings" was false.** Current-year retained earnings equal net income in all 231 entity-months | Texts corrected. The real question is that CAD 8.4M left equity other than through profit. It is one financing line on the cash-flow statement (it was split into an inflow and a balancing item), and decision 1 asks for it |
| "Growth is being financed through customer credit" | Operations generated CAD 8.4M after absorbing receivables; equity movements and capex used it. Sentence replaced everywhere |
| The EBITDA bridge and decision 2 judged costs against budgets the pack itself calls weak | The bridge shows the core region (North America: EBITDA -CAD 870K); decision 2 points at its overrun |
| 22.4% organic growth counted entities against their start-up year | North America's 7.5% is shown beside it |
| The outlook did not say what it leaves out | Entities without a budget are named; the outlook tile follows the same colour rule as the others |
| FY2025 cash flows treated a missing opening balance as zero | Left blank with the reason; trailing-twelve-month days need twelve months |
| Pacific (no budget) showed variances against nothing; the headline could say "186% of the beat"; a department filter turned every bar amber; the trend title ignored the selected month | Guards and wording fixed |
| The user mapping table was readable under every role; decision texts showed group figures to regional roles | The table is filtered in every role; the texts carry no figures |
| A renamed required column in a ledger file would have loaded as blanks | The refresh stops and names the file and the column |
| The account lookup, the year-end change and the forecast formula were still pasted in many measures | Five more shared functions (14 in all) |
| Statements in eight documents were stale | Corrected |

**A second round** by the same two reviewers, on the corrected code, found what the first round of corrections had missed or introduced:

| Finding | Correction |
|---|---|
| With one division selected, texts still said "North America" beside that division's figure | The label follows the selection: the region, the entity, or how many entities |
| A closed year named entities without a budget whose "later months count as zero", including one that had not joined yet | No such sentence at the fiscal year end; entities are listed only from the month they joined |
| Europe showed green tiles on budgets the pack rejects; Pacific showed green against no budget | Amber "Weak budget", grey "No budget"; titles say when there is no budget |
| FY2025 still showed closing balances as movements on the Balance Sheet and Working Capital pages | Left blank with the reason |
| The first month of the ledger was read through row-level security, so a Pacific user would have seen an empty cash-flow page | Read from the calendar, which is the same for every role |
| A region view is before eliminations, but one subtitle said otherwise | The subtitle says which |
| The headline could be read as "North America's budgets are weak" | Reworded |
| Picking a department called good budgets "weak", because revenue posts to one department | The rule ignores the department filter; the tile says "Not booked by department" |
| "2 of 6 on track" was amber on one page and red on another | One rule: all = green, some = amber, none = red |
| The cash bridge showed equity at -CAD 0.6M while the page said equity movements used CAD 8.4M | The bridge says what its equity step contains: profit and other movements |
| The opex overrun by department mixed credible and weak budgets | The title gives North America's part |

**Why the tests had not caught the headline:** the independent recalculation covered revenue, budget and profit, but not the credible-budget variance. It now covers that figure, core EBITDA, operating cash flow and equity movements in every slicer scenario: 335 values instead of 251.

**Not changed, with reasons.** Days for an entity in its first year are overstated (Australia: seven months of revenue in a twelve-month denominator; without it group receivable days would be 54.6, not 55.9): documented in the README. Headcount has no budget, so the calculation group's Budget item does not apply to it; no visual asks for it.

### Final scores (24 Dec 2026, labelled self-review)

Given by separate AI reviewers in the roles of a sceptical CFO and a Power BI architect, on the merged version. They count as a self-review, because AI also wrote most of the code. The closing scores are as given; the corrections made after them were not scored again.

| Area | 23 Dec | Closing | What held it back |
|---|---|---|---|
| Clarity | 8.5 | 8.5 | Australia was told to compare with a prior year it does not have. Fixed after the score |
| Financial correctness | 8.5 | 9 | |
| Model design | 9 | 9 | |
| DAX | 8 | 9 | |
| Visual design | 8 | 8.5 | "No budget" was red on one page and amber elsewhere. Fixed after the score |
| Documentation (CFO / architect) | 9 / 8 | 8.5 / 9 | One spoken sentence in the video said revenue is "up" 21.9% instead of "above budget". Fixed after the score |
| Reproducibility | 8 | 8 | Not yet opened on a computer that has never seen the project |
| Performance | not scored | not scored | 0 of 13 pages meet the 2 s target: accepted and documented ([08](08-performance.md)) |

**Applied in the service (27 Dec 2026).** Desktop was not available, so the changed measures were applied with the TMDL view of the Power BI service, from the same source files as this repository. A preview confirmed that only those measures changed. The three region colours were set in the report editor of the service. Afterwards the service had 509 measures, none in error, and the same key figures. A comparison of the whole published model with this repository found no difference except five internal role IDs. All page images, the PDF, the GIF and the video were then captured again from this final version (refresh stamp 27 Dec 2026 19:01 UTC).

The live test found a mistake that every other check had passed: the finding under the Overview title was blank for about eight minutes. The changed measure passed on another measure's result, which the header text did not show. It now returns text explicitly, the pattern `Header Note` already used.

**Reset now resets everything (27 Dec 2026).** *Reset all filters* used Power BI's "Clear all slicers", which skips every selector that always needs one choice. Someone who had switched to USD, or to EBITDA, stayed there after pressing it. The button now runs a bookmark that stores only the default choices (YTD, CAD, Revenue, Thousand) and never a month or an entity. Six pages share one bookmark, because their filters are synced; Budget vs Actual, H2 and H3 have their own. *Actuals until* is no longer forced to hold a month: it reads "Latest month" until one is picked, so it cannot go stale when a month is added. Tested in the published report on all nine pages: one or more filters changed, Reset pressed, every selector back at its default. Dark mode was on for two of these tests (Budget vs Actual and H3) and stayed on. `tests/test_model.py` fails if a reset misses a slicer or stores anything else. The forecast page image, the PDF, the GIF and the video were captured again; the other pages look the same as before. The four bookmarks were made in the service editor; this repository generates its own version of them (one rule was missing until 28 December, see below). The service writes them in format 2.3.0, which Microsoft has not published and an installed Desktop may refuse, so the repository uses 2.1.0 (March 2026); all four files pass Microsoft's schema for it. Release v2.0.1 was published before this was noticed; it was withdrawn the same evening and replaced by v2.0.2. Not yet done: opening them in Power BI Desktop.

**Formatting clean-up (28 Dec 2026).** Microsoft's report validator (`@microsoft/powerbi-report-authoring-cli`, preview) named 71 settings that it does not recognise or accept, all older than the Reset change. 68 were properties Power BI does not have in that place (`singleLine` 40, `roundEdge` on button outlines 27, `steppedLayout` 1, now written as `stepped`), plus one more in the theme; one chart asked for the line type `straight` instead of `linear`; and the theme's name did not match its file name. After the change the validator reports no errors. The report is meant to look the same: buttons without the removed setting already had the same rounded corners, and that chart already drew straight lines. The published report still holds the old settings until the next publish. A temporary copy with the cleaned files was compared with the published report on three pages: Balance Sheet is identical to the pixel, Budget vs Actual and H2 differ only by image compression.

**Reset kept too little (28 Dec 2026).** The same temporary copy, built in the Power BI service from this repository, was the first test of the generated bookmarks. Reset returned every selector to its default on Overview, Budget vs Actual, H2 and H3. It also removed a rule it should have kept: the Region and Entity lists hide entities without postings, and after a reset the Entity list also showed five holding companies without data. The published report never had this fault, because its bookmarks were saved by the service; release v2.0.2 has it in its files, and v2.0.3 replaces it. The bookmarks now carry that rule, checked by loading them into the temporary copy and pressing Reset on Budget vs Actual, and `tests/test_model.py` fails if a reset would clear a slicer's own filter.

**Opened in Power BI Desktop (29 Dec 2026).** Release v2.0.3 was opened in Power BI Desktop 2.161.851.0 (December 2026) from files identical to `main` and refreshed from the public repository: 50,687 ledger rows and the same key figures as before. All 13 pages render, 509 measures, none in error, and the eleven live checks pass. Reset was pressed after changing selectors on Overview, Budget vs Actual, H2 and H3: every selector returned to its default, and on Budget vs Actual the Entity list still showed only entities with postings. Desktop was closed without saving.

**Ledger detail named the wrong scope (29 Dec 2026).** A click-through of the published report found that the subtitle of the drillthrough page said "All entities" when only a region was selected, and did not mention a selected department. The rows and the total were right. The subtitle now reads, for example, "Europe, all entities · Corporate". One text measure changed (`PS GL`), tested with a query on seven filter combinations before it was applied in the service.

**Two mistakes made while editing in the service, both corrected the same day.** Saving in the web editor also stores the editor's own selections. The first save made the Rolling Forecast open on July instead of the latest month; a later one made the report open on a hidden page instead of the Overview. Both were found by comparing the published report with this repository, and [07](07-review-and-share.md) now has the steps that prevent them.

**Clean start.** Power BI Desktop was restarted and the project opened from files identical to `main`, with no data. A refresh from the public repository loaded 50,687 rows (28,981 actual, 19,840 budget, 1,866 eliminations), and the checks below were run on that copy before it was published.

**Checks.** 50,687 ledger rows, as before. DAX against the independent pandas recalculation: 335 of 335 values. Eleven live integrity checks pass. The new one exists because of a miss: one shared function used a reserved word (`absolute`) as a parameter name, so eight forecast measures failed in Power BI although every static test passed. Best Practice Analyzer: 0 findings, and two exemptions fewer than before.

## 17 Dec 2026 · The 10-second CFO pass (branch `improve/cfo-10-seconds`)

**Why.** A sceptical review found the story contradicted itself: the headline read "+21.9% vs budget", the revenue tile was green, and the rolling forecast said "On track", while the evidence showed the beat was perimeter (entities with weak or no budgets) and only 2 of 6 credible-budget entities were on track. The brief: an executive should get the answer in ten seconds, and every number must come from a DAX query run in the session. Plan and decisions: [plans/2026-12-16-cfo-10-second-plan.md](plans/2026-12-16-cfo-10-second-plan.md).

### Owner's decisions (16 Dec 2026)

1. Lead with "94% of the beat came from outside North America".
2. Colour red when the credible (or core-region) figure is negative; no tolerance band.
3. Plan the year on actual + remaining budget (CAD 52.0M); show the lowest-error method as upside (CAD 58.9M).
4. Keep all sidebar filters.
5. No further performance optimisation; the docs must report each page against a 2 s target.
6. Replace the 3:00 video with a short, finding-first one.
7. Decision owners and dates as recommended.

### What changed

| Area | Change |
|---|---|
| Executive page | Redesigned: a one-sentence answer, five KPIs, two bridges, three sentences (what happened, why, what to do) and five decisions with an owning role and a date. The revenue bridge now splits the variance to budget by budget credibility (credible +$352K, eliminations -$406K, weak budgets +$4.3M, no budget +$1.9M = +$6.2M). The top-5 table and the entity bars moved to Budget vs Actual |
| KPI colours and text | Revenue, EBITDA and net income tiles show the reported variance beside the credible or North America figure and take their colour from the latter. If there is no budget, they say "No budget" or "no credible budget" |
| Rolling forecast | "Plan on" (actual + remaining budget) and "Upside" (lowest backtest error) cards. Group status counts only credible-budget entities ("✗ 2 of 6 on track"), or says "No credible budget in view". Relaid out so the matrix, the target table and the method backtest fit without scrolling |
| Design pass, all pages | No text under 9 pt (generator clamp). Short KPI tiles get a taller value area. No scrollbars in commentary tables on Overview, Executive and Data Quality. Wider columns where names were cut. Shorter titles on Budget vs Actual. The currency chip no longer overflows in USD. Checked in light and dark mode, USD, QTD and the smallest entity (Australia) |
| Measures | 514 → 523: 19 added (answer sentences, credible and core tile texts and colours, three bridge components, page titles), 10 removed as unused. No measure is referenced nowhere ([11](11-reconciliation-and-security.md)) |
| Rigour | DAX vs independent pandas: 251 of 251 values within $1. Ten live integrity checks pass. RLS scenario per role. Measure review ([11](11-reconciliation-and-security.md)). Per-page times against the 2 s target: 0 of 13 pages meet it, reported, not optimised ([08](08-performance.md)) |
| Deliverables | README opens with the finding, one image and a three-line summary. The executive brief leads with the finding and states the planning basis. Page guide, methodology, images (13), PDF, GIF, and a 1:38 finding-first video recorded from Power BI Desktop |
| Tests | Check 14 now also catches "N DAX measures" (it had missed a stale "532" in the README) |

### After the two self-reviews (22 Dec 2026)

Two independent agent reviews (a sceptical CFO and a Power BI architect, labelled self-reviews) scored the pass. Fixed from their findings:

| Finding | Fix |
|---|---|
| The brief called the CAD 9.3M a "fall in retained earnings" (retained earnings fell CAD 1.5M) and ranked it last, although it is larger than year-to-date net income | Renamed "equity movement that net income does not explain" and made it action 1 in the brief and decision 1 on the page |
| Brief and page listed different actions (4 vs 5); the opex action targeted Northwest's CAD 0.73M while R&D and Corporate are 77% of the overrun; Northwest's opex grew with its volume | One list of five in both places, most material first; R&D and Corporate opex added; Northwest to be judged against a volume-flexed budget |
| A red ▲ on the revenue tile | Tiles now lead with the figure that sets the colour ("Credible ▼ 0.2%") and give the reported variance in brackets with a sign |
| Weak and no-budget bars were green on the revenue bridge, and the 94% was not on it | Neutral colours on that bridge (composition, not performance); its subtitle states the 94% |
| The bridge's credible step was credible minus eliminations, so a data change could break the total | The credible step is computed directly without eliminations; the steps always add up to the variance (live check in `tests/live_checks.dax`) |
| Three run-rate figures on two pages | Budget vs Actual shows one outlook and points to the Rolling Forecast page for methods and upside; `Metric Outlook Run-Rate` and `Budget YTD` removed |
| Receivable-days target 52 in the brief, 45 in the report | 45 in both |
| October not mentioned in the outlook | The brief notes October EBITDA (CAD -0.09M) |
| docs/09 said static roles were tested with *View as*; docs/11 says they were checked with DAX | docs/09 now says DAX-checked, service test open |
| Static tests do not parse DAX | New check: brackets and parentheses balance in every measure |
| Visual counts in docs/08, entity counts in docs/11, the `Sub RF Matrix` description | Explained or corrected |

### Owner's decisions after the reviews (22 Dec 2026)

| Question | Decision |
|---|---|
| Eliminations inside the credible-budget variance (-0.2%) or excluded (+1.3%) | Keep -0.2%; the bridge shows eliminations as their own step |
| Consolidation of the 25-50% holdings | State control: Notes policy and docs/00 now say the group controls every entity through board majority and operating agreements (fictional assumption), so full consolidation applies |
| Larger refactors (DAX shared functions, currency in Power Query, elimination mapping table) | Not now; kept as open items |

### Open items (not fixed in this pass)

| Item | Why it is open |
|---|---|
| ~~Notes page scrolls~~ | Closed 23 Dec 2026 |
| Pages whose layout changed are not re-measured | Performance Analyzer timings for Overview, Executive, Budget vs Actual, Data Quality and Rolling Forecast are from the 16 Dec layout |
| ~~Row-level security: roles not yet opened as a viewer~~ | Closed 24 Dec 2026: all five roles opened in the service ([11](11-reconciliation-and-security.md)). Only a mapped user of the dynamic role is still checked with DAX alone |
| ~~What an account without access reads~~ | Closed 27 Dec 2026: titles, headline and answers now say "No data: use Request support for access". A few chart subtitles still use their "no budget" wording for this viewer |
| ~~Region colours under a role~~ | Closed 27 Dec 2026: each region has a fixed colour, whichever regions a role can see |
| ~~Currency sentence without a budget~~ | Closed 27 Dec 2026: it no longer quotes a share of a variance that does not exist |
| ~~Service copy and portfolio site~~ | Closed 27 Dec 2026: published, refreshed in the service, portfolio tile, image and video updated from the final version |
| ~~Bar charts on Budget vs Actual scroll~~ | Closed 23 Dec 2026 |
| ~~DAX duplication~~ | Closed 23 Dec 2026: shared DAX functions (they left preview in June 2026; the earlier note here was out of date) |
| ~~Currency translation in calculated columns; elimination keys hard-coded~~ | Closed 23 Dec 2026: both moved to Power Query, eliminations read a mapping table |
| A two-region user's view includes intercompany sales between their regions | Documented in docs/11; production fix is counterparty-tagged eliminations |
| Performance: 0 of 13 pages meet 2 s | Levers documented in docs/08 (theme-free frame visuals, fewer visuals on Budget vs Actual and H2, isolate the Cash Flow regression); not done by decision |
