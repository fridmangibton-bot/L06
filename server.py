"""gmail-calendar MCP server (stdio). Exposes six tools; none sends or deletes."""

import calendar_tools
import gmail_tools
from google_auth import friendly_error
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("gmail-calendar")


def _run(fn, *args):
    try:
        return fn(*args)
    except Exception as exc:  # report a safe message, never secrets
        raise RuntimeError(friendly_error(exc)) from None


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> list[dict]:
    """Search Gmail with a Gmail query (e.g. 'from:bob is:unread'). Returns id, sender, subject, date, snippet."""
    return _run(gmail_tools.search_emails, query, max_results)


@mcp.tool()
def read_email(message_id: str) -> dict:
    """Read one email by its message id (from search_emails): headers and plain-text body."""
    return _run(gmail_tools.read_email, message_id)


@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> dict:
    """Create a Gmail DRAFT only. It is never sent."""
    return _run(gmail_tools.create_draft, to, subject, body)


@mcp.tool()
def list_events(days_ahead: int = 7) -> list[dict]:
    """List upcoming events on the primary calendar for the next N days (Asia/Jerusalem)."""
    return _run(calendar_tools.list_events, days_ahead)


@mcp.tool()
def find_free_slots(date: str, duration_minutes: int) -> list[dict]:
    """Find free slots of at least duration_minutes on a date (YYYY-MM-DD), 09:00-18:00 Asia/Jerusalem."""
    return _run(calendar_tools.find_free_slots, date, duration_minutes)


@mcp.tool()
def create_event(title: str, start: str, end: str, description: str = "") -> dict:
    """Create a calendar event. start/end are ISO 8601, e.g. 2026-12-01T14:00 (Asia/Jerusalem if no offset)."""
    return _run(calendar_tools.create_event, title, start, end, description)


if __name__ == "__main__":
    mcp.run(transport="stdio")
