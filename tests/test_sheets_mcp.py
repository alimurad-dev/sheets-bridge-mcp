import json
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastmcp import Client

from server import mcp


@pytest.fixture
def mock_worksheet():
    ws = MagicMock()
    ws.get_all_records.return_value = [
        {
            "Name": "Sara Khan",
            "Email": "sara@example.com",
            "Interest": "AI Chatbot",
            "Status": "Hot",
        },
        {
            "Name": "Usman Ali",
            "Email": "usman@example.com",
            "Interest": "Website",
            "Status": "Warm",
        },
    ]
    with patch("server.get_worksheet", return_value=ws):
        yield ws


async def test_get_leads_filtered_by_status(mock_worksheet):
    async with Client(mcp) as client:
        result = await client.call_tool("get_leads", {"status": "hot"})

    leads = json.loads(result.content[0].text)
    assert len(leads) == 1
    assert leads[0]["Name"] == "Sara Khan"
    assert leads[0]["Status"] == "Hot"


async def test_get_leads_no_matches(mock_worksheet):
    async with Client(mcp) as client:
        result = await client.call_tool("get_leads", {"status": "Closed"})

    assert result.content[0].text == "No matching leads found in Google Sheets."


async def test_add_lead_success(mock_worksheet):
    async with Client(mcp) as client:
        result = await client.call_tool(
            "add_lead",
            {
                "name": "Bilal Ahmed",
                "email": "bilal@example.com",
                "interest": "MCP Integration",
                "status": "New",
            },
        )

    assert (
        result.content[0].text
        == "Added lead 'Bilal Ahmed' (bilal@example.com) with status 'New'."
    )
    mock_worksheet.append_row.assert_called_once_with(
        ["Bilal Ahmed", "bilal@example.com", "MCP Integration", "New"]
    )


async def test_add_lead_blocks_duplicate_email(mock_worksheet):
    async with Client(mcp) as client:
        result = await client.call_tool(
            "add_lead",
            {
                "name": "Sara Duplicate",
                "email": "SARA@example.com",
                "interest": "Automation",
            },
        )

    assert "already exists in the sheet" in result.content[0].text
    mock_worksheet.append_row.assert_not_called()


async def test_add_lead_rejects_invalid_email(mock_worksheet):
    async with Client(mcp) as client:
        result = await client.call_tool(
            "add_lead",
            {
                "name": "Invalid User",
                "email": "not-an-email",
                "interest": "Automation",
            },
        )

    assert result.content[0].text == "Invalid email address provided."
    mock_worksheet.append_row.assert_not_called()


async def test_trigger_followup_workflow_posts_to_n8n(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/send-followup")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()

    mock_http_client = AsyncMock()
    mock_http_client.post.return_value = mock_response
    mock_http_client.__aenter__.return_value = mock_http_client
    mock_http_client.__aexit__.return_value = None

    with patch("server.httpx.AsyncClient", return_value=mock_http_client):
        async with Client(mcp) as client:
            result = await client.call_tool(
                "trigger_followup_workflow",
                {
                    "email": "bilal@example.com",
                    "customer_name": "Bilal Ahmed",
                    "custom_message": "Thanks for reaching out about MCP!",
                },
            )

    assert (
        result.content[0].text
        == "Triggered n8n follow-up workflow for Bilal Ahmed (bilal@example.com)."
    )
    mock_http_client.post.assert_awaited_once_with(
        "http://localhost:5678/webhook/send-followup",
        json={
            "email": "bilal@example.com",
            "customer_name": "Bilal Ahmed",
            "message": "Thanks for reaching out about MCP!",
        },
    )


async def test_trigger_followup_workflow_missing_url(monkeypatch):
    monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)

    async with Client(mcp) as client:
        result = await client.call_tool(
            "trigger_followup_workflow",
            {
                "email": "bilal@example.com",
                "customer_name": "Bilal Ahmed",
                "custom_message": "Hello!",
            },
        )

    assert result.content[0].text == "N8N_WEBHOOK_URL is not configured."
