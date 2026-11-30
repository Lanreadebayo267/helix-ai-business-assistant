from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUTPUT_DIR = Path("tmp_upload_samples")
OUTPUT_DIR.mkdir(exist_ok=True)

CONTENT = """
StyleJenich Fashion - Custom Order Information

StyleJenich Fashion creates custom outfits based on customer
preferences and orders.

Customers can select a sample outfit from the StyleJenich
website or social media, or describe an outfit they want created.

Customers should communicate their preferred design and
requirements.

Customers may provide their own body measurements. Alternatively,
they can visit StyleJenich Fashion physically for measurement
assistance.

A deposit is required for custom outfit orders.

Custom outfit pricing depends on:
- Cost of material.
- Transportation cost to purchase material.
- Workmanship.

Instagram: @StyleJenich1
Facebook: StyleJenich Fashion

Unconfirmed information:
Exact prices, deposit percentages, payment methods, production
timelines, and cancellation policies have not been confirmed.
Customers should contact StyleJenich directly for clarification.
"""

# Create TXT sample
(OUTPUT_DIR / "upload_test.txt").write_text(
    CONTENT.strip(), encoding="utf-8"
)

# Create DOCX sample
doc = Document()
for paragraph in CONTENT.strip().split("\n\n"):
    doc.add_paragraph(paragraph.strip())

doc.save(OUTPUT_DIR / "upload_test.docx")

# Create PDF sample
pdf_path = OUTPUT_DIR / "upload_test.pdf"
pdf = canvas.Canvas(str(pdf_path), pagesize=A4)
width, height = A4

y = height - 60
for line in CONTENT.strip().splitlines():
    if y < 60:
        pdf.showPage()
        y = height - 60

    pdf.drawString(50, y, line[:100])
    y -= 18

pdf.save()

print("Sample files created successfully:")
for file_path in sorted(OUTPUT_DIR.iterdir()):
    print(f"- {file_path}")