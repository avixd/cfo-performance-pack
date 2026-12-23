"""Build the one-page executive brief: three charts (PNG) and a one-page PDF.

Figures were read from the semantic model with DAX on 17 December 2026 (as-of month October 2026, FY2027 year to date,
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
FAV, UNFAV, REF = '#2F6DB5', '#C2621A', '#8A96A8'
INK, MUTED, GRID, NAVY = '#1F2A37', '#5B6676', '#E3E7ED', '#1F3A5F'

# ---- Figures from the model (CAD millions unless stated) -------------------------------------------------------
REGION_REV_VAR = {'North America': 0.351, 'Europe': 4.335, 'Australia': 1.883, 'Eliminations': -0.406}   # sums to 6.163
REGION_EBITDA_VAR = {'North America': -0.870, 'Europe': 1.514, 'Australia': 0.031, 'Eliminations': 0.0}  # sums to 0.675
BRIDGE = [('Revenue\nabove budget', 6.163), ('Higher cost\nof sales', -2.188), ('Operating\nexpenses', -3.300)]
EBITDA_VAR = 0.675
WC = {'DSO': (51.9, 55.9), 'DIO': (123.1, 84.1), 'DPO': (53.6, 59.9), 'Cash cycle': (121.45, 80.0)}  # (Mar 2026, Oct 2026)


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
    for ax, data, title in ((axes[0], REGION_REV_VAR, 'Revenue vs budget'), (axes[1], REGION_EBITDA_VAR, 'EBITDA vs budget')):
        vals = [data[n] for n in names]
        ax.barh(names, vals, height=0.55, color=[FAV if v >= 0 else UNFAV for v in vals])
        lim = max(abs(v) for v in vals) * 1.55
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


def chart_bridge(path):
    fig, ax = plt.subplots(figsize=(5.2, 2.4), dpi=300)
    run, labels = 0.0, []
    for i, (lab, v) in enumerate(BRIDGE):
        bottom = run if v >= 0 else run + v
        ax.bar(i, abs(v), bottom=bottom, width=0.6, color=FAV if v >= 0 else UNFAV)
        ax.text(i, bottom + abs(v) + 0.15, f'{v:+.2f}M', ha='center', fontsize=7.5, color=INK)
        run += v
        labels.append(lab)
    ax.bar(len(BRIDGE), EBITDA_VAR, width=0.6, color=NAVY)
    ax.text(len(BRIDGE), EBITDA_VAR + 0.15, f'+{EBITDA_VAR:.2f}M', ha='center', fontsize=7.5, color=INK)
    labels.append('EBITDA\nabove budget')
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylim(0, 7.2)
    ax.set_yticks([])
    style(ax)
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(path, facecolor='white')
    plt.close(fig)


def chart_wc(path):
    fig, ax = plt.subplots(figsize=(5.2, 2.4), dpi=300)
    names = list(WC)
    w = 0.36
    for k, (lab, col) in enumerate((('Mar 2026 (year end)', REF), ('Oct 2026', FAV))):
        xs = [i + (k - 0.5) * w for i in range(len(names))]
        vals = [WC[n][k] for n in names]
        ax.bar(xs, vals, width=w - 0.03, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 2, f'{v:.0f}', ha='center', fontsize=7.5, color=INK)
    ax.set_xticks(range(len(names)), names)
    ax.set_ylim(0, 145)
    ax.set_yticks([])
    ax.legend(frameon=False, fontsize=7.5, loc='upper left', labelcolor=INK)
    ax.set_ylabel('days', fontsize=7.5, color=MUTED)
    style(ax)
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(path, facecolor='white')
    plt.close(fig)


FINDINGS = [
    ('1. The beat is perimeter, not performance.',
     'Revenue is CAD 6.2M (+21.9%) above budget. North America, about four-fifths of revenue, contributes CAD 0.35M of it '
     '(+1.3%) and is <b>CAD 0.87M (-9.2%) below budget on EBITDA</b>. The other 94% comes from outside North America: Europe was budgeted before it was integrated '
     '(Germany: CAD 0.09M budget, 2.43M actual) and Australia has no budget. Reported growth is 29.5%; like-for-like, 22.4%.',
     'brief-1-regions.png'),
    ('2. Costs absorbed 89% of the revenue beat.',
     'Cost of sales took CAD 2.2M and operating expenses ran CAD 3.3M (29%) over budget, so EBITDA is only CAD 0.68M '
     '(+6.9%) ahead. EBITDA margin is 30.5% against 34.8% budgeted. In North America, Northwest opex is 61% over budget '
     'and Northeast revenue is 27% under.',
     'brief-2-bridge.png'),
    ('3. Operations made cash, yet cash fell.',
     'Operations generated CAD 8.4M (80% of EBITDA) and inventory days fell from 123 to 84, yet cash is down CAD 1.2M '
     'since March. Receivables absorbed CAD 1.7M (days 52 to 56, against a 45-day target), and a CAD 9.3M equity movement '
     'that net income does not explain (retained earnings fell only CAD 1.5M) outweighs the rest.',
     'brief-3-working-capital.png'),
]
ACTIONS = [
    'Explain the CAD 9.3M equity movement that net income does not explain; it is larger than year-to-date net income (Group Controller, before the December 2026 board pack).',
    'Review the opex overrun where it sits: Research and Development and Corporate are 77% of the CAD 3.3M (department heads, November 2026 close).',
    'Rebase Europe\'s FY2028 budget on its run rate (Regional CFO Europe, FY2028 budget cycle, January 2027).',
    'Set a first budget for Australia (Country GM Australia, January 2027).',
    'Review the Northeast net-revenue shortfall (CAD -1.27M, 27% under) and flex Northwest\'s opex budget for its volume (net revenue 60% over, opex 61% over) before judging it (division heads, November 2026 close).',
]
OUTLOOK = ('Plan FY2027 revenue on CAD 52.0M (actuals to October plus the remaining budget) against a CAD 45.8M target; CAD 58.9M is '
           'the upside from the method with the lowest backtest error (average month, 10.0%). The planning method came in 11.6% low in the '
           'FY2026 backtest, so it is the conservative case; one backtest year cannot separate the methods with confidence. Only 2 of the '
           '6 entities with a credible budget are on track, and October alone was weak (EBITDA CAD -0.09M on revenue of CAD 2.7M), so treat the upside with care. '
           'Net income is heading for CAD 11.1M against a CAD 10.5M budget. Judge performance on credible budgets and on North America, not on "+22% vs budget".')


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
        Paragraph('Revenue is 21.9% above budget, but 94% of the beat came from outside North America, where budgets are weak '
                  'or missing. On credible budgets revenue is 0.2% below budget, and North America is CAD 0.87M short on EBITDA.', lead),
        Spacer(1, 6),
    ]
    rows = []
    for title, text, img in FINDINGS:
        rows.append([[Paragraph(title, ft), Spacer(1, 3), Paragraph(text, body)], Image(str(IMG / img), width=3.75 * inch, height=1.73 * inch)])
    t = Table(rows, colWidths=[3.55 * inch, 3.85 * inch])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LINEBELOW', (0, 0), (-1, -2), 0.5, HexColor(GRID)),
                           ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                           ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    story += [t, Spacer(1, 10), Paragraph('Outlook', ft), Spacer(1, 2), Paragraph(OUTLOOK, body), Spacer(1, 6),
              Paragraph('Recommended actions', ft), Spacer(1, 2)]
    story += [Paragraph(f'{i}. {a}', body) for i, a in enumerate(ACTIONS, 1)]
    story += [Spacer(1, 8), Paragraph(
        'Fictional company. Data: Microsoft AdventureWorksDW sample (MIT licence), re-dated to a fiscal year ending March 2027; '
        'budgets generated by a documented script. Figures read from the semantic model with DAX on 17 and 22 December 2026. '
        'Source: github.com/avixd/cfo-performance-pack.', small)]
    doc.build(story)


if __name__ == '__main__':
    assert abs(sum(REGION_REV_VAR.values()) - 6.163) < 0.002 and abs(sum(REGION_EBITDA_VAR.values()) - EBITDA_VAR) < 0.002
    assert abs(sum(v for _, v in BRIDGE) - EBITDA_VAR) < 0.002
    chart_regions(IMG / 'brief-1-regions.png')
    chart_bridge(IMG / 'brief-2-bridge.png')
    chart_wc(IMG / 'brief-3-working-capital.png')
    build_pdf()
    print('wrote', PDF.relative_to(ROOT))
