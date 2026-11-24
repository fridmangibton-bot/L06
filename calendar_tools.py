"""Google Calendar helpers (primary calendar, Asia/Jerusalem). No delete/update."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from google_auth import TIMEZONE, service

TZ = ZoneInfo(TIMEZONE)
WORK_START_HOUR = 9
WORK_END_HOUR = 18


def _parse(value: str) -> datetime:
    """Parse an ISO datetime; naive values are treated as Asia/Jerusalem."""
    dt = datetime.fromisoformat(value)
    return dt if dt.tzinfo else dt.replace(tzinfo=TZ)


def _list(start: datetime, end: datetime) -> list[dict]:
    resp = service("calendar", "v3").events().list(
        calendarId="primary", timeMin=start.isoformat(), timeMax=end.isoformat(),
        singleEvents=True, orderBy="startTime", timeZone=TIMEZONE, maxResults=100,
    ).execute()
    return resp.get("items", [])


def list_events(days_ahead: int = 7) -> list[dict]:
    now = datetime.now(TZ)
    days_ahead = max(1, min(int(days_ahead), 90))
    events = _list(now, now + timedelta(days=days_ahead))
    return [
        {
            "id": e["id"],
            "title": e.get("summary", "(no title)"),
            "start": e["start"].get("dateTime", e["start"].get("date")),
            "end": e["end"].get("dateTime", e["end"].get("date")),
            "location": e.get("location", ""),
        }
        for e in events
    ]


def find_free_slots(date: str, duration_minutes: int) -> list[dict]:
    """Free gaps of at least duration_minutes between 09:00 and 18:00 on `date`."""
    duration = timedelta(minutes=int(duration_minutes))
    day = datetime.fromisoformat(date).date()
    day_start = datetime(day.year, day.month, day.day, WORK_START_HOUR, tzinfo=TZ)
    day_end = datetime(day.year, day.month, day.day, WORK_END_HOUR, tzinfo=TZ)

    busy = []
    for e in _list(day_start, day_end):
        if e.get("transparency") == "transparent" or "dateTime" not in e["start"]:
            continue  # skip "free" and all-day events
        busy.append((_parse(e["start"]["dateTime"]), _parse(e["end"]["dateTime"])))

    slots, cursor = [], day_start
    for start, end in sorted(busy):
        if start - cursor >= duration:
            slots.append({"start": cursor.isoformat(), "end": start.isoformat()})
        cursor = max(cursor, end)
    if day_end - cursor >= duration:
        slots.append({"start": cursor.isoformat(), "end": day_end.isoformat()})
    return slots


def create_event(title: str, start: str, end: str, description: str = "") -> dict:
    body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": _parse(start).isoformat(), "timeZone": TIMEZONE},
        "end": {"dateTime": _parse(end).isoformat(), "timeZone": TIMEZONE},
    }
    created = service("calendar", "v3").events().insert(
        calendarId="primary", body=body
    ).execute()
    return {"event_id": created["id"], "link": created.get("htmlLink", "")}
