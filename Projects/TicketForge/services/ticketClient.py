import os
import requests
from requests.auth import HTTPBasicAuth


JIRA_BASE_URL = os.environ.get("JIRA_BASE_URL", "https://pranjalimh.atlassian.net")
JIRA_EMAIL = os.environ.get("JIRA_EMAIL", "pranjalimh@gmail.com")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN", "ATATT3xFfGF0gbcsj4WZqnFktlkaqF7wXWJQS4hYx3OvfCimYZlPIth4X6mK92lHa1RZ3S0w2KvBTIetv9LE1501cEXZN35UMS9gP1k34VpwDvsJ1jXbenhXs1O217ei_hW0hJiOVjsdjOihQJwt57p2MSE8_pA-4Sn7h7z9QSeH28QpjBkBWko=BF3BAAA7")
JIRA_PROJECT_KEY = os.environ.get("JIRA_PROJECT_KEY", "CUS")

# extracted_json = {
#         "summary": "Customer unable to export monthly invoice PDF",
#         "description": "User reported a 500 error when clicking Export PDF on the billing page.",
#         "issue_type": "Task",
#         "sender": "customer@example.com",
#         "priority_hint": "High",
#         "labels": ["email-triage", "billing"],
#     }

def convert_to_jira_params(ticket: dict) -> dict:
    jiraParams = {}
    amount_str = f"{ticket.refund_amount:.2f}" if ticket.refund_amount is not None else "N/A"
    description = f"{ticket.summary}: {ticket.order_id}: {amount_str}"
    jiraParams = {
        "summary" : ticket.summary,
        "description" : description,
        "issue_type" : "Story",
        "sender" : ticket.customer.email,
        "priority_hint" : ticket.urgency,
        "labels" : ticket.category
    }
    return jiraParams

def build_adf_description(ticket_data: dict) -> dict:
    """Convert key-value pairs from a JSON dict into Atlassian Document Format (ADF)."""
    paragraphs = []

    main_desc = ticket_data.get("description")
    if main_desc:
        paragraphs.append({
            "type": "paragraph",
            "content": [{"type": "text", "text": str(main_desc)}],
        })

    # Append extra JSON keys/values so structured metadata isn't lost
    reserved_keys = {"summary", "description", "issue_type", "issuetype", "labels"}
    for key, value in ticket_data.items():
        if key in reserved_keys or value is None:
            continue
        paragraphs.append({
            "type": "paragraph",
            "content": [
                {"type": "text", "text": f"{key}: ", "marks": [{"type": "strong"}]},
                {"type": "text", "text": str(value)},
            ],
        })

    if not paragraphs:
        paragraphs.append({
            "type": "paragraph",
            "content": [{"type": "text", "text": "Created automatically from JSON payload."}],
        })

    return {
        "type": "doc",
        "version": 1,
        "content": paragraphs,
    }

def create_jira_ticket(
    ticket_data: dict,
    base_url: str = JIRA_BASE_URL,
    email: str = JIRA_EMAIL,
    api_token: str = JIRA_API_TOKEN,
    project_key: str = JIRA_PROJECT_KEY
) -> dict:
    url = f"{base_url.rstrip('/')}/rest/api/3/issue"
    auth = HTTPBasicAuth(email, api_token)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    summary = str(ticket_data.get("summary") or ticket_data.get("subject") or "New Ticket")[:255]
    issue_type = ticket_data.get("issue_type") or ticket_data.get("issuetype") or "Task"

    fields = {
        "project": {"key": project_key},
        "summary": summary,
        "description": build_adf_description(ticket_data),
        "issuetype": {"name": issue_type},
    }

    if isinstance(ticket_data.get("labels"), list):
        fields["labels"] = [str(lbl).replace(" ", "_") for lbl in ticket_data["labels"]]

    payload = {"fields": fields}

    response = requests.post(url, json=payload, headers=headers, auth=auth, timeout=30)
    response.raise_for_status()
    return response.json()