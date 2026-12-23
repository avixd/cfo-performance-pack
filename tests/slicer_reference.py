"""Independent check of the numbers behind every slicer.

Recomputes the headline measures straight from the CSV files in data/ with pandas (its own cleaning, currency translation
and fiscal-period logic; no DAX, no Power Query) for a matrix of slicer selections, and writes:
  tests/slicer_expected.json  expected values per scenario
  tests/slicer_checks.dax     one DAX query that asks the live model for the same scenarios, exactly as a report visual would
                              (SUMMARIZECOLUMNS with the slicer selections as filters)
Run:  python -I tests/slicer_reference.py    then run tests/slicer_checks.dax against the open model (DAX query view or MCP),
      save the result as tests/slicer_actual.json, and run  python -I tests/slicer_reference.py --compare tests/slicer_actual.json

Only the report-line definition (which accounts make up Net revenue, Gross profit, ...) is shared with the model, because it is
the accounting policy being tested, not the calculation.
"""
import json, os, sys
from decimal import Decimal, ROUND_HALF_EVEN
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from tmdl_model import Model, report_lines  # noqa: E402  (report-line -> account mapping, read from the TMDL)

COLS = ['Month', 'EntityKey', 'DepartmentKey', 'AccountKey', 'AmountLC']


def fy(d):
    return d.year + (1 if d.month >= 4 else 0)


# ---------------------------------------------------------------- load and clean (as the source-system rules say)
def load(folder, scenario):
    out = []
    for f in sorted(os.listdir(os.path.join(DATA, folder))):
        if not f.startswith('GL_') or not f.endswith('.csv'):
            continue
        t = pd.read_csv(os.path.join(DATA, folder, f), dtype=str, keep_default_na=False)
        t = t.reindex(columns=COLS + ['BudgetSource']).drop_duplicates()          # columns by name; drop re-exported rows
        t['DepartmentKey'] = t['DepartmentKey'].replace('', '0').fillna('0')       # blank department -> 0 Unassigned
        out.append(t)
    d = pd.concat(out, ignore_index=True)
    d['Scenario'] = scenario
    d['Month'] = pd.to_datetime(d['Month'])
    d['AmountLC'] = d['AmountLC'].astype(float)
    for k in ('EntityKey', 'DepartmentKey', 'AccountKey'):
        d[k] = d[k].astype(int)
    return d


gl = pd.concat([load('actuals', 'Actual'), load('budget', 'Budget')], ignore_index=True)
acct = pd.read_csv(os.path.join(DATA, 'reference', 'Account.csv'))
ent = pd.read_csv(os.path.join(DATA, 'reference', 'Entity.csv'))
dept = pd.read_csv(os.path.join(DATA, 'reference', 'Department.csv'))
SIGN = {'Revenue': 1, 'Expenditures': -1, 'Assets': 1, 'Liabilities': 1}
acct['Sign'] = acct['AccountType'].map(SIGN).fillna(0)
gl = gl.merge(acct[['AccountKey', 'Statement', 'Sign']], on='AccountKey', how='left')

# region = level-2 ancestor of the entity
parent = dict(zip(ent['EntityKey'], ent['ParentEntityKey']))
name = dict(zip(ent['EntityKey'], ent['EntityName']))
def region(k):
    chain = [k]
    while pd.notna(parent.get(chain[-1])):
        chain.append(int(parent[chain[-1]]))
    lvl2 = chain[-2] if len(chain) >= 2 else chain[-1]
    return {'North America Operations': 'North America', 'European Operations': 'Europe', 'Pacific Operations': 'Pacific'}.get(name[lvl2], name[lvl2])
ent['Region'] = ent['EntityKey'].map(region)
gl = gl.merge(ent[['EntityKey', 'EntityName', 'CurrencyCode', 'Region']], on='EntityKey', how='left')
gl = gl.merge(dept[['DepartmentKey', 'DepartmentName']], on='DepartmentKey', how='left')

