# zoning_calculator/rules.py

def get_base_zone_rules(zone):
    """
    Returns the base rules for a given zone.
    This data is extracted from the Town of Oakville Zoning By-law 2014-014.
    """
    # Note: For zones with different rules for detached/semi-detached, etc.,
    # a more complex logic would be needed. This structure assumes a primary rule set.
    # Values are stored as strings to preserve the notes from the by-law document.
    rules = {
        "RL1": {
            "min_lot_area_sqm": "1393.5 (2)",
            "min_lot_frontage_m": "30.5 (2)",
            "min_front_yard_m": "10.5 (-0)",
            "min_flankage_yard_m": "4.2",
            "min_interior_side_yard_m": "4.2",
            "min_rear_yard_m": "10.5",
            "max_height_m": "10.5 (-0)",
            "max_lot_coverage_percentage": "30% (-0)"
        },
        "RL2": {
            "min_lot_area_sqm": "836.0 (2)",
            "min_lot_frontage_m": "22.5 (2)",
            "min_front_yard_m": "9.0 (-0)",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "2.4 (4)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "30% (-0)"
        },
        "RL3": {
            "min_lot_area_sqm": "557.5 (2)",
            "min_lot_frontage_m": "18.0 (2)",
            "min_front_yard_m": "7.5 (-0)",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "2.4 and 1.2 (5)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "35% (-0)"
        },
        "RL4": {
            "min_lot_area_sqm": "511.0 (2)",
            "min_lot_frontage_m": "16.5 (2)",
            "min_front_yard_m": "7.5 (-0)",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "2.4 and 1.2 (5)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "35% (-0)"
        },
        "RL5": {
            "min_lot_area_sqm": "464.5 (2)",
            "min_lot_frontage_m": "15.0 (2)",
            "min_front_yard_m": "7.5 (-0)",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "2.4 and 1.2 (5)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "35% (-0)"
        },
        "RL6": {
            "min_lot_area_sqm": "250.0 (3)",
            "min_lot_frontage_m": "11.0 (3)",
            "min_front_yard_m": "3.0",
            "min_flankage_yard_m": "3.0 (8)",
            "min_interior_side_yard_m": "1.2 and 0.6",
            "min_rear_yard_m": "7.0 (6)",
            "max_height_m": "10.5",
            "max_lot_coverage_percentage": "n/a"
        },
        "RL7": { # Detached dwellings
            "min_lot_area_sqm": "557.5",
            "min_lot_frontage_m": "18.5",
            "min_front_yard_m": "7.5 (-0)",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "1.8 and 1.2 (1)",
            "min_rear_yard_m": "7.5 (3)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "35% (-0)"
        },
        "RL8": { # Detached dwellings
            "min_lot_area_sqm": "360.0 (1)",
            "min_lot_frontage_m": "12.0 (2)",
            "min_front_yard_m": "4.5 (-0)",
            "min_flankage_yard_m": "3.0 (9)",
            "min_interior_side_yard_m": "0.6 (5)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "10.5 (-0)",
            "max_lot_coverage_percentage": "n/a (-0)"
        },
        "RL9": { # Detached dwellings
            "min_lot_area_sqm": "270.0 (1)",
            "min_lot_frontage_m": "9.0 (2)",
            "min_front_yard_m": "4.5",
            "min_flankage_yard_m": "3.0 (8)",
            "min_interior_side_yard_m": "0.6 (5)",
            "min_rear_yard_m": "7.5 (6)",
            "max_height_m": "10.5",
            "max_lot_coverage_percentage": "n/a"
        },
        "RL10": { # Detached dwellings
            "min_lot_area_sqm": "464.5",
            "min_lot_frontage_m": "15.0",
            "min_front_yard_m": "7.5",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "2.4 and 1.2 (1)",
            "min_rear_yard_m": "7.5 (2)",
            "max_height_m": "12.0 (-0)",
            "max_lot_coverage_percentage": "35% (-0)"
        },
        "RL11": { # Linked dwellings
            "min_lot_area_sqm": "650.0",
            "min_lot_frontage_m": "18.0",
            "min_front_yard_m": "6.0",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "1.5 and 0.6",
            "min_rear_yard_m": "7.5 (1)",
            "max_height_m": "12.0",
            "max_lot_coverage_percentage": "35%"
        },
        "RUC": { # Detached dwellings
            "min_lot_area_sqm": "220.0",
            "min_lot_frontage_m": "7.0",
            "min_front_yard_m": "3.0 (1)",
            "min_flankage_yard_m": "2.0 (2)",
            "min_interior_side_yard_m": "0.6",
            "min_rear_yard_m": "3.0 (3,6)",
            "max_height_m": "12.0",
            "max_lot_coverage_percentage": "n/a"
        },
        "RM1": { # Townhouse dwellings
            "min_lot_area_sqm": "135.0 per dwelling",
            "min_lot_frontage_m": "30.5",
            "min_front_yard_m": "4.5",
            "min_flankage_yard_m": "3.0",
            "min_interior_side_yard_m": "1.2",
            "min_rear_yard_m": "6.0",
            "max_height_m": "12.0",
            "max_lot_coverage_percentage": "n/a"
        },
        "RM2": { # Back-to-back townhouse dwellings
            "min_lot_area_sqm": "135.0 per dwelling",
            "min_lot_frontage_m": "30.5",
            "min_front_yard_m": "6.0",
            "min_flankage_yard_m": "3.0 (1)",
            "min_interior_side_yard_m": "1.2",
            "min_rear_yard_m": "0.0",
            "max_height_m": "12.0",
            "max_lot_coverage_percentage": "n/a"
        },
        "RM3": { # Stacked townhouse dwellings
            "min_lot_area_sqm": "1486.5",
            "min_lot_frontage_m": "24.0",
            "min_front_yard_m": "6.0",
            "min_flankage_yard_m": "3.0 (1)",
            "min_interior_side_yard_m": "1.2",
            "min_rear_yard_m": "6.0",
            "max_height_m": "12.0",
            "max_lot_coverage_percentage": "n/a"
        },
        "RM4": { # Apartment dwellings
            "min_lot_area_sqm": "1486.5",
            "min_lot_frontage_m": "24.0",
            "min_front_yard_m": "6.0",
            "min_flankage_yard_m": "3.0",
            "min_interior_side_yard_m": "4.5",
            "min_rear_yard_m": "6.0",
            "max_height_m": "15.0",
            "max_lot_coverage_percentage": "n/a"
        },
        "RH": { # Apartment dwellings
            "min_lot_area_sqm": "1858.0",
            "min_lot_frontage_m": "24.0",
            "min_front_yard_m": "7.5",
            "min_flankage_yard_m": "3.5",
            "min_interior_side_yard_m": "4.5",
            "min_rear_yard_m": "7.5",
            "max_height_m": "The height legally existing on the lot on the effective date of this By-law",
            "max_lot_coverage_percentage": "35%"
        }
    }
    return rules.get(zone)

def apply_special_provisions(base_rules, special_provision):
    """
    Applies special provisions to the base rules.
    In a real application, this would be a more complex system.
    """
    # This function would need to be expanded to handle all possible special provisions.
    # The current implementation is just an example for RL2 SP:1.
    if special_provision == "SP:1" and base_rules:
        # Example override for RL2 SP:1
        base_rules["min_interior_side_yard_m"] = "2.4"  # As per the example
    return base_rules