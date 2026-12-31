"""Calculate the emissions and write the PDF."""

import json
from datetime import date
from pathlib import Path

from fpdf import FPDF

FACTORS = json.loads((Path(__file__).parent / "factors.json").read_text(encoding="utf-8"))


def emissions(fuel, quantity):
    return round(quantity * FACTORS[fuel]["kg_co2e_per_unit"], 2)


def build_pdf(fuel, quantity, report_id):
    factor = FACTORS[fuel]
    pdf = FPDF()
    pdf.set_title("Carbon footprint estimate")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(25, 105, 60)
    pdf.cell(0, 14, "Carbon footprint estimate", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(90, 90, 90)
    pdf.cell(0, 6, f"Sapphire Greens, {date.today():%d %B %Y}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Report {report_id}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", size=11)
    rows = [
        ("Source", factor["label"]),
        ("Quantity", f"{quantity:,.2f} {factor['unit']}"),
        ("Emission factor", f"{factor['kg_co2e_per_unit']} kg CO2e per {factor['unit']}"),
        ("Factor region and year", f"{factor['region']}, {factor['year']}"),
        ("Factor source", factor["source"]),
        ("Estimated emissions", f"{emissions(fuel, quantity):,.2f} kg CO2e"),
    ]
    with pdf.table(col_widths=(35, 65), first_row_as_headings=False, padding=2) as table:
        for row in rows:
            table.row(row)
    pdf.ln(6)
    pdf.set_font("Helvetica", size=9)
    pdf.multi_cell(
        0, 5, "The quantity was read from a bill and confirmed by the user. It has not been verified."
    )
    return bytes(pdf.output())