# consolidation: intercompany eliminations held by a "Group Eliminations" entity, in the seller's currency
# (sales: intercompany sales and cost of sales both reduced; balances: receivable and payable removed, mismatch to suspense 1999)
ic = gl[gl['AccountKey'].isin([52, 15, 34])]
def _mirror(rows, acct, sign):
    r = rows.copy()
    r['Seller'] = r['EntityKey']                      # the entity that booked the sale
    r['AccountKey'], r['AmountLC'] = acct, r['AmountLC'] * sign
    return r
elims = pd.concat([_mirror(ic[ic.AccountKey == 52], 52, -1), _mirror(ic[ic.AccountKey == 52], 56, -1),
                   _mirror(ic[ic.AccountKey == 15], 15, -1), _mirror(ic[ic.AccountKey == 15], 1999, -1),
                   _mirror(ic[ic.AccountKey == 34], 34, -1), _mirror(ic[ic.AccountKey == 34], 1999, 1)], ignore_index=True)
elims = elims.drop(columns=['Statement', 'Sign']).merge(
    pd.concat([acct[['AccountKey', 'Statement', 'Sign']], pd.DataFrame([{'AccountKey': 1999, 'Statement': 'Balance Sheet', 'Sign': 1}])]), on='AccountKey')
elims['EntityKey'], elims['EntityName'], elims['Region'] = 99, 'Group Eliminations', 'Eliminations'
gl = pd.concat([gl, elims], ignore_index=True)

# ---------------------------------------------------------------- currency (Bank of Canada, CAD per unit)
fx = pd.read_csv(os.path.join(DATA, 'fx', 'FX_Rates.csv'), parse_dates=['Month'])
obs = fx.dropna(subset=['AvgRate'])
fx['EndRate'] = fx['EndRate'].fillna(fx['AvgRate'])
months = pd.date_range(obs['Month'].min(), pd.Timestamp(fy(obs['Month'].max()), 3, 1), freq='MS')
def round4(x):
    # Round as a decimal, not as a float: 1.34875 is stored as 1.3487499... and float rounding would give 1.3487, not 1.3488.
    return float(Decimal(repr(x)).quantize(Decimal('0.0001'), ROUND_HALF_EVEN))


rates = {}
for c, g in fx.groupby('CurrencyCode'):
    g = g.set_index('Month').reindex(months).ffill()              # months after the last published rate carry it forward
    fyavg = obs[obs['CurrencyCode'] == c].assign(F=lambda t: t['Month'].map(fy)).groupby('F')['AvgRate'].mean()
    bud = pd.Series([fyavg.get(fy(m) - 1) for m in months], index=months).ffill().fillna(g['AvgRate'])
    # The model stores rates as fixed decimal (4 places), so the budget rate (an average) is rounded the same way.
    rates[c] = pd.DataFrame({'Avg': g['AvgRate'], 'End': g['EndRate'], 'Budget': bud.map(round4)})
def rate(c, m, kind):
    return rates[c].at[m, kind]
gl['RateType'] = ['End' if s == 'Balance Sheet' else ('Budget' if sc == 'Budget' else 'Avg') for s, sc in zip(gl['Statement'], gl['Scenario'])]
# Translated amounts are fixed decimal in the model too: each row is stored to 4 decimal places.
gl['CAD'] = [round(a * rate(c, m, k) * s, 4) for a, c, m, k, s in zip(gl['AmountLC'], gl['CurrencyCode'], gl['Month'], gl['RateType'], gl['Sign'])]
gl['USD'] = [round(v / rate('USD', m, k), 4) for v, m, k in zip(gl['CAD'], gl['Month'], gl['RateType'])]

AS_OF = gl.loc[gl['Scenario'] == 'Actual', 'Month'].max()
LINE_ACCTS = {k: set(a) for k, _, _, a in report_lines(Model())}   # includes suspense 1999 under intercompany payables
MONTH_ABBR = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


# ---------------------------------------------------------------- slicer semantics
def selected_month(s):
    """Reporting month: the latest closed month the date slicers allow; the close month if they allow none."""
    cal = pd.date_range(pd.Timestamp(fy(gl['Month'].min()) - 1, 4, 1), pd.Timestamp(fy(gl['Month'].max()), 3, 1), freq='MS')
    if s.get('fy'):
        cal = [m for m in cal if f'FY{fy(m)}' in s['fy']]
    if s.get('month'):
        cal = [m for m in cal if MONTH_ABBR[m.month - 1] in s['month']]
    closed = [m for m in cal if m <= AS_OF]          # a month after the close means its latest closed occurrence
    return max(closed) if closed else AS_OF


