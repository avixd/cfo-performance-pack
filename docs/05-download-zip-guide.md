# Using the project from a GitHub ZIP download

This guide is for someone who downloads the repository as a ZIP (no Git, no Python) and wants to open, refresh and explore the report in Power BI Desktop. It takes about 10 minutes.

## What you need

| Requirement | Notes |
|---|---|
| Windows 10/11 with **Power BI Desktop** (current release, free) | From the Microsoft Store or microsoft.com/power-bi. **Update to the newest version first.** The model needs June 2026 or later (DAX user-defined functions, compatibility level 1702), and the report pages are saved in a format newer than the one Microsoft published in September 2026, so an older build may refuse to open them. |
| About 50 MB of free disk space | The project itself is small; Desktop adds a local data cache after the first refresh. |
| No Power BI account or licence | Everything runs locally. Signing in to Desktop is optional (see *Sharing safely* below). |

All company data in the project is **fictitious** (Microsoft's AdventureWorksDW sample plus seeded synthetic budgets); [06-ai-safe-workflow.md](06-ai-safe-workflow.md) shows how to verify that.

Python is **not** needed to use the report. It is only needed to regenerate the model or the data (see the end of this guide).

## 1. Download the ZIP

1. Open the repository on GitHub with the branch selector on **`main`** (the default; it always holds the latest checked version).
2. Click **Code → Download ZIP**.

Direct link: `https://github.com/avixd/cfo-performance-pack/archive/refs/heads/main.zip`

## 2. Unblock and extract to a short local path

1. Right-click the ZIP → **Properties** → tick **Unblock** (if shown) → OK. Files extracted from a blocked ZIP keep the "downloaded from the internet" mark, which can trigger security warnings in Desktop.
2. Extract to a **short folder on a local drive**, for example `C:\PBI\`. Avoid `Downloads` and avoid OneDrive or other synced folders:
   - **Path length:** the deepest file in the project is 106 characters long and the ZIP adds its own top folder (`cfo-performance-pack-main`). Windows' default extract path (`C:\Users\<you>\Downloads\<zip name>\<zip name>\…`) gets close to the 260-character Windows limit, and Desktop fails with "path too long" or missing-file errors when it is crossed.
   - **Sync clients** (OneDrive, Dropbox) can lock files while Desktop writes them.
3. Optional: rename the extracted folder to something short, e.g. `C:\PBI\cfo-pack\`.

You should now have:

```
C:\PBI\cfo-pack\
  CFO-Performance-Pack.pbip          <- open this
  CFO-Performance-Pack.SemanticModel\
  CFO-Performance-Pack.Report\
  data\                              <- the CSV source files
  docs\  scripts\  tests\  README.md  LICENSE
```

## 3. Open the report

1. Double-click **`CFO-Performance-Pack.pbip`** (or File → Open in Desktop and pick it). Always open the `.pbip` file, never a file inside the two sub-folders.
2. If Desktop says it cannot open the project: **File → Options and settings → Options → Preview features**, tick **Power BI Project (.pbip) save option** and **Store reports using enhanced metadata format (PBIR)**, restart Desktop and open it again. (In recent releases both are on by default.)
3. The first open may show empty visuals and a banner saying some tables have incomplete or no data. That is expected until the first refresh.

## 4. First refresh

1. Click **Home → Refresh**.
2. Desktop asks how to connect to `https://raw.githubusercontent.com/`. Choose **Anonymous** and click **Connect**. If it asks about privacy levels, choose **Public** for that address. Nothing is signed in: the files are public.
3. The first refresh takes a minute or two and needs an internet connection.

The model does not read the `data` folder of your extracted copy. It reads the same files from the public repository, chosen by two parameters (**Transform data → Edit parameters**): **SourceRepo** (`avixd/cfo-performance-pack`) and **SourceRef** (`main`). The local `data` folder is there for the Python scripts and for checking the numbers yourself. This single web source is also why the published model refreshes in the Power BI service without a gateway.

## 5. Explore

| Page | What to try |
|---|---|
| 1 Overview to 9 Notes | Use the left-hand slicers: Fiscal year, Month, Period (YTD/QTD/MTD), Currency (CAD/USD), Region, Entity. Titles, headlines and KPI cards rewrite themselves. |
| KPI cards | Each card shows the value, the comparison (vs budget or prior year, green = favourable). Text with arrows only: no sparklines or bars. |
| Sun / moon toggle (top right) | Switches the whole report between light and dark themes. |
| Charts and tables | Click a bar, entity or month to cross-filter the rest of the page; click again to clear. |
| 6 Cash Flow | The check row at the bottom of the statement must show 0 (green): the statement ties to the balance sheet for any month, currency, region or entity from FY2026 on (FY2025 is blank: the ledger has no earlier balance). |
| Drill through | Right-click a line on the P&L or Balance Sheet, or an entity in a table: **Drill through → D1 · Ledger detail** lists the ledger rows behind the number with their source file. **Back** returns. |
| H1 to H3 | Revenue flow (Sankey), income statement explorer and rolling forecast (with the forecast-method backtest). They are hidden from the left-hand navigation; open them from the page tabs at the bottom of Desktop. |
| Row-level security | **Modeling → View as →** `Europe`, `North America` or `Pacific` to see the report as a regional user would. `Group` sees everything. The dynamic role `Regional access` reads the `User Access` table (fictitious example.com users); test it after publishing, in the Power BI service: **My workspace → the semantic model's menu → Security → the role's menu → Test as role**. An account that is not in the table sees no figures and reads "No data". Desktop cannot impersonate a local Windows sign-in. |

### Live demo: close the next month

The pack is "closed" at October 2026. The model reads from GitHub, so the demo needs your own fork: move `data/inbox/GL_Actual_2026-11.csv` into `data/actuals/`, change its path on the matching line of `data/MANIFEST.sha256` (the hash does not change), push, set **SourceRepo** to your fork and click Refresh. The as-of month, titles, YTD figures and outlook all move to November with no model change. Move it back to return to October.

## Sharing safely

When you save, Desktop creates a `.pbi` folder with local settings and a data cache. The model holds no local path, user name or credential: the data source is a public web address and the Anonymous choice is stored by Desktop on your PC, not in the project files. Before you share or publish your copy:

- Do not share the `.pbi` folders (`localSettings.json`, `cache.abf`); the repo's `.gitignore` already excludes them.
- The greeting at the top of each page ("Hello, …") shows the name of whoever opens the report: the Power BI sign-in name, or **the Windows user name when signed out**, so signing out does not hide it. Before sharing a screenshot or PDF, crop the greeting out, or temporarily set the `Greeting` measure to `"Hello"` for the export and undo the change (Ctrl+Z) before you save.
- To show or share figures from a different (real) source, turn on privacy mode first: **Edit parameters → MaskData = true** and a private **MaskScale**, then Refresh. Names become pseudonyms, amounts are scaled and every page footer says so. See [06-ai-safe-workflow.md](06-ai-safe-workflow.md).
- If you use Git, run `bash scripts/privacy_check.sh` before committing; it blocks real Windows user paths, OneDrive folder paths, tenant domains and e-mail addresses.

## Troubleshooting

| Symptom | Fix |
|---|---|
| "The path is too long" or files reported missing | Extract to a shorter path (step 2). |
| Refresh asks for credentials again, or says access to the resource is forbidden | **File → Options and settings → Data source settings**, select `https://raw.githubusercontent.com/`, **Edit permissions** → Credentials: **Anonymous**, Privacy level: **Public**. |
| Refresh error "could not resolve host" or a time-out | Check the internet connection; the model reads its files from GitHub. |
| Refresh error "There weren't enough elements in the enumeration" or a 404 | **SourceRepo** or **SourceRef** points at a repo or branch without that file; set them back to `avixd/cfo-performance-pack` and `main`. |
| Visuals show "Couldn't load the data" after opening | Run Home → Refresh. |
| Revenue cards show "--" after Refresh now on the yellow banner | Use **Home → Refresh** (the ribbon button). In a clean-room test on 16 Dec 2026 the banner refresh loaded the CSVs but left the calculated tables empty; the ribbon refresh rebuilt them. |
| A yellow bar "This project's files were changed externally" | Shown when the files change while Desktop is open (e.g. after regenerating with Python). Click **Apply external changes**. |
| Desktop warns about content from the internet | Close Desktop, unblock the ZIP (step 2) and extract again. |
| Cards or slicers look unformatted | Update Power BI Desktop to the current release. |

## Optional: regenerate from Python

Only needed if you want to change report pages or the data. Requires Python 3.10+ (standard library only; the optional `scripts/eda.py` also needs `pandas`, `numpy`, `scipy` and `matplotlib`). On Windows, use `py` instead of `python`.

```bash
python scripts/build_report.py .          # rewrite the PBIR report pages (reads the model from the TMDL)
python scripts/document_model.py          # rewrite docs/01-semantic-model.md
python tests/test_model.py                # model and report consistency checks
```

Change the model in Power BI Desktop or in the `.tmdl` files (they are the source of truth). Change report pages in `scripts/build_report.py`, not in the generated PBIR files: the next build overwrites them.

Then click **Apply external changes** in Desktop. `scripts/build_data.py` rebuilds the `data` folder from the public AdventureWorksDW CSVs (see the README).
