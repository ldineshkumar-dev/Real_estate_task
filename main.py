# main.py
import json
from zoning_calculator.calculations import calculate_zoning_details
from zoning_calculator.reports import generate_pdf_report, generate_csv_report

if __name__ == "__main__":
    # Example from the PDF
    property_address = "383 Maplehurst Ave"
    zone = "RL2"
    special_provision = "SP:1"
    lot_area_sqm = 1898.52
    lot_frontage_m = 83.05
    lot_depth_m = 22.86
    latitude = 43.467033
    longitude = -79.688180

    zoning_report = calculate_zoning_details(zone, special_provision, lot_area_sqm, lot_frontage_m, lot_depth_m, latitude, longitude, property_address)

    # Print the report
    print(json.dumps(zoning_report, indent=4))

    # Generate PDF and CSV reports
    generate_pdf_report(zoning_report)
    generate_csv_report(zoning_report)