"""
Generate a Jinja2-templated Proforma Invoice .docx for use with docxtpl.
Uses python-docx to build the document structure from scratch.
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, Emu, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from pathlib import Path
import os

LOGO_PATH = str(Path(__file__).parent.parent / "templates" / "artbox_logo.jpeg")

OUTPUT_PATH = r"d:\whatsap-automation-invoice\templates\proforma_invoice.docx"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}></w:tcBorders>')
    for edge, attrs in kwargs.items():
        el = parse_xml(
            f'<w:{edge} {nsdecls("w")} w:val="{attrs["val"]}" w:sz="{attrs["sz"]}" '
            f'w:space="0" w:color="{attrs["color"]}"/>'
        )
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_all_borders(cell, sz=4, color="000000"):
    borders = {"top": {"sz": sz, "val": "single", "color": color},
               "bottom": {"sz": sz, "val": "single", "color": color},
               "start": {"sz": sz, "val": "single", "color": color},
               "end": {"sz": sz, "val": "single", "color": color}}
    set_cell_border(cell, **borders)


def set_table_borders(table, sz=4, color="000000"):
    for row in table.rows:
        for cell in row.cells:
            set_all_borders(cell, sz=sz, color=color)


def add_run(paragraph, text, bold=False, size=10, font_name="Calibri", color=None):
    run = paragraph.add_run(text)
    run.font.name = font_name
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:eastAsia="{font_name}"/>')
        rPr.append(rFonts)
    return run


def set_paragraph(paragraph, alignment=None, space_before=0, space_after=0):
    if alignment is not None:
        paragraph.alignment = alignment
    pf = paragraph.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)


def merge_cells(table, row1, col1, row2, col2):
    cell_start = table.cell(row1, col1)
    cell_end = table.cell(row2, col2)
    cell_start.merge(cell_end)
    return cell_start


def write_cell(cell, text, bold=False, size=10, alignment=None, font_name="Calibri"):
    for p in cell.paragraphs:
        p.clear()
    p = cell.paragraphs[0]
    set_paragraph(p, alignment=alignment, space_before=1, space_after=1)
    add_run(p, text, bold=bold, size=size, font_name=font_name)
    return cell


def write_cell_multi(cell, lines, bold_flags=None, size=10, alignment=None, font_name="Calibri"):
    if bold_flags is None:
        bold_flags = [False] * len(lines)
    for p in cell.paragraphs:
        p.clear()
    for i, (line, bf) in enumerate(zip(lines, bold_flags)):
        if i == 0:
            p = cell.paragraphs[0]
        else:
            p = cell.add_paragraph()
        set_paragraph(p, alignment=alignment, space_before=0, space_after=0)
        add_run(p, line, bold=bf, size=size, font_name=font_name)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_col_width(table, col_idx, width_emu):
    for row in table.rows:
        row.cells[col_idx].width = width_emu


def set_row_height(table, row_idx, height_pt):
    tr = table.rows[row_idx]._tr
    trPr = tr.get_or_add_trPr()
    trHeight = parse_xml(
        f'<w:trHeight {nsdecls("w")} w:val="{int(height_pt * 20)}" w:hRule="atLeast"/>'
    )
    trPr.append(trHeight)


def write_jinja_row(table, row_idx, tag_text):
    """Write a Jinja2 {%tr ... %} tag into a single merged row.
    docxtpl will replace the entire <w:tr> with the jinja tag."""
    cell = merge_cells(table, row_idx, 0, row_idx, len(table.columns) - 1)
    p = cell.paragraphs[0]
    p.clear()
    set_paragraph(p, space_before=0, space_after=0)
    # The tag must contain {%tr ... %} so docxtpl recognises it
    add_run(p, tag_text, size=1, color=(255, 255, 255))


# ---------------------------------------------------------------------------
# Build the document
# ---------------------------------------------------------------------------

def build_template():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(1.0)
        section.bottom_margin = Cm(1.0)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)

    # -----------------------------------------------------------------------
    # Title
    # -----------------------------------------------------------------------
    p = doc.add_paragraph()
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_run(p, "Proforma Invoice", bold=True, size=16)

    p = doc.add_paragraph()
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_run(p, "(This is a Computer Generated Invoice)", size=8, color=(128, 128, 128))

    # -----------------------------------------------------------------------
    # Main table layout
    # -----------------------------------------------------------------------
    NUM_COLS = 7
    # Row indices:
    #  0  Company info + Invoice No
    #  1  Delivery Note + Payment Terms
    #  2  Reference + Other Refs
    #  3  Consignee (Ship to) + Delivery Terms
    #  4  Buyer (Bill to) + Destination
    #  5  Line items header
    #  6  {%tr for item in line_items %}  (jinja open tag row)
    #  7  Line item data row (loop body)
    #  8  {%tr endfor %}  (jinja close tag row)
    #  9  Shipping
    # 10  Subtotal
    # 11  Tax
    # 12  Round Off
    # 13  Grand Total
    # 14  Amount in words
    # 15  HSN/SAC header
    # 16  {%tr for tax in tax_details %}
    # 17  HSN/SAC data row (loop body)
    # 18  {%tr endfor %}
    # 19  HSN/SAC Total
    # 20  Tax in words
    # 21  Bank details + Signatory
    # 22  Declaration

    # Actually, docxtpl {%tr for %} works differently: the tag goes IN the
    # same row as the loop body content. The entire <w:tr> containing {%tr for ...%}
    # becomes the loop body. Then {%tr endfor %} goes in a SEPARATE row that
    # gets replaced entirely by {% endfor %}.

    NUM_ROWS = 21
    table = doc.add_table(rows=NUM_ROWS, cols=NUM_COLS)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    col_widths_cm = [0.8, 5.5, 1.6, 1.4, 1.5, 1.2, 2.0]
    total = sum(col_widths_cm)
    target = 18.0
    scale = target / total
    col_widths_cm = [w * scale for w in col_widths_cm]
    for i, w in enumerate(col_widths_cm):
        set_col_width(table, i, int(w * 360000))

    # ===================================================================
    # ROW 0: Company info (left) + Invoice No (right)
    # ===================================================================
    r = 0
    cell_company = merge_cells(table, r, 0, r, 3)
    # Add logo first
    p_logo = cell_company.paragraphs[0]
    p_logo.clear()
    set_paragraph(p_logo, alignment=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
    if os.path.exists(LOGO_PATH):
        run_logo = p_logo.add_run()
        run_logo.add_picture(LOGO_PATH, width=Cm(2.5))
    # Then company details below the logo
    lines = [
        "{{ company_name }}",
        "{{ company_address }}",
        "GSTIN/UIN: {{ company_gstin }}",
        "State Name: {{ company_state }}, Code: {{ company_state_code }}",
        "CIN: {{ company_cin }}",
    ]
    bold_flags = [True, False, False, False, False]
    for line, bf in zip(lines, bold_flags):
        p = cell_company.add_paragraph()
        set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0)
        add_run(p, line, bold=bf, size=9)

    cell_inv = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_inv, [
        "Invoice No.",
        "{{ invoice_number }}",
        "",
        "Dated",
        "{{ invoice_date }}",
    ], bold_flags=[True, False, False, True, False], size=9, alignment=WD_ALIGN_PARAGRAPH.LEFT)

    # ===================================================================
    # ROW 1: Delivery Note + Payment Terms
    # ===================================================================
    r = 1
    cell_left = merge_cells(table, r, 0, r, 3)
    write_cell_multi(cell_left, [
        "Delivery Note:",
        "{{ delivery_note }}",
    ], bold_flags=[True, False], size=9)

    cell_right = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_right, [
        "Mode/Terms of Payment:",
        "{{ payment_terms }}",
    ], bold_flags=[True, False], size=9)

    # ===================================================================
    # ROW 2: Reference / Other Refs
    # ===================================================================
    r = 2
    cell_left = merge_cells(table, r, 0, r, 3)
    write_cell_multi(cell_left, [
        "Reference No. & Date:",
        "{{ reference_no }}",
    ], bold_flags=[True, False], size=9)

    cell_right = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_right, [
        "Other References:",
        "{{ other_references }}",
    ], bold_flags=[True, False], size=9)

    # ===================================================================
    # ROW 3: Consignee (Ship to)
    # ===================================================================
    r = 3
    cell_left = merge_cells(table, r, 0, r, 3)
    write_cell_multi(cell_left, [
        "Consignee (Ship to):",
        "{{ client_name }}",
        "{{ client_address }}",
        "State Name: {{ client_state }}, Code: {{ client_state_code }}",
    ], bold_flags=[True, True, False, False], size=9)

    cell_right = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_right, [
        "Delivery Terms:",
        "{{ delivery_terms }}",
        "",
        "Dispatch Through:",
        "{{ dispatch_through }}",
    ], bold_flags=[True, False, False, True, False], size=9)

    # ===================================================================
    # ROW 4: Buyer (Bill to)
    # ===================================================================
    r = 4
    cell_left = merge_cells(table, r, 0, r, 3)
    write_cell_multi(cell_left, [
        "Buyer (Bill to):",
        "{{ buyer_name }}",
        "{{ buyer_address }}",
        "GSTIN/UIN: {{ buyer_gstin }}",
        "State Name: {{ buyer_state }}, Code: {{ buyer_state_code }}",
    ], bold_flags=[True, True, False, False, False], size=9)

    cell_right = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_right, [
        "Destination:",
        "{{ destination }}",
    ], bold_flags=[True, False], size=9)

    # ===================================================================
    # ROW 5: Line items header
    # ===================================================================
    r = 5
    headers = ["Sl No.", "Description of Services", "HSN/SAC", "Quantity", "Rate", "Per", "Amount"]
    for c, h in enumerate(headers):
        cell = table.cell(r, c)
        write_cell(cell, h, bold=True, size=9, alignment=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_shading(cell, "D9E2F3")
    set_row_height(table, r, 18)

    # ===================================================================
    # ROW 6: Line items loop body (contains {%tr for ... %} tag + data)
    # The {%tr for %} tag goes in the first cell; docxtpl extracts the
    # entire <w:tr> and wraps it inside {% for item in line_items %}
    # ===================================================================
    r = 6
    # First cell: loop open tag + sl_no
    cell0 = table.cell(r, 0)
    p = cell0.paragraphs[0]
    p.clear()
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before=1, space_after=1)
    add_run(p, "{%tr for item in line_items %}", size=1, color=(255, 255, 255))
    add_run(p, "{{ item.sl_no }}", size=9)

    write_cell(table.cell(r, 1), "{{ item.description }}", size=9, alignment=WD_ALIGN_PARAGRAPH.LEFT)
    write_cell(table.cell(r, 2), "{{ item.hsn_sac }}", size=9, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(table.cell(r, 3), "{{ item.quantity }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 4), "{{ item.rate }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 5), "{{ item.unit }}", size=9, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(table.cell(r, 6), "{{ item.amount }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 7: {%tr endfor %} - separate row, docxtpl replaces entire row
    # ===================================================================
    r = 7
    write_jinja_row(table, r, "{%tr endfor %}")

    # ===================================================================
    # ROW 8: Shipping
    # ===================================================================
    r = 8
    cell_label = merge_cells(table, r, 0, r, 5)
    write_cell(cell_label, "Shipping Charges", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 6), "{{ shipping_charge }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 9: Subtotal
    # ===================================================================
    r = 9
    cell_label = merge_cells(table, r, 0, r, 5)
    write_cell(cell_label, "Sub Total", bold=True, size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 6), "{{ subtotal }}", bold=True, size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 10: Tax line (IGST or CGST+SGST)
    # ===================================================================
    r = 10
    cell_label = merge_cells(table, r, 0, r, 5)
    p = cell_label.paragraphs[0]
    p.clear()
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.RIGHT, space_before=1, space_after=1)
    add_run(p, "{% if is_igst %}Output IGST @ {{ tax_rate }}%{% else %}Output CGST @ {{ cgst_rate }}% + SGST @ {{ sgst_rate }}%{% endif %}", size=9)

    write_cell(table.cell(r, 6), "{{ tax_total }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 11: Round Off
    # ===================================================================
    r = 11
    cell_label = merge_cells(table, r, 0, r, 5)
    write_cell(cell_label, "Round Off", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 6), "{{ round_off }}", size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 12: Grand Total
    # ===================================================================
    r = 12
    cell_label = merge_cells(table, r, 0, r, 5)
    write_cell(cell_label, "Grand Total", bold=True, size=10, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    cell_gt = table.cell(r, 6)
    write_cell(cell_gt, "{{ grand_total }}", bold=True, size=10, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    set_cell_shading(cell_label, "D9E2F3")
    set_cell_shading(cell_gt, "D9E2F3")

    # ===================================================================
    # ROW 13: Amount in words
    # ===================================================================
    r = 13
    cell = merge_cells(table, r, 0, r, 6)
    p = cell.paragraphs[0]
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
    add_run(p, "Amount Chargeable (in words): ", bold=True, size=9)
    add_run(p, "{{ amount_in_words }}", bold=True, size=9)

    # ===================================================================
    # ROW 14: HSN/SAC Summary Header
    # ===================================================================
    r = 14
    hsn_headers = ["HSN/SAC", "Taxable Value", "CGST Amt", "SGST Amt", "IGST Amt", "", ""]
    for c, h in enumerate(hsn_headers):
        if c < NUM_COLS:
            cell = table.cell(r, c)
            if h:
                write_cell(cell, h, bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.CENTER)
            set_cell_shading(cell, "D9E2F3")
    merge_cells(table, r, 5, r, 6)
    write_cell(table.cell(r, 5), "Total Tax Amount", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_shading(table.cell(r, 5), "D9E2F3")
    set_row_height(table, r, 16)

    # ===================================================================
    # ROW 15: HSN/SAC loop body (contains {%tr for tax in tax_details %})
    # ===================================================================
    r = 15
    cell0 = table.cell(r, 0)
    p = cell0.paragraphs[0]
    p.clear()
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before=1, space_after=1)
    add_run(p, "{%tr for tax in tax_details %}", size=1, color=(255, 255, 255))
    add_run(p, "{{ tax.hsn_sac }}", size=8)

    write_cell(table.cell(r, 1), "{{ tax.taxable_value }}", size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 2), "{{ tax.cgst_amount }}", size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 3), "{{ tax.sgst_amount }}", size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 4), "{{ tax.igst_amount }}", size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    merge_cells(table, r, 5, r, 6)
    write_cell(table.cell(r, 5), "{{ tax.total_tax }}", size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 16: {%tr endfor %} for tax_details
    # ===================================================================
    r = 16
    write_jinja_row(table, r, "{%tr endfor %}")

    # ===================================================================
    # ROW 17: HSN/SAC Total row
    # ===================================================================
    r = 17
    write_cell(table.cell(r, 0), "Total", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(table.cell(r, 1), "{{ tax_summary_taxable }}", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 2), "{{ tax_summary_cgst }}", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 3), "{{ tax_summary_sgst }}", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(table.cell(r, 4), "{{ tax_summary_igst }}", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    merge_cells(table, r, 5, r, 6)
    write_cell(table.cell(r, 5), "{{ tax_summary_total }}", bold=True, size=8, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 18: Tax amount in words
    # ===================================================================
    r = 18
    cell = merge_cells(table, r, 0, r, 6)
    p = cell.paragraphs[0]
    set_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
    add_run(p, "Tax Amount (in words): ", bold=True, size=9)
    add_run(p, "{{ tax_amount_in_words }}", size=9)

    # ===================================================================
    # ROW 19: Bank Details + Authorized Signatory
    # ===================================================================
    r = 19
    cell_left = merge_cells(table, r, 0, r, 3)
    write_cell_multi(cell_left, [
        "Company's PAN: {{ company_pan }}",
        "",
        "Bank Details:",
        "Bank Name: {{ company_bank_name }}",
        "A/c No.: {{ company_bank_account }}",
        "Branch & IFSC Code: {{ company_bank_branch }}, {{ company_bank_ifsc }}",
    ], bold_flags=[True, False, True, False, False, False], size=9)

    cell_right = merge_cells(table, r, 4, r, 6)
    write_cell_multi(cell_right, [
        "",
        "",
        "",
        "for {{ company_name }}",
        "",
        "",
        "Authorised Signatory",
    ], bold_flags=[False, False, False, True, False, False, True], size=9, alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # ===================================================================
    # ROW 20: Declaration
    # ===================================================================
    r = 20
    cell = merge_cells(table, r, 0, r, 6)
    write_cell_multi(cell, [
        "Declaration:",
        "We declare that this invoice shows the actual price of the goods described",
        "and that all particulars are true and correct.",
    ], bold_flags=[True, False, False], size=8)

    # -----------------------------------------------------------------------
    # Apply borders to all cells
    # -----------------------------------------------------------------------
    set_table_borders(table, sz=4, color="000000")

    # -----------------------------------------------------------------------
    # Save
    # -----------------------------------------------------------------------
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"Template saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_template()
