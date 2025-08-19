# zoning_calculator/checks.py
import requests

def is_in_conservation_area(latitude, longitude):
    """
    Checks if a property is within a conservation area.
    """
    url = "https://maps.conservationhalton.ca/arcgis/rest/services/External/CH_Regulation_Limit/FeatureServer/0/query"
    params = {
        "geometry": f"{longitude},{latitude}",
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*",
        "returnGeometry": "false",
        "f": "json"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        return len(data.get("features", [])) > 0
    except requests.exceptions.RequestException as e:
        print(f"Error checking conservation area: {e}")
        return False

def is_on_heritage_list(address):
    """
    Checks if a property is on the heritage list.
    """
    url = "https://services.arcgis.com/5I425aC5uhwX2yIG/arcgis/rest/services/Oakville_Heritage_Register/FeatureServer/0/query"
    # This is a simplified query. A more robust solution would handle variations in address formatting.
    where_clause = f"UPPER(STREET_NAME) = UPPER('{address.split(' ')[1]}') AND STREET_NUMBER = {address.split(' ')[0]}"
    params = {
        "where": where_clause,
        "outFields": "*",
        "returnGeometry": "false",
        "f": "json"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return len(data.get("features", [])) > 0
    except requests.exceptions.RequestException as e:
        print(f"Error checking heritage list: {e}")
        return False

def is_arborist_report_required(lot_area_sqm):
    """
    Checks if an arborist report is likely required based on lot size.
    This is a simplified rule. A real-world application would need more complex logic.
    """
    # Assume lots over 1000 sqm are more likely to have large trees
    return lot_area_sqm > 1000
