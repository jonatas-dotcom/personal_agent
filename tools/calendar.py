from __future__ import annotations

import json
from datetime import datetime, timezone

from agents.decorators import tool
from googleapiclient.discovery import build

from activity_log import log_action
from tools.google_auth import get_google_credentials


def _service():
    return build("calendar", "v3", credentials=get_google_credentials(), cache_discovery=False)


@tool
def calendar_list_events(time_min: str = "", time_max: str = "", max_results: int = 10) -> str:
    """List upcoming events on the primary Google Calendar. time_min/time_max are RFC3339 timestamps; time_min defaults to now."""
    service = _service()
    time_min = time_min or datetime.now(timezone.utc).isoformat()
    request = service.events().list(
        calendarId="primary",
        timeMin=time_min,
        timeMax=time_max or None,
        maxResults=max_results,
        singleEvents=True,
        orderBy="startTime",
    )
    response = request.execute()
    items = [
        {
            "id": event["id"],
            "summary": event.get("summary", "(sem título)"),
            "start": event.get("start", {}).get("dateTime") or event.get("start", {}).get("date"),
            "end": event.get("end", {}).get("dateTime") or event.get("end", {}).get("date"),
            "location": event.get("location", ""),
        }
        for event in response.get("items", [])
    ]
    log_action("calendar_list_events", time_min=time_min, time_max=time_max, count=len(items))
    return json.dumps(items, ensure_ascii=False)


@tool(needs_approval=True)
def calendar_create_event(
    summary: str,
    start: str,
    end: str,
    description: str = "",
    attendees: list[str] | None = None,
) -> str:
    """Create an event on the primary Google Calendar. start/end are RFC3339 timestamps. Requires approval."""
    service = _service()
    body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": start},
        "end": {"dateTime": end},
    }
    if attendees:
        body["attendees"] = [{"email": email} for email in attendees]

    event = service.events().insert(calendarId="primary", body=body).execute()
    log_action("calendar_create_event", summary=summary, start=start, end=end, event_id=event.get("id"))
    return f"Event created: {event.get('htmlLink', event.get('id'))}"


@tool(needs_approval=True)
def calendar_delete_event(event_id: str) -> str:
    """Delete an event from the primary Google Calendar by id. Requires approval."""
    service = _service()
    service.events().delete(calendarId="primary", eventId=event_id).execute()
    log_action("calendar_delete_event", event_id=event_id)
    return f"Event {event_id} deleted."
