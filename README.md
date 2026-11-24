# gmail-calendar MCP server

A Python MCP server (official SDK, FastMCP, stdio transport) for Gmail and Google Calendar.
Time zone: Asia/Jerusalem. It can read mail, create **drafts only**, and read/create calendar
events. It has no tool that sends or deletes anything.

## Tools

| Tool | What it does |
|---|---|
| `search_emails(query, max_results)` | Search Gmail, return id/from/subject/date/snippet |
| `read_email(message_id)` | Read one email (headers + plain-text body) |
| `create_draft(to, subject, body)` | Create a draft (never sent) |
| `list_events(days_ahead)` | Upcoming events on the primary calendar |
| `find_free_slots(date, duration_minutes)` | Free gaps 09:00-18:00 on a date |
| `create_event(title, start, end, description)` | Create a calendar event |

## Credentials

The server reuses the existing Google `token.json`, located in the folder named by the
environment variable `GOOGLE_PRIVATE_DIR` (e.g. `C:\my-private`). Files are never copied into
this project, secrets are never printed, and the server never opens a browser. If the token
expires it is refreshed in place; if it cannot be refreshed the tool returns an error.

**Scopes.** The server uses whatever scopes the token already has. The token from last week
has `gmail.compose` and `calendar.events`, which cover `create_draft`, `list_events`,
`find_free_slots` and `create_event`. `search_emails` and `read_email` need the
`gmail.readonly` scope and will return a permission error until the token includes it.
To add it, run the included `authorize.py` yourself (it opens a browser, so it is kept separate
from the server):

```powershell
$env:GOOGLE_PRIVATE_DIR = "C:\my-private"
uv run authorize.py
```

It requests `gmail.compose`, `gmail.readonly` and `calendar.events`, reads the client secret
from `GOOGLE_PRIVATE_DIR`, and replaces `token.json` there. Nothing secret is printed.

## Run

```powershell
$env:GOOGLE_PRIVATE_DIR = "C:\my-private"
uv sync
uv run server.py
```

Test with the MCP inspector: `uv run mcp dev server.py`

## Use with Claude Code

```powershell
claude mcp add gmail-calendar --env GOOGLE_PRIVATE_DIR=C:\my-private -- uv run --directory C:\Users\User\AI-Course\L06 server.py
```

## Files

- `server.py` - tool definitions
- `gmail_tools.py`, `calendar_tools.py` - API logic
- `google_auth.py` - token loading and safe error messages
