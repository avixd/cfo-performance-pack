# CFO Performance Pack · Power BI financial reporting built as code

> **The finding (October 2026, FY2027 to date, CAD):** revenue is 21.9% above budget, but 95% of the beat came from entities outside North America with weak or no budgets. On credible budgets revenue is on plan (+1.1%) while costs are not: North America is CAD 0.87M short on EBITDA. And although operations generated CAD 8.4M, as much left through equity movements the ledger does not explain, so cash fell.

![Executive Summary: the answer, five KPIs, the revenue bridge by budget credibility, the EBITDA bridge, and the decisions needed](docs/images/02-executive-summary.jpg)

- **What it is:** a month-end reporting pack for a fictional Canadian group, 13 report pages and 509 DAX measures, built as code in Power BI (PBIP: TMDL model, report pages generated from Python).
- **Why the numbers can be trusted:** an independent pandas recalculation matches the model on 335 values within $1, eleven live integrity checks pass, and CI runs on every push ([docs/11](docs/11-reconciliation-and-security.md)).
- **What to do about it:** five decisions, each with an owning role and a date, on the Executive page and in the [one-page brief](docs/executive-brief.md).

*Definitions:* **reported** variance = every entity against its budget; **credible-budget** variance = only entities whose budget was not built on their start-up year, each net of its own intercompany sales. Entities with a weak budget or none show a planning gap, not outperformance. All definitions: Notes page and [docs/04](docs/04-methodology.md).

Highlights: consolidation with intercompany eliminations · an indirect cash-flow statement that ties to the balance sheet, with a working-capital bridge · a rolling forecast whose method is chosen by a backtest (MAPE) · drillthrough from any statement line to the ledger rows and source files · dynamic row-level security · light and dark mode.

![Walkthrough: the answer first, one entity without a budget, a click on a bar, drill through to the ledger, rolling forecast, dark mode](docs/images/walkthrough.gif)

The project is a PBIP (TMDL + PBIR text files), so every measure, visual and colour is reviewable in a diff. The semantic model's TMDL is the source of truth, edited like any PBIP model; the 13 report pages are generated from Python (`scripts/build_report.py`), and automated checks guard both on every push.

> **All company data in this repository is fictitious.** It is Microsoft's AdventureWorksDW sample (a fictional bicycle company, MIT licence), re-dated, with seeded synthetic budgets and seeded data-quality issues. Anyone can rebuild `data/` byte for byte from the public sample (`scripts/build_data.py`, seed 20261111) and check it against `data/MANIFEST.sha256` (`scripts/verify_data.py`); CI does this on every push. Exchange rates are real public Bank of Canada rates. Details and the AI-safe workflow (anonymise, fake data, swap source, schema only): [docs/06-ai-safe-workflow.md](docs/06-ai-safe-workflow.md).

> **Report preview:** walkthrough GIF above · [narrated video, 2:13, recorded in the Power BI service](docs/video/cfo-performance-pack-walkthrough.mp4) · [PDF of all 13 pages](docs/CFO-Performance-Pack.pdf) (24 Dec 2026) · page images below · page-by-page guide: [docs/03-page-guide.md](docs/03-page-guide.md). There is deliberately no public Publish-to-web link: anyone with such a link can see the report, and it needs a licence the project does not pay for ([docs/07-review-and-share.md](docs/07-review-and-share.md)).

## Start here

