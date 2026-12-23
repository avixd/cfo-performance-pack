"""Read the semantic model from its TMDL files (the source of truth) for the report builder, docs and tests.

A deliberately small reader for the subset of TMDL this project uses: tables, columns, measures, relationships,
their `///` descriptions and the properties the tools need. It does not write TMDL: model changes are made in the
.tmdl files (Power BI Desktop TMDL view, VS Code, or Tabular Editor) and reviewed as ordinary diffs.
"""
from dataclasses import dataclass, field
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
DEFINITION = ROOT / 'CFO-Performance-Pack.SemanticModel' / 'definition'


@dataclass
class Measure:
    name: str
    table: str
    expr: str = ''
    desc: str = ''
    folder: str = ''
    fmt: str | None = None
    fmt_expr: str | None = None
    hidden: bool = False
    data_category: str | None = None


@dataclass
class Column:
    name: str
    table: str
    desc: str = ''
    hidden: bool = False
    data_type: str | None = None
    calculated: bool = False
    sort_by: str | None = None


@dataclass
class Table:
    name: str
    desc: str = ''
    hidden: bool = False
    columns: list = field(default_factory=list)
    measures: list = field(default_factory=list)
    partition_kind: str | None = None      # m, calculated (DAX) or None for a calculation group
    source: str = ''                       # the partition's Power Query or DAX
    query_group: str = ''
    calc_items: list = field(default_factory=list)   # (name, expression) for a calculation group


def unquote(name: str) -> str:
    name = name.strip()
    if name.startswith("'") and name.endswith("'"):
        return name[1:-1].replace("''", "'")
    return name


_HEAD = re.compile(r"^(\t*)(table|column|measure|partition|calculationGroup|calculationItem|hierarchy)\b\s*(.*)$")
_PROP = re.compile(r"^(\t+)([A-Za-z]+)\s*:\s*(.*)$")


def _split_name(rest: str):
    """'Name' = expr  |  Name = expr  |  'Name'  ->  (name, expr or None)"""
    rest = rest.strip()
    if not rest:
        return '', None
    if rest.startswith("'"):
        i = 1
        while True:
            j = rest.index("'", i)
            if j + 1 < len(rest) and rest[j + 1] == "'":
                i = j + 2
                continue
            break
        name, tail = rest[:j + 1], rest[j + 1:].strip()
    else:
        m = re.match(r"([^=\s]+)\s*(.*)$", rest)
        name, tail = m.group(1), m.group(2).strip()
    if tail.startswith('='):
        return unquote(name), tail[1:].strip()
    return unquote(name), None


def _body(lines, i, depth):
    """Lines after a header at `depth` that belong to its multi-line expression (indented 2+ deeper), de-indented."""
    out, j = [], i + 1
    while j < len(lines) and (lines[j].startswith('\t' * (depth + 2)) or lines[j].strip() == ''):
        if lines[j].startswith('\t' * (depth + 2)) and _PROP.match(lines[j]) and len(_PROP.match(lines[j]).group(1)) == depth + 1:
            break
        out.append(lines[j][depth + 2:] if lines[j].strip() else '')
        j += 1
    while out and not out[-1].strip():
        out.pop()
    return out, j


def read_table(path: Path) -> Table:
    lines = path.read_text(encoding='utf-8').splitlines()
    t, cur, desc, i = None, None, [], 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith('///'):
            desc.append(s[3:].strip())
            i += 1
            continue
        h = _HEAD.match(ln)
        if h:
            depth, kind, rest = len(h.group(1)), h.group(2), h.group(3)
            name, expr = _split_name(rest)
            if kind == 'table':
                t = Table(name=name, desc=' '.join(desc))
                cur = t
            elif kind == 'measure':
                body, j = _body(lines, i, depth)
                body = ([expr] if expr else []) + body
                cur = Measure(name=name, table=t.name, expr='\n'.join(body).strip(), desc=' '.join(desc))
                t.measures.append(cur)
                i = j
                desc = []
                continue
            elif kind == 'column':
                cur = Column(name=name, table=t.name, desc=' '.join(desc), calculated=expr is not None)
                t.columns.append(cur)
            elif kind == 'partition':
                m = re.search(r"=\s*(\w+)\s*$", rest)
                t.partition_kind = m.group(1) if m else None
                cur = t
                j = i + 1
                while j < len(lines) and (lines[j].startswith('\t' * (depth + 1)) or not lines[j].strip()):
                    st = lines[j].strip()
                    if st.startswith('queryGroup:'):
                        t.query_group = unquote(st.split(':', 1)[1])
                    if st == 'source =' or st.startswith('source ='):
                        body, j2 = _body(lines, j, depth + 1)
                        first = st.split('=', 1)[1].strip()
                        t.source = '\n'.join(([first] if first else []) + body)
                        j = j2
                        continue
                    j += 1
                i = j
                desc = []
                continue
            elif kind == 'calculationItem':
                body, j = _body(lines, i, depth)
                t.calc_items.append((name, '\n'.join(([expr] if expr else []) + body).strip()))
                i = j
                desc = []
                continue
            else:
                cur = None
            desc = []
            i += 1
            continue
        p = _PROP.match(ln)
        if p and cur is not None:
            key, val = p.group(2), p.group(3).strip()
            if key == 'displayFolder' and isinstance(cur, Measure):
                cur.folder = val
            elif key == 'formatString' and isinstance(cur, Measure):
                cur.fmt = val
            elif key == 'isHidden':
                cur.hidden = True
            elif key == 'dataCategory' and isinstance(cur, Measure):
                cur.data_category = val
            elif key == 'dataType' and isinstance(cur, Column):
                cur.data_type = val
            elif key == 'sortByColumn' and isinstance(cur, Column):
                cur.sort_by = unquote(val)
        elif s.startswith('formatStringDefinition') and isinstance(cur, Measure):
            cur.fmt_expr = s.split('=', 1)[1].strip()
        elif s == 'isHidden' and cur is not None:
            cur.hidden = True
        if s and not s.startswith('///'):
            desc = []
        i += 1
    return t


