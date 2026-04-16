#!/usr/bin/env python3
"""Generate a Proforma Invoice PDF from a JSON data file.

Usage:
    python scripts/generate_invoice.py ./output/invoice_data.json

Reads invoice data from JSON, fills the .docx template, converts to PDF,
and prints the output PDF path to stdout.
"""

import json
import platform
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

from docxtpl import DocxTemplate
from num2words import num2words

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"
OUTPUT_DIR = PROJECT_ROOT / "output"


def amount_to_words(amount: float) -> str:
    """Convert amount to Indian English words."""
    rupees = int(amount)
    paise = round((amount - rupees) * 100)
    words = num2words(rupees, lang="en_IN").title()
    if paise > 0:
        paise_words = num2words(paise, lang="en_IN").title()
        return f"INR {words} and {paise_words} Paise Only"
    return f"INR {words} Only"


def format_indian_number(num: float) -> str:
    """Format number in Indian style: 1,25,000."""
    if num == int(num):
        num_str = str(int(num))
    else:
        num_str = f"{num:.2f}"

    parts = num_str.split(".")
    integer_part = parts[0]
    decimal_part = parts[1] if len(parts) > 1 else None

    if len(integer_part) <= 3:
        formatted = integer_part
    else:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]
        groups = []
        while remaining:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]
        formatted = ",".join(groups) + "," + last_three

    return f"{formatted}.{decimal_part}" if decimal_part else formatted


def generate_invoice_number() -> str:
    """Generate unique invoice number: ABS/PI/YY-YY/XXXX."""
    now = datetime.now()
    fy_start = now.year if now.month >= 4 else now.year - 1
    fy_end = fy_start + 1
    fy = f"{fy_start % 100:02d}-{fy_end % 100:02d}"
    seq = uuid.uuid4().hex[:4].upper()
    return f"ABS/PI/{fy}/{seq}"


def convert_to_pdf(docx_path: Path) -> Path:
    """Convert .docx to .pdf."""
    pdf_path = docx_path.with_suffix(".pdf")

    if platform.system() == "Windows":
        try:
            from docx2pdf import convert
            convert(str(docx_path), str(pdf_path))
            return pdf_path
        except ImportError:
            pass

    # LibreOffice headless fallback
    subprocess.run(
        ["libreoffice", "--headless", "--convert-to", "pdf",
         "--outdir", str(docx_path.parent), str(docx_path)],
        check=True, capture_output=True, timeout=60,
    )
    return pdf_path


