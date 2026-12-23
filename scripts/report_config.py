"""Report-only settings used by build_report.py: branding, sidebar colours and the header filter chips.

Everything about the semantic model (tables, measures, descriptions, formats) is read from the TMDL files through
tmdl_model.py; nothing here defines a measure.
"""

BRAND = 'CFO Performance Pack'
TAGLINE = 'Every number traces to the ledger.'

# Sidebar colours (light theme value is used: the sidebar keeps fixed colours in both themes, see docs/08-performance.md).
SIDEBAR_COLOURS = {
    'Sidebar': '#0F2340',
    'Sidebar Text': '#E8EDF4',
    'Sidebar Muted': '#8FA3BF',
    'Sidebar Active': '#23497A',
}

# Header chips: one per sidebar filter a page has, drawn by an SVG measure (the 'Filter Chips*' measures in the model).
# (chip label, slicer key in build_report, width in px)
CHIP_ORDER = [('Period', 's_m', 160), ('Currency', 's_c', 100), ('Region', 's_r', 150), ('Entity', 's_e', 150), ('Department', 's_d', 184)]
CHIP_GAP = 6
CHIP_MEASURES = {
    (('Period', 160), ('Currency', 100), ('Region', 150), ('Entity', 150)): 'Filter Chips',
    (('Period', 160), ('Currency', 100), ('Region', 150), ('Entity', 150), ('Department', 184)): 'Filter Chips BvA',
    (('As At', 160), ('Currency', 100), ('Region', 150), ('Entity', 150)): 'Filter Chips BS',
    (('Currency', 100), ('Region', 150), ('Entity', 150)): 'Filter Chips RF',
}


def chip_set(page_key, keep):
    """The header chips a page shows: one per sidebar filter it has (the balance sheet and cash flow show 'As at')."""
    return tuple(('As At' if (k == 'Period' and page_key in ('BS', 'CF')) else k, w) for k, slicer, w in CHIP_ORDER if slicer in keep)


def chips_width(chips):
    return sum(w for _, w in chips) + CHIP_GAP * (len(chips) - 1)


def chips_measure(chips):
    return CHIP_MEASURES[chips]