| I want to… | Read | Needs |
|---|---|---|
| Watch the report used in the Power BI service (2:13, narrated): filter, click, drill to the ledger, replay the forecast | [docs/video/cfo-performance-pack-walkthrough.mp4](docs/video/cfo-performance-pack-walkthrough.mp4) (synthetic voice, captions burnt in; [.srt](docs/video/cfo-performance-pack-walkthrough.srt)) | A video player |
| Read the findings on one page | [Executive brief](docs/executive-brief.md) ([one-page PDF](docs/CFO-Executive-Brief.pdf)) | |
| See the report without installing anything | [PDF](docs/CFO-Performance-Pack.pdf) and the images below | A PDF reader |
| Open and explore it in Power BI | [docs/05-download-zip-guide.md](docs/05-download-zip-guide.md) (about 10 minutes) | Windows, free Power BI Desktop |
| Understand each page | [docs/03-page-guide.md](docs/03-page-guide.md), then [docs/00-company-and-thesis.md](docs/00-company-and-thesis.md) | |
| Review, collaborate or share it securely | [docs/07-review-and-share.md](docs/07-review-and-share.md) | A GitHub account to comment |
| Use an AI assistant or a real data source safely | [docs/06-ai-safe-workflow.md](docs/06-ai-safe-workflow.md) | |
| See how it would run in production (Dev/Test/Prod, refresh, security, BCBS 239) | [docs/09-production-architecture.md](docs/09-production-architecture.md) | |
| Check what each requirement is, where it is met and which test proves it | [docs/10-requirements-traceability.md](docs/10-requirements-traceability.md) | |
| See what changed and what is still open | [docs/change-log.md](docs/change-log.md) | |
| Change measures, pages or data | [Rebuild everything from source](#rebuild-everything-from-source) below | Python 3.10+ |

New to the project? Open the report first (row 2), then read the page guide with the report open beside it.

---

## The business question

Adventure Works Group (fictional; Canadian parent, reports in CAD, fiscal year 1 April to 31 March) closes October 2026, month 7 of FY2027, with revenue **22% above budget**. The board will hear "we beat budget". The pack tests whether that is true in the way that matters:

| Question | What the pack shows (FY2027 YTD, CAD) |
|---|---|
| **Is growth organic or bought?** | Revenue +29.5% vs prior year (consolidated, after intercompany eliminations), **+22.4% like for like**, but **+7.5% in North America**: like-for-like still counts France and Germany against their start-up year. CAD 1.9M comes from an Australian joint venture that has **no budget**. On entities with a credible budget, revenue is **+1.1% vs budget** (CAD +295K): on plan. The +21.9% is a budgeting gap, not outperformance. |
| **Is cost growth eating the upside?** | Yes, where budgets can be trusted. In North America costs ran **CAD 1.16M over budget** against CAD 0.29M of extra revenue, so EBITDA is **CAD 0.87M (9.2%) short**; Corporate and R&D are 97% of the opex overrun. The group shows EBITDA 6.9% above budget only because of the entities without a credible budget. |
| **Where will the year land?** | Rolling outlook (7 months actual + 5 months budget): net income **CAD 11.1M vs 10.5M budget**, with North America CAD 0.45M behind. The method is cautious: it counts nothing for Australia after October, because Australia has no budget. |
| **Is the balance sheet funding growth?** | No, operations are: they generated **CAD 8.4M** (80% of EBITDA) after receivables absorbed CAD 1.7M (56 days, up from 52). Cash still **fell CAD 1.2M**, because **CAD 8.4M left through equity movements other than profit** (capital, distributions; the ledger does not say) and CAD 1.2M went into capex. Liquidity is not at risk: current ratio 3.6x, debt/equity 0.12x. |

Full narrative: [docs/00-company-and-thesis.md](docs/00-company-and-thesis.md).

## Report pages

| Page | Purpose | Highlights |
|---|---|---|
| Company Overview | Who the group is and what changed | The CFO's four questions with their answers beside them, the constant-currency effect, revenue share by region and year, and a perimeter table that flags weak and missing budgets |
| Executive Summary | What is the answer, and what do we do? | One-sentence answer written by DAX; five KPI tiles coloured by credible budgets or the core region; revenue variance bridge by budget credibility (credible, weak, no budget); EBITDA bridge by driver for the core region, where budgets are credible; what happened, why, what to do; five decisions with owner and date |
| Budget vs Actual | Where are the variances? | Measure selector (revenue to net income), monthly actual / outlook / budget / PY, cumulative full-year outlook, variance by entity, the top 5 entity x P&L-line variances, and opex variance by department |
| Income Statement | Line-by-line performance | Dynamic P&L (Goodly template method): actual, budget, variance, growth, % of revenue, full-year outlook |
| Balance Sheet & Cash | Liquidity and working capital | Closing vs year-end balances, current ratio, leverage, DSO/DIO/DPO and cash conversion cycle, cash by month |
| Cash Flow | Did we generate cash, and where did it go? | Indirect cash-flow statement vs prior year with a check row that ties to the balance sheet, free cash flow, cash conversion, working-capital bridge split into activity and days effects |
| Data Quality | Can I trust it? | Integrity checks, injected-vs-detected reconciliation, per-file profile, EDA findings |
| Data Dictionary | What is in the model? | Every table, column, measure and relationship with its description and DAX, filterable by type, table, folder and name |
| Notes | What do the numbers assume? | Policies, definitions, the fictitious-data statement and privacy mode |
| H1-H3 (deep dives) | Where does revenue go; how does each line compare with last year; will we reach the target? | Sankey drawn by one DAX measure, income statement explorer, rolling forecast with an *Actuals until* selector and five forecast methods backtested on the last complete year (MAPE, bias) |
| D1 Ledger detail (drillthrough) | Which ledger rows make up this number? | Right-click any statement line or entity: month, entity, account, signed local amount, rate, reporting amount and source file; the total ties to the statement |

Every business page responds to the **fiscal year, month, currency, region and entity** selectors, and to **MTD/QTD/YTD** where the period can change the answer ([which page has which](docs/03-page-guide.md)). Titles and narrative sentences are DAX measures, so they rewrite themselves for every selection; the company story and the decision list are fixed text. Colour is used only to carry meaning: dark = actual, grey dashed = budget, light blue = outlook, **green/red = favourable/unfavourable** (sign-normalised, so green is always good).

| | |
|---|---|
| ![Company Overview](docs/images/01-company-overview.jpg) **Company Overview** | ![Executive Summary](docs/images/02-executive-summary.jpg) **Executive Summary** |
| ![Budget vs Actual](docs/images/03-budget-vs-actual.jpg) **Budget vs Actual** | ![Income Statement](docs/images/04-income-statement.jpg) **Income Statement** |
| ![Balance Sheet & Cash](docs/images/05-balance-sheet-cash.jpg) **Balance Sheet & Cash** | ![Cash Flow](docs/images/09-cash-flow.jpg) **Cash Flow** |
| ![Revenue flow](docs/images/10-revenue-flow.jpg) **H1 Where the revenue goes** | ![Rolling forecast](docs/images/12-rolling-forecast.jpg) **H3 Rolling forecast** |
| ![Ledger detail](docs/images/13-ledger-detail.jpg) **D1 Ledger detail (drillthrough)** | ![Data Quality](docs/images/06-data-quality.jpg) **Data Quality** |

All 13 pages, including the Income Statement Explorer, Data Dictionary and Notes, are in the [PDF](docs/CFO-Performance-Pack.pdf). Images, PDF, GIF and video captured in the Power BI service on 23 and 24 Dec 2026 (consolidated figures, after eliminations); the viewer greeting is anonymised.

## What is in the repo

```
CFO-Performance-Pack.pbip               open this in Power BI Desktop
CFO-Performance-Pack.SemanticModel/     TMDL model (source of truth), incl. 14 shared DAX functions
CFO-Performance-Pack.Report/            PBIR report pages + theme (generated)
data/                                   reference, actuals, budget, fx, inbox (demo files)
docs/00-company-and-thesis.md           company story and reporting thesis
docs/01-semantic-model.md               model reference (generated: tables, relationships, every measure with DAX)
docs/02-startup-guide.md                optional: free-to-start tenant and its security (reference only; not used to share)
docs/03-page-guide.md                   what each page shows and what to click
docs/04-methodology.md                  method, assumptions and limits (forecast backtest, budget credibility rule), all 22 policies
docs/08-performance.md                  performance baseline, what changed and what is still slow
docs/09-production-architecture.md      production design: Git and deployment pipelines, incremental refresh, security, BCBS 239 lineage
docs/10-requirements-traceability.md    each requirement, where it is met, the measures behind it and the test that proves it
docs/executive-brief.md                 one-page executive brief (also docs/CFO-Executive-Brief.pdf)
docs/05-download-zip-guide.md           open and refresh the report from a GitHub ZIP download (no Git or Python)
docs/06-ai-safe-workflow.md             fictitious-data proof; anonymise, fake data, swap source, schema-only sharing
docs/07-review-and-share.md             how to review and share securely (GitHub, ZIP, PDF; no Python needed)
docs/CFO-Performance-Pack.pdf           all 13 report pages as a PDF (captured 23 and 24 Dec 2026)
docs/images/                            page images used in this README
docs/video/                             narrated walkthrough (MP4, synthetic voice), its captions (.srt), captures and storyboard
docs/eda/                               data-quality and exploratory analysis report + charts
scripts/build_data.py                   builds data/ from AdventureWorksDW (seeded, deterministic)
scripts/verify_data.py                  proves data/ (or a rebuild) matches the seeded build: data/MANIFEST.sha256
scripts/anonymise_data.py               masked copy of any source folder (pseudonyms, scaled amounts) + validation report
scripts/eda.py                          data-quality checks and EDA -> docs/eda/
CFO-Performance-Pack.SemanticModel/     the semantic model as TMDL (source of truth): Power Query, tables, 509 measures
scripts/build_report.py                 writes the 13 PBIR report pages (reads the model from the TMDL)
scripts/tmdl_model.py                   small TMDL reader used by the report builder, the docs and the tests
scripts/report_config.py                report-only settings: branding, sidebar colours, header chips
scripts/document_model.py               writes docs/01-semantic-model.md from the TMDL
scripts/build_brief.py                  rebuilds the executive brief charts and PDF
scripts/build_video.py                  builds the narrated walkthrough from docs/video/service-frames (open-source Kokoro voice)
scripts/privacy_check.sh                blocks commits containing local paths, tenant domains or personal e-mail addresses
tests/test_model.py                     model, report, privacy and data checks (also run by CI)
tests/live_checks.dax                   reconciliation checks to paste into Desktop's DAX query view
```

## How it was built

The model and report were never assembled by hand in the Power BI canvas. The workflow was:

1. **Generate:** the model was first generated from Python and, from v1.2, is maintained directly as TMDL, the standard PBIP workflow (see *Code structure* below). `scripts/build_report.py` renders every page and visual to PBIR JSON (positions, fields, conditional colours, measure-driven titles, synced slicers, theme) and refuses to reference a measure or column the TMDL does not define.
2. **Apply:** Power BI Desktop picks up the regenerated files with *Apply external changes* (or a reopen) and refreshes.
3. **Validate:** DAX queries run against the live model through the Power BI Modeling MCP bridge reconcile every headline number to the independent pandas EDA, and the rendered pages are reviewed visually before each commit.

That loop caught real defects that a screenshot-only review would have missed. The EDA was adding returns to budgeted revenue instead of netting them (CAD 33.5M vs the correct 29.6M, before intercompany eliminations). A function-built folder path made Power BI demand a gateway. A slicer property name was silently ignored. A department chart was meaningless because the source ledger posts all revenue to one department.

## Code structure

| Layer | Source of truth | How it is changed | What guards it |
|---|---|---|---|
| Semantic model (tables, Power Query, 509 measures, roles) | TMDL files in `CFO-Performance-Pack.SemanticModel/definition` | Power BI Desktop (TMDL view), VS Code or Tabular Editor; reviewed as a diff | `tests/test_model.py` (descriptions, references, reserved words, unused measures, relationships, roles) and Microsoft's Best Practice Analyzer rules (Tabular Editor 2, error-level rules fail the build; see `.github/bpa`) |
| Report (13 pages) | `scripts/build_report.py` + `scripts/report_config.py` | Python; deterministic IDs, so a rebuild with no change rewrites nothing | CI rebuilds the report and fails if the committed pages differ; every field must exist in the TMDL |
| Model reference | `docs/01-semantic-model.md` | Generated from the TMDL by `scripts/document_model.py` | CI regenerates it and fails on a difference |
| Data | `data/` | Rebuilt from the public sample by `scripts/build_data.py` | CI rebuilds it and compares all files with `data/MANIFEST.sha256` |

Up to v1.1 the model itself was also generated from Python (a 2,454-line `model_def.py` in which later sections rewrote measures defined earlier). In v1.2 the TMDL became the source of truth instead: it is the format Power BI teams already review and deploy (Fabric Git integration, deployment pipelines, `fabric-cicd`), and every measure is now defined exactly once, in one place. The switch was verified byte for byte: the model files did not change, and the report rebuilt from the TMDL with 0 of 445 files changed. The old generator is in the Git history (tag `v1.1`).

## Run it

> Downloaded the ZIP instead of cloning? Follow **[docs/05-download-zip-guide.md](docs/05-download-zip-guide.md)** (short extract path, first refresh, troubleshooting, sharing safely).

1. Clone the repo (or download the ZIP) and open `CFO-Performance-Pack.pbip` in a recent Power BI Desktop. If it will not open, enable *Options → Preview features → Power BI Project (.pbip) save option* and restart.
2. Click **Refresh**. The model reads the CSV files in `data/` straight from this public repository (`https://raw.githubusercontent.com/<SourceRepo>/<SourceRef>/data/…`), so there is no folder path to set. On the first refresh Desktop asks how to connect to `raw.githubusercontent.com`: choose **Anonymous**, and if it asks for a privacy level choose **Public**. No account, key or password is involved.
3. Optional, before pointing the model at another source or sharing screenshots: set **MaskData** = `true` and a private **MaskScale** (*Transform data → Edit parameters*) to pseudonymise names and scale amounts while loading. See [docs/06-ai-safe-workflow.md](docs/06-ai-safe-workflow.md).

Two parameters say where the data comes from: **SourceRepo** (`avixd/cfo-performance-pack`) and **SourceRef** (`main`; a branch, tag or commit). The file list comes from `data/MANIFEST.sha256`, plus `fx/FX_Rates.csv`. Because the source is a single public web address, the published model refreshes in the Power BI service with no gateway (set the data source credentials to Anonymous there once).

### Live demo: close the next month

The pack is "closed" at October 2026. In your own fork, move `data/inbox/GL_Actual_2026-11.csv` into `data/actuals/`, change its path on the matching line of `data/MANIFEST.sha256` (the hash does not change), push, set **SourceRepo** to your fork and refresh: the as-of month, every title, the YTD figures and the outlook all move to November with no model change. A new budget file (`budget/GL_Budget_FY2028.csv`) listed in the manifest makes FY2028 appear in the calendar and selectors. Remove a file and its line, and the period disappears.

### Rebuild everything from source

```bash
python -I scripts/build_data.py <adventureworksdw_csv_dir> data      # source files (deterministic)
python -I scripts/eda.py data docs/eda                                # data-quality + EDA report
python scripts/build_report.py .                                      # PBIR report pages (the model is the TMDL itself)
python scripts/document_model.py                                      # model reference doc from the TMDL
python tests/test_model.py                                            # checks (run after committing: one check compares with Git)
```

Never commit local paths (the privacy check blocks them). Only `eda.py` needs extra packages (`pandas`, `numpy`, `scipy`, `matplotlib`); the other scripts use the Python standard library. `build_data.py` expects the pipe-delimited AdventureWorksDW CSVs from the [microsoft/sql-server-samples](https://github.com/microsoft/sql-server-samples) "adventureworks" release.

## Data quality and EDA

The generator injects realistic source-system problems (seeded and logged in `data/dq_injection_log.csv`); Power Query fixes them and the Data Quality page proves it:

| Injected | Detected | Treatment |
|---|---|---|
| 30 exact duplicate rows (re-export) | 30 | Removed in Power Query |
| 30 rows with blank department (ERP migration) | 30 | Mapped to department 0 "Unassigned" |
| 1 file with reordered columns + extra column (ERP v2) | 1 | Columns matched by name |
| New GL account mid-year (software subscriptions) | mapped | Added to chart and report-line map |

Integrity: balance sheet balances in every month; no rows without an FX rate; no unmapped accounts. EDA ([report](docs/eda/eda_report.md)): monthly group revenue is normal (Shapiro-Wilk p = 0.52) but ledger lines are heavily skewed, so outliers use median/MAD; revenue and cost of sales correlate at Spearman 0.94; first digits conform to Benford's law (MAD 0.0068). The EDA reconciles to the model's entity-level ledger to the dollar (YTD revenue CAD 36,185,471; budget CAD 29,615,683). The report shows consolidated figures after intercompany eliminations: revenue CAD 34,366,250, budget CAD 28,202,906 (checked 23 Dec 2026).

## Modelling decisions

- **Fiscal year April-March**, named by the year it ends. Calendar is a DAX table spanning whatever years the ledger contains.
- **FX (Bank of Canada, CAD per unit):** P&L at monthly average rates, balance sheet at month-end rates, budget at the prior fiscal year's average rate, so budget variance excludes FX noise. Months after the last published rate carry the last rate forward.
- **Sign convention:** revenue and liabilities positive, costs negative; every variance is actual minus budget and positive is favourable.
- **Goodly template method:** report lines live in a table; subtotals are lists of accounts, applied with `TREATAS`, so the P&L layout is data, not DAX.
- **Perimeter:** like-for-like (organic) revenue counts only entities that traded in the same period last year; unbudgeted revenue is isolated so acquisitions cannot masquerade as outperformance.
- **Ownership:** entities are fully consolidated; effective ownership (multiplied down the hierarchy) splits net income between the group and non-controlling interests.

## Limitations (read before quoting numbers)

- Fictional company. The ledger is Microsoft's AdventureWorksDW finance sample, re-dated; FY2026-FY2028 budgets are synthetic (prior-year actual × growth × seeded noise) and tagged as such.
- The source ledger posts all revenue and cost of sales to one department, so department analysis is shown for operating expenses only.
- Germany's FY2027 budget is very small relative to its actuals (a feature of the source data), which inflates its variance.
- Intercompany balances do not match in the source (difference CAD -0.92M, held in a suspense line), and CAD 8.4M leaves equity during the year other than through profit (profit +7.8M, total equity -0.6M) without an explanation in the ledger; both are shown openly (Data Quality page, Cash Flow page) rather than hidden in a balancing line.
- The ledger starts in April 2024, so FY2025 has no opening balance sheet: cash flows and trailing-twelve-month days are left blank there, not estimated. Days for an entity in its first year (Australia) are overstated, because twelve-month revenue holds only its months in the group.
- The cash-flow statement is not statutory: balances are translated at month-end rates, so movements include FX translation, and capex is derived (change in net PP&E + D&A) because there is no fixed-asset register.
- The forecast backtest has one complete year to test on, so its error figures are indicative.
- No mobile layout. A report-page tooltip for P&L lines was tried and removed because it did not render on the table in Power BI Desktop (Nov 2026).
- FX rates come from the Bank of Canada Valet API. A sample of 33 month-end rates (every month Jun-Oct 2026 plus six earlier month ends, including the March year ends) was checked against the source on 2026-11-12 and matched exactly; months after the last published rate carry the last rate forward.

## Credits

- Report structure inspired by Goodly's [Budget vs Actual](https://www.youtube.com/watch?v=_JE5oTFmkeQ) and [dynamic P&L](https://www.youtube.com/watch?v=tEe727ar8SY) techniques.
- Data: AdventureWorksDW, © Microsoft, MIT licence. FX rates: Bank of Canada.

## Licence

MIT; see [LICENSE](LICENSE).
