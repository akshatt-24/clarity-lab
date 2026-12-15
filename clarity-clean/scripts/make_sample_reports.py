"""Regenerates the synthetic demo PDFs in docs/samples (requires reportlab)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.tests.pdfs import CBC, HBA1C, make_pdf  # noqa: E402

out = ROOT / "docs" / "samples"
make_pdf(out / "sample_cbc_report.pdf", "Complete Blood Count", CBC)
make_pdf(out / "sample_hba1c_report.pdf", "HbA1c", HBA1C)
