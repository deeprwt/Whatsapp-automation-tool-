# Proforma Invoice Template Placeholders

Open your existing `.docx` invoice template in Word and replace dynamic values with these Jinja2 placeholders, then save as `templates/proforma_invoice.docx`.

## Header
| Placeholder | Example |
|---|---|
| `{{ invoice_number }}` | ABS/PI/25-26/A3F2 |
| `{{ invoice_date }}` | 03-Nov-25 |
| `{{ payment_terms }}` | 50% Advance and 50% before dispatch |
| `{{ delivery_terms }}` | 5-7 working days after confirmation/PO |

## Seller (auto-filled from script)
| Placeholder | Value |
|---|---|
| `{{ company_name }}` | ArtBox Business Solutions Pvt Ltd |
| `{{ company_address }}` | FF 07, TDI Centre, Near Sarita Vihar, New Delhi 110025 |
| `{{ company_gstin }}` | 07AAWCA7854M1ZP |
| `{{ company_pan }}` | AAWCA7854M |
| `{{ company_state }}` / `{{ company_state_code }}` | Delhi / 07 |
| `{{ company_cin }}` | U92100KA2022PTC159717 |
| `{{ company_bank_name }}` | Axis Bank |
| `{{ company_bank_account }}` | 921020031278487 |
| `{{ company_bank_ifsc }}` | UTIB0000009 |

## Client (buyer)
| Placeholder | Description |
|---|---|
| `{{ client_name }}` | Client company name |
| `{{ client_address }}` | Client billing address |
| `{{ client_gstin }}` | Client GSTIN |
| `{{ client_state }}` | Client state |
| `{{ client_contact_person }}` | Contact person name |

## Line Items (inside a table row)
```
{% for item in line_items %}
{{ item.sl_no }}  {{ item.description }}  {{ item.hsn_sac }}  {{ item.quantity }}  {{ item.rate }}  {{ item.unit }}  {{ item.amount }}
{% endfor %}
```

## Totals
| Placeholder | Description |
|---|---|
| `{{ subtotal }}` | Subtotal before tax |
| `{{ tax_total }}` | Total tax amount |
| `{{ grand_total }}` | Grand total |
| `{{ amount_in_words }}` | Grand total in words |
| `{{ total_quantity }}` | Sum of all quantities |

## Tax (conditional)
```
{% if is_igst %}
  Output IGST: {{ tax_total }}
{% endif %}
```
