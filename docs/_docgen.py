"""
Shared helpers for generating the four document-management Word guides.

These helpers wrap python-docx with a consistent house style (colours, fonts,
heading numbering, tables, code blocks and a lightweight flowchart renderer
built from single-cell shaded tables connected by arrows).
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
# House palette (matches the Followup Studio earthy theme)
# ---------------------------------------------------------------------------
ACCENT      = RGBColor(0xA8, 0x44, 0x1B)   # terracotta
ACCENT_DARK = RGBColor(0x7A, 0x2F, 0x12)
INK         = RGBColor(0x2A, 0x1F, 0x14)
MUTED       = RGBColor(0x78, 0x68, 0x52)
INFO        = RGBColor(0x2D, 0x5F, 0x7A)
SUCCESS     = RGBColor(0x4A, 0x7C, 0x3A)
WARNING     = RGBColor(0xB3, 0x7D, 0x13)

BODY_FONT = "Calibri"
MONO_FONT = "Consolas"

# Shading hex (no '#')
SH_HEADER   = "A8441B"   # table header fill
SH_BAND     = "F0E9DC"   # zebra band
SH_BOX      = "D6E6EE"   # process box
SH_DECISION = "F5E2B8"   # decision box
SH_START    = "DEECD0"   # start/end box
SH_CODE     = "2A1F14"   # code block fill (dark)
SH_NOTE     = "F7DFCF"   # callout fill


# ---------------------------------------------------------------------------
# Low-level XML helpers
# ---------------------------------------------------------------------------
def _shade(element, fill):
    """Apply background shading to a paragraph or table cell <w:..Pr>."""
    pr = element.get_or_add_tcPr() if element.tag.endswith('}tc') else None
    if pr is None:
        # paragraph
        pr = element.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    pr.append(shd)


def _cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def _para_shade(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    pPr.append(shd)


def _set_cell_border(cell, color="C8BBA1", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), sz)
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), color)
        borders.append(e)
    tcPr.append(borders)


def _no_borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'nil')
        borders.append(e)
    tcPr.append(borders)


# ---------------------------------------------------------------------------
# Document scaffolding
# ---------------------------------------------------------------------------
def new_document():
    doc = Document()
    # Base normal style
    normal = doc.styles['Normal']
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    # Margins
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # Heading styles
    for lvl, size, color in [(1, 16, ACCENT), (2, 13, ACCENT_DARK), (3, 11.5, INFO)]:
        st = doc.styles[f'Heading {lvl}']
        st.font.name = BODY_FONT
        st.font.size = Pt(size)
        st.font.color.rgb = color
        st.font.bold = True
        st.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True
    return doc


def add_footer(doc, text):
    section = doc.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.text = text
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = MUTED
    # page number field
    p2 = footer.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p2.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instr); run._r.append(fldChar2)
    run.font.size = Pt(8); run.font.color.rgb = MUTED


def cover(doc, doc_no, title, subtitle, meta):
    """Title block at the top of a document."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run("KOLTE ASSOCIATES")
    r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = MUTED
    r.font.name = BODY_FONT
    p2 = doc.add_paragraph()
    r2 = p2.add_run(f"DOCUMENT {doc_no}")
    r2.font.size = Pt(10); r2.font.bold = True; r2.font.color.rgb = ACCENT

    t = doc.add_paragraph()
    rt = t.add_run(title)
    rt.font.size = Pt(26); rt.font.bold = True; rt.font.color.rgb = INK
    rt.font.name = BODY_FONT
    t.paragraph_format.space_after = Pt(2)

    s = doc.add_paragraph()
    rs = s.add_run(subtitle)
    rs.font.size = Pt(13); rs.font.italic = True; rs.font.color.rgb = MUTED

    # meta bar
    _rule(doc)
    mp = doc.add_paragraph()
    for k, v in meta.items():
        run = mp.add_run(f"{k}:  ")
        run.font.bold = True; run.font.size = Pt(9); run.font.color.rgb = ACCENT_DARK
        run2 = mp.add_run(f"{v}    ")
        run2.font.size = Pt(9); run2.font.color.rgb = INK
    _rule(doc)
    doc.add_paragraph()


