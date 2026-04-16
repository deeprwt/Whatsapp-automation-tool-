# WhatsApp Invoice Agent (OpenClaw + AI)

AI-powered WhatsApp bot that generates and sends Proforma Invoices, built with **OpenClaw** for agent orchestration and **Claude AI** or **Google Gemini (Free)** for conversation handling.

## Architecture

```
WhatsApp User
    |
OpenClaw (WhatsApp channel - built-in)
    |
AI Model (Claude OR Gemini - switchable)
    |
Skills:
  |-- generate-invoice -> Python script (docxtpl -> PDF)
  |-- send-email -> Python script (SMTP)
    |
PDF sent back via WhatsApp + optionally emailed
```

## AI Provider Options

| Provider | Cost | How to Get Key |
|---|---|---|
| **Google Gemini** (Recommended) | Free (15 req/min) | https://aistudio.google.com/apikey |
| **Anthropic Claude** | Paid (~Rs 2-5/invoice) | https://console.anthropic.com |

## Project Structure

```
whatsap-automation-invoice/
├── SOUL.md                          # Agent personality & behavior
├── openclaw.json                    # OpenClaw configuration
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
├── .env                             # Your config (gitignored)
│
├── skills/
│   ├── generate-invoice/SKILL.md    # Invoice generation skill
│   └── send-email/SKILL.md          # Email sending skill
│
├── scripts/
│   ├── generate_invoice.py          # docxtpl -> PDF conversion
│   ├── send_email.py                # SMTP email sender
│   ├── switch_provider.py           # Switch between Anthropic/Gemini
│   └── create_proforma_template.py  # Regenerate .docx template
│
├── templates/
│   ├── proforma_invoice.docx        # Invoice template with Jinja2 placeholders
│   ├── artbox_logo.jpeg             # Company logo
│   └── TEMPLATE_GUIDE.md            # Placeholder reference
│
└── output/                          # Generated PDFs (gitignored)
```

## Setup

### 1. Install OpenClaw
```bash
npm install -g openclaw
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
pip install docx2pdf    # Windows only
```

### 3. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` and set:
- `AI_PROVIDER=gemini` (or `anthropic`)
- Your API key (Gemini or Anthropic)
- SMTP credentials for email

### 4. Setup OpenClaw
```bash
openclaw setup --non-interactive --accept-risk --workspace .
openclaw channels add --channel whatsapp
```

### 5. Switch AI Provider
```bash
# Switch to Gemini (free)
python scripts/switch_provider.py gemini

# Switch to Anthropic (paid)
python scripts/switch_provider.py anthropic
```

### 6. Start the Bot
```bash
# For Gemini:
export GEMINI_API_KEY="your_key_here"
openclaw gateway run --verbose

# For Anthropic:
export ANTHROPIC_API_KEY="your_key_here"
openclaw gateway run --verbose
```

### 7. Link WhatsApp (first time only)
```bash
openclaw channels login --channel whatsapp
```
Scan the QR code with WhatsApp -> Settings -> Linked Devices.

### 8. Approve Users
When someone messages the bot for the first time, approve them:
```bash
openclaw pairing approve whatsapp <PAIRING_CODE>
```

## Usage

Send a WhatsApp message to the connected number:

1. **"Hi, I need an invoice"** - Start a new invoice
2. Provide client name, address, GSTIN
3. Provide product details (description, qty, rate)
4. Confirm the summary
5. Receive PDF on WhatsApp + email

### Commands
| Message | Action |
|---|---|
| `new invoice` / `reset` | Start fresh |
| `change rate to 500` | Modify after generation |
| `email it to xyz@email.com` | Send via email |

## Tech Stack

| Component | Technology |
|---|---|
| Agent framework | [OpenClaw](https://github.com/openclaw/openclaw) |
| AI model | Google Gemini (Free) / Anthropic Claude (Paid) |
| WhatsApp | OpenClaw built-in (WhatsApp Web) |
| Document generation | docxtpl (Jinja2 in .docx) |
| PDF conversion | docx2pdf (Windows) / LibreOffice (Linux) |
| Email | SMTP |
"# Whatsapp-automation-tool-" 
"# Whatsapp-automation-tool-" 
