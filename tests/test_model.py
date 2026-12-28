"""Static checks on the model (TMDL, the source of truth) and the generated report. Run: python tests/test_model.py
(CI runs it on every push).

No Power BI needed. What the engine must compute (balance sheet balances, bridges tie) is in tests/live_checks.dax,
which is run against the open model (DAX query view or any XMLA client) before a release.
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from tmdl_model import Model, relationship_columns  # noqa: E402

M = Model()

SM = os.path.join(ROOT, 'CFO-Performance-Pack.SemanticModel', 'definition')
RP = os.path.join(ROOT, 'CFO-Performance-Pack.Report', 'definition')
FAIL = []


def check(ok, msg):
    if not ok:
        FAIL.append(msg)


measures = M.measures
columns = set(M.columns)
tables = set(M.table)

# 0 the TMDL reads cleanly: every table file parsed, every relationship joins existing columns
check(len(M.tables) == len(glob.glob(os.path.join(SM, 'tables', '*.tmdl'))), 'a table file did not parse')
check(sum(len(t.measures) for t in M.tables) == len(measures), 'duplicate measure names')
for rel in M.relationships:
    ft, fc, tt, tc = relationship_columns(rel)
    check((ft, fc) in columns and (tt, tc) in columns, f"relationship {rel['name']}: unknown column")
    _a, _b = M.columns.get((ft, fc)), M.columns.get((tt, tc))
    if _a and _b and _a.data_type and _b.data_type:      # calculated columns infer their type; only declared types are compared
        check(_a.data_type == _b.data_type, f"relationship {rel['name']}: {ft}[{fc}] is {_a.data_type} but {tt}[{tc}] is {_b.data_type}")

# 1 every measure is documented
for n, m in measures.items():
    check(bool(m.desc), f'measure without description: {n}')
# 1b every visible column is documented (the Data Dictionary page shows these descriptions)
for (tn, cn), c in M.columns.items():
    check(c.hidden or M.table[tn].hidden or bool(c.desc), f"column without description: {tn}[{cn}]")

# 1c shared DAX functions: documented, used, every call names a function that exists, and the blocks they replaced stay out of the measures
#    (91 pasted money-text blocks, 110 pasted format strings and 101 pasted account filters until 23 Dec 2026)
FUNCS = M.functions
_calls = ' '.join(m.expr + ' ' + (m.fmt_expr or '') for m in measures.values())
for _n, _f in FUNCS.items():
    check(bool(_f.desc), f'function without description: {_n}')
    check(f'{_n} (' in _calls or any(f'{_n} (' in g.expr for g in FUNCS.values() if g is not _f), f'unused function: {_n}')
for _n in set(re.findall(r'\b((?:Fmt|Line|Fiscal|Forecast|Budget)\.\w+) \(', _calls)):
    check(_n in FUNCS, f'call to an unknown function: {_n}')
# a parameter named like a DAX keyword compiles nowhere but in this file: 'absolute' broke eight forecast measures on 23 Dec 2026
KEYWORDS = set('absolute relative asc desc at by column date default define evaluate false first highest in last lowest measure not order partition return start step table true var'.split())
for _n, _f in FUNCS.items():
    for _p in re.findall(r'(\w+)\s*:', _f.expr.split('=>')[0]):
        check(_p.lower() not in KEYWORDS, f'function {_n}: parameter name is a DAX keyword: {_p}')
for n, m in measures.items():
    _e = m.expr + ' ' + (m.fmt_expr or '')
    check('>= 1e6, FORMAT (' not in _e, f'measure {n}: inline money text; use Fmt.Money, Fmt.MoneySigned or Fmt.MoneyArrow')
    check('"$#,0,,.0\\M' not in _e, f'measure {n}: inline money format string; use Fmt.MoneyFormat')
    check("TREATAS ( CALCULATETABLE ( VALUES ( 'Report Line Map'[AccountKey] )" not in _e, f'measure {n}: inline account filter; use Line.Accounts')

# 2 DAX variable names must not be DAX function names or keywords (broke measures twice: use, start, cos, top)
RESERVED = {'use', 'start', 'end', 'cos', 'sin', 'top', 'value', 'values', 'filter', 'all', 'sum', 'min', 'max', 'count', 'rank', 'date', 'time',
            'year', 'month', 'day', 'hour', 'now', 'today', 'left', 'right', 'mid', 'len', 'find', 'search', 'format', 'abs', 'round', 'int', 'trunc',
            'and', 'or', 'not', 'if', 'switch', 'true', 'false', 'blank', 'return', 'var', 'in', 'asc', 'desc', 'pi', 'exp', 'ln', 'log', 'sqrt',
            'power', 'mod', 'sign', 'even', 'odd', 'rand', 'path', 'row', 'union', 'except', 'error', 'concatenate', 'contains', 'divide', 'average',
            'median', 'product', 'related', 'calculate', 'earlier', 'earliest', 'first', 'last', 'next', 'previous', 'offset', 'index', 'window',
            'measure', 'column', 'table', 'define', 'evaluate', 'order', 'by', 'currency', 'boolean', 'double', 'integer', 'string', 'datetime'}
for n, m in measures.items():
    for v in re.findall(r'\bVAR\s+([A-Za-z_]\w*)', m.expr):
        check(v.lower() not in RESERVED, f'measure {n}: reserved word used as VAR name: {v}')

# 3 measure references in DAX resolve ([Name] not preceded by a table name, not a VAR-table column like [@v])
for n, m in measures.items():
    code = re.sub(r'(//|--)[^\n]*', '', m.expr)            # comments may mention measures by pattern ([Col ...])
    code = re.sub(r'"(?:[^"]|"")*"', '""', code)               # and so may string literals (SVG, sentences)
    for ref in re.findall(r"(?<![\w'\]])\[([^\]@][^\]]*)\]", code):
        ok = ref in measures or any(c == ref for _, c in columns) or ref in ('Value', 'Value1', 'Value2')
        check(ok, f'measure {n}: unknown reference [{ref}]')

# 3b the hand-run DAX test files only use measures that exist
for _f in glob.glob(os.path.join(ROOT, 'tests', '*.dax')):
    _code = re.sub(r'"(?:[^"]|"")*"', '""', re.sub(r'(//|--)[^\n]*', '', open(_f, encoding='utf-8').read()))
    for ref in set(re.findall(r"(?<![\w'\]])\[([^\]@][^\]]*)\]", _code)):
        check(ref in measures or any(c == ref for _, c in columns) or ref in ('Value', 'Value1', 'Value2', 'State'), f'{os.path.basename(_f)}: unknown reference [{ref}]')

# 4 every field used by a visual exists in the model
for vf in glob.glob(os.path.join(RP, 'pages', '*', 'visuals', '*', 'visual.json')):
    txt = open(vf, encoding='utf-8').read()
    for ent, prop in re.findall(r'"Measure": \{"Expression": \{"SourceRef": \{"Entity": "([^"]+)"\}\}, "Property": "([^"]+)"\}', txt):
        check(prop in measures, f'{os.path.relpath(vf, ROOT)}: unknown measure {prop}')
    for ent, prop in re.findall(r'"Column": \{"Expression": \{"SourceRef": \{"Entity": "([^"]+)"\}\}, "Property": "([^"]+)"\}', txt):
        check(ent in tables and ((ent, prop) in columns or ent in ('Data Dictionary',)), f'{os.path.relpath(vf, ROOT)}: unknown column {ent}[{prop}]')

# 5 TMDL: a dynamic format string comes after the plain properties and never together with a fixed one
tm = open(os.path.join(SM, 'tables', '_Measures.tmdl'), encoding='utf-8').read()
for block in re.split(r'\n\tmeasure ', tm)[1:]:
    name = block.split(' =', 1)[0]
    if 'formatStringDefinition' in block:
        check('formatString:' not in block, f'TMDL {name}: both formatString and formatStringDefinition')
        check(block.index('formatStringDefinition') > block.index('lineageTag'), f'TMDL {name}: formatStringDefinition before plain properties')

# 6 narrative rows unique; every role filter names a real table
keys = re.findall(r'\{"([^"]+)", (\d+), "', M.table['Story'].source)
check(len(keys) > 0 and len(keys) == len(set(keys)), 'Story rows missing or duplicate (Page, Sort)')
for rf in glob.glob(os.path.join(SM, 'roles', '*.tmdl')):
    for tn in re.findall(r"tablePermission ('(?:[^']|'')+'|\S+)", open(rf, encoding='utf-8').read()):
        check(tn.strip("'") in tables, f'{os.path.basename(rf)}: unknown table {tn}')

# 7 the report and the model reference are in sync with their sources (report: scripts/build_report.py; reference: the TMDL)
if '--no-build' not in sys.argv:
    subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'build_report.py'), ROOT], check=True, capture_output=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'document_model.py')], check=True, capture_output=True)
    diff = subprocess.run(['git', 'status', '--porcelain', '--', 'CFO-Performance-Pack.Report', 'docs/01-semantic-model.md'],
                          cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check(not diff, 'generated files differ; run scripts/build_report.py and scripts/document_model.py and commit:\n' + diff[:800])

# 8 privacy mode: parameters exist and every masked query reads them
EXPR = open(os.path.join(SM, 'expressions.tmdl'), encoding='utf-8').read()
check('expression SourceRepo = "avixd/cfo-performance-pack"' in EXPR and 'expression SourceRef = "main"' in EXPR,
      'SourceRepo / SourceRef must point at the public repo and main (a fork or private path would be published)')
# One cloud source, refreshable in the Service with no gateway: no local-file connector anywhere, and every Web.Contents call uses the
# static base URL with RelativePath (a URL built as one string is a dynamic source the Service cannot refresh).
_all_m = EXPR + ''.join(open(os.path.join(SM, 'tables', f), encoding='utf-8').read() for f in os.listdir(os.path.join(SM, 'tables')))
for _bad in ('Folder.Files', 'File.Contents', 'Folder.Contents', 'DataRoot'):
    check(_bad not in _all_m, f'{_bad} found in the model: local sources need a gateway in the Power BI Service')
for _call in re.findall(r'Web\.Contents\(([^,\n]*),', _all_m):
    check(_call.strip() == 'Base', f'Web.Contents({_call.strip()}, ...): use the static Base URL and RelativePath')
check('Base = "https://raw.githubusercontent.com",' in EXPR, 'fnSourceFiles base URL changed')
# fnSourceFiles lists the manifest plus the non-generated files; together they must be exactly the files in data/
_extra = set(re.findall(r'Paths = Generated & \{([^}]*)\}', EXPR)[0].replace('"', '').replace(' ', '').split(','))
_manifest = {l.split()[1] for l in open(os.path.join(ROOT, 'data', 'MANIFEST.sha256'), encoding='utf-8') if l.strip() and not l.startswith('#')}
_files = {os.path.relpath(os.path.join(d, f), os.path.join(ROOT, 'data')).replace(os.sep, '/') for d, _, fs in os.walk(os.path.join(ROOT, 'data')) for f in fs} - {'MANIFEST.sha256'}
check(_manifest | _extra == _files, f'data/ and the model file list differ: missing {sorted(_files - _manifest - _extra)}, extra {sorted((_manifest | _extra) - _files)}')
_vd = open(os.path.join(ROOT, 'scripts', 'verify_data.py'), encoding='utf-8').read()
check(_extra == set(re.findall(r"NOT_GENERATED = \{([^}]*)\}", _vd)[0].replace("'", '').replace(' ', '').split(',')), 'fnSourceFiles extra files differ from verify_data.NOT_GENERATED')
check('expression MaskData = false' in EXPR and 'expression MaskScale = 1' in EXPR, 'privacy parameters missing or not defaulted off')
for _tn in ('Entity', 'Department', 'GL', 'Privacy Mode'):
    check('MaskData' in open(os.path.join(SM, 'tables', f'{_tn}.tmdl'), encoding='utf-8').read(), f'{_tn} query ignores MaskData')

# 9 data is the seeded fictitious build (hash manifest) and the anonymiser keeps keys/ratios and leaks no names
import tempfile
r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'verify_data.py')], capture_output=True, text=True)
check(r.returncode == 0, 'data/ does not match data/MANIFEST.sha256:\n' + r.stdout[-600:])
with tempfile.TemporaryDirectory() as _tmp:
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'anonymise_data.py'), os.path.join(ROOT, 'data'),
                        os.path.join(_tmp, 'masked'), '--seed', '1'], capture_output=True, text=True)
    check(r.returncode == 0, 'anonymiser validation failed:\n' + r.stdout[-600:])

# 10 no unused measures: every measure is shown by a visual or used by another measure (keeps generated families lean)
import glob as _glob
_vis = ''.join(open(f, encoding='utf-8').read() for f in _glob.glob(os.path.join(ROOT, 'CFO-Performance-Pack.Report', 'definition', '**', '*.json'), recursive=True))
_all = '\n'.join(m.expr for m in measures.values())
_unused = [n for n in measures if f'"Property": "{n}"' not in _vis and f'[{n}]' not in _all]
check(not _unused, f'{len(_unused)} unused measures (delete them from _Measures.tmdl): {_unused[:12]}')

# 12 Best Practice Analyzer exemptions are documented, and the house number formats replace the two format rules exempted
HOUSE_FORMATS = {'#,0', '#,0.0', '#,0;(#,0);-', '#,0;(#,0);0', '#,0,;(#,0,);-', '$#,0;($#,0);$0', '0.0%;-0.0%;-', '+0.0%;-0.0%;-',
                 '0.00\\x', '0.0000', 'mmm yyyy'}   # percentages: one decimal, the policy on the Notes page
for n, m in measures.items():
    if not m.hidden and not M.table[m.table].hidden and m.fmt:
        check(m.fmt in HOUSE_FORMATS, f'measure {n}: format {m.fmt!r} is not a house format (tests/test_model.py HOUSE_FORMATS)')
_bpa_doc = open(os.path.join(ROOT, '.github', 'bpa', 'README.md'), encoding='utf-8').read()
for _f in glob.glob(os.path.join(SM, '**', '*.tmdl'), recursive=True):
    for _rules in re.findall(r'annotation BestPracticeAnalyzer_IgnoreRules = (\{.*\})', open(_f, encoding='utf-8').read()):
        for _rid in json.loads(_rules)['RuleIDs']:
            check(f'`{_rid}`' in _bpa_doc, f'{os.path.basename(_f)}: analyzer rule {_rid} is ignored but not documented in .github/bpa/README.md')

# 13 Power Query: every step except the last ends with a comma (a missing one only fails when Desktop loads the model)
for _f in glob.glob(os.path.join(SM, '**', '*.tmdl'), recursive=True):
    for _blk in re.findall(r'\n\t+let\n(.*?)\n\t+in\n', open(_f, encoding='utf-8').read(), re.S):
        _lines = [l for l in _blk.split('\n') if l.strip() and not l.strip().startswith('//')]
        for _a, _b in zip(_lines, _lines[1:]):
            if re.match(r'\t+    [A-Za-z#]\w* = ', _b) and not _a.rstrip().endswith(','):
                check(False, f'{os.path.basename(_f)}: Power Query step before "{_b.strip()[:40]}" has no trailing comma')

# 14 counts quoted in the docs match the model (they drifted twice: 493, then 532)
for _doc in ['README.md', 'scripts/build_video.py', 'docs/video/cfo-performance-pack-walkthrough.srt'] + sorted(os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, 'docs', '*.md'))):
    _t = open(os.path.join(ROOT, _doc), encoding='utf-8').read()
    for _n in re.findall(r'(\d[\d,]*)\s+(?:DAX\s+)?measures(?! at the time)', _t):   # historical counts say 'at the time'; '532 DAX measures' slipped through until 16 Dec 2026
        check(int(_n.replace(',', '')) == len(measures), f'{_doc}: says {_n} measures, the model has {len(measures)}')
    for _n in re.findall(r"\('(\d+)', 'DAX measures", _t):        # the video's 'Built as code' card
        check(int(_n) == len(measures), f'{_doc}: card says {_n} measures, the model has {len(measures)}')
    for _n in re.findall(r'(\d+) tables', _t):
        check(int(_n) == len(M.tables), f'{_doc}: says {_n} tables, the model has {len(M.tables)}')

# 15 every model name quoted in the requirements traceability doc exists (measures, Table[Column], tables, roles, parameters)
_roles = {os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(SM, 'roles', '*.tmdl'))}
for _name in re.findall(r'`([^`]+)`', open(os.path.join(ROOT, 'docs', '10-requirements-traceability.md'), encoding='utf-8').read()):
    if re.search(r'[/\\]|\.(py|dax|md|json|sha256)$', _name):
        continue                                                  # a file path, not a model object
    _m = re.fullmatch(r"'?([^'\[]+)'?\[([^\]]+)\]", _name)
    _ok = ((_m.group(1), _m.group(2)) in columns) if _m else (_name in measures or _name in tables or _name in _roles or _name in ('MaskData', 'MaskScale'))
    check(_ok, f'docs/10-requirements-traceability.md: `{_name}` is not in the model')

# 16 a condition kept in a variable must not be tested with ISBLANK: IF ( cond, a >= b ) returns FALSE, not BLANK, when cond is
#    false, so 'no prior year' coloured red instead of grey in 18 measures (fixed 15 Dec 2026)
for n, m in measures.items():
    check(not (re.search(r'VAR (\w+) = IF \(', m.expr) and re.search(r'IF \( ISBLANK \( (\w+) \)', m.expr)
               and set(re.findall(r'VAR (\w+) = IF \(', m.expr)) & set(re.findall(r'IF \( ISBLANK \( (\w+) \)', m.expr))),
          f'measure {n}: tests a VAR that holds IF ( cond, boolean ) with ISBLANK; keep the condition in its own VAR')

# 16b bracket balance (the static tests do not parse DAX; a missing quote or parenthesis only showed up in Desktop on 16 Dec 2026):
#     outside strings and comments, ( ) and [ ] must balance and never close before they open
def _balance(expr):
    code = re.sub(r'"(?:[^"]|"")*"', '""', expr)          # DAX strings, with "" as an escaped quote
    code = re.sub(r'(//|--)[^\n]*', '', code)
    code = re.sub(r"'(?:[^']|'')*'", "''", code)            # quoted table names
    depth = {'(': 0, '[': 0}
    for ch in code:
        if ch in '([':
            depth[ch] += 1
        elif ch == ')':
            depth['('] -= 1
        elif ch == ']':
            depth['['] -= 1
        if min(depth.values()) < 0:
            return False
    return depth == {'(': 0, '[': 0}

for n, m in measures.items():
    check(_balance(m.expr), f'measure {n}: unbalanced parentheses, brackets or quotes')
for n, f in FUNCS.items():
    check(_balance(f.expr.replace('=>', '')), f'function {n}: unbalanced parentheses, brackets or quotes')

# 16c budget credibility is decided by facts known when the budget was set: no measure may judge a budget by the actuals measured
#     against it (until 23 Dec 2026 the rule was "actual within 2x budget", and it changed with the month selected)
for n, m in measures.items():
    check(not re.search(r'DIVIDE \( \[Revenue\], \[Revenue Budget\] \) (<=|>) 2', m.expr), f'measure {n}: budget credibility must use [Budget Is Credible]')

def _top_level_comparison(expr):
    # True when the expression is a comparison outside any parentheses or strings: a >= b, ABS ( x ) < 0.5
    depth, i, q = 0, 0, False
    while i < len(expr):
        c = expr[i]
        if c == '"':
            q = not q
        elif not q:
            if c in '([{':
                depth += 1
            elif c in ')]}':
                depth -= 1
            elif depth == 0 and c in '<>=':
                return True
        i += 1
    return False


# 16b the same bug in its plain form: VAR g = a >= b is TRUE or FALSE, never BLANK, so IF ( ISBLANK ( g ), muted, ...) never mutes
#    (4 measures: DSO Target Color and the three DQ check colours, found by the independent review on 16 Dec 2026)
for n, m in measures.items():
    code = re.sub(r'(//|--)[^\n]*', '', m.expr)
    tested = set(re.findall(r'ISBLANK \( (\w+) \)', code))
    for v, e in re.findall(r'VAR (\w+) = (.*?)(?=\s+VAR\s|\s+RETURN\s)', code, flags=re.S):
        check(not (v in tested and _top_level_comparison(e)),
              f'measure {n}: VAR {v} holds a comparison (TRUE/FALSE, never BLANK) but is tested with ISBLANK; test the inputs instead')

# 10b "Reset all filters": on every page with a selector that always needs one choice, the button must run a data-only bookmark that
# returns each of the page's slicers except Light / Dark to its default (Power BI's own "Clear all slicers" skips those selectors).
# A slicer is covered when the bookmark holds it, or holds the one it is synced with (pages without own selectors share a bookmark).
_def = os.path.join(ROOT, 'CFO-Performance-Pack.Report', 'definition')
_json = lambda *q: json.load(open(os.path.join(_def, *q), encoding='utf-8'))
_slicers, _reset, _own = {}, {}, {}      # _own: a slicer's own visual filter (Region and Entity list only entities with postings)
for _p in _glob.glob(os.path.join(_def, 'pages', '*', 'page.json')):
    _pid = os.path.basename(os.path.dirname(_p))
    _vs = [json.load(open(_f, encoding='utf-8')) for _f in _glob.glob(os.path.join(os.path.dirname(_p), 'visuals', '*', 'visual.json'))]
    _slicers[_pid] = {v['name']: v['visual'] for v in _vs if v['visual']['visualType'] in ('slicer', 'listSlicer')}
    _own.update({v['name']: v['filterConfig']['filters'] for v in _vs if v['name'] in _slicers[_pid] and v.get('filterConfig', {}).get('filters')})
    _reset[_pid] = [v['visual']['visualContainerObjects']['visualLink'][0]['properties'] for v in _vs if 'Reset all filters' in json.dumps(v)]
_sync = {n: v.get('syncGroup', {}).get('groupName') for pg in _slicers.values() for n, v in pg.items()}
_default = {'YTD', 'CAD', 'Revenue', 'Thousand'}      # the only choices a reset may store: fixed lists, no month or entity
_text = lambda o: set(re.findall(r'"Value": "\'([^"]*)\'"', json.dumps(o)))
for _pid, _sl in _slicers.items():
    if not any('"strictSingleSelect": {"expr": {"Literal": {"Value": "true"' in json.dumps(v) for v in _sl.values()):
        continue
    check(len(_reset[_pid]) == 1 and 'bookmark' in _reset[_pid][0], f'page {_pid}: the reset button does not run a bookmark')
    _b = _json('bookmarks', _reset[_pid][0]['bookmark']['expr']['Literal']['Value'].strip("'") + '.bookmark.json')
    # The service writes bookmark format 2.3.0, which Microsoft has not published; Desktop checks each file against its format and may
    # refuse the whole project. 2.1.0 (March 2026) is older than any Desktop version that can open the model.
    check(_b['$schema'].endswith('/bookmark/2.1.0/schema.json') and 'preserveNewVisualVisibility' not in _b['options'], f'page {_pid}: bookmark format newer than 2.1.0')
    _targets = set(_b['options']['targetVisualNames'])
    _groups = {_sync.get(n) for n in _targets} - {None}
    check(all(n in _targets or _sync[n] in _groups for n in _sl), f'page {_pid}: the reset bookmark does not cover every slicer')
    check(all(_b['options'].get(o) for o in ('applyOnlyToTargetVisuals', 'suppressDisplay', 'suppressActiveSection')) and not _b['options'].get('suppressData'), f'page {_pid}: reset bookmark options')
    _held = {n: s['singleVisual'] for sec in _b['explorationState']['sections'].values() for n, s in sec['visualContainers'].items() if n in _targets}
    check(set(_held) == _targets, f'page {_pid}: the reset bookmark names slicers it holds no state for')
    # a data bookmark clears every visual filter it does not name, so the holding companies without data would appear in the lists
    _state = {n: s.get('filters', {}).get('byExpr', []) for sec in _b['explorationState']['sections'].values() for n, s in sec['visualContainers'].items()}
    for _n in _targets:
        check([(f['name'], f['expression'], f['filter']) for f in _state.get(_n, [])] == [(f['name'], f['field'], f['filter']) for f in _own.get(_n, [])], f'page {_pid}: a reset would clear the own filter of slicer {_n}')
    for _n, _v in _held.items():
        _forced = '"strictSingleSelect": {"expr": {"Literal": {"Value": "true"' in json.dumps(next(pg[_n] for pg in _slicers.values() if _n in pg))
        _kept = _text(_v['objects']['merge'].get('general', []))
        check(len(_kept) == (1 if _forced else 0) and _kept <= _default, f'page {_pid}: slicer {_n} is reset to {_kept or "nothing"}')
check(all('strictSingleSelect' not in json.dumps(v) or '"strictSingleSelect": {"expr": {"Literal": {"Value": "false"' in json.dumps(v)
          for pg in _slicers.values() for v in pg.values() if 'Actuals Until' in json.dumps(v)), 'Actuals until must not be forced: it would keep an old month')
check(all(not _text(v.get('objects', {}).get('general', [])) for pg in _slicers.values() for v in pg.values()), 'a slicer is saved with a chosen value')

# 11 accessibility: every visual except decorative shapes (empty text boxes) has alt text for screen readers
_noalt = []
for _f in _glob.glob(os.path.join(ROOT, 'CFO-Performance-Pack.Report', 'definition', 'pages', '*', 'visuals', '*', 'visual.json')):
    _v = json.load(open(_f, encoding='utf-8'))['visual']
    if _v['visualType'] != 'textbox' and not _v.get('visualContainerObjects', {}).get('general', [{}])[0].get('properties', {}).get('altText'):
        _noalt.append(f"{_v['visualType']} {_f.split(os.sep)[-2]}")
check(not _noalt, f'{len(_noalt)} visuals without alt text: {_noalt[:6]}')

# 11b accessibility: WCAG 2.x contrast (AA, 4.5:1 for normal-size text; the report's text is 7.5 to 12 pt) for every text
#     colour on every background it is drawn on, in both the light and the dark theme (theme measures 'Col <name>')
def _lum(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def _ratio(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)
_theme = {}
for _n in ('Page', 'Panel', 'Subtotal', 'Total', 'Accent Soft', 'Button', 'Text', 'Muted', 'Accent', 'Good', 'Bad', 'Warn', 'Title'):
    _m = re.search(r'IF \( \[Is Dark\], "(#[0-9A-Fa-f]{6})", "(#[0-9A-Fa-f]{6})" \)', measures['Col ' + _n].expr)
    check(_m, f'Col {_n}: expected IF ( [Is Dark], "#dark", "#light" )')
    if _m:
        _theme[_n] = {'dark': _m.group(1), 'light': _m.group(2)}
for _fg in ('Text', 'Muted', 'Accent', 'Good', 'Bad', 'Warn', 'Title'):
    for _bg in ('Page', 'Panel', 'Subtotal', 'Total', 'Accent Soft', 'Button'):
        for _mode in ('light', 'dark'):
            if _fg in _theme and _bg in _theme:
                _r = _ratio(_theme[_fg][_mode], _theme[_bg][_mode])
                check(_r >= 4.5, f'contrast {_mode}: Col {_fg} on Col {_bg} is {_r:.2f}:1, below WCAG AA 4.5:1')
_sb = RC_SIDEBAR = {}
_cfg = open(os.path.join(ROOT, 'scripts', 'report_config.py'), encoding='utf-8').read()
for _k in ('Sidebar', 'Sidebar Text', 'Sidebar Muted', 'Sidebar Active'):
    _sb[_k] = re.search(r"'" + _k + r"': '(#[0-9A-Fa-f]{6})'", _cfg).group(1)
for _fg, _bg in (('Sidebar Text', 'Sidebar'), ('Sidebar Muted', 'Sidebar'), ('Sidebar Text', 'Sidebar Active')):
    _r = _ratio(_sb[_fg], _sb[_bg])
    check(_r >= 4.5, f'contrast sidebar: {_fg} on {_bg} is {_r:.2f}:1, below WCAG AA 4.5:1')
_br = open(os.path.join(ROOT, 'scripts', 'build_report.py'), encoding='utf-8').read()
_hb, _hf = re.search(r"HEADER_BG, HEADER_FG = '(#[0-9A-Fa-f]{6})', '(#[0-9A-Fa-f]{6})'", _br).groups()
check(_ratio(_hf, _hb) >= 4.5, f'contrast: table header text on header fill is {_ratio(_hf, _hb):.2f}:1')

FAIL = [f for f in FAIL if f]
print(f'{len(measures)} measures, {len(M.tables)} tables checked')
if FAIL:
    print('FAILED (%d):' % len(FAIL)); print('\n'.join(' - ' + f for f in FAIL[:60])); sys.exit(1)
print('All checks passed.')
