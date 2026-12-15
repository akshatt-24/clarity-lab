"""Builds small synthetic lab-report PDFs for tests and the public demo."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

CBC = [
    "Haemoglobin 14.5 Gm/dL 12.5 - 18",
    "Total W.B.C. Count L 3.88 10^3/uL. 5.0 - 10.0",
    "RBC Count 5.10 10^6/uL 4.5 - 6.5",
    "Platelet Count L 138 10^3/uL 150 - 450",
    "M.C.V. 83.7 fL 83 - 101",
    "M.C.H. 28.4 pg 27 - 32",
    "M.C.H.C. 33.9 g/dL 31.5 - 34.5",
    "RDW-SD 42.5 fL 39.0-46.0",
]
HBA1C = [
    "GLYCOSYLATED HEMOGLOBIN(HBA1C),EDTA WHOLE BLOOD",
    "HBA1C 6.3 High Non-diabetic: < 5.7 %",
    "ESTIMATED AVERAGE GLUCOSE(EAG) 134.1 High < 116.0 mg/dL",
]
LIPID = ["Lipid Profile", "Total Cholesterol 190 mg/dL < 200", "HDL Cholesterol 45 mg/dL > 40",
         "LDL Cholesterol 110 mg/dL < 100", "Triglycerides 150 mg/dL < 150"]


def make_pdf(path, title, lines):
    c = canvas.Canvas(str(path), pagesize=A4)
    y = 800
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, f"{title} (SYNTHETIC SAMPLE - NOT A REAL PATIENT)")
    c.setFont("Helvetica", 10)
    for line in lines:
        y -= 20
        c.drawString(50, y, line)
    c.save()
    return path
