from __future__ import annotations

import os
import sys
from pathlib import Path

from openpyxl import load_workbook

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
os.environ["AGENT_READ_ROOTS"] = str(PROJECT / "workspace")
os.environ["AGENT_WRITE_ROOTS"] = str(PROJECT / "workspace")

from tools.spreadsheets import append_rows, create_workbook, read_sheet, set_cell  # noqa: E402


def main() -> None:
    workbook = PROJECT / "workspace" / "smoke_test.xlsx"
    if workbook.exists():
        workbook.unlink()

    # __wrapped__ intentionally bypasses the Agents SDK approval runtime for local smoke testing.
    print(create_workbook.__wrapped__("smoke_test.xlsx", ["Nome", "Valor"], "Dados"))
    print(append_rows.__wrapped__("smoke_test.xlsx", [["Teste", "10"], ["Outro", "20"]], "Dados"))
    print(set_cell.__wrapped__("smoke_test.xlsx", "B2", "15", "Dados"))
    print(read_sheet.__wrapped__("smoke_test.xlsx", "Dados", 10, 10))

    wb = load_workbook(workbook, data_only=True)
    ws = wb["Dados"]
    assert ws["A2"].value == "Teste"
    assert ws["B2"].value == "15"
    assert ws["A3"].value == "Outro"
    wb.close()
    print("SMOKE TEST OK")


if __name__ == "__main__":
    main()
