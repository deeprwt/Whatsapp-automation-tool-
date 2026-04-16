#!/usr/bin/env python3
"""Send an invoice PDF as an email attachment.

Usage:
    python scripts/send_email.py <to_email> <invoice_number> <client_name> <pdf_path>
"""

import os
import smtplib
import sys
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def send_email(to_email: str, invoice_number: str, client_name: str, pdf_path: str) -> None:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_password = os.getenv("SMTP_PASSWORD", "")
    from_email = os.getenv("FROM_EMAIL", smtp_user)
    from_name = os.getenv("FROM_NAME", "ArtBox Business Solutions")

    if not smtp_user or not smtp_password:
        print("ERROR: SMTP credentials not configured in .env", file=sys.stderr)
        sys.exit(1)

    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        print(f"ERROR: PDF not found at {pdf_path}", file=sys.stderr)
        sys.exit(1)

    msg = MIMEMultipart()
    msg["From"] = f"{from_name} <{from_email}>"
    msg["To"] = to_email
    msg["Subject"] = f"Proforma Invoice {invoice_number} - {from_name}"

    body = f"""Dear {client_name},

Please find attached the Proforma Invoice {invoice_number} from {from_name}.

Payment Terms: 50% Advance and 50% before dispatch.

If you have any questions, please don't hesitate to reach out.

Best regards,
{from_name}
"""
    msg.attach(MIMEText(body, "plain"))

    with open(pdf_file, "rb") as f:
        attachment = MIMEApplication(f.read(), _subtype="pdf")
        attachment.add_header(
            "Content-Disposition", "attachment",
            filename=f"Proforma_Invoice_{invoice_number.replace('/', '_')}.pdf",
        )
        msg.attach(attachment)

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)

    print(f"Email sent to {to_email}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage: python send_email.py <to_email> <invoice_number> <client_name> <pdf_path>",
              file=sys.stderr)
        sys.exit(1)

    send_email(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
