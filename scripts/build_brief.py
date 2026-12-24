"""Build the one-page executive brief: three charts (PNG) and a one-page PDF.

Figures were read from the semantic model with DAX on 23 December 2026 (as-of month October 2026, FY2027 year to date,
CAD, consolidated after eliminations). They are typed in here so the brief rebuilds without Power BI; re-read them
from the model after each close. Run:  python -I scripts/build_brief.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'docs' / 'images'
PDF = ROOT / 'docs' / 'CFO-Executive-Brief.pdf'

# Palette (validated with the dataviz validator: CVD and contrast pass for the diverging pair).
FAV, UNFAV = '#2F6DB5', '#C2621A'
INK, MUTED, GRID, NAVY = '#1F2A37', '#5B6676', '#E3E7ED', '#1F3A5F'

# ---- Figures from the model (CAD millions unless stated) -------------------------------------------------------
REGION_REV_VAR = {'North America': 0.295, 'Europe': 4.077, 'Australia': 1.792}      # each net of its own intercompany sales; sums to 6.163
REGION_EBITDA_VAR = {'North America': -0.870, 'Europe': 1.514, 'Australia': 0.031}   # sums to 0.675
EBITDA_VAR = 0.675                                                                         # group
CORE_BRIDGE = [('Revenue', 0.295), ('Cost of sales', -0.357), ('Operating\nexpenses', -0.808)]     # North America, where budgets are credible
CORE_EBITDA = -0.870
CASH_BRIDGE = [('Operations', 8.387), ('Equity movements\nother than profit', -8.358), ('Capex', -1.178), ('Other', -0.069)]
CASH_CHANGE = -1.217


def style(ax):
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(axis='x', color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def chart_regions(path):
    fig, axes = plt.subplots(1, 2, figsize=(5.2, 2.4), dpi=300, sharey=True)
    names = list(REGION_REV_VAR)[::-1]
    lim = max(abs(v) for v in REGION_REV_VAR.values()) * 1.45        # one scale for both panels, so bar lengths compare
    for ax, data, title in ((axes[0], REGION_REV_VAR, 'Revenue vs budget'), (axes[1], REGION_EBITDA_VAR, 'EBITDA vs budget')):
        vals = [data[n] for n in names]
        ax.barh(names, vals, height=0.55, color=[FAV if v >= 0 else UNFAV for v in vals])
        ax.set_xlim(-lim, lim)
        ax.axvline(0, color=MUTED, linewidth=0.8)
        for y, v in enumerate(vals):
            ax.text(v + (0.04 * lim if v >= 0 else -0.04 * lim), y, (f'{v:+.2f}M' if v else '0'), va='center',
                    ha='left' if v >= 0 else 'right', fontsize=7.5, color=INK)
        ax.set_title(title, fontsize=8.5, color=INK, loc='left')
        ax.set_xticks([])
        style(ax)
        ax.grid(False)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(path, transparent=False, facecolor='white')
    plt.close(fig)


def chart_bridge(path, steps, total, total_label):
    """Waterfall: steps then the total, in CAD millions."""
    fig, ax = plt.subplots(figsize=(5.2, 2.4), dpi=300)
    run, tops, bottoms = 0.0, [], []
    for i, (_, v) in enumerate(steps):
        lo, hi = min(run, run + v), max(run, run + v)
        ax.bar(i, hi - lo, bottom=lo, width=0.6, color=FAV if v >= 0 else UNFAV)
        run += v
        tops.append(hi), bottoms.append(lo)
    n = len(steps)
    ax.bar(n, abs(total), bottom=min(0, total), width=0.6, color=NAVY)
    tops.append(max(0, total)), bottoms.append(min(0, total))
    span = max(tops) - min(bottoms)
    for i, v in enumerate([v for _, v in steps] + [total]):
        y, va = (tops[i] + 0.03 * span, 'bottom') if v >= 0 else (bottoms[i] - 0.03 * span, 'top')
        ax.text(i, y, f'{v:+.2f}M', ha='center', va=va, fontsize=7.5, color=INK)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.set_xticks(range(n + 1), [lab for lab, _ in steps] + [total_label])
    ax.set_ylim(min(bottoms) - 0.16 * span, max(tops) + 0.14 * span)
    ax.set_yticks([])
    style(ax)
    ax.spines['bottom'].set_visible(False)
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(path, facecolor='white')
    plt.close(fig)


FINDINGS = [
    ('1. The beat is perimeter, not performance.',
     'Revenue is CAD 6.2M (+21.9%) above budget, but 95% of the beat came from outside North America, where budgets were '
     'built on a start-up year (France, Germany) or do not exist (Australia). Where budgets are credible, the six North '
     'American divisions, revenue is CAD 0.29M (+1.1%) ahead: on plan, no more. Revenue grew 29.5% on last year, 22.4% like '
     'for like, but 7.5% in North America.',
     'brief-1-regions.png'),
    ('2. North American costs outran the plan.',
     'In North America costs ran CAD 1.16M over budget against CAD 0.29M of extra revenue, so EBITDA is <b>CAD 0.87M (-9.2%) '
     'short</b>. Corporate and Research and Development are 97% of the operating-expense overrun. Group EBITDA is CAD 0.68M '
     '(+6.9%) ahead only because of the entities without a credible budget.',
     'brief-2-bridge.png'),
    ('3. Operations made cash; equity movements used it.',
     'Operations generated CAD 8.4M (80% of EBITDA), after receivables absorbed CAD 1.7M (days 52 to 56, against a 45-day '
     'target) and inventory released CAD 0.7M. Cash still fell CAD 1.2M: CAD 8.4M left through equity movements other than '
     'profit, more than the net income of the year to date, and CAD 1.2M went into capex.',
     'brief-3-cash.png'),
]
ACTIONS = [
    'Explain the CAD 8.4M that left equity other than through profit; Southwest, Canada and Central account for CAD 7.3M '
    '(Group Controller, before the January 2027 board pack).',
    'Review North American operating expenses: Corporate and Research and Development are 97% of the CAD 0.81M overrun '
    '(heads of Corporate and R&amp;D, December 2026 close).',
    "Rebase Europe's FY2028 budget on its run rate (Regional CFO Europe, FY2028 budget cycle, January 2027).",
    'Set a first budget for Australia (Country GM Australia, January 2027).',
    "Review the Northeast net-revenue shortfall (CAD -1.27M, 27% under) and flex Northwest's opex budget for its volume "
    '(net revenue 60% over, opex 61% over) before judging it (division heads, December 2026 close).',
]
OUTLOOK = ('Plan FY2027 revenue on CAD 52.0M (actuals to October plus the remaining budget) against a CAD 45.8M target; CAD 58.9M '
           'is the upside from the method with the lowest backtest error (average month, 10.0%). The planning method came in 11.6% '
           'low in the FY2026 backtest, so it is the conservative case; one backtest year cannot separate the methods with '
           'confidence. It counts nothing for Australia after October (no budget) and CAD 0.03M for Germany, which is running at '
           'CAD 0.35M a month. Net income is heading for CAD 11.1M against a CAD 10.5M budget, but North America is CAD 0.45M '
           'behind. Only 2 of the 6 entities with a credible budget are on track, and October alone was weak (EBITDA CAD -0.09M on '
           'revenue of CAD 2.7M).')


def build_pdf():
    doc = SimpleDocTemplate(str(PDF), pagesize=letter, leftMargin=0.55 * inch, rightMargin=0.55 * inch,
                            topMargin=0.45 * inch, bottomMargin=0.4 * inch,
                            title='Adventure Works Group: FY2027 executive brief', author='CFO Performance Pack')
    h = ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=HexColor(NAVY))
    sub = ParagraphStyle('s', fontName='Helvetica', fontSize=8.5, leading=11, textColor=HexColor(MUTED))
    lead = ParagraphStyle('l', fontName='Helvetica-Bold', fontSize=10.5, leading=13.5, textColor=HexColor(INK))
    ft = ParagraphStyle('ft', fontName='Helvetica-Bold', fontSize=9.5, leading=12, textColor=HexColor(NAVY))
    body = ParagraphStyle('b', fontName='Helvetica', fontSize=8.5, leading=11, textColor=HexColor(INK))
    small = ParagraphStyle('sm', fontName='Helvetica', fontSize=7, leading=9, textColor=HexColor(MUTED))
    story = [
        Paragraph('Adventure Works Group: FY2027 to date, executive brief', h),
        Paragraph('April to October 2026 (7 of 12 months) · CAD, consolidated after intercompany eliminations · '
                  'prepared from the CFO Performance Pack', sub),
        Spacer(1, 7),
        Paragraph('Revenue is 21.9% above budget, but 95% of the beat came from entities outside North America with weak or no '
                  'budgets. On credible budgets revenue is on plan (+1.1%) while costs are not: North America is CAD 0.87M short on EBITDA.', lead),
        Spacer(1, 6),
    ]
    rows = []
    for title, text, img in FINDINGS:
        rows.append([[Paragraph(title, ft), Spacer(1, 3), Paragraph(text, body)], Image(str(IMG / img), width=3.75 * inch, height=1.73 * inch)])
    t = Table(rows, colWidths=[3.45 * inch, 3.78 * inch])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LINEBELOW', (0, 0), (-1, -2), 0.5, HexColor(GRID)),
                           ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                           ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    story += [t, Spacer(1, 10), Paragraph('Outlook', ft), Spacer(1, 2), Paragraph(OUTLOOK, body), Spacer(1, 6),
              Paragraph('Recommended actions', ft), Spacer(1, 2)]
    story += [Paragraph(f'{i}. {a}', body) for i, a in enumerate(ACTIONS, 1)]
    story += [Spacer(1, 8), Paragraph(
        'Fictional company. Data: Microsoft AdventureWorksDW sample (MIT licence), re-dated to a fiscal year ending March 2027; '
        'budgets generated by a documented script. Figures read from the semantic model with DAX on 23 December 2026. '
        'Source: github.com/avixd/cfo-performance-pack.', small)]
    doc.build(story)


if __name__ == '__main__':
    assert abs(sum(REGION_REV_VAR.values()) - 6.163) < 0.002 and abs(sum(REGION_EBITDA_VAR.values()) - EBITDA_VAR) < 0.002
    assert abs(sum(v for _, v in CORE_BRIDGE) - CORE_EBITDA) < 0.002 and abs(sum(v for _, v in CASH_BRIDGE) - CASH_CHANGE) < 0.002
    chart_regions(IMG / 'brief-1-regions.png')
    chart_bridge(IMG / 'brief-2-bridge.png', CORE_BRIDGE, CORE_EBITDA, 'EBITDA vs budget')
    chart_bridge(IMG / 'brief-3-cash.png', CASH_BRIDGE, CASH_CHANGE, 'Change in cash')
    build_pdf()
    print('wrote', PDF.relative_to(ROOT))
