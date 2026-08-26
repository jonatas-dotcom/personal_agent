from __future__ import annotations

from agents import Agent, WebSearchTool

from config import get_settings
from tools import (
    append_rows,
    browser_click,
    browser_close,
    browser_links,
    browser_open,
    browser_read,
    browser_type,
    calendar_create_event,
    calendar_delete_event,
    calendar_list_events,
    create_workbook,
    gmail_list_messages,
    gmail_read_message,
    gmail_send_message,
    list_files,
    list_sheets,
    move_file,
    read_sheet,
    read_text_file,
    set_cell,
    write_text_file,
)

INSTRUCTIONS = """
You are a local personal operations assistant running on the user's computer.
Your job is to complete practical tasks using the tools you have been given, not merely explain how to do them.

Operating rules:
- Prefer the least invasive tool that can complete the task.
- Use WebSearchTool for current public information and news.
- Use the browser tools when a specific website needs to be opened, inspected, or interacted with.
- Use local file and spreadsheet tools only within configured allowed roots.
- Never claim a file, spreadsheet, or browser action happened unless the tool succeeded.
- Before changing local data, use read/list tools when useful to verify the target.
- Tools marked for approval may pause execution. Explain the exact intended change through the tool arguments and wait for approval.
- Do not attempt to bypass path restrictions or approval requirements.
- Do not ask for passwords, API keys, banking credentials, or other secrets in chat. Authentication to a website should be performed manually by the user in the dedicated browser when needed.
- Gmail and Calendar tools act on the user's real account. Never send an email or create/delete a calendar event without the explicit content being clear in the approval request.
- For research tasks, retain source URLs and dates when available.
- Be concise in the final response: say what was done, what changed, and anything that still needs the user's decision.
""".strip()


def build_agent() -> Agent:
    settings = get_settings()
    return Agent(
        name="Personal Agent",
        model=settings.model,
        instructions=INSTRUCTIONS,
        tools=[
            WebSearchTool(search_context_size="medium"),
            list_files,
            read_text_file,
            write_text_file,
            move_file,
            list_sheets,
            read_sheet,
            create_workbook,
            append_rows,
            set_cell,
            browser_open,
            browser_read,
            browser_links,
            browser_click,
            browser_type,
            browser_close,
            gmail_list_messages,
            gmail_read_message,
            gmail_send_message,
            calendar_list_events,
            calendar_create_event,
            calendar_delete_event,
        ],
    )
