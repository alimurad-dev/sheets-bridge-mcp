import os
import json
import httpx
import gspread
from google.oauth2.service_account import Credentials
from fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP(
    name="Sheets & Workflow Bridge MCP",
    instructions=(
        "You manage a live Google Sheets CRM and can trigger n8n follow-up "
        "workflows. Always check existing leads before adding duplicates."
    ),
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]


def get_worksheet():
    creds_path = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
    sheet_name = os.getenv("GOOGLE_SHEET_NAME", "Client_Leads_2026")
    creds = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open(sheet_name).sheet1


@mcp.tool()
def get_leads(status: str | None = None) -> str:
    """Fetch rows from the Google Sheets CRM, optionally filtered by Status (e.g., Hot, Warm, New)."""
    ws = get_worksheet()
    records = ws.get_all_records()

    if status:
        target = status.strip().lower()
        records = [
            r for r in records if str(r.get("Status", "")).strip().lower() == target
        ]

    if not records:
        return "No matching leads found in Google Sheets."
    return json.dumps(records[:30], indent=2)


@mcp.tool()
def add_lead(name: str, email: str, interest: str, status: str = "New") -> str:
    """Append a new customer lead row to Google Sheets after checking for duplicate emails."""
    if "@" not in email:
        return "Invalid email address provided."

    ws = get_worksheet()
    existing = ws.get_all_records()
    if any(str(r.get("Email", "")).strip().lower() == email.strip().lower() for r in existing):
        return f"Lead with email '{email}' already exists in the sheet."

    ws.append_row([name.strip(), email.strip(), interest.strip(), status.strip()])
    return f"Added lead '{name}' ({email}) with status '{status}'."


@mcp.tool()
async def trigger_followup_workflow(
    email: str, customer_name: str, custom_message: str
) -> str:
    """Trigger an external n8n webhook to send an instant email or WhatsApp follow-up."""
    webhook_url = os.getenv("N8N_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return "N8N_WEBHOOK_URL is not configured."

    payload = {
        "email": email.strip(),
        "customer_name": customer_name.strip(),
        "message": custom_message.strip(),
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(webhook_url, json=payload)
        response.raise_for_status()

    return f"Triggered n8n follow-up workflow for {customer_name} ({email})."


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8001)
