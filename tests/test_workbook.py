import openpyxl

import build_workbook
import config as C


def test_workbook_is_built_and_every_check_points_at_a_formula():
    wb = openpyxl.load_workbook(build_workbook.OUTPUT)
    rec = wb["Reconciliation"]
    refs = [rec[f"E{r}"].value for r in range(7, rec.max_row + 1) if rec[f"E{r}"].value]
    assert len(refs) >= 130
    for ref in refs:
        sheet, cell = ref[1:].split("!")
        assert str(wb[sheet.strip("'")][cell.replace("$", "")].value).startswith("="), ref


def test_data_sheet_is_the_ats_export():
    wb = openpyxl.load_workbook(build_workbook.OUTPUT, read_only=True)
    ws = wb["Applications"]
    head = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
    assert list(head) == build_workbook.APP_COLS
    n = sum(1 for _ in C.ATS.open(encoding="utf-8")) - 1
    assert ws.max_row == n + 1
