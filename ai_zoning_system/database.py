"""
Enhanced AI-Powered Database System for Zoning Regulations
Implements intelligent data storage and retrieval with ML capabilities
"""

import sqlite3
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from pathlib import Path
import json
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

@dataclass
class ZoningRule:
    zone_id: str
    zone_name: str
    min_lot_area: float
    min_frontage: float
    min_front_yard: float
    min_side_yard: float
    min_rear_yard: float
    max_height: float
    max_coverage: float
    special_provisions: Dict[str, Any]
    dwelling_types: List[str]
    additional_rules: Dict[str, Any]

@dataclass
class PropertyInfo:
    address: str
    zone: str
    coordinates: Tuple[float, float]
    lot_area: float
    frontage: float
    depth: float
    special_provisions: List[str]
    is_conservation: bool
    is_heritage: bool

class AIZoningDatabase:
    def __init__(self, db_path: str = "zoning_ai.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        
        # Initialize AI components with proper device handling
        import torch
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2', device=device)
        
        # Initialize ChromaDB with proper settings
        import chromadb.config as chroma_config
        settings = chroma_config.Settings(
            is_persistent=True,
            persist_directory="./chroma_db",
            anonymized_telemetry=False
        )
        self.chroma_client = chromadb.Client(settings)
        
        self._initialize_database()
        self._initialize_vector_store()
    
    def _initialize_database(self):
        """Initialize enhanced database schema with AI-ready structure"""
        cursor = self.conn.cursor()
        
        # Enhanced zoning rules table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS zoning_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_id TEXT UNIQUE NOT NULL,
            zone_name TEXT NOT NULL,
            zone_category TEXT NOT NULL,
            min_lot_area REAL,
            min_frontage REAL,
            min_front_yard REAL,
            min_side_yard_primary REAL,
            min_side_yard_secondary REAL,
            min_rear_yard REAL,
            min_flankage_yard REAL,
            max_height REAL,
            max_stories INTEGER,
            max_coverage_percentage REAL,
            max_floor_area_ratio REAL,
            dwelling_types TEXT,  -- JSON array
            special_provisions TEXT,  -- JSON object
            additional_rules TEXT,  -- JSON object
            rule_embedding BLOB,  -- Vector embedding for AI search
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Special provisions table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS special_provisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            provision_code TEXT UNIQUE NOT NULL,
            zone_id TEXT,
            description TEXT,
            modifications TEXT,  -- JSON object
            conditions TEXT,  -- JSON array
            embedding BLOB,
            FOREIGN KEY (zone_id) REFERENCES zoning_rules (zone_id)
        )
        """)
        
        # Property analysis cache
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS property_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT UNIQUE NOT NULL,
            normalized_address TEXT,
            coordinates_lat REAL,
            coordinates_lng REAL,
            zone_id TEXT,
            lot_area REAL,
            frontage REAL,
            depth REAL,
            is_conservation BOOLEAN DEFAULT 0,
            is_heritage BOOLEAN DEFAULT 0,
            last_verified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            analysis_result TEXT,  -- JSON object
            confidence_score REAL
        )
        """)
        
        # Conservation areas table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS conservation_areas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            area_name TEXT NOT NULL,
            boundary_polygon TEXT,  -- GeoJSON
            authority TEXT,
            restrictions TEXT,  -- JSON object
            website_url TEXT
        )
        """)
        
        # Heritage properties table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS heritage_properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT NOT NULL,
            property_name TEXT,
            designation_type TEXT,
            designation_date TEXT,
            heritage_attributes TEXT,  -- JSON array
            restrictions TEXT,  -- JSON object
            coordinates_lat REAL,
            coordinates_lng REAL
        )
        """)
        
        self.conn.commit()
        self._populate_initial_data()
    
    def _initialize_vector_store(self):
        """Initialize vector database for semantic search"""
        try:
            self.rule_collection = self.chroma_client.get_or_create_collection(
                name="zoning_rules",
                metadata={"description": "Zoning rules with semantic embeddings"}
            )
            self.provision_collection = self.chroma_client.get_or_create_collection(
                name="special_provisions", 
                metadata={"description": "Special provisions with semantic search"}
            )
        except Exception as e:
            print(f"Warning: Could not initialize vector store: {e}")
            self.rule_collection = None
            self.provision_collection = None
    
    def _populate_initial_data(self):
        """Populate database with comprehensive Oakville zoning data"""
        cursor = self.conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM zoning_rules")
        if cursor.fetchone()[0] > 0:
            return
        
        # Enhanced zoning data with all residential zones
        zoning_data = [
            # RL1 - Large Lot Residential
            {
                "zone_id": "RL1",
                "zone_name": "Residential Low 1",
                "zone_category": "Residential Low",
                "min_lot_area": 1393.5,
                "min_frontage": 30.5,
                "min_front_yard": 10.5,
                "min_side_yard_primary": 4.2,
                "min_side_yard_secondary": 4.2,
                "min_rear_yard": 10.5,
                "min_flankage_yard": 4.2,
                "max_height": 10.5,
                "max_stories": None,
                "max_coverage_percentage": 30.0,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["detached"]),
                "special_provisions": json.dumps({
                    "corner_lot_reduction": {"min_lot_area": 1393.5, "min_frontage": 30.5},
                    "garage_side_yard_reduction": {"conditions": ["attached_garage"], "reduction": 0},
                    "subdivision_flexibility": {"registered_after": "1965-11-01", "reduction": 4.5}
                }),
                "additional_rules": json.dumps({
                    "single_storey_extension": {"max_depth": 20.0, "rear_extension": 3.0},
                    "height_notes": "Subject to -0 suffix zone modifications"
                })
            },
            # RL2 - Standard Residential
            {
                "zone_id": "RL2",
                "zone_name": "Residential Low 2", 
                "zone_category": "Residential Low",
                "min_lot_area": 836.0,
                "min_frontage": 22.5,
                "min_front_yard": 9.0,
                "min_side_yard_primary": 2.4,
                "min_side_yard_secondary": 2.4,
                "min_rear_yard": 7.5,
                "min_flankage_yard": 3.5,
                "max_height": 12.0,
                "max_stories": None,
                "max_coverage_percentage": 30.0,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["detached"]),
                "special_provisions": json.dumps({
                    "garage_reduction": {"side_yard_reduction": 1.2, "conditions": ["attached_garage"]},
                    "corner_lot": {"rear_yard_reduction": 3.5, "required_side_yard": 3.0}
                }),
                "additional_rules": json.dumps({
                    "subdivision_flexibility": True,
                    "height_suffix_zone": "-0 suffix modifications apply"
                })
            },
            # RL3 - Medium Density Residential
            {
                "zone_id": "RL3",
                "zone_name": "Residential Low 3",
                "zone_category": "Residential Low", 
                "min_lot_area": 557.5,
                "min_frontage": 18.0,
                "min_front_yard": 7.5,
                "min_side_yard_primary": 2.4,
                "min_side_yard_secondary": 1.2,
                "min_rear_yard": 7.5,
                "min_flankage_yard": 3.5,
                "max_height": 12.0,
                "max_stories": None,
                "max_coverage_percentage": 35.0,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["detached"]),
                "special_provisions": json.dumps({
                    "dual_side_yards": {"primary": 2.4, "secondary": 1.2},
                    "garage_provisions": {"both_sides_reduction": 1.2}
                }),
                "additional_rules": json.dumps({})
            },
            # RL6 - Compact Residential
            {
                "zone_id": "RL6",
                "zone_name": "Residential Low 6",
                "zone_category": "Residential Low",
                "min_lot_area": 250.0,
                "min_frontage": 11.0,
                "min_front_yard": 3.0,
                "min_side_yard_primary": 1.2,
                "min_side_yard_secondary": 0.6,
                "min_rear_yard": 7.0,
                "min_flankage_yard": 3.0,
                "max_height": 10.5,
                "max_stories": 2,
                "max_coverage_percentage": None,
                "max_floor_area_ratio": 75.0,
                "dwelling_types": json.dumps(["detached"]),
                "special_provisions": json.dumps({
                    "corner_lot": {"min_area": 285.0, "min_frontage": 12.5},
                    "floor_area_limit": {"max_area": 355.0, "ratio_based": True}
                }),
                "additional_rules": json.dumps({
                    "daylight_triangle_setback": 0.7
                })
            },
            # RUC - Residential Uptown Core
            {
                "zone_id": "RUC",
                "zone_name": "Residential Uptown Core",
                "zone_category": "Mixed Use",
                "min_lot_area": 220.0,
                "min_frontage": 7.0,
                "min_front_yard": 3.0,
                "min_side_yard_primary": 0.6,
                "min_side_yard_secondary": 0.6,
                "min_rear_yard": 3.0,
                "min_flankage_yard": 2.0,
                "max_height": 12.0,
                "max_stories": 3,
                "max_coverage_percentage": None,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["detached", "semi-detached", "townhouse"]),
                "special_provisions": json.dumps({
                    "per_dwelling_area": {"detached": 220.0, "semi": 350.0, "town": 150.0},
                    "special_setbacks": {"glenashton_parkhaven": 4.5},
                    "lane_access": {"rear_setback": 0.3, "garage_allowed": True}
                }),
                "additional_rules": json.dumps({
                    "parking_regulations": "Section 6.8 applies",
                    "accessory_building_height": 5.5
                })
            },
            # RM1 - Townhouse Medium Density
            {
                "zone_id": "RM1", 
                "zone_name": "Residential Medium 1",
                "zone_category": "Residential Medium",
                "min_lot_area": 135.0,  # per dwelling
                "min_frontage": 30.5,
                "min_front_yard": 4.5,
                "min_side_yard_primary": 1.2,
                "min_side_yard_secondary": 1.2,
                "min_rear_yard": 6.0,
                "min_flankage_yard": 3.0,
                "max_height": 12.0,
                "max_stories": 3,
                "max_coverage_percentage": None,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["townhouse"]),
                "special_provisions": json.dumps({
                    "per_dwelling_calculation": True,
                    "separation_distance": 2.4,
                    "landscaping_requirement": 10.0
                }),
                "additional_rules": json.dumps({
                    "daylight_triangle": 0.7
                })
            },
            # RM4 - Apartment High Density
            {
                "zone_id": "RM4",
                "zone_name": "Residential Medium 4", 
                "zone_category": "Residential Medium",
                "min_lot_area": 1486.5,
                "min_frontage": 24.0,
                "min_front_yard": 6.0,
                "min_side_yard_primary": 4.5,
                "min_side_yard_secondary": 4.5,
                "min_rear_yard": 6.0,
                "min_flankage_yard": 3.0,
                "max_height": 15.0,
                "max_stories": 4,
                "max_coverage_percentage": None,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["apartment"]),
                "special_provisions": json.dumps({
                    "separation_distance": 2.4,
                    "landscaping_requirement": 10.0
                }),
                "additional_rules": json.dumps({})
            },
            # RH - Residential High
            {
                "zone_id": "RH",
                "zone_name": "Residential High",
                "zone_category": "Residential High", 
                "min_lot_area": 1858.0,
                "min_frontage": 24.0,
                "min_front_yard": 7.5,
                "min_side_yard_primary": 4.5,
                "min_side_yard_secondary": 4.5,
                "min_rear_yard": 7.5,
                "min_flankage_yard": 3.5,
                "max_height": None,  # Height legally existing
                "max_stories": None,
                "max_coverage_percentage": 35.0,
                "max_floor_area_ratio": None,
                "dwelling_types": json.dumps(["apartment"]),
                "special_provisions": json.dumps({
                    "height_legally_existing": True,
                    "landscaping_requirement": 10.0
                }),
                "additional_rules": json.dumps({
                    "height_note": "The height legally existing on the lot on the effective date of this By-law"
                })
            }
        ]
        
        # Insert zoning data
        for zone in zoning_data:
            cursor.execute("""
                INSERT OR REPLACE INTO zoning_rules 
                (zone_id, zone_name, zone_category, min_lot_area, min_frontage,
                 min_front_yard, min_side_yard_primary, min_side_yard_secondary,
                 min_rear_yard, min_flankage_yard, max_height, max_stories,
                 max_coverage_percentage, max_floor_area_ratio, dwelling_types,
                 special_provisions, additional_rules)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                zone["zone_id"], zone["zone_name"], zone["zone_category"],
                zone["min_lot_area"], zone["min_frontage"], zone["min_front_yard"],
                zone["min_side_yard_primary"], zone["min_side_yard_secondary"],
                zone["min_rear_yard"], zone["min_flankage_yard"], zone["max_height"],
                zone["max_stories"], zone["max_coverage_percentage"], 
                zone["max_floor_area_ratio"], zone["dwelling_types"],
                zone["special_provisions"], zone["additional_rules"]
            ))
        
        # Add sample special provisions
        special_provisions = [
            {
                "provision_code": "SP:1",
                "zone_id": "RL2",
                "description": "Modified side yard requirements for specific properties",
                "modifications": json.dumps({
                    "min_side_yard_primary": 2.4,
                    "conditions": ["attached_garage_not_required"]
                }),
                "conditions": json.dumps(["property_specific", "municipal_approval"])
            },
            {
                "provision_code": "SP:15",
                "zone_id": "RUC", 
                "description": "Mixed use provisions for uptown core",
                "modifications": json.dumps({
                    "commercial_ground_floor": True,
                    "residential_upper_floors": True
                }),
                "conditions": json.dumps(["arterial_road_frontage", "parking_provided"])
            }
        ]
        
        for provision in special_provisions:
            cursor.execute("""
                INSERT OR REPLACE INTO special_provisions
                (provision_code, zone_id, description, modifications, conditions)
                VALUES (?, ?, ?, ?, ?)
            """, (
                provision["provision_code"], provision["zone_id"],
                provision["description"], provision["modifications"],
                provision["conditions"]
            ))
        
        self.conn.commit()
    
    def get_zone_rules(self, zone_id: str) -> Optional[ZoningRule]:
        """Retrieve comprehensive zoning rules for a specific zone"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM zoning_rules WHERE zone_id = ?
        """, (zone_id,))
        
        result = cursor.fetchone()
        if not result:
            return None
        
        # Convert to ZoningRule object
        columns = [description[0] for description in cursor.description]
        row_dict = dict(zip(columns, result))
        
        return ZoningRule(
            zone_id=row_dict["zone_id"],
            zone_name=row_dict["zone_name"],
            min_lot_area=row_dict["min_lot_area"] or 0,
            min_frontage=row_dict["min_frontage"] or 0,
            min_front_yard=row_dict["min_front_yard"] or 0,
            min_side_yard=row_dict["min_side_yard_primary"] or 0,
            min_rear_yard=row_dict["min_rear_yard"] or 0,
            max_height=row_dict["max_height"] or float('inf'),
            max_coverage=row_dict["max_coverage_percentage"] or 100,
            special_provisions=json.loads(row_dict["special_provisions"] or "{}"),
            dwelling_types=json.loads(row_dict["dwelling_types"] or "[]"),
            additional_rules=json.loads(row_dict["additional_rules"] or "{}")
        )
    
    def get_special_provisions(self, provision_codes: List[str]) -> List[Dict]:
        """Retrieve special provisions by codes"""
        cursor = self.conn.cursor()
        placeholders = ",".join("?" * len(provision_codes))
        cursor.execute(f"""
            SELECT * FROM special_provisions 
            WHERE provision_code IN ({placeholders})
        """, provision_codes)
        
        results = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        return [dict(zip(columns, row)) for row in results]
    
    def cache_property_analysis(self, address: str, analysis: Dict):
        """Cache property analysis results for faster retrieval"""
        cursor = self.conn.cursor()
        # Handle coordinates tuple properly
        coordinates = analysis.get("coordinates", (0, 0))
        lat = coordinates[0] if isinstance(coordinates, (tuple, list)) and len(coordinates) >= 1 else 0
        lng = coordinates[1] if isinstance(coordinates, (tuple, list)) and len(coordinates) >= 2 else 0
        
        cursor.execute("""
            INSERT OR REPLACE INTO property_cache
            (address, normalized_address, coordinates_lat, coordinates_lng,
             zone_id, lot_area, frontage, depth, is_conservation, is_heritage,
             analysis_result, confidence_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            address,
            analysis.get("normalized_address", ""),
            lat,
            lng, 
            analysis.get("zone_id", ""),
            analysis.get("lot_area"),
            analysis.get("frontage"),
            analysis.get("depth"),
            analysis.get("is_conservation_area", False),
            analysis.get("is_heritage_property", False),
            json.dumps(analysis),
            analysis.get("confidence_score", 1.0)
        ))
        self.conn.commit()
    
    def get_cached_analysis(self, address: str) -> Optional[Dict]:
        """Retrieve cached property analysis"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT analysis_result FROM property_cache
            WHERE address = ? OR normalized_address = ?
            ORDER BY last_verified DESC LIMIT 1
        """, (address, address))
        
        result = cursor.fetchone()
        if result:
            return json.loads(result[0])
        return None
    
    def semantic_search_rules(self, query: str, limit: int = 5) -> List[Dict]:
        """Perform semantic search on zoning rules"""
        if not self.rule_collection:
            return []
        
        try:
            results = self.rule_collection.query(
                query_texts=[query],
                n_results=limit
            )
            return results
        except Exception as e:
            print(f"Semantic search error: {e}")
            return []
    
    def close(self):
        """Close database connections"""
        if self.conn:
            self.conn.close()