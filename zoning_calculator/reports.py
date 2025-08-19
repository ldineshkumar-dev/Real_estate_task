# zoning_calculator/reports.py
import csv
from fpdf import FPDF

def generate_pdf_report(data):
    """
    Generates a PDF report from the zoning data.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Zoning Report", ln=True, align='C')

    for key, value in data.items():
        if isinstance(value, dict):
            pdf.cell(200, 10, txt=f"{key.replace('_', ' ').title()}:", ln=True)
            for sub_key, sub_value in value.items():
                pdf.cell(200, 10, txt=f"  {sub_key.replace('_', ' ').title()}: {sub_value}", ln=True)
        else:
            pdf.cell(200, 10, txt=f"{key.replace('_', ' ').title()}: {value}", ln=True)

    pdf.output("zoning_report.pdf")
    print("Successfully generated zoning_report.pdf")

def generate_csv_report(data):
    """
    Generates a CSV report from the zoning data.
    """
    with open('zoning_report.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Parameter', 'Value'])
        for key, value in data.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    writer.writerow([f"{key.replace('_', ' ').title()} - {sub_key.replace('_', ' ').title()}", sub_value])
            else:
                writer.writerow([key.replace('_', ' ').title(), value])
    print("Successfully generated zoning_report.csv")