def relationship_columns(rel):
    """(from table, from column, to table, to column) of a relationship dict."""
    ft, fc = rel['fromColumn'].split('.', 1)
    tt, tc = rel['toColumn'].split('.', 1)
    return unquote(ft), unquote(fc), unquote(tt), unquote(tc)


def read_relationships(path: Path = DEFINITION / 'relationships.tmdl'):
    rels, cur = [], None
    for ln in path.read_text(encoding='utf-8').splitlines():
        s = ln.strip()
        if s.startswith('relationship '):
            cur = {'name': s.split(' ', 1)[1]}
            rels.append(cur)
        elif cur is not None and ':' in s:
            k, v = s.split(':', 1)
            cur[k.strip()] = v.strip()
    return rels


def read_expressions(path: Path = DEFINITION / 'expressions.tmdl'):
    """Shared Power Query expressions (parameters and functions): name -> M code."""
    lines, out, i = path.read_text(encoding='utf-8').splitlines(), {}, 0
    while i < len(lines):
        if lines[i].startswith('expression '):
            name, first = _split_name(lines[i][len('expression '):])
            body, j = _body(lines, i, 0)
            out[name] = '\n'.join(([first] if first else []) + body).strip()
            i = j
            continue
        i += 1
    return out


@dataclass
class Function:
    name: str
    expr: str = ''
    desc: str = ''


def read_functions(path: Path = DEFINITION / 'functions.tmdl'):
    """DAX user-defined functions, in file order: name -> Function."""
    lines, out, desc, i = path.read_text(encoding='utf-8').splitlines(), {}, [], 0
    while i < len(lines):
        if lines[i].startswith('///'):
            desc.append(lines[i][3:].strip())
        elif lines[i].startswith('function '):
            name, first = _split_name(lines[i][len('function '):])
            body, j = _body(lines, i, 0)
            out[name] = Function(name, '\n'.join(([first] if first else []) + body).strip(), ' '.join(desc))
            desc, i = [], j
            continue
        elif lines[i].strip():
            desc = []
        i += 1
    return out


def read_query_groups(path: Path = DEFINITION / 'model.tmdl'):
    return [unquote(ln[len('queryGroup '):]) for ln in path.read_text(encoding='utf-8').splitlines() if ln.startswith('queryGroup ')]


def report_lines(model):
    """(key, name, type, account keys) for every report line, from the Report Line and Report Line Map queries."""
    import collections
    rows = re.findall(r'\{(\d+), "((?:[^"]|"")*)", "[^"]*", "([^"]*)"', model.table['Report Line'].source)
    accts = collections.defaultdict(list)
    for k, a in re.findall(r'\{(\d+), (\d+)\}', model.table['Report Line Map'].source):
        accts[int(k)].append(int(a))
    return [(int(k), n.replace('""', '"'), typ, accts[int(k)]) for k, n, typ in rows]


class Model:
    def __init__(self, definition: Path = DEFINITION):
        tables = {t.name: t for t in (read_table(p) for p in (definition / 'tables').glob('*.tmdl'))}
        order = [unquote(ln[len('ref table '):]) for ln in (definition / 'model.tmdl').read_text(encoding='utf-8').splitlines()
                 if ln.startswith('ref table ')]
        self.tables = [tables[n] for n in order] + [t for n, t in sorted(tables.items()) if n not in order]   # model.tmdl order
        self.relationships = read_relationships(definition / 'relationships.tmdl')
        self.expressions = read_expressions(definition / 'expressions.tmdl')
        self.functions = read_functions(definition / 'functions.tmdl')
        self.query_groups = read_query_groups(definition / 'model.tmdl')
        self.measures = {m.name: m for t in self.tables for m in t.measures}
        self.columns = {(c.table, c.name): c for t in self.tables for c in t.columns}
        self.table = {t.name: t for t in self.tables}


if __name__ == '__main__':
    m = Model()
    print(len(m.tables), 'tables,', len(m.measures), 'measures,', len(m.columns), 'columns,', len(m.relationships), 'relationships')
