from __future__ import annotations

from pathlib import Path
from openpyxl import Workbook, load_workbook


HEADERS = ["Date", "Company", "Job Title", "Resume Version", "Selected Experience", "Selected Projects", "Match Score", "ATS Score", "Status", "Resume Path", "Notes"]


def append_run(path: str | Path, values: dict) -> None:
    path = Path(path)
    if path.exists():
        workbook = load_workbook(path)
        sheet = workbook.active
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Applications"
        sheet.append(HEADERS)
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = "A1:K1"
    sheet.append([values.get(h, "") for h in HEADERS])
    for column, width in {"A": 14, "B": 22, "C": 32, "D": 14, "E": 36, "F": 36, "G": 14, "H": 12, "I": 14, "J": 55, "K": 60}.items():
        sheet.column_dimensions[column].width = width
    workbook.save(path)
