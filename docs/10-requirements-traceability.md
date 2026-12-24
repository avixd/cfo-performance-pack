# Requirements traceability

Each requirement of the pack, where it is met in the report, which measures compute it, and the test that proves it. Measure and column names are exact (they are checked against the model by `tests/test_model.py`, check 15). Evidence dates are the last time the test was run against the live model.

How the tests are run:

| Test | What it proves | How it runs | Last result |
|---|---|---|---|
| `tests/test_model.py` | Static checks (numbered 0 to 16, plus 11b contrast): descriptions, references, formats, relationships, roles, unused measures, alt text, privacy parameters, counts quoted in the docs | CI, every push | Pass |
| Best Practice Analyzer (`.github/bpa`) | Microsoft's 71 model rules; error-level rules fail the build | CI, every push | 0 findings |
| `scripts/verify_data.py` (CI job "replicate-data") | `data/` is rebuilt byte for byte from Microsoft's public sample with the seeded generator | CI, every push | Pass |
| `tests/live_checks.dax` | 11 checks: every measure and function compiles, balance sheet balances, cash / revenue / EBITDA bridges tie, rolling-forecast identities, FX and chart-of-accounts coverage, cash-flow statement check, privacy off | By hand against the open model | 11 of 11 pass (23 Dec 2026) |
| `tests/slicer_reference.py` + `tests/slicer_checks.dax` | An independent pandas calculation from the CSV files (no DAX, no Power Query) agrees with the model for 23 slicer combinations | By hand against the open model | 335 of 335 values match, including the credible-budget variance, core EBITDA variance, operating cash flow and equity movements added on 23 Dec 2026 |
| Desktop review | All 13 pages read against a checklist (no broken visuals, titles match the state, house formats, colour meaning, no clipping) | By hand | Defects F1 to F10 fixed (6 Dec 2026); colour measures grey when there is nothing to compare, perimeter and reforecast text fit (15 Dec 2026); all pages reviewed again after the refactor: no commentary scrolls, every entity, department and year is visible (23 Dec 2026) |
| Clean-room ZIP test | The repository downloaded as a ZIP opens and refreshes on its own, following [05-download-zip-guide.md](05-download-zip-guide.md) | By hand: ZIP extracted to a local folder outside OneDrive, fresh Desktop, Home → Refresh | Pass (16 Dec 2026) with the earlier local-folder source: revenue, variance, EBITDA and file count identical to the working copy. The GitHub source that replaced it gave identical figures in the working copy (16 Dec 2026); on 23 Dec 2026 a restarted Desktop opened files byte-identical to the main branch, empty, and loaded all 50,687 rows from GitHub. Still to do: the same on a computer that has never opened the project |
| Service refresh | The published model refreshes in the Power BI service with no gateway | Republished to My workspace, data source credentials Anonymous / privacy Public, Refresh now | Pass (23 Dec 2026): published from the main branch, refreshed in the service at 19:58 ET in under a minute; the report shows the refresh stamp and the corrected figures |
| Figures in the docs | Every number quoted in the README, the executive brief and docs 00, 03 and 04 matches the model | By hand, DAX against the open model | Pass after 3 corrections (15 Dec 2026) |

## Business questions (from [00-company-and-thesis.md](00-company-and-thesis.md))

| # | Requirement | Where | Key measures | Verified by |
|---|---|---|---|---|
| Q1 | Separate organic growth from growth bought through new entities; show that a budget beat on unbudgeted entities is not outperformance | 1 · Overview (KPI cards, perimeter table); 2 · Executive (answer sentence; revenue bridge by budget credibility: credible, weak, no budget); 3 · Budget vs Actual (variance by entity) | `Organic Growth %`, `Revenue New Entities`, `Entity Budget Status`, `Revenue Var Credible`, `Revenue Var % Credible`, `Revenue Var vs Budget (constant currency)` | Slicer reference (revenue and budget by entity and region); Desktop review (F4: eliminations are not an entity); independent review (16 Dec 2026): the Overview had quoted +15.2% on budgeted entities, which still counted France and Germany; it now leads with the credible-budget figure, +1.1% (corrected 23 Dec 2026) |
| Q2 | Show whether cost growth is eating the upside | 2 · Executive (EBITDA bridge); 3 · Budget vs Actual (opex by department); 4 · P&L | `EBITDA Bridge Value`, `EBITDA Var vs Budget`, `OpEx % of Revenue`, `Gross Profit Margin %` | Live check "EBITDA bridge = EBITDA variance to budget"; slicer reference (gross profit, operating expenses, EBITDA) |
| Q3 | Show where FY2027 will land: actuals to date plus remaining budget against the full-year budget, and which forecast method to trust | 3 · Budget vs Actual (outlook card and cumulative chart); H3 · Rolling Forecast | `Metric Outlook FY`, `RF Total`, `RF Target`, `RF Required per Month`, `FC Backtest MAPE` | Live checks "Rolling forecast = metric outlook" and "Required per month x months left"; slicer reference (budget FY, outlook FY) |
| Q4 | Show whether the balance sheet is funding the growth: cash, working-capital days, leverage | 5 · Balance Sheet; 6 · Cash Flow | `Cash`, `DSO (days)`, `DIO (days)`, `DPO (days)`, `Cash Conversion Cycle (days)`, `Current Ratio`, `Debt to Equity`, `CF Value` | Live checks "Balance sheet balances" and "Cash bridge steps add up"; slicer reference (cash) |

## Reporting rules