def _rule(doc, color=ACCENT):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), '%02X%02X%02X' % (color[0], color[1], color[2]))
    pbdr.append(bottom); pPr.append(pbdr)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)


def h1(doc, text): return doc.add_heading(text, level=1)
def h2(doc, text): return doc.add_heading(text, level=2)
def h3(doc, text): return doc.add_heading(text, level=3)


def para(doc, text, italic=False, color=None, size=10.5):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.italic = italic
    r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    return p


def bullet(doc, text, level=0, bold_lead=None):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    if bold_lead:
        r = p.add_run(bold_lead)
        r.font.bold = True
        r.font.color.rgb = ACCENT_DARK
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def numbered(doc, text, bold_lead=None):
    p = doc.add_paragraph(style='List Number')
    if bold_lead:
        r = p.add_run(bold_lead); r.font.bold = True; r.font.color.rgb = ACCENT_DARK
    p.add_run(text)
    return p


def table(doc, headers, rows, widths=None, font_size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    hdr = t.rows[0].cells
    for i, htext in enumerate(headers):
        _cell_shade(hdr[i], SH_HEADER)
        _set_cell_border(hdr[i])
        cell_p = hdr[i].paragraphs[0]
        cell_p.paragraph_format.space_after = Pt(2)
        cell_p.paragraph_format.space_before = Pt(2)
        run = cell_p.add_run(htext)
        run.font.bold = True; run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            _set_cell_border(cells[i])
            if ridx % 2 == 1:
                _cell_shade(cells[i], SH_BAND)
            cp = cells[i].paragraphs[0]
            cp.paragraph_format.space_after = Pt(2)
            cp.paragraph_format.space_before = Pt(2)
            run = cp.add_run(str(val))
            run.font.size = Pt(font_size)
            run.font.color.rgb = INK
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def code_block(doc, lines, title=None):
    """Dark monospace code/prompt block."""
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.font.bold = True; r.font.size = Pt(9); r.font.color.rgb = INFO
        p.paragraph_format.space_after = Pt(2)
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    _cell_shade(cell, SH_CODE)
    _set_cell_border(cell, color="2A1F14")
    cell.paragraphs[0].paragraph_format.space_after = Pt(0)
    first = True
    for line in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(line if line else " ")
        run.font.name = MONO_FONT
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0xF0, 0xE9, 0xDC)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def callout(doc, label, text, fill=SH_NOTE, accent=ACCENT_DARK):
    t = doc.add_table(rows=1, cols=1)
    cell = t.rows[0].cells[0]
    _cell_shade(cell, fill)
    _set_cell_border(cell, color="C8BBA1")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run(f"{label}  ")
    r.font.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = accent
    r2 = p.add_run(text)
    r2.font.size = Pt(9.5); r2.font.color.rgb = INK
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ---------------------------------------------------------------------------
# Flowchart renderer (centered shaded boxes + arrows)
# ---------------------------------------------------------------------------
def flow_box(doc, text, kind="process", width=4.6):
    """kind: start | process | decision | io | end"""
    fill = {
        "start": SH_START, "end": SH_START,
        "process": SH_BOX, "decision": SH_DECISION, "io": SH_NOTE,
    }.get(kind, SH_BOX)
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Inches(width)
    _cell_shade(cell, fill)
    _set_cell_border(cell, color="C8BBA1", sz="6")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.space_before = Pt(3)
    prefix = {"start": "● ", "end": "■ ", "decision": "◇ ", "io": "▤ "}.get(kind, "")
    r = p.add_run(prefix + text)
    r.font.size = Pt(9.5)
    r.font.bold = kind in ("start", "end", "decision")
    r.font.color.rgb = INK
    # tighten row width
    for row in t.rows:
        row.cells[0].width = Inches(width)
    return t


def flow_arrow(doc, label=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    txt = "▼" if not label else f"▼  {label}"
    r = p.add_run(txt)
    r.font.size = Pt(10); r.font.color.rgb = ACCENT; r.font.bold = True
    return p


def flow_branch(doc, left_label, right_label):
    """Render a YES/NO style split label row under a decision box."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(f"◄ {left_label}        {right_label} ►")
    r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = INFO
    return p


def spacer(doc, pts=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(pts)
    return p
