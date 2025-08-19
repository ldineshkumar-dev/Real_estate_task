# zoning_calculator/calculations.py
import re
from .rules import get_base_zone_rules, apply_special_provisions
from .checks import is_in_conservation_area, is_on_heritage_list, is_arborist_report_required

def parse_numeric_value(value):
    """
    Parses a numeric value from a string, ignoring notes like (1) or (-0).
    """
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        # Use regex to find the first number in the string
        match = re.search(r'[\d.]+', value)
        if match:
            return float(match.group())
    return 0 # Return 0 if no numeric value is found

def calculate_zoning_details(zone, special_provision, lot_area_sqm, lot_frontage_m, lot_depth_m, latitude, longitude, address):
    """
    Calculates the buildable area and other zoning details.
    """
    base_rules = get_base_zone_rules(zone)
    if not base_rules:
        return {"error": f"Zone '{zone}' not found."}

    rules = apply_special_provisions(base_rules, special_provision)

    # Calculations
    coverage_percentage = parse_numeric_value(rules.get("max_lot_coverage_percentage", "0"))
    max_footprint_sqm = lot_area_sqm * (coverage_percentage / 100)

    # Extra Checks
    conservation_status = "Yes" if is_in_conservation_area(latitude, longitude) else "No"
    heritage_status = "Yes" if is_on_heritage_list(address) else "No"
    arborist_required = "Yes" if is_arborist_report_required(lot_area_sqm) else "No"

    # Generate Report Data
    report = {
        "zone": f"{zone} {special_provision}",
        "lot_area_sqm": lot_area_sqm,
        "max_buildable_footprint_sqm": round(max_footprint_sqm, 2),
        "max_building_height_m": rules.get("max_height_m", "N/A"),
        "setbacks_m": {
            "front": rules.get("min_front_yard_m", "N/A"),
            "side": rules.get("min_interior_side_yard_m", "N/A"),
            "rear": rules.get("min_rear_yard_m", "N/A"),
        },
        "extra_checks": {
            "conservation_area": conservation_status,
            "heritage_listing": heritage_status,
            "arborist_required": arborist_required,
        }
    }
    return report