def window(m, view):
    if view == 'MTD':
        return m, m
    if view == 'QTD':
        return pd.Timestamp(m.year, (m.month - 1) // 3 * 3 + 1, 1), m
    return pd.Timestamp(fy(m) - 1, 4, 1), m


def value(s, line, scenario, view=None, shift=0, fullyear=False):
    m = selected_month(s)
    if shift:
        m = m - pd.DateOffset(months=12)
    a, b = window(m, view or s.get('view', 'YTD'))
    if fullyear:
        a, b = pd.Timestamp(fy(m) - 1, 4, 1), pd.Timestamp(fy(m), 3, 1)
    d = gl[(gl['Scenario'] == scenario) & (gl['Month'] >= a) & (gl['Month'] <= b) & gl['AccountKey'].isin(LINE_ACCTS[line])]
    for col, key in (('Region', 'region'), ('EntityName', 'entity'), ('DepartmentName', 'dept')):
        if s.get(key):
            d = d[d[col].isin(s[key])]
    return float(d[s.get('ccy', 'CAD')].sum())


def closing(s, line):
    m = selected_month(s)
    d = gl[(gl['Scenario'] == 'Actual') & (gl['Month'] == m) & gl['AccountKey'].isin(LINE_ACCTS[line])]
    for col, key in (('Region', 'region'), ('EntityName', 'entity')):
        if s.get(key):
            d = d[d[col].isin(s[key])]
    return float(d[s.get('ccy', 'CAD')].sum())


def in_view(s, d):
    for col, key in (('Region', 'region'), ('EntityName', 'entity')):
        if s.get(key):
            d = d[d[col].isin(s[key])]
    return d


def judged(s):
    """The figures the pack judges performance on, and the funding answer (added 23 Dec 2026: the headline variance had no
    independent check, which is how a misallocation of eliminations went unnoticed)."""
    m, ccy = selected_month(s), s.get('ccy', 'CAD')
    a, b = window(m, s.get('view', 'YTD'))
    start = gl['Month'].min()
    p = in_view(s, gl[(gl['Month'] >= a) & (gl['Month'] <= b)])
    first = gl[(gl['Scenario'] == 'Actual') & (gl['EntityKey'] != 99)].groupby('EntityKey')['Month'].min().map(fy)
    rev = p[p['AccountKey'].isin(LINE_ACCTS[3])]
    has_budget = set(rev[(rev['Scenario'] == 'Budget') & (rev['EntityKey'] != 99)]['EntityKey'])
    good = {e for e in has_budget if first[e] <= fy(start) or first[e] < fy(m) - 1}
    core = {e for e, r in zip(ent['EntityKey'], ent['Region']) if r == 'North America'} & set(p['EntityKey'])

    def net_var(line, entities):      # variance of these entities, less the eliminations of their own intercompany sales
        d = p[p['AccountKey'].isin(LINE_ACCTS[line])]
        d = d[d['EntityKey'].isin(entities) | ((d['EntityKey'] == 99) & d['Seller'].isin(entities))]
        return float(d.loc[d['Scenario'] == 'Actual', ccy].sum() - d.loc[d['Scenario'] == 'Budget', ccy].sum())
    out = {'Revenue Var Credible': net_var(3, good) if good else None,
           'EBITDA Var Core': net_var(13, core) if core else None}
    ye = pd.Timestamp(fy(m) - 1, 3, 1)
    if ye < start:                    # no balance for the previous March: movements cannot be derived
        return {**out, 'Cash from Operations': None, 'Equity Roll-forward Gap': None}
    act = in_view(s, gl[gl['Scenario'] == 'Actual'])

    def change(*lines):
        d = act[act['AccountKey'].isin(set().union(*(LINE_ACCTS[k] for k in lines)))]
        return float(d.loc[d['Month'] == m, ccy].sum() - d.loc[d['Month'] == ye, ccy].sum())
    ytd = act[(act['Month'] > ye) & (act['Month'] <= m)]
    ni = float(ytd.loc[ytd['AccountKey'].isin(LINE_ACCTS[20]), ccy].sum())
    da = -float(ytd.loc[ytd['AccountKey'].isin(LINE_ACCTS[14]), ccy].sum())
    out['Cash from Operations'] = ni + da - change(102, 103, 104) + change(109, 110, 112, 115)
    out['Equity Roll-forward Gap'] = change(117, 118) - ni
    return out


def expected(s):
    out = {'Revenue': value(s, 3, 'Actual'), 'Revenue Budget': value(s, 3, 'Budget'), 'Revenue PY': value(s, 3, 'Actual', shift=1),
           'Gross Profit': value(s, 5, 'Actual'), 'Operating Expenses': value(s, 12, 'Actual'), 'EBITDA': value(s, 13, 'Actual'),
           'Net Income': value(s, 20, 'Actual'), 'Revenue Budget FY': value(s, 3, 'Budget', fullyear=True)}
    m = selected_month(s)
    out['Revenue Outlook FY'] = value(s, 3, 'Actual', view='YTD') + float(gl[(gl['Scenario'] == 'Budget') & gl['AccountKey'].isin(LINE_ACCTS[3])
        & (gl['Month'] > m) & (gl['Month'] <= pd.Timestamp(fy(m), 3, 1))
        & (gl['Region'].isin(s['region']) if s.get('region') else True) & (gl['EntityName'].isin(s['entity']) if s.get('entity') else True)
        & (gl['DepartmentName'].isin(s['dept']) if s.get('dept') else True)][s.get('ccy', 'CAD')].sum())
    if not s.get('dept'):
        out['Cash'] = closing(s, 101)
        out.update(judged(s))
    out['Selected Month'] = m.strftime('%Y-%m')
    return out


# ---------------------------------------------------------------- scenarios: every slicer, alone and combined
SCENARIOS = [
    ('default (no selection)', {}),
    ('FY2027', {'fy': ['FY2027']}),
    ('FY2026 (closed year)', {'fy': ['FY2026']}),
    ('FY2025', {'fy': ['FY2025']}),
    ('FY2027 + Jun', {'fy': ['FY2027'], 'month': ['Jun']}),
    ('FY2026 + Dec', {'fy': ['FY2026'], 'month': ['Dec']}),
    ('FY2027 + Apr,May (multi)', {'fy': ['FY2027'], 'month': ['Apr', 'May']}),
    ('Jun only (no year)', {'month': ['Jun']}),
    ('Nov only (after close in FY2027)', {'month': ['Nov']}),
    ('QTD', {'view': 'QTD'}),
    ('MTD', {'view': 'MTD'}),
    ('FY2026 + Dec + QTD', {'fy': ['FY2026'], 'month': ['Dec'], 'view': 'QTD'}),
    ('USD', {'ccy': 'USD'}),
    ('USD + FY2026 + MTD', {'ccy': 'USD', 'fy': ['FY2026'], 'view': 'MTD'}),
    ('Region Europe', {'region': ['Europe']}),
    ('Region Pacific', {'region': ['Pacific']}),
    ('Region North America + USD', {'region': ['North America'], 'ccy': 'USD'}),
    ('Entity France', {'entity': ['France']}),
    ('Entities Canadian Division, Central Division', {'entity': ['Canadian Division', 'Central Division']}),
    ('Region Europe + Entity Germany', {'region': ['Europe'], 'entity': ['Germany']}),
    ('Region Europe + Entity Canadian Division (empty)', {'region': ['Europe'], 'entity': ['Canadian Division']}),
]
depts = sorted(set(gl.loc[gl['AccountKey'].isin(LINE_ACCTS[12]), 'DepartmentName'].dropna()))
SCENARIOS += [(f'Department {depts[0]}', {'dept': [depts[0]]}), (f'Department {depts[-1]} + Europe + QTD', {'dept': [depts[-1]], 'region': ['Europe'], 'view': 'QTD'})]
# full-year figures come from the Comparison calculation group (one definition for every KPI)
DAX_OF = {'Revenue Budget FY': 'CALCULATE ( [Revenue], Comparison[Comparison] = "Budget FY" )',
          'Revenue Outlook FY': 'CALCULATE ( [Revenue], Comparison[Comparison] = "Outlook FY" )'}
MEASURES = ['Revenue', 'Revenue Budget', 'Revenue PY', 'Gross Profit', 'Operating Expenses', 'EBITDA', 'Net Income', 'Revenue Budget FY', 'Revenue Outlook FY', 'Cash']
NOT_BY_DEPT = ['Revenue Var Credible', 'EBITDA Var Core', 'Cash from Operations', 'Equity Roll-forward Gap']
MEASURES += NOT_BY_DEPT


def dax_filter(s):
    f = []
    if s.get('fy'): f.append("TREATAS ( {%s}, 'Date'[Fiscal Year] )" % ', '.join(f'"{v}"' for v in s['fy']))
    if s.get('month'): f.append("TREATAS ( {%s}, 'Date'[Month Name] )" % ', '.join(f'"{v}"' for v in s['month']))
    if s.get('view'): f.append(f"TREATAS ( {{\"{s['view']}\"}}, 'Period View'[View] )")
    if s.get('ccy'): f.append(f"TREATAS ( {{\"{s['ccy']}\"}}, 'Reporting Currency'[Currency] )")
    if s.get('region'): f.append("TREATAS ( {%s}, Entity[Region] )" % ', '.join(f'"{v}"' for v in s['region']))
    if s.get('entity'): f.append("TREATAS ( {%s}, Entity[EntityName] )" % ', '.join(f'"{v}"' for v in s['entity']))
    if s.get('dept'): f.append("TREATAS ( {%s}, Department[DepartmentName] )" % ', '.join(f'"{v}"' for v in s['dept']))
    return f


def main():
    if '--compare' in sys.argv:
        exp = json.load(open(os.path.join(ROOT, 'tests', 'slicer_expected.json')))
        act = json.load(open(sys.argv[sys.argv.index('--compare') + 1]))
        bad = 0
        for i, (label, e) in enumerate(exp.items()):
            a = act[str(i)]
            for k, v in e.items():
                if k == 'Selected Month':
                    ok = a.get(k, '')[:7] == v
                elif v is None:
                    ok = a.get(k) is None                                    # blank expected: no credible entity, or no opening balance
                else:
                    av = a.get(k) or 0.0
                    ok = abs(av - v) <= 1.0                                    # one dollar: rows are summed after translation
                if not ok:
                    bad += 1
                    print(f'MISMATCH  {label:50s} {k:20s} expected {v!s:>18} model {a.get(k)!s:>18}')
        n = sum(len(e) for e in exp.values())
        print(f'{n - bad} of {n} values match ({len(exp)} slicer scenarios).')
        return 1 if bad else 0
    exp = {label: expected(s) for label, s in SCENARIOS}
    json.dump(exp, open(os.path.join(ROOT, 'tests', 'slicer_expected.json'), 'w'), indent=1)
    q = ['// Generated by tests/slicer_reference.py: each block is one slicer selection, queried the way a report visual queries it.']
    for i, (label, s) in enumerate(SCENARIOS):
        cols = ', '.join(f'"{mname}", {DAX_OF.get(mname, "[" + mname + "]")}' for mname in MEASURES if not (mname in ['Cash'] + NOT_BY_DEPT and s.get('dept')))
        args = ',\n    '.join(dax_filter(s) + [f'"Scenario", {i}', cols, '"Selected Month", FORMAT ( [Selected Month], "yyyy-mm" )'])
        q.append(f'// {i}: {label}\nEVALUATE SUMMARIZECOLUMNS (\n    {args}\n)')
    open(os.path.join(ROOT, 'tests', 'slicer_checks.dax'), 'w').write('\n'.join(q) + '\n')
    print(f'{len(SCENARIOS)} scenarios, {sum(len(e) for e in exp.values())} expected values; as-of {AS_OF:%b %Y}')
    for label, e in list(exp.items())[:4]:
        print(f'  {label:30s} month {e["Selected Month"]}  revenue {e["Revenue"]:>14,.0f}  budget {e["Revenue Budget"]:>14,.0f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
