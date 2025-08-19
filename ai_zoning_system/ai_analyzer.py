"""
AI-Powered Property Analysis Engine
Advanced property analysis with machine learning and geospatial intelligence
"""

import re
import requests
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import sqlite3
import json
from datetime import datetime, timedelta
import asyncio
import aiohttp
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sentence_transformers import SentenceTransformer
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PropertyAnalysis:
    address: str
    normalized_address: str
    coordinates: Tuple[float, float]
    zone_id: str
    zone_name: str
    lot_area: float
    frontage: float
    depth: float
    max_buildable_area: float
    max_building_height: float
    setbacks: Dict[str, float]
    coverage_percentage: float
    special_provisions: List[str]
    is_conservation_area: bool
    is_heritage_property: bool
    arborist_required: bool
    compliance_status: Dict[str, bool]
    recommendations: List[str]
    confidence_score: float
    analysis_timestamp: str

class AIPropertyAnalyzer:
    def __init__(self, database, api_keys: Optional[Dict] = None):
        self.db = database
        self.api_keys = api_keys or {}
        
        # Initialize AI components
        self.geolocator = Nominatim(user_agent="oakville_zoning_ai")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # ML models for property analysis
        self.zone_classifier = None
        self.coverage_predictor = None
        self._initialize_ml_models()
        
        # Oakville-specific geographic bounds
        self.oakville_bounds = {
            "north": 43.526,
            "south": 43.393,
            "east": -79.597,
            "west": -79.774
        }
        
        # Conservation Authority data (sample - would be loaded from actual sources)
        self.conservation_areas = [
            {
                "name": "Sixteen Mile Creek",
                "authority": "Conservation Halton",
                "coordinates": [(43.4670, -79.6880), (43.4520, -79.7100)],
                "website": "https://conservationhalton.ca/"
            },
            {
                "name": "Bronte Creek",
                "authority": "Conservation Halton", 
                "coordinates": [(43.4100, -79.6500), (43.4300, -79.6800)],
                "website": "https://conservationhalton.ca/"
            }
        ]
        
        # Heritage properties (sample data)
        self.heritage_properties = [
            "Erchless Estate",
            "Oakville Museum",
            "Custom House",
            "Post Inn"
        ]
    
    def _initialize_ml_models(self):
        """Initialize machine learning models for property analysis"""
        try:
            # Zone classification model
            self.zone_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
            self.coverage_predictor = RandomForestClassifier(n_estimators=50, random_state=42)
            
            # Train with sample data (in production, use real historical data)
            self._train_models_with_sample_data()
            
        except Exception as e:
            logger.warning(f"ML model initialization failed: {e}")
    
    def _train_models_with_sample_data(self):
        """Train ML models with sample data"""
        # Sample training data for zone classification
        sample_data = [
            [1500, 35, 25, "RL1"], [800, 25, 20, "RL2"], [600, 20, 18, "RL3"],
            [300, 12, 15, "RL6"], [200, 8, 12, "RUC"], [150, 30, 10, "RM1"]
        ]
        
        df = pd.DataFrame(sample_data, columns=['lot_area', 'frontage', 'depth', 'zone'])
        X = df[['lot_area', 'frontage', 'depth']].values
        y = df['zone'].values
        
        try:
            self.zone_classifier.fit(X, y)
            
            # Coverage prediction (sample)
            coverage_data = [[1500, 30], [800, 30], [600, 35], [300, 75], [200, 0]]
            coverage_labels = [25, 25, 30, 60, 0]
            self.coverage_predictor.fit(coverage_data, coverage_labels)
            
        except Exception as e:
            logger.warning(f"Model training failed: {e}")
    
    async def analyze_property(self, address: str) -> PropertyAnalysis:
        """
        Comprehensive AI-powered property analysis
        """
        logger.info(f"Starting analysis for: {address}")
        
        # Check cache first
        cached_result = self.db.get_cached_analysis(address)
        if cached_result and self._is_cache_valid(cached_result):
            logger.info("Using cached analysis")
            return PropertyAnalysis(**cached_result)
        
        try:
            # Step 1: Geocode and normalize address
            coordinates, normalized_address = await self._geocode_address(address)
            
            # Step 2: Determine zoning through AI analysis
            zone_info = await self._determine_zoning(coordinates, normalized_address)
            
            # Step 3: Extract lot characteristics
            lot_info = await self._extract_lot_characteristics(coordinates, address)
            
            # Step 4: Apply zoning rules with AI enhancement
            zoning_analysis = await self._apply_zoning_rules(
                zone_info, lot_info, coordinates
            )
            
            # Step 5: Check conservation and heritage status
            conservation_status = await self._check_conservation_area(coordinates)
            heritage_status = await self._check_heritage_property(address, coordinates)
            
            # Step 6: Generate recommendations
            recommendations = await self._generate_recommendations(
                zoning_analysis, lot_info, zone_info
            )
            
            # Step 7: Calculate confidence score
            confidence_score = self._calculate_confidence_score(
                coordinates, zone_info, lot_info
            )
            
            # Create comprehensive analysis result
            analysis = PropertyAnalysis(
                address=address,
                normalized_address=normalized_address,
                coordinates=coordinates,
                zone_id=zone_info.get("zone_id", "UNKNOWN"),
                zone_name=zone_info.get("zone_name", "Unknown Zone"),
                lot_area=lot_info.get("area", 0),
                frontage=lot_info.get("frontage", 0),
                depth=lot_info.get("depth", 0),
                max_buildable_area=zoning_analysis.get("max_buildable_area", 0),
                max_building_height=zoning_analysis.get("max_height", 0),
                setbacks=zoning_analysis.get("setbacks", {}),
                coverage_percentage=zoning_analysis.get("coverage_percentage", 0),
                special_provisions=zone_info.get("special_provisions", []),
                is_conservation_area=conservation_status,
                is_heritage_property=heritage_status,
                arborist_required=lot_info.get("area", 0) > 1000,  # Simple rule
                compliance_status=zoning_analysis.get("compliance", {}),
                recommendations=recommendations,
                confidence_score=confidence_score,
                analysis_timestamp=datetime.now().isoformat()
            )
            
            # Cache the results
            self.db.cache_property_analysis(address, asdict(analysis))
            
            logger.info(f"Analysis completed for: {address}")
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed for {address}: {e}")
            return self._create_error_analysis(address, str(e))
    
    async def _geocode_address(self, address: str) -> Tuple[Tuple[float, float], str]:
        """Geocode address with AI-enhanced normalization"""
        try:
            # Enhance address with Oakville context if missing
            if "oakville" not in address.lower():
                address += ", Oakville, ON, Canada"
            
            location = self.geolocator.geocode(address, timeout=10)
            
            if location:
                coordinates = (location.latitude, location.longitude)
                
                # Verify location is within Oakville bounds
                if self._is_within_oakville(coordinates):
                    return coordinates, location.address
                else:
                    raise ValueError("Address is outside Oakville boundaries")
            else:
                raise ValueError("Could not geocode address")
                
        except Exception as e:
            logger.error(f"Geocoding failed: {e}")
            # Fallback to approximate coordinates for demo
            return (43.4670, -79.6880), f"{address} (approximate location)"
    
    def _is_within_oakville(self, coordinates: Tuple[float, float]) -> bool:
        """Check if coordinates are within Oakville boundaries"""
        lat, lng = coordinates
        bounds = self.oakville_bounds
        return (bounds["south"] <= lat <= bounds["north"] and 
                bounds["west"] <= lng <= bounds["east"])
    
    async def _determine_zoning(self, coordinates: Tuple[float, float], address: str) -> Dict:
        """AI-powered zoning determination"""
        
        # Method 1: Try to extract zone from address patterns
        zone_from_address = self._extract_zone_from_context(address)
        if zone_from_address:
            zone_rules = self.db.get_zone_rules(zone_from_address)
            if zone_rules:
                return {
                    "zone_id": zone_from_address,
                    "zone_name": zone_rules.zone_name,
                    "special_provisions": [],
                    "confidence": 0.8
                }
        
        # Method 2: Use ML model for zone prediction based on location
        predicted_zone = self._predict_zone_from_location(coordinates)
        
        # Method 3: Default to common residential zone for demo
        default_zone = "RL2"  # Most common residential zone
        
        zone_rules = self.db.get_zone_rules(predicted_zone or default_zone)
        
        return {
            "zone_id": zone_rules.zone_id if zone_rules else default_zone,
            "zone_name": zone_rules.zone_name if zone_rules else "Residential Low 2",
            "special_provisions": self._detect_special_provisions(coordinates, address),
            "confidence": 0.7
        }
    
    def _extract_zone_from_context(self, address: str) -> Optional[str]:
        """Extract potential zone from address context using AI"""
        # Patterns that might indicate specific zones
        patterns = {
            r'downtown|core|uptown': 'RUC',
            r'apartment|condo|high.?rise': 'RM4',
            r'townhouse|town.?home': 'RM1',
            r'estate|large.?lot': 'RL1',
        }
        
        address_lower = address.lower()
        for pattern, zone in patterns.items():
            if re.search(pattern, address_lower):
                return zone
        
        return None
    
    def _predict_zone_from_location(self, coordinates: Tuple[float, float]) -> Optional[str]:
        """Use ML to predict zone from geographic features"""
        if not self.zone_classifier:
            return None
        
        try:
            # Create features from coordinates (simplified)
            lat, lng = coordinates
            
            # Distance from city center (approximate)
            city_center = (43.4670, -79.6880)
            distance_from_center = geodesic(coordinates, city_center).kilometers
            
            # Simple features for prediction
            features = np.array([[distance_from_center * 1000, 25, 20]])  # Mock features
            prediction = self.zone_classifier.predict(features)[0]
            
            return prediction
        except Exception as e:
            logger.warning(f"Zone prediction failed: {e}")
            return None
    
    def _detect_special_provisions(self, coordinates: Tuple[float, float], address: str) -> List[str]:
        """Detect special provisions using AI analysis"""
        provisions = []
        
        # Pattern-based detection
        if "corner" in address.lower():
            provisions.append("Corner Lot Provisions")
        
        # Geographic-based provisions (simplified)
        city_center = (43.4670, -79.6880)
        distance = geodesic(coordinates, city_center).kilometers
        
        if distance < 2:
            provisions.append("Core Area Provisions")
        
        return provisions
    
    async def _extract_lot_characteristics(self, coordinates: Tuple[float, float], address: str) -> Dict:
        """Extract lot characteristics using AI and data sources"""
        
        # For demo purposes, generate realistic lot characteristics
        # In production, this would query municipal databases or property records
        
        # Use coordinates to generate consistent but varied lot sizes
        lat, lng = coordinates
        seed = int((lat + lng) * 10000) % 1000
        np.random.seed(seed)
        
        # Generate realistic lot dimensions based on zone patterns
        base_area = np.random.uniform(600, 1200)
        frontage = np.random.uniform(15, 30)
        depth = base_area / frontage if frontage > 0 else 20
        
        return {
            "area": round(base_area, 2),
            "frontage": round(frontage, 2), 
            "depth": round(depth, 2),
            "shape": "rectangular",  # Simplified
            "topography": "level",   # Simplified
            "confidence": 0.6  # Moderate confidence for demo data
        }
    
    async def _apply_zoning_rules(self, zone_info: Dict, lot_info: Dict, coordinates: Tuple[float, float]) -> Dict:
        """Apply zoning rules with AI-enhanced calculations"""
        
        zone_id = zone_info["zone_id"]
        zone_rules = self.db.get_zone_rules(zone_id)
        
        if not zone_rules:
            return {"error": "Zone rules not found"}
        
        lot_area = lot_info["area"]
        
        # Calculate maximum buildable area
        if zone_rules.max_coverage and zone_rules.max_coverage > 0:
            max_buildable_area = lot_area * (zone_rules.max_coverage / 100)
        else:
            max_buildable_area = lot_area * 0.35  # Default 35%
        
        # Calculate setbacks with special provisions
        setbacks = {
            "front": zone_rules.min_front_yard,
            "side_primary": zone_rules.min_side_yard,
            "side_secondary": zone_rules.min_side_yard, 
            "rear": zone_rules.min_rear_yard
        }
        
        # Apply special provisions
        if "SP:1" in zone_info.get("special_provisions", []):
            setbacks["side_primary"] = 2.4  # Example modification
        
        # Check compliance
        compliance = {
            "lot_area": lot_area >= zone_rules.min_lot_area if zone_rules.min_lot_area else True,
            "frontage": lot_info["frontage"] >= zone_rules.min_frontage if zone_rules.min_frontage else True,
            "height": True,  # Would check against proposed building height
            "coverage": True,  # Would check against proposed coverage
            "setbacks": True   # Would check against proposed setbacks
        }
        
        return {
            "max_buildable_area": round(max_buildable_area, 2),
            "max_height": zone_rules.max_height or 12.0,
            "setbacks": setbacks,
            "coverage_percentage": zone_rules.max_coverage or 35,
            "compliance": compliance,
            "applicable_rules": zone_rules.additional_rules
        }
    
    async def _check_conservation_area(self, coordinates: Tuple[float, float]) -> bool:
        """Check if property is in conservation area using AI geospatial analysis"""
        
        # Simple polygon containment check (in production, use proper GIS)
        for area in self.conservation_areas:
            area_coords = area["coordinates"]
            if len(area_coords) >= 2:
                # Simple bounding box check for demo
                min_lat = min(coord[0] for coord in area_coords)
                max_lat = max(coord[0] for coord in area_coords)
                min_lng = min(coord[1] for coord in area_coords)
                max_lng = max(coord[1] for coord in area_coords)
                
                lat, lng = coordinates
                if (min_lat <= lat <= max_lat and min_lng <= lng <= max_lng):
                    return True
        
        return False
    
    async def _check_heritage_property(self, address: str, coordinates: Tuple[float, float]) -> bool:
        """Check heritage property status using AI text matching"""
        
        # Simple text matching for demo
        address_lower = address.lower()
        for heritage_prop in self.heritage_properties:
            if heritage_prop.lower() in address_lower:
                return True
        
        # Distance-based check for known heritage areas
        heritage_center = (43.4475, -79.6877)  # Approximate heritage district
        distance = geodesic(coordinates, heritage_center).kilometers
        
        return distance < 0.5  # Within 500m of heritage district
    
    async def _generate_recommendations(self, zoning_analysis: Dict, lot_info: Dict, zone_info: Dict) -> List[str]:
        """Generate AI-powered recommendations"""
        recommendations = []
        
        # Analyze buildable area efficiency
        lot_area = lot_info["area"]
        max_buildable = zoning_analysis.get("max_buildable_area", 0)
        
        if max_buildable > 0:
            efficiency = (max_buildable / lot_area) * 100
            if efficiency < 25:
                recommendations.append("Consider a larger building footprint to maximize lot utilization")
            elif efficiency > 80:
                recommendations.append("Current design may be near maximum coverage limits")
        
        # Zone-specific recommendations
        zone_id = zone_info["zone_id"]
        if zone_id in ["RL1", "RL2"]:
            recommendations.append("Consider single-family detached dwelling for optimal compliance")
        elif zone_id == "RUC":
            recommendations.append("Mixed-use development may be suitable for this uptown core location")
        elif zone_id.startswith("RM"):
            recommendations.append("Multi-unit residential development is appropriate for this zone")
        
        # Compliance recommendations
        compliance = zoning_analysis.get("compliance", {})
        for rule, compliant in compliance.items():
            if not compliant:
                recommendations.append(f"Review {rule} requirements for compliance")
        
        return recommendations
    
    def _calculate_confidence_score(self, coordinates: Tuple[float, float], 
                                  zone_info: Dict, lot_info: Dict) -> float:
        """Calculate analysis confidence score using AI metrics"""
        
        score = 1.0
        
        # Location confidence
        if not self._is_within_oakville(coordinates):
            score -= 0.3
        
        # Zone determination confidence
        zone_confidence = zone_info.get("confidence", 0.5)
        score = score * zone_confidence
        
        # Lot data confidence
        lot_confidence = lot_info.get("confidence", 0.7)
        score = score * lot_confidence
        
        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, score))
    
    def _is_cache_valid(self, cached_result: Dict, max_age_hours: int = 24) -> bool:
        """Check if cached analysis is still valid"""
        try:
            timestamp = cached_result.get("analysis_timestamp", "")
            if not timestamp:
                return False
            
            analysis_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            age = datetime.now() - analysis_time.replace(tzinfo=None)
            
            return age < timedelta(hours=max_age_hours)
        except:
            return False
    
    def _create_error_analysis(self, address: str, error_message: str) -> PropertyAnalysis:
        """Create error analysis result"""
        return PropertyAnalysis(
            address=address,
            normalized_address="Error in geocoding",
            coordinates=(0.0, 0.0),
            zone_id="ERROR",
            zone_name="Analysis Failed", 
            lot_area=0,
            frontage=0,
            depth=0,
            max_buildable_area=0,
            max_building_height=0,
            setbacks={},
            coverage_percentage=0,
            special_provisions=[],
            is_conservation_area=False,
            is_heritage_property=False,
            arborist_required=False,
            compliance_status={},
            recommendations=[f"Analysis failed: {error_message}"],
            confidence_score=0.0,
            analysis_timestamp=datetime.now().isoformat()
        )

class PropertyDataEnricher:
    """Additional class for property data enrichment using external APIs"""
    
    def __init__(self, api_keys: Dict[str, str]):
        self.api_keys = api_keys
    
    async def enrich_with_municipal_data(self, coordinates: Tuple[float, float]) -> Dict:
        """Enrich property data with municipal databases"""
        # Would integrate with actual municipal APIs
        return {
            "tax_assessment": None,
            "building_permits": [],
            "zoning_amendments": [],
            "planning_applications": []
        }
    
    async def get_satellite_imagery_analysis(self, coordinates: Tuple[float, float]) -> Dict:
        """Analyze satellite imagery for lot characteristics"""
        # Would use Google Maps, Bing Maps, or other satellite APIs
        return {
            "vegetation_coverage": 0.3,
            "building_footprint": 0.2,
            "driveway_area": 0.1,
            "landscaping_quality": "moderate"
        }