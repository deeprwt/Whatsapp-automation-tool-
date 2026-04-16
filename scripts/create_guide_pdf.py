#!/usr/bin/env python3
"""Generate a WhatsApp Invoice Bot User Guide PDF."""

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from pathlib import Path
import platform

PROJECT_ROOT = Path(__file__).parent.parent
LOGO_PATH = PROJECT_ROOT / "templates" / "artbox_logo.jpeg"
OUTPUT_DIR = PROJECT_ROOT / "output"


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x8B, 0x45, 0x13)  # Brown to match ArtBox
    return h


def add_para(doc, text, bold=False, size=11, color=None, align=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    return p


def add_chat_bubble(doc, sender, message, is_user=False):
    """Add a chat-style bubble."""
    p = doc.add_paragraph()
    if is_user:
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        label = "You: "
        color = RGBColor(0x07, 0x5E, 0x54)  # WhatsApp green
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        label = "Bot: "
        color = RGBColor(0x8B, 0x45, 0x13)  # Brown

    run_label = p.add_run(label)
    run_label.bold = True
    run_label.font.size = Pt(10)
    run_label.font.color.rgb = color

    run_msg = p.add_run(message)
    run_msg.font.size = Pt(10)
    run_msg.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return p


def add_step_box(doc, step_num, title, description):
    """Add a numbered step with title and description."""
    p = doc.add_paragraph()
    run_num = p.add_run(f"  Step {step_num}  ")
    run_num.bold = True
    run_num.font.size = Pt(12)
    run_num.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # Highlight background
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="8B4513" w:val="clear"/>')
    run_num._element.get_or_add_rPr().append(shading)

    run_title = p.add_run(f"  {title}")
    run_title.bold = True
    run_title.font.size = Pt(12)
    run_title.font.color.rgb = RGBColor(0x8B, 0x45, 0x13)

    if description:
        p2 = doc.add_paragraph()
        run_desc = p2.add_run(description)
        run_desc.font.size = Pt(10)
        run_desc.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    return p


def build_guide():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)

    # ── Title Page ──
    doc.add_paragraph()  # spacer
    if LOGO_PATH.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(LOGO_PATH), width=Cm(5))

    add_para(doc, "ArtBox Business Solutions Pvt Ltd", bold=True, size=18,
             color=(0x8B, 0x45, 0x13), align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    add_para(doc, "WhatsApp Invoice Bot", bold=True, size=24,
             color=(0x33, 0x33, 0x33), align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "User Guide", bold=True, size=16,
             color=(0x8B, 0x45, 0x13), align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    add_para(doc, "Generate Proforma Invoices via WhatsApp in minutes",
             size=12, color=(0x77, 0x77, 0x77), align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "Powered by Claude AI + OpenClaw",
             size=10, color=(0x99, 0x99, 0x99), align=WD_ALIGN_PARAGRAPH.CENTER)

    doc.add_page_break()

    # ── Page 2: Overview ──
    add_heading(doc, "How It Works", level=1)
    add_para(doc,
        "This bot helps you generate professional Proforma Invoices directly from WhatsApp. "
        "Simply chat with the bot, provide client and product details, and receive a "
        "production-ready PDF invoice — all without opening any software.", size=11)

    doc.add_paragraph()
    add_heading(doc, "What You Need", level=2)
    items = [
        "Client/Buyer company name",
        "Client billing address (city, state, pin code)",
        "Product or service details (description, quantity, rate)",
        "GST percentage (default: 18%)",
        "Email address for delivery (optional)",
    ]
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        for run in p.runs:
            run.font.size = Pt(10)

    doc.add_paragraph()
    add_heading(doc, "Optional Details", level=2)
    optional = [
        "Client GSTIN number",
        "Contact person name and phone",
        "HSN/SAC codes for each item",
        "Shipping charges",
        "Custom payment terms",
    ]
    for item in optional:
        p = doc.add_paragraph(item, style="List Bullet")
        for run in p.runs:
            run.font.size = Pt(10)

    doc.add_page_break()

    # ── Page 3: Step-by-step ──
    add_heading(doc, "Step-by-Step Guide", level=1)
    doc.add_paragraph()

    # Step 1
    add_step_box(doc, 1, "Start the Conversation", "Send a greeting or request to begin.")
    add_chat_bubble(doc, "You", "Hi, I need to generate a proforma invoice", is_user=True)
    add_chat_bubble(doc, "Bot", "Hi! I'd be happy to help you create a Proforma Invoice. Let's start \u2014 what's the client company name?")
    doc.add_paragraph()

    # Step 2
    add_step_box(doc, 2, "Provide Client Details", "Share the buyer's company name, address, state, and GSTIN.")
    add_chat_bubble(doc, "You", "Client: Magickwoods Exports Pvt Ltd\nAddress: A-8, Industrial Complex, Maraimalai Nagar, Chengalpattu - 603209, Tamil Nadu\nGSTIN: 33AABCM1234F1Z5", is_user=True)
    add_chat_bubble(doc, "Bot", "Got it! I have:\n\u2022 Magickwoods Exports Pvt Ltd\n\u2022 A-8, Industrial Complex, Tamil Nadu\n\u2022 GSTIN: 33AABCM1234F1Z5\n\nNow, what products or services should I include?")
    doc.add_paragraph()

    # Step 3
    add_step_box(doc, 3, "Provide Product/Service Details", "List each item with quantity and rate per unit.")
    add_chat_bubble(doc, "You", "1. Personalized Executive Essentials Kit (Black) - Qty: 30, Rate: 845\n   Includes: A5 Diary, Pen, Card Holder, Temp Bottle, Customized Box\n2. Shipping charges: 3300", is_user=True)
    add_chat_bubble(doc, "Bot", "Got it! Here's what I have:\n\n1. Executive Essentials Kit \u2014 30 \u00d7 \u20b9845 = \u20b925,350\n2. Shipping: \u20b93,300\n\nWhat GST percentage should I apply? (Default: 18%)")

    doc.add_page_break()

    # Step 4
    add_step_box(doc, 4, "Confirm Tax & Email", "Specify GST percentage and optional email for delivery.")
    add_chat_bubble(doc, "You", "GST is 18%. Email it to purchasing@magickwoods.com", is_user=True)
    add_chat_bubble(doc, "Bot", "Here's your invoice summary:\n\n\u2022 Client: Magickwoods Exports Pvt Ltd\n\u2022 Item: Executive Essentials Kit \u2014 30 \u00d7 \u20b9845 = \u20b925,350\n\u2022 Shipping: \u20b93,300\n\u2022 Subtotal: \u20b928,650\n\u2022 IGST 18%: \u20b94,563\n\u2022 Grand Total: \u20b933,213\n\u2022 Email: purchasing@magickwoods.com\n\nShall I generate this invoice?")
    doc.add_paragraph()

    # Step 5
    add_step_box(doc, 5, "Generate Invoice", "Confirm and receive the PDF.")
    add_chat_bubble(doc, "You", "Yes, generate it", is_user=True)
    add_chat_bubble(doc, "Bot", "\u23f3 Generating your invoice, please wait...")
    add_chat_bubble(doc, "Bot", "\u2705 Invoice ABS/PI/26-27/E093 has been generated and sent!\nEMAIL: Also emailed to purchasing@magickwoods.com\n\n[PDF Document Attached]\n\nNeed any changes? Just tell me what to update.")
    doc.add_paragraph()

    # Step 6
    add_step_box(doc, 6, "Make Corrections (Optional)", "If you need changes, just describe them.")
    add_chat_bubble(doc, "You", "Change the rate of item 1 to 900", is_user=True)
    add_chat_bubble(doc, "Bot", "Updated! Rate changed to \u20b9900.\n\nNew total: 30 \u00d7 \u20b9900 = \u20b927,000 + \u20b93,300 shipping\nIGST 18%: \u20b94,860\nGrand Total: \u20b935,160\n\nShall I regenerate the invoice?")

    doc.add_page_break()

    # ── Page 5: Quick Reference ──
    add_heading(doc, "Quick Reference Commands", level=1)
    doc.add_paragraph()

    # Commands table
    table = doc.add_table(rows=7, cols=2)
    table.style = "Light Shading Accent 1"

    headers = ["What to Say", "What Happens"]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.runs[0].bold = True

    commands = [
        ("Hi / Hello / I need an invoice", "Start a new invoice conversation"),
        ("new invoice / reset / start over", "Clear current data, begin fresh"),
        ("Change the rate to 500", "Modify a field after generation"),
        ("Add another item: Widget, qty 100, rate 50", "Add more line items"),
        ("Email it to xyz@email.com", "Send PDF to an email address"),
        ("Remove shipping charges", "Update specific fields"),
    ]
    for i, (cmd, desc) in enumerate(commands):
        table.rows[i + 1].cells[0].text = cmd
        table.rows[i + 1].cells[1].text = desc

    doc.add_paragraph()

    # ── Tips ──
    add_heading(doc, "Tips for Best Results", level=1)
    tips = [
        "You can provide all details in one message or spread across multiple messages.",
        "The bot remembers context \u2014 you don't need to repeat information.",
        "Use natural language \u2014 no special format required.",
        "For multiple items, number them (1, 2, 3...) for clarity.",
        "Default GST is 18% \u2014 only mention it if different.",
        "Default payment terms: 50% Advance, 50% before dispatch.",
        "IGST applies for inter-state (outside Delhi). CGST+SGST for Delhi clients.",
        "The bot auto-generates invoice numbers in format: ABS/PI/YY-YY/XXXX.",
    ]
    for tip in tips:
        p = doc.add_paragraph(tip, style="List Bullet")
        for run in p.runs:
            run.font.size = Pt(10)

    doc.add_paragraph()

    # ── Sample Invoices ──
    add_heading(doc, "Example: Complete Conversation", level=1)
    doc.add_paragraph()

    conversations = [
        (True, "Hi, I want to create an invoice for Travesla Global Alliance"),
        (False, "Sure! What's their address and GSTIN?"),
        (True, "Delhi based, GSTIN: 06AALCT3016F1ZK. Contact: Mr. Maaviya Qureshi, +91 9082250369"),
        (False, "Got it! What items should I include?"),
        (True, "1. Mouse Pad Printed - 400 qty at Rs 80 each\n2. Metal Pen - 400 qty at Rs 55 each"),
        (False, "Here's the summary:\n\n1. Mouse Pad Printed \u2014 400 \u00d7 \u20b980 = \u20b932,000\n2. Metal Pen \u2014 400 \u00d7 \u20b955 = \u20b922,000\nSubtotal: \u20b954,000\nCGST 9%: \u20b94,860 + SGST 9%: \u20b94,860\nGrand Total: \u20b963,720\n\nConfirm to generate?"),
        (True, "Yes, and email it to maaviya@travesla.com"),
        (False, "\u2705 Invoice ABS/PI/26-27/B7F1 generated!\nEMAIL: Emailed to maaviya@travesla.com\n[PDF Attached]"),
    ]

    for is_user, msg in conversations:
        add_chat_bubble(doc, "You" if is_user else "Bot", msg, is_user=is_user)

    doc.add_paragraph()

    # ── Footer ──
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("ArtBox Business Solutions Pvt Ltd")
    run.bold = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x8B, 0x45, 0x13)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("FF 07, TDI Centre, Near Sarita Vihar, New Delhi 110025 | +918296234368")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

    # ── Save ──
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    docx_path = OUTPUT_DIR / "WhatsApp_Invoice_Bot_Guide.docx"
    doc.save(str(docx_path))

    # Convert to PDF
    pdf_path = docx_path.with_suffix(".pdf")
    if platform.system() == "Windows":
        try:
            from docx2pdf import convert
            convert(str(docx_path), str(pdf_path))
            print(f"PDF saved: {pdf_path}")
            docx_path.unlink()
            return str(pdf_path)
        except ImportError:
            pass

    print(f"DOCX saved: {docx_path}")
    return str(docx_path)


if __name__ == "__main__":
    result = build_guide()
    print(f"Guide created: {result}")
