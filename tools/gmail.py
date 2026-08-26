from __future__ import annotations

import base64
import json
from email.mime.text import MIMEText

from agents.decorators import tool
from googleapiclient.discovery import build

from activity_log import log_action
from tools.google_auth import get_google_credentials


def _service():
    return build("gmail", "v1", credentials=get_google_credentials(), cache_discovery=False)


def _header(headers: list[dict], name: str) -> str:
    for header in headers:
        if header.get("name", "").lower() == name.lower():
            return header.get("value", "")
    return ""


def _extract_plain_text(payload: dict) -> str:
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

    for part in payload.get("parts", []) or []:
        text = _extract_plain_text(part)
        if text:
            return text
    return ""


@tool
def gmail_list_messages(query: str = "", max_results: int = 10) -> str:
    """List recent Gmail messages (subject, sender, date, snippet). Optional Gmail search query."""
    service = _service()
    response = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    items = []
    for entry in response.get("messages", []):
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=entry["id"], format="metadata", metadataHeaders=["From", "Subject", "Date"])
            .execute()
        )
        headers = msg.get("payload", {}).get("headers", [])
        items.append(
            {
                "id": msg["id"],
                "from": _header(headers, "From"),
                "subject": _header(headers, "Subject"),
                "date": _header(headers, "Date"),
                "snippet": msg.get("snippet", ""),
            }
        )
    log_action("gmail_list_messages", query=query, count=len(items))
    return json.dumps(items, ensure_ascii=False)


@tool
def gmail_read_message(message_id: str) -> str:
    """Read the full plain-text body of a Gmail message by id."""
    service = _service()
    msg = service.users().messages().get(userId="me", id=message_id, format="full").execute()
    headers = msg.get("payload", {}).get("headers", [])
    body = _extract_plain_text(msg.get("payload", {})) or msg.get("snippet", "")
    result = {
        "id": message_id,
        "from": _header(headers, "From"),
        "to": _header(headers, "To"),
        "subject": _header(headers, "Subject"),
        "date": _header(headers, "Date"),
        "body": body,
    }
    log_action("gmail_read_message", message_id=message_id)
    return json.dumps(result, ensure_ascii=False)


@tool(needs_approval=True)
def gmail_send_message(to: str, subject: str, body: str) -> str:
    """Send an email from the user's Gmail account. Requires approval."""
    service = _service()
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    log_action("gmail_send_message", to=to, subject=subject, message_id=sent.get("id"))
    return f"Email sent to {to} (id: {sent.get('id')})"
