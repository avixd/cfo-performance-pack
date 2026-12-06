# Best Practice Analyzer rules

`BPARules.json` is Microsoft's standard rule set, copied unchanged from
[microsoft/Analysis-Services](https://github.com/microsoft/Analysis-Services/blob/d3ccb5032c9029b097276b88412f7b61df6e73b8/BestPracticeRules/BPARules.json)
at commit `d3ccb50` (MIT licence, Copyright (c) 2016 Microsoft). It is pinned so a rule change upstream can't break the build without a reviewed commit here.

CI (`.github/workflows/checks.yml`, job `best-practice-analyzer`) runs it with Tabular Editor 2 (free, MIT, version and SHA-256 pinned) against the TMDL in `CFO-Performance-Pack.SemanticModel/definition`. The run is offline: no workspace, no credentials. Error-level rules (severity 3) fail the build; warnings and information-level findings are shown as annotations.

Run it locally on Windows:

```
TabularEditor.exe "CFO-Performance-Pack.SemanticModel\definition" -A ".github\bpa\BPARules.json"
```
