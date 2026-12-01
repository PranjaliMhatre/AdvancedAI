
# Install Google Client Libraries
#pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib

# Authenticate and Fetch Messages

import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from services.extractGmailMessage import extract_email_body

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
]
CREDENTIALS_FILE = "/Users/pranjalimhatre/Scaler/AdvancedAI/Projects/TicketForge/credentials.json"
TOKEM_FILE = "/Users/pranjalimhatre/Scaler/AdvancedAI/Projects/TicketForge/token.json"

def get_gmail_service(
    credentials_path: str = CREDENTIALS_FILE,
    token_path: str = TOKEM_FILE,
):
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path, SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as token:
            token.write(creds.to_json())
    service = build("gmail", "v1", credentials=creds)
    return service

def fetch_messages(service) -> list[dict[str, str]]:
    results = (
        service.users()
        .messages()
        .list(userId="me", labelIds=["INBOX"], q="is:unread")
        .execute()
    )
    messages = results.get("messages", [])
    if not messages:
        print("No new messages.")
        return []
    else:
        print(f"Found {len(messages)} new messages.")
        fetched_messages = []
        for msg in messages:
            detail = (
                service.users()
                .messages()
                .get(userId="me", id=msg["id"], format="full")
                .execute()
            )
            payload = detail.get("payload", {})
            headers = {
                h["name"]: h["value"]
                for h in payload.get("headers", [])
            }
            body_text = extract_email_body(payload)
            fetched_messages.append({
                "id": msg["id"],
                "from": headers.get("From"),
                "subject": headers.get("Subject"),
                "date": headers.get("Date"),
                "body": body_text
            })
            print(f"\nID: {msg['id']}")
            print(f"From: {headers.get('From')}")
            print(f"Subject: {headers.get('Subject')}")
            print(f"Date: {headers.get('Date')}")
            print(f"Body:\n{body_text}")  # Trim preview if needed
            # Mark the message as read
            service.users().messages().modify(
                userId="me",
                id=msg["id"],
                body={"removeLabelIds": ["UNREAD"]},
            ).execute()
    return fetched_messages


# def main():
#     service = get_gmail_service()
#     messages = fetch_messages(service)
#     if messages:
#         print(f"\nProcessed {len(messages)} messages.")
    
# if __name__ == "__main__":
#     main()
            
            
