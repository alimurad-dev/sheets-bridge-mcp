# Sheets & Workflow Bridge MCP — Google Sheets + n8n Webhooks

A lightweight **Model Context Protocol (MCP)** server built with **Python** and **FastMCP** that connects AI agents (Claude Desktop, Cursor, OpenCode, n8n) directly to a live **Google Sheets CRM** and external **n8n automation webhooks**.

## Features
- **Live Google Sheets CRM Tools:** Filter leads by status (`get_leads`) and append validated new leads with duplicate-email checks (`add_lead`).
- **n8n Webhook Actions:** Trigger instant email or WhatsApp follow-ups (`trigger_followup_workflow`) via async HTTP calls.
- **Offline Pytest Suite & CI:** Fast mocked unit tests (`pytest -v`) and GitHub Actions workflow included.

## Setup & Usage

1. **Google Sheet Setup:**
   Create a Google Sheet named `Client_Leads_2026` with row 1 headers: `Name`, `Email`, `Interest`, `Status`, and share it (Editor access) with your Google Cloud Service Account email.

2. **Install & Run:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   pytest -v
   python server.py
   ```

3. **Connect Your AI Agent:**
   ```json
   {
     "mcpServers": {
       "sheets-bridge": {
         "url": "http://localhost:8001/mcp"
       }
     }
   }
   ```
