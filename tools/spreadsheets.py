from __future__ import annotations

import json
from pathlib import Path

from agents.decorators import tool
from openpyxl import Workbook, load_workbook

from activity_log import log_action
from permissions import resolve_user_path


def _sheet(workbook, sheet_name: str):
    if sheet_name:
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Sheet '{sheet_name}' not found. Available: {workbook.sheetnames}")
        return workbook[sheet_name]
    return workbook.active


@tool
def list_sheets(path: str) -> str:
    """List sheet names in an allowed .xlsx workbook."""
    target = resolve_user_path(path)
    wb = load_workbook(target, read_only=True, data_only=False)
    names = wb.sheetnames
    wb.close()
    log_action("list_sheets", path=str(target), sheets=names)
    return json.dumps(names, ensure_ascii=False)


@tool
def read_sheet(path: str, sheet_name: str = "", max_rows: int = 100, max_cols: int = 30) -> str:
    """Read cells from an .xlsx workbook and return a JSON matrix."""
    target = resolve_user_path(path)
    wb = load_workbook(target, read_only=True, data_only=True)
    ws = _sheet(wb, sheet_name)
    rows = []
    for row in ws.iter_rows(min_row=1, max_row=max_rows, max_col=max_cols, values_only=True):
        rows.append(list(row))
    result = {
        "path": str(target),
        "sheet": ws.title,
        "rows": rows,
        "truncated_at_rows": max_rows,
        "truncated_at_cols": max_cols,
    }
    wb.close()
    log_action("read_sheet", path=str(target), sheet=ws.title, rows=len(rows))
    return json.dumps(result, ensure_ascii=False, default=str)


@tool(needs_approval=True)
def create_workbook(path: str, headers: list[str], sheet_name: str = "Sheet1") -> str:
    """Create a new .xlsx workbook in an allowed write root. Requires approval."""
    target = resolve_user_path(path, write=True)
    if target.exists():
        return f"Refusing to overwrite existing workbook: {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    if headers:
        ws.append(headers)
    wb.save(target)
    log_action("create_workbook", path=str(target), sheet=sheet_name, headers=headers)
    return f"Workbook created: {target}"


@tool(needs_approval=True)
def append_rows(path: str, rows: list[list[str]], sheet_name: str = "") -> str:
    """Append one or more rows to an existing .xlsx workbook. Requires approval."""
    target = resolve_user_path(path, write=True)
    if not target.exists():
        return f"Workbook does not exist: {target}"
    wb = load_workbook(target)
    ws = _sheet(wb, sheet_name)
    for row in rows:
        ws.append(row)
    wb.save(target)
    count = len(rows)
    title = ws.title
    wb.close()
    log_action("append_rows", path=str(target), sheet=title, rows=count)
    return f"Appended {count} row(s) to {target} / {title}"


@tool(needs_approval=True)
def set_cell(path: str, cell: str, value: str, sheet_name: str = "") -> str:
    """Set one Excel cell in an existing .xlsx workbook. Requires approval."""
    target = resolve_user_path(path, write=True)
    if not target.exists():
        return f"Workbook does not exist: {target}"
    wb = load_workbook(target)
    ws = _sheet(wb, sheet_name)
    ws[cell] = value
    wb.save(target)
    title = ws.title
    wb.close()
    log_action("set_cell", path=str(target), sheet=title, cell=cell, value=value)
    return f"Updated {target} / {title}!{cell}"
