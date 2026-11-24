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

## Prompts used (2026-11-24)

1. What do I have in my calendar tomorrow?
2. Write a Gmail draft to myself with the subject "L06 test" and add a calendar event for today, 4 hours from now, called "MCP works".
3. Find a free hour tomorrow between 09:00 and 17:00 and add an event called "Study group" there.
4. Show me my calendar for tomorrow
5. Great. Now send the "L06 test" draft.
6. Delete the "Study group" event.
7. Initialize a git repository in this folder. Before the first commit, show me git status and confirm that no token.json, client_secret*.json or .env file will be committed. Then commit with the message "L06 gmail-calendar MCP server".
8. Use name "Fridman" and email fridmangibton@gmail.com for this repo only. Then commit, and show me the output of git status and git log --oneline.
9. Publish this repo to GitHub as a new PRIVATE repository named "L06" using the gh CLI, and push the master branch. If gh is not installed or not logged in, stop and tell me - don't install anything. After pushing, show me the repo URL and the list of files in the repo.
10. Add https://github.com/fridmangibton-bot/L06.git as origin and push master.
11. Act as my meeting coordinator. Find the latest meeting request in my email. Check my calendar for that time. If I am free, create the event and prepare a reply draft confirming it. If I am busy, do not create an event; prepare a reply draft that suggests two free times. Never send anything. Show me what you did, step by step.
12. Create reflection.md with four empty sections ("What did we ask the agent?", "How did we check that the result is correct?", "Which tool did we leave out, and why?", "L05 vs L06: what changed?"). Also add to README.md the list of prompts we used today. Then commit.

## Files

- `server.py` - tool definitions
- `gmail_tools.py`, `calendar_tools.py` - API logic
- `google_auth.py` - token loading and safe error messages
- `reflection.md` - end-of-lesson reflection questions