def main(json_path: str) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Find template
    template_file = TEMPLATE_DIR / "proforma_invoice.docx"
    if not template_file.exists():
        print(f"ERROR: Template not found at {template_file}", file=sys.stderr)
        sys.exit(1)

    doc = DocxTemplate(str(template_file))

    # Process line items
    line_items = data.get("line_items", [])
    processed_items = []
    subtotal = 0
    tax_total = 0

    for i, item in enumerate(line_items):
        qty = int(item["quantity"])
        rate = float(item["rate"])
        tax_pct = float(item.get("tax_percent", 18))
        amount = qty * rate
        tax_amt = amount * tax_pct / 100

        subtotal += amount
        tax_total += tax_amt

        processed_items.append({
            "sl_no": i + 1,
            "description": item["description"],
            "hsn_sac": item.get("hsn_sac", ""),
            "quantity": qty,
            "unit": item.get("unit", "No"),
            "rate": format_indian_number(rate),
            "amount": format_indian_number(amount),
            "tax_percent": tax_pct,
            "tax_amount": format_indian_number(tax_amt),
        })

    shipping = float(data.get("shipping_charge", 0))
    subtotal += shipping
    grand_total = subtotal + tax_total

    invoice_number = generate_invoice_number()
    invoice_date = datetime.now().strftime("%d-%b-%y")

    # Determine tax type (IGST if inter-state)
    client_state = data.get("client_state", "").lower()
    is_igst = bool(client_state and client_state != "delhi")

    # Tax breakdown
    tax_rate = 18  # default
    if processed_items:
        tax_rate = processed_items[0].get("tax_percent", 18)
    half_tax_rate = tax_rate / 2

    # Tax summary for HSN table
    taxable_amount = subtotal - shipping
    tax_details = [{
        "hsn_sac": item.get("hsn_sac", "") or "",
        "taxable_value": format_indian_number(int(item["quantity"]) * float(item["rate"])),
        "tax_rate": item.get("tax_percent", 18),
        "tax_amount": format_indian_number(
            int(item["quantity"]) * float(item["rate"]) * float(item.get("tax_percent", 18)) / 100
        ),
    } for item in line_items]

    # Template context — matches all 47 placeholders in the template
    context = {
        # Header
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "payment_terms": data.get("payment_terms", "50% Advance and 50% before dispatch"),
        "delivery_terms": data.get("delivery_terms", "5-7 working days after confirmation/PO\nNo Refund once order is placed"),
        "delivery_note": "",
        "reference_no": "",
        "other_references": "",
        "dispatch_through": "",
        "destination": "",
        # Company (seller)
        "company_name": "ArtBox Business Solutions Pvt Ltd",
        "company_address": "FF 07, TDI Centre, Near Sarita Vihar, New Delhi 110025",
        "company_gstin": "07AAWCA7854M1ZP",
        "company_pan": "AAWCA7854M",
        "company_state": "Delhi",
        "company_state_code": "07",
        "company_cin": "U92100KA2022PTC159717",
        "company_bank_name": "Axis Bank",
        "company_bank_account": "921020031278487",
        "company_bank_ifsc": "UTIB0000009",
        "company_bank_branch": "BANGALORE",
        # Client / Consignee (ship to)
        "client_name": data.get("client_name", ""),
        "client_address": data.get("client_address", ""),
        "client_state": data.get("client_state", ""),
        "client_state_code": data.get("client_state_code", ""),
        # Buyer (bill to) — same as client unless specified
        "buyer_name": data.get("buyer_name", data.get("client_name", "")),
        "buyer_address": data.get("buyer_address", data.get("client_address", "")),
        "buyer_gstin": data.get("client_gstin", ""),
        "buyer_state": data.get("buyer_state", data.get("client_state", "")),
        "buyer_state_code": data.get("buyer_state_code", data.get("client_state_code", "")),
        # Items
        "line_items": processed_items,
        # Shipping
        "shipping_charge": format_indian_number(shipping) if shipping else "0",
        # Totals
        "subtotal": format_indian_number(subtotal),
        "tax_total": format_indian_number(tax_total),
        "grand_total": format_indian_number(grand_total),
        "round_off": "0.00",
        "amount_in_words": amount_to_words(grand_total),
        "tax_amount_in_words": amount_to_words(tax_total),
        # Tax
        "is_igst": is_igst,
        "tax_rate": f"{tax_rate}%",
        "cgst_rate": f"{half_tax_rate}%",
        "sgst_rate": f"{half_tax_rate}%",
        # Tax summary table
        "tax_details": tax_details,
        "tax_summary_taxable": format_indian_number(taxable_amount),
        "tax_summary_igst": format_indian_number(tax_total) if is_igst else "0",
        "tax_summary_cgst": format_indian_number(tax_total / 2) if not is_igst else "0",
        "tax_summary_sgst": format_indian_number(tax_total / 2) if not is_igst else "0",
        "tax_summary_total": format_indian_number(tax_total),
    }

    doc.render(context)

    # Save .docx
    filename = f"{invoice_number.replace('/', '_')}_{uuid.uuid4().hex[:6]}"
    docx_path = OUTPUT_DIR / f"{filename}.docx"
    doc.save(str(docx_path))

    # Convert to PDF
    pdf_path = convert_to_pdf(docx_path)

    # Clean up .docx
    try:
        docx_path.unlink()
    except Exception:
        pass

    # Output: print PDF path and invoice number for the caller
    print(json.dumps({
        "pdf_path": str(pdf_path),
        "invoice_number": invoice_number,
        "grand_total": grand_total,
    }))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python generate_invoice.py <invoice_data.json>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1])
