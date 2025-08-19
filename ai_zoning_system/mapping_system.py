"""
Advanced Mapping System with AI-Powered Geographic Analysis
Integrates with Oakville's zoning maps and external data sources
"""

import folium
from folium import plugins
import requests
import json
from typing import Dict, List, Tuple, Optional
import pandas as pd
from geopy.distance import geodesic
from shapely.geometry import Point, Polygon
from shapely.ops import transform
import geopandas as gpd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class OakvilleZoningMap:
    """Interactive zoning map system with AI integration"""
    
    def __init__(self):
        # Oakville center coordinates
        self.center = (43.4670, -79.6880)
        
        # Zoning colors for visualization
        self.zone_colors = {
            'RL1': '#1f77b4',  # Blue
            'RL2': '#ff7f0e',  # Orange  
            'RL3': '#2ca02c',  # Green
            'RL4': '#d62728',  # Red
            'RL5': '#9467bd',  # Purple
            'RL6': '#8c564b',  # Brown
            'RL7': '#e377c2',  # Pink
            'RL8': '#7f7f7f',  # Gray
            'RL9': '#bcbd22',  # Olive
            'RL10': '#17becf', # Cyan
            'RL11': '#aec7e8', # Light Blue
            'RUC': '#ffbb78',  # Light Orange
            'RM1': '#98df8a',  # Light Green
            'RM2': '#ff9896',  # Light Red
            'RM3': '#c5b0d5',  # Light Purple
            'RM4': '#c49c94',  # Light Brown
            'RH': '#f7b6d3'    # Light Pink
        }
        
        # Conservation areas (sample data)
        self.conservation_areas = [
            {
                "name": "Sixteen Mile Creek Conservation Area",
                "authority": "Conservation Halton",
                "boundary": [
                    [43.4720, -79.6920],
                    [43.4680, -79.6850],
                    [43.4620, -79.6900],
                    [43.4660, -79.6970]
                ],
                "restrictions": ["No building within 30m of creek", "Flood plain restrictions"],
                "website": "https://conservationhalton.ca/"
            },
            {
                "name": "Bronte Creek Conservation Area", 
                "authority": "Conservation Halton",
                "boundary": [
                    [43.4150, -79.6550],
                    [43.4100, -79.6480],
                    [43.4080, -79.6520],
                    [43.4130, -79.6590]
                ],
                "restrictions": ["Environmental protection zone", "Limited development"],
                "website": "https://conservationhalton.ca/"
            }
        ]
        
        # Heritage properties (sample)
        self.heritage_properties = [
            {
                "name": "Erchless Estate", 
                "address": "8 Navy St, Oakville, ON",
                "coordinates": [43.4475, -79.6877],
                "designation": "National Historic Site",
                "year_built": 1858,
                "restrictions": ["No exterior modifications", "Heritage approval required"]
            },
            {
                "name": "Oakville Museum",
                "address": "8 Navy St, Oakville, ON", 
                "coordinates": [43.4476, -79.6875],
                "designation": "Municipal Heritage",
                "year_built": 1900,
                "restrictions": ["Protected viewscape", "Heritage guidelines apply"]
            }
        ]
        
        # Simulated zoning boundaries (in production, load from municipal GIS)
        self.zoning_boundaries = self._create_sample_zoning_boundaries()
    
    def _create_sample_zoning_boundaries(self) -> Dict:
        """Create sample zoning boundaries for demonstration"""
        boundaries = {}
        
        # RL2 zone (central residential area)
        boundaries['RL2'] = [
            [43.4700, -79.6900],
            [43.4650, -79.6850], 
            [43.4600, -79.6890],
            [43.4640, -79.6940]
        ]
        
        # RUC zone (uptown core)
        boundaries['RUC'] = [
            [43.4480, -79.6890],
            [43.4470, -79.6870],
            [43.4460, -79.6880],
            [43.4470, -79.6900]
        ]
        
        # RM1 zone (medium density)
        boundaries['RM1'] = [
            [43.4550, -79.6800],
            [43.4520, -79.6780],
            [43.4500, -79.6820],
            [43.4530, -79.6840]
        ]
        
        # RL1 zone (large lot residential)
        boundaries['RL1'] = [
            [43.4750, -79.7000],
            [43.4720, -79.6950],
            [43.4690, -79.6980],
            [43.4720, -79.7030]
        ]
        
        return boundaries
    
    def create_interactive_map(self, center_coordinates: Optional[Tuple[float, float]] = None,
                             zoom_level: int = 13) -> folium.Map:
        """Create interactive Folium map with zoning layers"""
        
        if center_coordinates:
            map_center = center_coordinates
        else:
            map_center = self.center
        
        # Create base map
        m = folium.Map(
            location=map_center,
            zoom_start=zoom_level,
            tiles='OpenStreetMap'
        )
        
        # Add additional tile layers
        folium.TileLayer('CartoDB positron').add_to(m)
        folium.TileLayer('CartoDB dark_matter').add_to(m)
        
        # Add zoning boundaries
        self._add_zoning_layers(m)
        
        # Add conservation areas
        self._add_conservation_layers(m)
        
        # Add heritage properties
        self._add_heritage_layers(m)
        
        # Add controls
        folium.LayerControl().add_to(m)
        
        # Add measurement tool
        plugins.MeasureControl().add_to(m)
        
        # Add fullscreen option
        plugins.Fullscreen().add_to(m)
        
        return m
    
    def _add_zoning_layers(self, map_obj: folium.Map):
        """Add zoning boundary layers to map"""
        
        zoning_group = folium.FeatureGroup(name="Zoning Boundaries")
        
        for zone_id, boundary in self.zoning_boundaries.items():
            color = self.zone_colors.get(zone_id, '#gray')
            
            # Create polygon for zone
            folium.Polygon(
                locations=boundary,
                popup=folium.Popup(f"""
                <div style='min-width: 200px'>
                    <h4>{zone_id} Zone</h4>
                    <p><strong>Zone:</strong> {zone_id}</p>
                    <p><strong>Category:</strong> {self._get_zone_category(zone_id)}</p>
                    <p><strong>Primary Use:</strong> {self._get_zone_use(zone_id)}</p>
                    <p><em>Click property for detailed analysis</em></p>
                </div>
                """, max_width=300),
                tooltip=f"{zone_id} - {self._get_zone_category(zone_id)}",
                color=color,
                weight=2,
                opacity=0.8,
                fill=True,
                fillColor=color,
                fillOpacity=0.3
            ).add_to(zoning_group)
        
        zoning_group.add_to(map_obj)
    
    def _add_conservation_layers(self, map_obj: folium.Map):
        """Add conservation area layers"""
        
        conservation_group = folium.FeatureGroup(name="Conservation Areas")
        
        for area in self.conservation_areas:
            folium.Polygon(
                locations=area["boundary"],
                popup=folium.Popup(f"""
                <div style='min-width: 250px'>
                    <h4>{area['name']}</h4>
                    <p><strong>Authority:</strong> {area['authority']}</p>
                    <p><strong>Restrictions:</strong></p>
                    <ul>
                    {''.join(f'<li>{r}</li>' for r in area['restrictions'])}
                    </ul>
                    <p><a href='{area['website']}' target='_blank'>More Info</a></p>
                </div>
                """, max_width=350),
                tooltip=f"Conservation: {area['name']}",
                color='green',
                weight=3,
                opacity=0.8,
                fill=True,
                fillColor='green',
                fillOpacity=0.2,
                dashArray='10, 10'
            ).add_to(conservation_group)
        
        conservation_group.add_to(map_obj)
    
    def _add_heritage_layers(self, map_obj: folium.Map):
        """Add heritage property markers"""
        
        heritage_group = folium.FeatureGroup(name="Heritage Properties")
        
        for prop in self.heritage_properties:
            folium.Marker(
                location=prop["coordinates"],
                popup=folium.Popup(f"""
                <div style='min-width: 200px'>
                    <h4>{prop['name']}</h4>
                    <p><strong>Address:</strong> {prop['address']}</p>
                    <p><strong>Designation:</strong> {prop['designation']}</p>
                    <p><strong>Year Built:</strong> {prop['year_built']}</p>
                    <p><strong>Restrictions:</strong></p>
                    <ul>
                    {''.join(f'<li>{r}</li>' for r in prop['restrictions'])}
                    </ul>
                </div>
                """, max_width=300),
                tooltip=f"Heritage: {prop['name']}",
                icon=folium.Icon(color='red', icon='info-sign')
            ).add_to(heritage_group)
        
        heritage_group.add_to(map_obj)
    
    def add_property_marker(self, map_obj: folium.Map, coordinates: Tuple[float, float],
                           property_info: Dict, analysis_results: Dict):
        """Add detailed property marker with analysis results"""
        
        # Determine marker color based on compliance
        compliance = analysis_results.get('compliance_status', {})
        all_compliant = all(compliance.values()) if compliance else False
        marker_color = 'green' if all_compliant else 'orange'
        
        # Create detailed popup content
        popup_content = f"""
        <div style='min-width: 300px; font-family: Arial, sans-serif;'>
            <h3 style='margin-top: 0; color: #333;'>{property_info.get('address', 'Property Analysis')}</h3>
            
            <div style='border-bottom: 1px solid #ddd; padding-bottom: 10px; margin-bottom: 10px;'>
                <h4 style='margin-bottom: 5px; color: #555;'>Zoning Information</h4>
                <p><strong>Zone:</strong> {analysis_results.get('zone_id', 'N/A')} - {analysis_results.get('zone_name', 'N/A')}</p>
                <p><strong>Lot Area:</strong> {analysis_results.get('lot_area', 0):,.1f} m²</p>
                <p><strong>Frontage:</strong> {analysis_results.get('frontage', 0):.1f} m</p>
            </div>
            
            <div style='border-bottom: 1px solid #ddd; padding-bottom: 10px; margin-bottom: 10px;'>
                <h4 style='margin-bottom: 5px; color: #555;'>Building Potential</h4>
                <p><strong>Max Buildable Area:</strong> {analysis_results.get('max_buildable_area', 0):,.1f} m²</p>
                <p><strong>Max Height:</strong> {analysis_results.get('max_building_height', 0):.1f} m</p>
                <p><strong>Coverage Limit:</strong> {analysis_results.get('coverage_percentage', 0):.0f}%</p>
            </div>
            
            <div style='border-bottom: 1px solid #ddd; padding-bottom: 10px; margin-bottom: 10px;'>
                <h4 style='margin-bottom: 5px; color: #555;'>Setback Requirements</h4>
        """
        
        setbacks = analysis_results.get('setbacks', {})
        for setback_type, value in setbacks.items():
            popup_content += f"<p><strong>{setback_type.replace('_', ' ').title()}:</strong> {value:.1f} m</p>"
        
        popup_content += """
            </div>
            
            <div style='border-bottom: 1px solid #ddd; padding-bottom: 10px; margin-bottom: 10px;'>
                <h4 style='margin-bottom: 5px; color: #555;'>Special Considerations</h4>
        """
        
        if analysis_results.get('is_conservation_area'):
            popup_content += "<p style='color: green;'>✓ In Conservation Area</p>"
        if analysis_results.get('is_heritage_property'):
            popup_content += "<p style='color: red;'>⚠ Heritage Property</p>"
        if analysis_results.get('arborist_required'):
            popup_content += "<p style='color: orange;'>🌳 Arborist Report Required</p>"
        
        popup_content += f"""
            </div>
            
            <div>
                <h4 style='margin-bottom: 5px; color: #555;'>Analysis Confidence</h4>
                <p><strong>Score:</strong> {analysis_results.get('confidence_score', 0):.1%}</p>
                <p style='font-size: 0.8em; color: #666;'>
                    Analyzed: {analysis_results.get('analysis_timestamp', 'Unknown')}
                </p>
            </div>
        </div>
        """
        
        folium.Marker(
            location=coordinates,
            popup=folium.Popup(popup_content, max_width=400),
            tooltip=f"Property: {property_info.get('address', 'Unknown Address')}",
            icon=folium.Icon(color=marker_color, icon='home')
        ).add_to(map_obj)
    
    def _get_zone_category(self, zone_id: str) -> str:
        """Get zone category description"""
        categories = {
            'RL1': 'Large Lot Residential',
            'RL2': 'Standard Residential', 
            'RL3': 'Medium Density Residential',
            'RL4': 'Medium Density Residential',
            'RL5': 'Medium Density Residential',
            'RL6': 'Compact Residential',
            'RL7': 'Mixed Detached/Semi-Detached',
            'RL8': 'Compact Detached',
            'RL9': 'High Density Detached',
            'RL10': 'Detached/Duplex',
            'RL11': 'Linked Dwellings',
            'RUC': 'Uptown Core Mixed Use',
            'RM1': 'Townhouse Medium Density',
            'RM2': 'Back-to-Back Townhouse',
            'RM3': 'Stacked Townhouse',
            'RM4': 'Apartment Medium Density',
            'RH': 'High Rise Apartment'
        }
        return categories.get(zone_id, 'Unknown Zone')
    
    def _get_zone_use(self, zone_id: str) -> str:
        """Get primary use description"""
        if zone_id.startswith('RL'):
            return 'Single/Multi-Family Residential'
        elif zone_id == 'RUC':
            return 'Mixed Use Residential/Commercial'
        elif zone_id.startswith('RM'):
            return 'Multi-Unit Residential'
        elif zone_id == 'RH':
            return 'High Density Residential'
        return 'Residential'
    
    def get_zone_at_coordinates(self, coordinates: Tuple[float, float]) -> Optional[str]:
        """Determine zoning at specific coordinates"""
        point = Point(coordinates[1], coordinates[0])  # longitude, latitude for Shapely
        
        for zone_id, boundary_coords in self.zoning_boundaries.items():
            # Convert boundary to Shapely polygon
            boundary_points = [(coord[1], coord[0]) for coord in boundary_coords]
            polygon = Polygon(boundary_points)
            
            if polygon.contains(point):
                return zone_id
        
        # Default to RL2 if not found in boundaries
        return 'RL2'
    
    def is_in_conservation_area(self, coordinates: Tuple[float, float]) -> Tuple[bool, Optional[str]]:
        """Check if coordinates are in conservation area"""
        point = Point(coordinates[1], coordinates[0])
        
        for area in self.conservation_areas:
            boundary_points = [(coord[1], coord[0]) for coord in area["boundary"]]
            polygon = Polygon(boundary_points)
            
            if polygon.contains(point):
                return True, area["name"]
        
        return False, None
    
    def is_heritage_property(self, coordinates: Tuple[float, float], address: str = "") -> Tuple[bool, Optional[str]]:
        """Check if property is designated heritage"""
        # Check by coordinates (within 50m of known heritage properties)
        for prop in self.heritage_properties:
            prop_point = (prop["coordinates"][0], prop["coordinates"][1])
            distance = geodesic(coordinates, prop_point).meters
            
            if distance < 50:  # Within 50 meters
                return True, prop["name"]
        
        # Check by address keywords
        if address:
            address_lower = address.lower()
            for prop in self.heritage_properties:
                if any(keyword in address_lower for keyword in 
                      prop["name"].lower().split() + prop["address"].lower().split()):
                    return True, prop["name"]
        
        return False, None

