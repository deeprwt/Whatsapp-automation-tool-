---
name: generate-invoice
description: Generate a Proforma Invoice PDF from collected client and product data
version: 1.0.0
triggers:
  - generate invoice
  - create invoice
  - make PI
  - generate PI
inputs:
  - name: client_name
    type: string
    required: true
    description: Client/buyer company name
  - name: client_address
    type: string
    required: true
    description: Client billing and shipping address
  - name: client_gstin
    type: string
    required: false
    description: Client GSTIN number
  - name: client_state
    type: string
    required: false
    description: Client state name
  - name: client_contact_person
    type: string
    required: false
    description: Client contact person name
  - name: client_contact_phone
    type: string
    required: false
    description: Client contact phone
  - name: line_items
    type: json
    required: true
    description: >
      JSON array of line items. Each item: 
      {"description": "...", "quantity": N, "rate": N, "tax_percent": 18, "hsn_sac": "...", "unit": "No"}
  - name: shipping_charge
    type: number
    required: false
    description: Shipping charges (default 0)
  - name: payment_terms
    type: string
    required: false
    description: Payment terms (default "50% Advance and 50% before dispatch")
  - name: delivery_terms
    type: string
    required: false
    description: Delivery terms (default "5-7 working days after confirmation/PO")
---

# Generate Proforma Invoice

This skill generates a Proforma Invoice PDF using the collected data.

## Steps

1. **Validate inputs**: Ensure `client_name`, `client_address`, and `line_items` are provided. Each line item must have `description`, `quantity` (positive integer), and `rate` (positive number).

2. **Prepare the data file**: Write all invoice data as a JSON file to `./output/invoice_data.json` using the shell tool:

```bash
cat > ./output/invoice_data.json << 'JSONEOF'
{
  "client_name": "{{client_name}}",
  "client_address": "{{client_address}}",
  "client_gstin": "{{client_gstin}}",
  "client_state": "{{client_state}}",
  "client_contact_person": "{{client_contact_person}}",
  "client_contact_phone": "{{client_contact_phone}}",
  "line_items": {{line_items}},
  "shipping_charge": {{shipping_charge | default: 0}},
  "payment_terms": "{{payment_terms | default: '50% Advance and 50% before dispatch'}}",
  "delivery_terms": "{{delivery_terms | default: '5-7 working days after confirmation/PO'}}"
}
JSONEOF
```

3. **Run the Python invoice generator script**:

```bash
python scripts/generate_invoice.py ./output/invoice_data.json
```

This script will:
- Read the JSON data
- Fill the `.docx` template using `docxtpl`
- Convert to PDF
- Print the output PDF path to stdout

4. **Return the PDF path** to the agent so it can be sent via WhatsApp as a document attachment.

5. **Send the PDF** to the user via WhatsApp using OpenClaw's built-in file sending capability.

6. **Confirm delivery**: Tell the user the invoice has been generated and sent. Include the invoice number. Ask if they need any changes or want to create another invoice.

## Error Handling

- If the Python script fails, inform the user: "Sorry, I couldn't generate the invoice. Please try again."
- If any required field is missing, ask the user for it before proceeding.
- If the template file is not found, inform the user to set up the template first.