| # | Requirement | Where it is implemented | Verified by |
|---|---|---|---|
| R1 | Fiscal year April to March, named by the year it ends; MTD, QTD and YTD views | `Date` table; `Selected Month`, `Actual (Period)` | Slicer reference: FY, month and period-view combinations |
| R2 | Reporting currency CAD, with a USD view and a constant-currency view at budget rates | `GL[Amount CAD]`, `GL[Amount USD]`, `GL[Amount CAD (budget rate)]`; `Reporting Currency` slicer; the *Currency* line on 1 · Overview (`Insight Currency`) | Slicer reference: USD scenarios; budget rates rounded to 4 decimals in both the model and the reference |
| R3 | Consolidation: entities fully consolidated, effective ownership down the hierarchy, non-controlling interest split out, intercompany eliminated | `Entity[Effective Ownership]`, `Net Income Attributable to NCI`, GL eliminations layer | Live check "Balance sheet balances"; Desktop review F1 to F4 (eliminations kept out of entity views and file counts) |
| R4 | Comparisons: budget, prior year, full-year budget and outlook | `Comparison` calculation group | Slicer reference: revenue PY, budget FY, outlook FY in every scenario |
| R5 | Budget credibility: flag entities with no budget or one built on their start-up year, by a rule that does not depend on results | `Budget Is Credible`, `Entity Budget Status`, `Sub Entities Short`, `Revenue Var Credible` | Desktop review (Overview perimeter table and card agree: 1 with no budget, 2 weak; 23 Dec 2026); static check 16c rejects any rule based on actual / budget |
| R6 | One number format for the whole report: millions to one decimal, whole thousands, negatives in brackets, percentages to one decimal, "n.m." above 999% | Format strings on every visible measure; Notes page | Static check 12 (house formats); Desktop review F5 to F7 |
| R7 | Every number can be traced to ledger rows | D1 · Ledger detail (drillthrough) | Desktop review: the drillthrough total equals the statement line (net income 7,794,375) |
| R8 | The data's quality is shown, not assumed | 7 · Data Quality | Live checks "Every ledger row has an FX rate" and "Every ledger account is in the chart of accounts"; injected issues all detected (30/30, 30/30, 1/1) |
| R9 | The model documents itself | 8 · Data Dictionary (built from the INFO.VIEW functions on every refresh); `docs/01-semantic-model.md` | Static check 1 (every measure has a description); CI regenerates the reference doc |

## Non-functional requirements

| # | Requirement | Where | Verified by | Status |
|---|---|---|---|---|
| N1 | Row-level security by region, static and dynamic | Roles `Europe`, `North America`, `Pacific`, `Group`, `Regional access`; table `User Access` | Role filters evaluated in DAX for every role and user (6 Dec 2026): each region sees only itself, Group sees all; engine check in Desktop **Modeling → View as → Europe** (16 Dec 2026): revenue CAD 6.3M, the same as the DAX result; service **Test as role → Europe** (24 Dec 2026): only France and Germany, revenue CAD 6.3M | Met |
| N2 | Privacy: no real data in the repository; a switch masks names and scales amounts before rows reach the model | `MaskData`, `MaskScale` parameters; `scripts/anonymise_data.py` | Privacy check in CI; masking test (6 Dec 2026): revenue exactly halves at scale 0.5, ratios unchanged | Met |
| N3 | Reproducible data | `scripts/build_data.py`, `data/MANIFEST.sha256` | CI job "replicate-data" | Met |
| N4 | Maintainable model: one source of truth, reviewed as text, best practices enforced | TMDL in Git; `.github/bpa` | Best Practice Analyzer in CI; static checks | Met |
| N5 | Accessible: every visual has alt text; colour is never the only signal; text meets WCAG 2.x AA contrast; keyboard order follows reading order | Alt text on every visual; arrows and labels beside colours; theme colours checked in both modes; tab order set by the report builder (sidebar, header, content top-left to bottom-right, footer, decorative shapes last) | Alt text: static check 11. Contrast: check 11b, every text colour on every background in light and dark mode, 4.5:1 minimum (automated; on 16 Dec 2026 it found light warn, good and bad and dark bad below 4.5:1 on total rows, since darkened or lightened in the same hue). Colour plus arrow or label: Desktop review of all 13 pages (16 Dec 2026). Tab order: generated, not tested with a screen reader | Met, except a screen-reader pass, which is not done |
| N6 | Fast enough to present: 2 s per page, warm (target of the 17 Dec review; it replaced 3 s for the slowest visual on first render) | Whole report | Performance Analyzer in Desktop and browser timing in the service (16 Dec 2026), see [08-performance.md](08-performance.md) | **Not met, accepted for this build (16 Dec 2026)**: Desktop pages finish in 3.5–16.5 s (warm); in the service Overview takes 6.4 s and Executive 14.2 s on shared capacity |

## Open items

1. **N6 performance (accepted).** A page's time is the total work on it: 22–26 concurrent queries, about 14 of them frame visuals coloured by theme measures for light/dark mode. A tested rewrite of the core period measure gave no proven gain (08-performance.md). Meeting it needs less executive content, no dark mode or a dedicated capacity; the last of these is the production route.
2. **Regression files in CI.** `tests/live_checks.dax` and `tests/slicer_checks.dax` need a live model, so they run by hand; in production they would run against a Test workspace (see [09-production-architecture.md](09-production-architecture.md)).
3. **Balance-sheet residue.** The balance check shows 0.0002 (two hundredths of a cent): amounts are translated row by row and stored to four decimals. An exact zero would need translation after aggregation.
