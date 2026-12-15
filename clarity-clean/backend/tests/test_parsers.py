from backend.app.services.cbc_parser_core import extract_from_text as cbc
from backend.app.services.parser.detector import ReportType, detect_report_types
from backend.app.services.parser.hba1c_parser import extract_from_text as hba1c
from backend.tests.pdfs import CBC, HBA1C, LIPID


def test_cbc_rows():
    rows = {b.test_name: b for b in cbc("\n".join(CBC))}
    assert rows["Haemoglobin"].status == "NORMAL"
    assert rows["Total W.B.C. Count"].status == "LOW"
    assert rows["Platelet Count"].status == "LOW"
    assert rows["M.C.H.C."].value == "33.9"      # not swallowed by M.C.H.
    assert rows["M.C.H."].value == "28.4"


def test_explanatory_text_is_not_a_row():
    assert cbc("RDW-SD (Red Blood Cell Distribution Width)- It is the red cell volume 5") == []


def test_hba1c():
    rows = {b.test_name: b for b in hba1c("\n".join(HBA1C))}
    assert rows["HbA1c"].value == "6.3" and rows["HbA1c"].status == "HIGH"
    assert rows["Estimated Average Glucose"].status == "HIGH"


def test_detection_uses_whole_tokens():
    assert ReportType.LIVER not in detect_report_types("GOOD HEALTH FASTING SAMPLE")
    assert detect_report_types("\n".join(CBC)) == [ReportType.CBC]
    assert ReportType.HBA1C in detect_report_types("\n".join(HBA1C))
    assert ReportType.LIPID in detect_report_types("\n".join(LIPID))


def test_range_before_unit_layout():
    row = cbc("PLATELET COUNT 396 150 - 410 thou/µL")[0]
    assert (row.test_name, row.unit, row.reference_range, row.status) == (
        "Platelet Count", "thou/µL", "150 - 410", "NORMAL")
