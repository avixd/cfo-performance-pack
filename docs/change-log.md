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
| Measures | 514 → 524: 18 added (answer sentences, credible and core tile texts and colours, three bridge components, page titles), 8 removed as unused. No measure is referenced nowhere ([11](11-reconciliation-and-security.md)) |
| Rigour | DAX vs independent pandas: 251 of 251 values within $1. Ten live integrity checks pass. RLS scenario per role. Measure review ([11](11-reconciliation-and-security.md)). Per-page times against the 2 s target: 0 of 13 pages meet it, reported, not optimised ([08](08-performance.md)) |
| Deliverables | README opens with the finding, one image and a three-line summary. The executive brief leads with the finding and states the planning basis. Page guide, methodology, images (13), PDF, GIF, and a 1:38 finding-first video recorded from Power BI Desktop |
| Tests | Check 14 now also catches "N DAX measures" (it had missed a stale "532" in the README) |

### Open items (not fixed in this pass)

| Item | Why it is open |
|---|---|
| Credible-budget variance includes intercompany eliminations (-0.2%; +1.3% without them) | A definition for the owner to confirm; the bridge shows eliminations as a separate step so the figure ties either way |
| Notes page scrolls | 22 policies do not fit one page at 9 pt without cutting content |
| Pages whose layout changed are not re-measured | Performance Analyzer timings for Overview, Executive, Budget vs Actual, Data Quality and Rolling Forecast are from the 16 Dec layout |
| RLS enforcement in the Power BI service | Role filters were checked with DAX; a "Test as role" check in the service is still to do |
| Service copy and portfolio site | The published report and the portfolio tile still show the 16 Dec version until this branch is approved and merged |
| Bar charts on Budget vs Actual scroll | They list every entity and department; they are charts, not commentary |
