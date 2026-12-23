# Change log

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
| Notes page scrolls | 22 policies do not fit one page at 9 pt without cutting content |
| Pages whose layout changed are not re-measured | Performance Analyzer timings for Overview, Executive, Budget vs Actual, Data Quality and Rolling Forecast are from the 16 Dec layout |
| RLS enforcement in the Power BI service | Role filters were checked with DAX; a "Test as role" check in the service is still to do |
| Service copy and portfolio site | The published report and the portfolio tile still show the 16 Dec version until this branch is approved and merged |
| Bar charts on Budget vs Actual scroll | They list every entity and department; they are charts, not commentary |
| DAX duplication (the amount-to-text block repeated across fifty text measures, repeated format strings and thresholds) | Fix is DAX user-defined functions, a preview feature; or parameter measures for the thresholds |
| Currency translation in six calculated columns with LOOKUPVALUE; elimination keys hard-coded in Power Query | Move translation into Power Query (or a lakehouse view) and drive eliminations from a mapping table |
| A two-region user's view includes intercompany sales between their regions | Documented in docs/11; production fix is counterparty-tagged eliminations |
| Performance: 0 of 13 pages meet 2 s | Levers documented in docs/08 (theme-free frame visuals, fewer visuals on Budget vs Actual and H2, isolate the Cash Flow regression); not done by decision |
