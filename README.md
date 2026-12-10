# 🔗 Sheets & Workflow Bridge MCP

**A lightweight Model Context Protocol (MCP) server that connects AI agents to a live Google Sheets CRM and n8n automation webhooks.**

An agent can read your pipeline, add a validated lead, and fire an email or WhatsApp follow-up — without you copying rows or opening another tab.

Built with **Python**, **FastMCP** and the **Google Sheets API**.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Google Sheets](https://img.shields.io/badge/Google_Sheets-API-34A853?style=flat&logo=googlesheets&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-webhooks-EA4B71?style=flat&logo=n8n&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat)

---

## Why this exists

A spreadsheet is where most small businesses actually keep their leads, and n8n is where the follow-up automation lives. Both are perfectly good systems — what was missing was a way for an AI agent to work with them safely.

This server is that bridge. It gives the agent three narrow tools instead of a full spreadsheet API, so it can only do what you would want it to do.

## Features

| Feature | Detail |
|---|---|
| **Live Google Sheets CRM** | `get_leads` filters by status; `add_lead` appends a new row **after checking the email does not already exist** |
| **n8n webhook actions** | `trigger_followup_workflow` fires an async HTTP call to your n8n webhook for instant email or WhatsApp follow-up |
| **Service-account auth** | Authenticates with a Google Cloud service account — no personal Google password anywhere in the code |
| **Offline test suite** | Fully mocked `pytest` tests, so CI needs no Google credentials |
| **GitHub Actions CI** | Tests run on every push |

## Tools

| Tool | Description |
|---|---|
| `get_leads(status=None)` | Returns leads as a formatted string, optionally filtered by status (e.g. `New`, `Contacted`, `Won`) |
| `add_lead(name, email, interest, status="New")` | Appends a validated lead; rejects an email that is already in the sheet |
| `trigger_followup_workflow(...)` | POSTs to your n8n webhook to start a follow-up automation |

## Setup

### 1. Prepare the sheet

Create a Google Sheet named `Client_Leads_2026` with these row-1 headers:

```
Name | Email | Interest | Status
```

Share it, with **Editor** access, to the service-account email from your Google Cloud project.

### 2. Install and run

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # fill in your service-account JSON path and n8n webhook URL
pytest -v
python server.py
```

### 3. Connect your AI agent

```json
{
  "mcpServers": {
    "sheets-bridge": {
      "url": "http://localhost:8001/mcp"
    }
  }
}
```

## Example: what the agent does

> **You:** "Add Sara Khan (sara@example.com) as a new lead interested in the AI automation setup, then start the follow-up."
>
> **Agent:** calls `add_lead` → confirms the row was written → calls `trigger_followup_workflow` → reports back that both steps completed.

## Project structure

```
sheets-bridge-mcp/
├── server.py           # FastMCP server and Google Sheets client
├── tests/              # mocked pytest suite
├── requirements.txt
├── pytest.ini
├── .env.example
└── .github/workflows/  # CI
```

## Notes and limits

- The sheet must exist with the exact headers above; the server does not create it.
- `add_lead` checks for a duplicate email before writing, but it is not a transaction — for high-volume use, move the dedupe into the sheet itself.

## License

MIT

---

Built by [Ali Murad](https://github.com/alimurad-dev) — Python & AI developer, Lahore, Pakistan.
