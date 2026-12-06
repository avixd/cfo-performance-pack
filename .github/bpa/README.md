# Best Practice Analyzer rules

`BPARules.json` is Microsoft's standard rule set, copied unchanged from
[microsoft/Analysis-Services](https://github.com/microsoft/Analysis-Services/blob/d3ccb5032c9029b097276b88412f7b61df6e73b8/BestPracticeRules/BPARules.json)
at commit `d3ccb50` (MIT licence, Copyright (c) 2016 Microsoft). It is pinned so a rule change upstream can't break the build without a reviewed commit here.

CI (`.github/workflows/checks.yml`, job `best-practice-analyzer`) runs it with Tabular Editor 2 (free, MIT, version and SHA-256 pinned) against the TMDL in `CFO-Performance-Pack.SemanticModel/definition`. The run is offline: no workspace, no credentials. Error-level rules (severity 3) fail the build; any other finding is shown as an annotation. The model has none.

Run it locally on Windows:

```
TabularEditor.exe "CFO-Performance-Pack.SemanticModel\definition" -A ".github\bpa\BPARules.json"
```

## Exemptions

A rule is exempted only where applying it would break the report or contradict a documented design choice. Each exemption is a `BestPracticeAnalyzer_IgnoreRules` annotation in the TMDL (the standard Tabular Editor mechanism), and `tests/test_model.py` (check 12) fails if an exempted rule is missing from this table.

### Whole model (`model.tmdl`)

| Rule | Why it does not apply | What checks the same risk instead |
|---|---|---|
| `UNNECESSARY_MEASURES` | Flags hidden measures no other measure uses. The analyzer cannot see the report, so it flags the 300-odd text, colour and layout measures that visuals use. Deleting them breaks the report. | `tests/test_model.py` check 10: a measure must be used by a visual or another measure. |
| `INTEGER_FORMATTING` | Demands exactly `#,0` or `#,0.0` for every format without `$` or `%`, including dynamic formats (Thousand / Absolute toggle, K/M scaling), ratios (`0.00x`) and dates. | Check 12: every visible measure uses a house format (counts and days use `#,0`). |
| `PERCENTAGE_FORMATTING` | Demands exactly `#,0.0%;-#,0.0%;#,0.0%`. The house formats keep an explicit sign on variances (`+0.0%`) and a dash for zero, the usual finance convention. | Check 12, as above. |
| `ENSURE_TABLES_HAVE_RELATIONSHIPS` | Slicer, parameter and narrative tables are disconnected by design; report lines map to accounts with `TREATAS`, so the mapping stays data, not relationships. | Check 0: every relationship joins existing columns. |
| `REDUCE_USAGE_OF_CALCULATED_TABLES` | The calendar and the small constant tables are calculated on purpose: they have no source file, and defining the constant tables with `DATATABLE` is what fixed an earlier first-refresh cyclic-reference error. | |
| `MINIMIZE_POWER_QUERY_TRANSFORMATIONS` | The source is CSV files with no database to push work to; the remaining steps are the data-quality fixes the Data Quality page reports, and the consolidation eliminations. | Data Quality page; `data/MANIFEST.sha256`. |
| `REMOVE_ROLES_WITH_NO_MEMBERS` | Row-level security members are assigned in the Power BI service, never in the file (no user names in a public repo). | Check 6: every role filter names a real table. |
| `RELATIONSHIP_COLUMNS_SHOULD_BE_OF_INTEGER_DATA_TYPE` | GL joins the calendar on a month date. VertiPaq stores dates as integers, so an extra integer key would add a column for no gain. | |
| `REDUCE_USAGE_OF_CALCULATED_COLUMNS_THAT_USE_THE_RELATED_FUNCTION`, `REDUCE_NUMBER_OF_CALCULATED_COLUMNS` | Currency translation is stored once per GL row at refresh (about 51,000 rows), so reports never translate at query time, and the rates stay auditable in one table. | |

### Single objects

| Object | Rule | Why |
|---|---|---|
| `Story[Page]`, `Report Line[MatrixRow]`, `Entity[Has Postings]` | `UNNECESSARY_COLUMNS` | Used by report filters, which the analyzer cannot see. |
| `_Measures[Placeholder]` | `UNNECESSARY_COLUMNS` | A measure table needs one column. |
| `GL[CurrencyCode]` | `REMOVE_REDUNDANT_COLUMNS_IN_RELATED_TABLES` | Not redundant: elimination rows keep the seller's currency, unlike `Entity[CurrencyCode]` of the eliminations entity. |
| `DQ Injection Log[Month]` | `MONTH_(AS_A_STRING)_MUST_BE_SORTED` | Holds ISO months and ranges such as `2026-04+`, which sort correctly as text. |
| `Date[Month]` | `MONTHCOLUMN_FORMATSTRING` | Axes use the short `mmm yyyy` (Apr 2026) rather than the rule's `MMMM yyyy`. |
| `Entity[EntityKey]`, `Entity[ParentEntityKey]` | `ISAVAILABLEINMDX_FALSE_NONATTRIBUTE_COLUMNS` | `PATH()` builds the entity hierarchy (effective ownership, region, row-level security) and needs the attribute hierarchy of both columns; turning it off breaks those columns. Found in the Desktop regression test. |