class GeospatialAnalyzer:
    """Advanced geospatial analysis tools"""
    
    def __init__(self):
        self.oakville_map = OakvilleZoningMap()
    
    def calculate_property_metrics(self, coordinates: Tuple[float, float], 
                                 lot_area: float) -> Dict:
        """Calculate various property metrics"""
        
        # Distance to city center
        city_center = (43.4670, -79.6880)
        distance_to_center = geodesic(coordinates, city_center).kilometers
        
        # Distance to nearest major road (simplified)
        major_roads = [
            (43.4670, -79.6880),  # Downtown core
            (43.4500, -79.6900),  # QEW area
            (43.4800, -79.6800)   # North Oakville
        ]
        
        distance_to_major_road = min(
            geodesic(coordinates, road).kilometers for road in major_roads
        )
        
        # Property density classification
        if lot_area > 1200:
            density = "Low Density"
        elif lot_area > 600:
            density = "Medium Density" 
        else:
            density = "High Density"
        
        return {
            "distance_to_center_km": round(distance_to_center, 2),
            "distance_to_major_road_km": round(distance_to_major_road, 2),
            "density_classification": density,
            "walkability_score": self._calculate_walkability(coordinates),
            "transit_accessibility": self._assess_transit_access(coordinates)
        }
    
    def _calculate_walkability(self, coordinates: Tuple[float, float]) -> int:
        """Calculate walkability score (0-100)"""
        # Simplified walkability based on distance to center
        distance_to_center = geodesic(coordinates, (43.4670, -79.6880)).kilometers
        
        if distance_to_center < 1:
            return 90
        elif distance_to_center < 2:
            return 75
        elif distance_to_center < 3:
            return 60
        elif distance_to_center < 5:
            return 45
        else:
            return 30
    
    def _assess_transit_access(self, coordinates: Tuple[float, float]) -> str:
        """Assess public transit accessibility"""
        # Simplified transit assessment
        distance_to_center = geodesic(coordinates, (43.4670, -79.6880)).kilometers
        
        if distance_to_center < 1:
            return "Excellent"
        elif distance_to_center < 2:
            return "Good"
        elif distance_to_center < 3:
            return "Moderate"
        else:
            return "Limited"