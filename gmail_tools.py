"""Gmail helpers: search, read, and create drafts. Nothing here sends or deletes."""

import base64
from email.message import EmailMessage

from google_auth import service


def _header(headers: list[dict], name: str) -> str:
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def search_emails(query: str, max_results: int = 10) -> list[dict]:
    gmail = service("gmail", "v1")
    max_results = max(1, min(int(max_results), 50))
    resp = gmail.users().messages().list(
        userId="me", q=query, maxResults=max_results
    ).execute()
    results = []
    for item in resp.get("messages", []):
        msg = gmail.users().messages().get(
            userId="me", id=item["id"], format="metadata",
            metadataHeaders=["From", "To", "Subject", "Date"],
        ).execute()
        headers = msg.get("payload", {}).get("headers", [])
        results.append({
            "id": msg["id"],
            "from": _header(headers, "From"),
            "subject": _header(headers, "Subject"),
            "date": _header(headers, "Date"),
            "snippet": msg.get("snippet", ""),
        })
    return results


def _decode(data: str) -> str:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode(
        "utf-8", errors="replace"
    )


def _find_text(payload: dict) -> str:
    """Prefer text/plain; fall back to the first text part found."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return _decode(payload["body"]["data"])
    for part in payload.get("parts", []) or []:
        text = _find_text(part)
        if text:
            return text
    if payload.get("body", {}).get("data"):
        return _decode(payload["body"]["data"])
    return ""


def read_email(message_id: str) -> dict:
    gmail = service("gmail", "v1")
    msg = gmail.users().messages().get(
        userId="me", id=message_id, format="full"
    ).execute()
    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    return {
        "id": msg["id"],
        "from": _header(headers, "From"),
        "to": _header(headers, "To"),
        "subject": _header(headers, "Subject"),
        "date": _header(headers, "Date"),
        "body": _find_text(payload),
    }


def create_draft(to: str, subject: str, body: str) -> dict:
    gmail = service("gmail", "v1")
    msg = EmailMessage()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = gmail.users().drafts().create(
        userId="me", body={"message": {"raw": raw}}
    ).execute()
    return {"draft_id": draft["id"], "status": "Draft created. Nothing was sent."}
