---
name: send-email
description: Send the generated invoice PDF to a specified email address
version: 1.0.0
triggers:
  - send email
  - email invoice
  - mail the invoice
inputs:
  - name: to_email
    type: string
    required: true
    description: Recipient email address
  - name: invoice_number
    type: string
    required: true
    description: Invoice number for the subject line
  - name: client_name
    type: string
    required: true
    description: Client name for the email greeting
  - name: pdf_path
    type: string
    required: true
    description: Path to the PDF file to attach
---

# Send Invoice Email

This skill sends the generated invoice PDF as an email attachment.

## Steps

1. **Validate the email address**: Ensure it contains `@` and a domain.

2. **Run the email sender script**:

```bash
python scripts/send_email.py "{{to_email}}" "{{invoice_number}}" "{{client_name}}" "{{pdf_path}}"
```

3. **Confirm to the user**: Tell them the invoice has been emailed to the specified address.

## Error Handling

- If email sending fails, inform the user and suggest they check the email address or try again.
- The PDF file must exist at the specified path.
