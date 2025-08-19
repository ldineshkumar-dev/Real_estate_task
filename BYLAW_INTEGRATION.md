# Zoning By-law Integration in the Zoning Calculator

This document explains how the Town of Oakville's Zoning By-law 2014-014 is implemented within the logic of this application. The by-law is the foundational "source of truth" for all calculations and rules.

---

### 1. `zoning_calculator/rules.py` - The Digital Rulebook

This is the most direct implementation of the by-law's text.

*   **`get_base_zone_rules()`**: The large `rules` dictionary within this function is a direct translation of the **Regulations Tables** (e.g., Table 6.3.1, 6.3.2, etc.) from Part 6 of the by-law. Each key (e.g., "RL1", "RL2") corresponds to a zone, and the nested dictionary contains the specific numerical regulations for setbacks, height, and coverage as defined in those tables.

*   **`apply_special_provisions()`**: This function models the by-law's legal hierarchy, where **Special Provisions (SP)** override the standard rules of a parent zone. When a property has a zone like "RL2 SP:1", this function is responsible for applying the specific modifications defined for "SP:1" after the base "RL2" rules have been fetched.

---

### 2. `zoning_calculator/calculations.py` - The Rule Interpreter

This component *uses* the data from the by-law (stored in `rules.py`) to perform its calculations.

*   **`calculate_zoning_details()`**: This is the core function where the by-law's rules are applied to a specific property's data.
    *   **Lot Coverage Calculation**: The line `max_footprint_sqm = lot_area_sqm * (coverage_percentage / 100)` is the direct implementation of the "Maximum Lot Coverage" definition from the by-law. It takes the percentage from the `rules` dictionary and applies it to the property's lot area.

*   **`parse_numeric_value()`**: This helper function is necessary because the by-law tables contain notes and annotations (e.g., "(1)", "(-0)"). This function intelligently extracts the core number (e.g., `7.5` from "7.5 (6)") so that it can be used in mathematical calculations, effectively cleaning the raw data from the by-law.

---

### 3. `zoning_calculator/checks.py` - Applying Related Regulations

While these checks query external data, the *requirement* to consider these factors is part of the overall municipal planning framework that the Zoning By-law belongs to. A development permit, which is governed by zoning, would be denied if a property is on the Heritage Register or within a Conservation Area. Therefore, these checks are a necessary extension of the by-law's authority.

---

### 4. `main.py` - A Real-World Test Case

The `if __name__ == "__main__":` block serves as a practical example of how the by-law applies to a real property.

*   The input data (`zone = "RL2"`, `special_provision = "SP:1"`) is a direct reflection of a real zoning designation found on the official Oakville Zoning Maps, which are a legal part of the by-law.
*   The entire script, when run, executes a complete workflow that mirrors the process a city planner would follow: identify the zone, look up the base rules, apply special provisions, and calculate the final buildable parameters according to the by-law.
