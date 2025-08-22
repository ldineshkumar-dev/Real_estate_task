"""
AI-Powered Chatbot for Real Estate Zoning System
Provides intelligent assistance for Oakville zoning regulations and property analysis
"""

import asyncio
import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import uuid

# LLM and AI imports
try:
    from groq import Groq
    import os
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

# Fallback to transformers if Groq not available
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

# OpenAI as additional fallback
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Vector search and embeddings
try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    from chromadb.config import Settings
    VECTOR_SEARCH_AVAILABLE = True
except ImportError:
    VECTOR_SEARCH_AVAILABLE = False

import sqlite3
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class ChatMessage:
    """Represents a chat message"""
    id: str
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str
    context: Optional[Dict] = None
    intent: Optional[str] = None
    confidence: Optional[float] = None

@dataclass
class ChatSession:
    """Represents a chat session with context"""
    session_id: str
    messages: List[ChatMessage]
    created_at: str
    last_activity: str
    user_context: Dict
    analysis_context: Optional[Dict] = None

class IntentClassifier:
    """Classifies user intents for better response routing"""
    
    def __init__(self):
        self.intent_patterns = {
            "zoning_rules": [
                r"(?i)(zoning|zone|RL\d+|RM\d+|RUC|RH)\s+(rule|regulation|requirement)",
                r"(?i)(what is|tell me about|explain)\s+(RL\d+|RM\d+|RUC|RH)",
                r"(?i)(minimum|maximum)\s+(lot size|frontage|setback|height|coverage)",
                r"(?i)(zoning by-?law|municipal regulation|oakville zoning)"
            ],
            "calculation_help": [
                r"(?i)(calculate|computation|formula)\s+(setback|coverage|height|area)",
                r"(?i)(how to calculate|how do I calculate|calculation method)",
                r"(?i)(building envelope|buildable area|floor area ratio)",
                r"(?i)(coverage percentage|lot utilization|building potential)"
            ],
            "special_provisions": [
                r"(?i)(special provision|SP:\d+|exception|modification)",
                r"(?i)(property.specific|unique requirement|special rule)",
                r"(?i)(corner lot|heritage property|conservation area)\s+(provision|rule)"
            ],
            "heritage_conservation": [
                r"(?i)(heritage|conservation|protected|designated)\s+(property|area|site)",
                r"(?i)(conservation halton|heritage committee|protected area)",
                r"(?i)(environmental restriction|tree preservation|arborist)"
            ],
            "property_analysis": [
                r"(?i)(analyze|analysis|assess)\s+(property|address|lot)",
                r"(?i)(property report|zoning compliance|building potential)",
                r"(?i)(what can I build|development potential|construction allowance)"
            ],
            "pdf_questions": [
                r"(?i)(document|by-?law|regulation|section \d+)",
                r"(?i)(official document|municipal document|zoning map)",
                r"(?i)(where can I find|show me the document|reference)"
            ],
            "system_help": [
                r"(?i)(how to use|help|guide|tutorial|instruction)",
                r"(?i)(what can you do|capabilities|features)",
                r"(?i)(getting started|user guide|documentation)"
            ],
            "greeting": [
                r"(?i)^(hello|hi|hey|good morning|good afternoon|good evening)",
                r"(?i)^(greetings|welcome|start)"
            ],
            "general_inquiry": [
                r"(?i)(what|how|why|when|where|who)\s+",
                r"(?i)(tell me|explain|describe|define)"
            ]
        }
    
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """Classify user intent from message"""
        scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            max_score = 0
            for pattern in patterns:
                if re.search(pattern, message):
                    # Basic scoring based on pattern match
                    score = len(re.findall(pattern, message)) * 0.3
                    max_score = max(max_score, score)
            scores[intent] = max_score
        
        if not any(scores.values()):
            return "general_inquiry", 0.5
        
        best_intent = max(scores, key=scores.get)
        confidence = min(scores[best_intent] + 0.5, 1.0)
        
        return best_intent, confidence

class SafetyFilter:
    """Filters content to ensure chatbot stays within domain and PDF/task related content"""
    
    def __init__(self):
        self.allowed_topics = {
            "zoning", "real estate", "property", "building", "regulations",
            "oakville", "setbacks", "coverage", "height", "conservation",
            "heritage", "permits", "bylaw", "analysis", "calculation",
            "residential", "commercial", "industrial", "municipal",
            "planning", "development", "construction", "lot", "frontage",
            "pdf", "document", "report", "file", "upload", "attachment",
            "zone", "rl1", "rl2", "rl3", "rm1", "rm2", "rm3", "rm4", "ruc", "rh"
        }
        
        self.restricted_topics = {
            "politics", "religion", "personal", "medical", "financial advice",
            "legal advice", "investment", "market prediction", "stocks",
            "weather", "sports", "entertainment", "cooking", "travel",
            "general knowledge", "history", "science", "technology"
        }
        
        self.restriction_responses = [
            "Sorry, I can't help with that. I'm designed to assist only with Oakville zoning and real estate questions, or questions related to uploaded PDF documents and task analysis.",
            "I apologize, but I can only provide assistance with property analysis, zoning regulations, PDF document analysis, and task-related queries for Oakville real estate.",
            "Sorry, that's outside my expertise. Please ask questions about Oakville zoning, building regulations, property analysis, or content from uploaded documents.",
            "I can't assist with that topic. My focus is on Oakville zoning compliance, property analysis, PDF document processing, and related real estate tasks."
        ]
    
    def is_allowed_topic(self, message: str) -> bool:
        """Check if the message topic is allowed (PDF/task related or zoning related)"""
        message_lower = message.lower()
        
        # First check for explicitly restricted topics
        if any(topic in message_lower for topic in self.restricted_topics):
            return False
        
        # Allow if directly related to allowed topics
        if any(topic in message_lower for topic in self.allowed_topics):
            return True
        
        # Allow questions that seem property/zoning related even if keywords don't match exactly
        property_indicators = [
            "build", "construct", "permit", "approval", "compliance",
            "requirement", "restriction", "allowable", "maximum", "minimum",
            "floor", "area", "ratio", "envelope", "footage", "square", "meter", "metres",
            "distance", "measurement", "calculate", "formula", "rule"
        ]
        
        # PDF and document related terms
        document_indicators = [
            "document", "file", "pdf", "upload", "attachment", "content",
            "section", "page", "chapter", "paragraph", "text", "reference"
        ]
        
        # Check for property/zoning indicators
        if any(indicator in message_lower for indicator in property_indicators):
            return True
            
        # Check for document/PDF related indicators
        if any(indicator in message_lower for indicator in document_indicators):
            return True
        
        # If message is very short (greeting, simple question), allow it
        if len(message.split()) <= 3:
            return True
            
        return False
    
    def get_restriction_message(self) -> str:
        """Get a random restriction message"""
        import random
        return random.choice(self.restriction_responses)

class ContextManager:
    """Manages conversation context and session state"""
    
    def __init__(self):
        self.sessions = {}
        self.max_context_messages = 10
    
    def create_session(self, session_id: str = None) -> str:
        """Create a new chat session"""
        if not session_id:
            session_id = str(uuid.uuid4())
        
        session = ChatSession(
            session_id=session_id,
            messages=[],
            created_at=datetime.now().isoformat(),
            last_activity=datetime.now().isoformat(),
            user_context={}
        )
        
        self.sessions[session_id] = session
        return session_id
    
    def add_message(self, session_id: str, message: ChatMessage):
        """Add a message to the session"""
        if session_id not in self.sessions:
            self.create_session(session_id)
        
        session = self.sessions[session_id]
        session.messages.append(message)
        session.last_activity = datetime.now().isoformat()
        
        # Keep only recent messages for context
        if len(session.messages) > self.max_context_messages:
            session.messages = session.messages[-self.max_context_messages:]
    
    def get_context(self, session_id: str) -> Dict:
        """Get conversation context for the session"""
        if session_id not in self.sessions:
            return {}
        
        session = self.sessions[session_id]
        
        # Build context from recent messages
        recent_messages = session.messages[-5:] if session.messages else []
        
        context = {
            "recent_messages": [
                {"role": msg.role, "content": msg.content, "intent": msg.intent}
                for msg in recent_messages
            ],
            "session_info": {
                "created_at": session.created_at,
                "message_count": len(session.messages)
            },
            "user_context": session.user_context,
            "analysis_context": session.analysis_context
        }
        
        return context
    
    def set_analysis_context(self, session_id: str, analysis_data: Dict):
        """Set current analysis context for the session"""
        if session_id not in self.sessions:
            self.create_session(session_id)
        
        self.sessions[session_id].analysis_context = analysis_data
    
    def clear_session(self, session_id: str):
        """Clear a specific session"""
        if session_id in self.sessions:
            del self.sessions[session_id]

class ZoningKnowledgeBase:
    """Knowledge base for zoning information and document search"""
    
    def __init__(self, zoning_database=None):
        self.zoning_db = zoning_database
        self.vector_store = None
        self.embedding_model = None
        self.knowledge_cache = {}
        
        if VECTOR_SEARCH_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                self.vector_store = chromadb.PersistentClient(path="./chroma_db")
                self.knowledge_collection = self.vector_store.get_or_create_collection(
                    name="zoning_knowledge",
                    metadata={"description": "Zoning knowledge base for chatbot"}
                )
            except Exception as e:
                logger.warning(f"Vector search initialization failed: {e}")
    
    def initialize_knowledge_base(self):
        """Initialize the knowledge base with comprehensive zoning data"""
        try:
            logger.info("🔄 Initializing comprehensive zoning knowledge base...")
            
            # Load zoning rules knowledge
            self._load_zoning_rules_knowledge()
            
            # Load enhanced FAQ and common questions
            self._load_faq_knowledge()
            
            # Load calculation methods and formulas
            self._load_calculation_knowledge()
            
            # Load zone-specific detailed information
            self._load_detailed_zone_knowledge()
            
            logger.info("✅ Knowledge base initialized successfully with enhanced zoning data")
        except Exception as e:
            logger.error(f"❌ Failed to initialize knowledge base: {e}")
    
    def _load_detailed_zone_knowledge(self):
        """Load detailed information for each zone type from extracted PDF data"""
        # Load comprehensive zone data from the extracted Oakville Zoning By-law 2014-014
        detailed_zones = [
            {
                "zone_id": "RL1",
                "zone_name": "Residential Low 1",
                "description": "Low density residential zone for large single-detached homes",
                "content": "RL1 zone permits detached dwellings, attached/detached additional residential units, bed & breakfast, conservation use, day care, emergency service facility, home occupation, park public, private home day care, short-term accommodation, and stormwater management facility. Minimum lot area 1,393.5 m², minimum frontage 30.5m. Setbacks: front 10.5m, flankage 4.2m, interior side 4.2m, rear 10.5m. Maximum height 10.5m, maximum coverage 30%, maximum dwelling depth 20.0m."
            },
            {
                "zone_id": "RL2", 
                "zone_name": "Residential Low 2",
                "description": "Standard residential zone for single and semi-detached homes",
                "content": "RL2 permits detached dwellings, attached/detached additional residential units, bed & breakfast, conservation use, day care, emergency service facility, home occupation, park public, private home day care, short-term accommodation, and stormwater management facility. Minimum lot area 836.0 m², minimum frontage 22.5m. Setbacks: front 9.0m, flankage 3.5m, interior side 2.4m, rear 7.5m. Maximum height 12.0m, maximum coverage 30%."
            },
            {
                "zone_id": "RL3",
                "zone_name": "Residential Low 3", 
                "description": "Medium density residential for smaller lots",
                "content": "RL3 permits detached dwellings, attached/detached additional residential units, bed & breakfast, conservation use, day care, emergency service facility, home occupation, park public, private home day care, short-term accommodation, and stormwater management facility. Minimum lot area 557.5 m², minimum frontage 18.0m. Setbacks: front 7.5m, flankage 3.5m, interior side 2.4m & 1.2m, rear 7.5m. Maximum height 12.0m, maximum coverage 35%."
            },
            {
                "zone_id": "RL4",
                "zone_name": "Residential Low 4",
                "description": "Medium density residential for smaller lots",
                "content": "RL4 permits same uses as RL3. Minimum lot area 511.0 m², minimum frontage 16.5m. Setbacks: front 7.5m, flankage 3.5m, interior side 2.4m & 1.2m, rear 7.5m. Maximum height 12.0m, maximum coverage 35%."
            },
            {
                "zone_id": "RL5",
                "zone_name": "Residential Low 5",
                "description": "Medium density residential for smaller lots",
                "content": "RL5 permits same uses as RL3. Minimum lot area 464.5 m², minimum frontage 15.0m. Setbacks: front 7.5m, flankage 3.5m, interior side 2.4m & 1.2m, rear 7.5m. Maximum height 12.0m, maximum coverage 35%."
            },
            {
                "zone_id": "RL6",
                "zone_name": "Residential Low 6",
                "description": "Higher density residential for small lots",
                "content": "RL6 permits same uses as RL3. Minimum lot area 250.0 m² (285.0 m² for corner lots), minimum frontage 11.0m (12.5m for corner lots). Setbacks: front 3.0m, flankage 3.0m, interior side 1.2m & 0.6m, rear 7.0m. Maximum height 10.5m, maximum 2 storeys, maximum residential floor area ratio 75% or 355.0 m² whichever is less."
            },
            {
                "zone_id": "RL7",
                "zone_name": "Residential Low 7",
                "description": "Medium density allowing detached and semi-detached dwellings",
                "content": "RL7 permits detached and semi-detached dwellings with same accessory uses as other RL zones. Detached: min lot area 557.5 m², frontage 18.5m, setbacks front 7.5m, sides 1.8m & 1.2m, rear 7.5m. Semi-detached: min lot area 743.0 m², frontage 21.0m, setbacks front 7.5m, sides 3.0m, rear 7.5m. Maximum height 12.0m, maximum coverage 35%."
            },
            {
                "zone_id": "RL8",
                "zone_name": "Residential Low 8",
                "description": "Higher density allowing very small lots",
                "content": "RL8 permits detached and semi-detached dwellings. Detached: min lot area 360.0 m² (405.0 m² corner), frontage 12.0m (13.5m corner), setbacks front 4.5m, sides 0.6m (2.4m aggregate), rear 7.5m. Semi-detached: min lot area 450.0 m² (510.0 m² corner), frontage 18.0m (20.0m corner). Maximum height 10.5m, 2 storeys, residential floor area ratio 65%."
            },
            {
                "zone_id": "RL9",
                "zone_name": "Residential Low 9",
                "description": "High density allowing very small lots",
                "content": "RL9 permits detached and semi-detached dwellings. Detached: min lot area 270.0 m² (315.0 m² corner), frontage 9.0m (10.5m corner), setbacks front 4.5m, sides 0.6m (2.4m aggregate), rear 7.5m. Semi-detached: min lot area 450.0 m² (510.0 m² corner), frontage 15.0m (17.0m corner). Maximum height 10.5m, 2 storeys, residential floor area ratio 65%."
            },
            {
                "zone_id": "RL10",
                "zone_name": "Residential Low 10",
                "description": "Medium density allowing detached and duplex dwellings",
                "content": "RL10 permits detached and duplex dwellings with same accessory uses. Detached: min lot area 464.5 m², frontage 15.0m, setbacks front 7.5m, sides 2.4m & 1.2m, rear 7.5m, max coverage 35%. Duplex: min lot area 743.0 m², frontage 21.0m, setbacks front 7.5m, sides 3.5m, rear 7.5m, max coverage 25%. Maximum height 12.0m."
            },
            {
                "zone_id": "RL11",
                "zone_name": "Residential Low 11",
                "description": "Medium density zone for linked dwellings",
                "content": "RL11 permits linked dwellings only plus standard accessory uses. Minimum lot area 650.0 m², minimum frontage 18.0m. Setbacks: front 6.0m, flankage 3.5m, interior side 1.5m & 0.6m, rear 7.5m (3.5m on corner with 3.0m side). Maximum height 12.0m, maximum coverage 35%."
            },
            {
                "zone_id": "RUC",
                "zone_name": "Residential Uptown Core",
                "description": "Urban intensification zone allowing multiple dwelling types",
                "content": "RUC permits detached, semi-detached, and townhouse dwellings plus standard accessory uses. Detached: min lot area 220.0 m², frontage 7.0m. Semi-detached: min lot area 350.0 m², frontage 11.0m. Townhouse: min lot area 150.0 m² per dwelling, frontage 14.5m. All types: setbacks front 3.0m (4.5m near Glenashton/Parkhaven), flankage 2.0m, interior side 0.6m, rear 3.0m (13.0m if lot depth ≥30m). Maximum height 12.0m, 3 storeys."
            },
            {
                "zone_id": "RM1",
                "zone_name": "Residential Medium 1",
                "description": "Medium density zone for townhouse dwellings",
                "content": "RM1 permits townhouse dwellings, attached/detached additional residential units, conservation use, day care, emergency service facility, home occupation, park public, private home daycare, short-term accommodation, and stormwater management facility. Minimum lot area 135.0 m² per dwelling, minimum frontage 30.5m. Setbacks: front 4.5m, flankage 3.0m, interior side 1.2m, rear 6.0m. Maximum height 12.0m, 3 storeys, minimum landscaping 10%."
            },
            {
                "zone_id": "RM2",
                "zone_name": "Residential Medium 2",
                "description": "Medium density zone for back-to-back townhouse dwellings",
                "content": "RM2 permits back-to-back townhouse dwellings, conservation use, day care, emergency service facility, home occupation, park public, private home daycare, short-term accommodation, and stormwater management facility. Minimum lot area 135.0 m² per dwelling, minimum frontage 30.5m. Setbacks: front 6.0m, flankage 3.0m, interior side 1.2m, rear 0.0m. Maximum height 12.0m, 3 storeys, minimum landscaping 10%."
            },
            {
                "zone_id": "RM3",
                "zone_name": "Residential Medium 3",
                "description": "Medium density zone for stacked townhouse and apartment dwellings",
                "content": "RM3 permits apartment dwellings, stacked townhouse dwellings, conservation use, day care, emergency service facility, home occupation, long term care facility, park public, private home daycare, retirement home, short-term accommodation, and stormwater management facility. Minimum lot area 1,486.5 m², minimum frontage 24.0m. Setbacks: front 6.0m, flankage 3.0m, interior side 1.2m, rear 6.0m. Maximum height 12.0m, 3 storeys, minimum landscaping 10%."
            },
            {
                "zone_id": "RM4",
                "zone_name": "Residential Medium 4",
                "description": "Medium density zone for apartment dwellings",
                "content": "RM4 permits apartment dwellings, conservation use, day care, emergency service facility, home occupation, long term care facility, park public, private home daycare, retail store (accessory), retirement home, short-term accommodation, and stormwater management facility. Minimum lot area 1,486.5 m², minimum frontage 24.0m. Setbacks: front 6.0m, flankage 3.0m, interior side 4.5m, rear 6.0m. Maximum height 15.0m, 4 storeys, minimum landscaping 10%."
            },
            {
                "zone_id": "RH",
                "zone_name": "Residential High",
                "description": "High density zone for apartment dwellings",
                "content": "RH permits apartment dwellings, conservation use, day care, emergency service facility, home occupation, long term care facility, park public, private home daycare, retail store (accessory), retirement home, short-term accommodation, and stormwater management facility. Minimum lot area 1,858.0 m², minimum frontage 24.0m. Setbacks: front 7.5m, flankage 3.5m, interior side 4.5m, rear 7.5m. Maximum height is the legally existing height on the effective date, maximum coverage 35%, minimum landscaping 10%."
            }
        ]
        
        for zone_info in detailed_zones:
            knowledge_text = f"Zone: {zone_info['zone_id']} - {zone_info['zone_name']}\nDescription: {zone_info['description']}\nDetails: {zone_info['content']}"
            
            if self.vector_store and self.knowledge_collection:
                try:
                    self.knowledge_collection.add(
                        documents=[knowledge_text],
                        metadatas=[{
                            "type": "detailed_zone", 
                            "zone_id": zone_info["zone_id"],
                            "zone_name": zone_info["zone_name"]
                        }],
                        ids=[f"detailed_{zone_info['zone_id']}"]
                    )
                except Exception as e:
                    logger.warning(f"Failed to add detailed zone {zone_info['zone_id']} to vector store: {e}")
            
            self.knowledge_cache[f"detailed_{zone_info['zone_id']}"] = knowledge_text
    
    def _load_zoning_rules_knowledge(self):
        """Load zoning rules into knowledge base"""
        if not self.zoning_db:
            return
        
        # Get all zoning rules
        try:
            cursor = self.zoning_db.conn.cursor()
            cursor.execute("SELECT * FROM zoning_rules")
            rules = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            for rule in rules:
                rule_dict = dict(zip(columns, rule))
                
                # Create knowledge text for this zone
                knowledge_text = self._format_zone_knowledge(rule_dict)
                
                # Add to vector store if available
                if self.vector_store and self.knowledge_collection:
                    try:
                        self.knowledge_collection.add(
                            documents=[knowledge_text],
                            metadatas=[{"type": "zoning_rule", "zone_id": rule_dict["zone_id"]}],
                            ids=[f"zone_{rule_dict['zone_id']}"]
                        )
                    except Exception as e:
                        logger.warning(f"Failed to add zone {rule_dict['zone_id']} to vector store: {e}")
                
                # Add to cache
                self.knowledge_cache[f"zone_{rule_dict['zone_id']}"] = knowledge_text
        
        except Exception as e:
            logger.error(f"Failed to load zoning rules knowledge: {e}")
    
    def _format_zone_knowledge(self, rule_dict: Dict) -> str:
        """Format zoning rule data into searchable text"""
        zone_id = rule_dict.get("zone_id", "Unknown")
        zone_name = rule_dict.get("zone_name", "Unknown Zone")
        
        knowledge_text = f"""
        Zone: {zone_id} - {zone_name}
        Category: {rule_dict.get("zone_category", "Residential")}
        
        Lot Requirements:
        - Minimum lot area: {rule_dict.get("min_lot_area", 0)} square meters
        - Minimum frontage: {rule_dict.get("min_frontage", 0)} meters
        
        Setback Requirements:
        - Front yard: {rule_dict.get("min_front_yard", 0)} meters minimum
        - Side yard (primary): {rule_dict.get("min_side_yard_primary", 0)} meters minimum
        - Side yard (secondary): {rule_dict.get("min_side_yard_secondary", 0)} meters minimum
        - Rear yard: {rule_dict.get("min_rear_yard", 0)} meters minimum
        - Flankage yard: {rule_dict.get("min_flankage_yard", 0)} meters minimum
        
        Building Limits:
        - Maximum height: {rule_dict.get("max_height", 0)} meters
        - Maximum stories: {rule_dict.get("max_stories", "Not specified")}
        - Maximum coverage: {rule_dict.get("max_coverage_percentage", 0)}%
        - Maximum floor area ratio: {rule_dict.get("max_floor_area_ratio", "Not specified")}
        
        Permitted dwelling types: {rule_dict.get("dwelling_types", "[]")}
        """
        
        return knowledge_text.strip()
    
    def _load_faq_knowledge(self):
        """Load FAQ and common questions based on extracted zoning rules"""
        faq_data = [
            {
                "question": "What is the minimum lot size for RL2 zone?",
                "answer": "The minimum lot size for RL2 (Residential Low 2) zone is 836.0 square meters with a minimum frontage of 22.5 meters. Setbacks are: front 9.0m, flankage 3.5m, interior side 2.4m, rear 7.5m. Maximum height is 12.0m with 30% maximum coverage.",
                "category": "zoning_rules"
            },
            {
                "question": "What uses are permitted in residential zones?",
                "answer": "All residential zones permit detached dwellings (where allowed), attached/detached additional residential units, bed & breakfast establishments, conservation use, day care, emergency service facility, home occupation, park public, private home day care, short-term accommodation, and stormwater management facility. Some zones allow additional uses like semi-detached, duplex, townhouse, or apartment dwellings.",
                "category": "zoning_rules"
            },
            {
                "question": "How do I calculate building setbacks?",
                "answer": "Building setbacks are minimum distances from property lines measured perpendicularly. Each zone has specific requirements: RL1 has the largest setbacks (front 10.5m), while RL6 and RUC have smaller setbacks (front 3.0m). Corner lots may have additional flankage setback requirements.",
                "category": "calculation_help"
            },
            {
                "question": "What is the -0 Suffix Zone?",
                "answer": "The -0 Suffix Zone has special regulations that override base zone requirements. Key rules: maximum 2 storeys, maximum height 9.0m, floor area prohibited above second storey, balconies prohibited above first storey, and variable residential floor area ratio based on lot size (29%-43%).",
                "category": "special_provisions"
            },
            {
                "question": "What are the differences between RL zones?",
                "answer": "RL zones vary by density: RL1 (largest lots, 1,393.5m²), RL2 (standard, 836.0m²), RL3-RL5 (medium density, 464.5-557.5m²), RL6 (small lots, 250.0m²), RL7-RL9 (compact development, 270.0-557.5m²), RL10 (allows duplex), RL11 (linked dwellings only). Setbacks and coverage limits decrease as density increases.",
                "category": "zoning_rules"
            },
            {
                "question": "How do I know if my property is in a conservation area?",
                "answer": "Conservation areas are protected environmental zones managed by Conservation Halton. Properties within these areas have additional building restrictions and may require environmental approvals. Check with Conservation Halton or the Town of Oakville Planning Department.",
                "category": "heritage_conservation"
            },
            {
                "question": "What is the difference between RM zones?",
                "answer": "RM1 allows townhouse dwellings (135.0m² per unit), RM2 allows back-to-back townhouses (135.0m² per unit, 0.0m rear setback), RM3 allows stacked townhouses and apartments (1,486.5m² minimum), RM4 allows apartments with accessory retail (1,486.5m² minimum, 15.0m max height, 4 storeys).",
                "category": "zoning_rules"
            },
            {
                "question": "What are accessory buildings regulations?",
                "answer": "Accessory buildings must be on the same lot as primary use, cannot be used for habitation. Maximum height 4.0m (reduced to 2.5m within 3.5m of flankage line), minimum 0.6m from lot lines in rear/flankage yards, maximum coverage 5% of lot area or 42.0m² whichever is greater, minimum 2.0m separation from dwelling.",
                "category": "calculation_help"
            },
            {
                "question": "What documents do I need for a building permit?",
                "answer": "You typically need: site plan showing setbacks, architectural drawings, zoning compliance report, tree preservation plan (if required), heritage permit (for heritage properties), and conservation authority approval (if in conservation area). Contact Oakville Building Services at 905-845-6601.",
                "category": "system_help"
            },
            {
                "question": "What is RUC zone and what makes it different?",
                "answer": "RUC (Residential Uptown Core) promotes urban intensification with small lots and diverse housing. Minimum lot areas: detached 220.0m², semi-detached 350.0m², townhouse 150.0m² per unit. Small setbacks (3.0m front, 0.6m sides), 12.0m height, 3 storeys, special parking rules (garages only in rear, driveways cross rear lot lines only).",
                "category": "zoning_rules"
            }
        ]
        
        for faq in faq_data:
            knowledge_text = f"Q: {faq['question']}\nA: {faq['answer']}\nCategory: {faq['category']}"
            
            if self.vector_store and self.knowledge_collection:
                try:
                    self.knowledge_collection.add(
                        documents=[knowledge_text],
                        metadatas=[{"type": "faq", "category": faq["category"]}],
                        ids=[f"faq_{hash(faq['question'])}"]
                    )
                except Exception as e:
                    logger.warning(f"Failed to add FAQ to vector store: {e}")
            
            self.knowledge_cache[f"faq_{hash(faq['question'])}"] = knowledge_text
    
    def _load_calculation_knowledge(self):
        """Load calculation methods and formulas"""
        calculation_data = [
            {
                "topic": "lot_coverage_calculation",
                "content": "Lot coverage is calculated as: (Building footprint area / Total lot area) × 100. This percentage must not exceed the maximum allowed for your zone."
            },
            {
                "topic": "setback_calculation",
                "content": "Setbacks are minimum distances from property lines to buildings. Measure perpendicular distance from each property line to the nearest building wall."
            },
            {
                "topic": "building_envelope",
                "content": "Building envelope is the 3D space where you can build. It's defined by setbacks (horizontal limits) and height restrictions (vertical limit)."
            },
            {
                "topic": "floor_area_ratio",
                "content": "Floor Area Ratio (FAR) = Total floor area of all floors / Lot area. Some zones specify maximum FAR instead of coverage percentage."
            }
        ]
        
        for calc in calculation_data:
            if self.vector_store and self.knowledge_collection:
                try:
                    self.knowledge_collection.add(
                        documents=[calc["content"]],
                        metadatas=[{"type": "calculation", "topic": calc["topic"]}],
                        ids=[f"calc_{calc['topic']}"]
                    )
                except Exception as e:
                    logger.warning(f"Failed to add calculation to vector store: {e}")
            
            self.knowledge_cache[f"calc_{calc['topic']}"] = calc["content"]
    
    def search_knowledge(self, query: str, intent: str = None, limit: int = 5) -> List[Dict]:
        """Search the knowledge base for relevant information"""
        results = []
        
        # Try vector search first if available
        if self.vector_store and self.knowledge_collection:
            try:
                search_results = self.knowledge_collection.query(
                    query_texts=[query],
                    n_results=limit,
                    where={"type": intent} if intent in ["zoning_rule", "faq", "calculation"] else None
                )
                
                for i, doc in enumerate(search_results["documents"][0]):
                    results.append({
                        "content": doc,
                        "metadata": search_results["metadatas"][0][i] if search_results["metadatas"] else {},
                        "score": 1.0 - (search_results["distances"][0][i] if search_results["distances"] else 0.5),
                        "source": "vector_search"
                    })
            
            except Exception as e:
                logger.warning(f"Vector search failed: {e}")
        
        # Fallback to keyword search in cache
        if not results:
            results = self._keyword_search(query, intent, limit)
        
        return results
    
    def _keyword_search(self, query: str, intent: str = None, limit: int = 5) -> List[Dict]:
        """Fallback keyword-based search"""
        query_lower = query.lower()
        results = []
        
        for key, content in self.knowledge_cache.items():
            content_lower = content.lower()
            
            # Simple keyword matching
            query_words = query_lower.split()
            matches = sum(1 for word in query_words if word in content_lower)
            
            if matches > 0:
                score = matches / len(query_words)
                results.append({
                    "content": content,
                    "metadata": {"source_key": key},
                    "score": score,
                    "source": "keyword_search"
                })
        
        # Sort by score and limit results
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]

class LLMManager:
    """Manages LLM interactions for response generation using Groq"""
    
    def __init__(self):
        self.groq_client = None
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        self.model_loaded = False
        self.use_groq = False
        
        self.model_config = {
            "model_name": "llama-3.1-8b-instant",  # Fast Groq model
            "max_tokens": 1024,
            "temperature": 0.3,  # Lower for more factual responses
            "top_p": 0.9,
        }
        
        # Groq model options in order of preference
        self.groq_models = [
            "llama-3.1-8b-instant",     # Fast and accurate
            "llama-3.1-70b-versatile",  # More capable but slower
            "gemma2-9b-it",            # Alternative option
        ]
        
        # Fallback transformer models
        self.transformer_models = [
            "microsoft/Phi-3-mini-4k-instruct",  # Best for instructions
            "microsoft/DialoGPT-medium",         # Fallback conversational
            "distilgpt2"                         # Lightweight fallback
        ]
        
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the LLM model with Groq as primary and transformers as fallback"""
        
        # First, try to initialize Groq
        if GROQ_AVAILABLE:
            try:
                # Get API key from environment or will be provided by user
                api_key = os.getenv('GROQ_API_KEY')
                if api_key:
                    self.groq_client = Groq(api_key=api_key)
                    self.use_groq = True
                    self.model_loaded = True
                    logger.info("✅ Successfully initialized Groq client")
                    return
                else:
                    logger.info("Groq API key not found in environment. Will use user-provided key.")
            except Exception as e:
                logger.warning(f"❌ Failed to initialize Groq: {e}")
        
        # Fallback to transformers if Groq not available
        if not self.model_loaded and TRANSFORMERS_AVAILABLE:
            for model_name in self.transformer_models:
                try:
                    logger.info(f"Attempting to load transformer model: {model_name}")
                    
                    # Load tokenizer and model
                    self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
                    self.model = AutoModelForCausalLM.from_pretrained(
                        model_name, 
                        trust_remote_code=True,
                        torch_dtype="auto" if torch and torch.cuda.is_available() else None,
                        device_map="auto" if torch and torch.cuda.is_available() else None
                    )
                    
                    # Set padding token
                    if self.tokenizer.pad_token is None:
                        self.tokenizer.pad_token = self.tokenizer.eos_token
                        self.model_config["pad_token_id"] = self.tokenizer.eos_token_id
                    
                    self.model_config["model_name"] = model_name
                    self.model_loaded = True
                    self.use_groq = False
                    logger.info(f"✅ Successfully loaded transformer model: {model_name}")
                    break
                    
                except Exception as e:
                    logger.warning(f"❌ Failed to load {model_name}: {e}")
                    continue
        
        if not self.model_loaded:
            logger.error("❌ Failed to load any LLM model. Using rule-based fallbacks.")
            self.model_loaded = False
    
    def set_groq_api_key(self, api_key: str):
        """Set Groq API key and reinitialize client"""
        try:
            self.groq_client = Groq(api_key=api_key)
            
            # Test the API key with a simple request
            test_completion = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": "Hello"}],
                model="llama3-8b-8192",
                max_tokens=10
            )
            
            self.use_groq = True
            self.model_loaded = True
            logger.info("✅ Successfully set and verified Groq API key")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to set or verify Groq API key: {e}")
            self.groq_client = None
            self.use_groq = False
            return False
    
    async def generate_response(self, prompt: str, context: Dict, retrieved_docs: List[Dict], groq_api_key: str = None) -> str:
        """Generate a response using Groq or fallback LLM"""
        if not self.model_loaded:
            return self._generate_fallback_response(prompt, context, retrieved_docs)
        
        # Try Groq first if available
        if self.use_groq or groq_api_key:
            try:
                # Set API key if provided
                if groq_api_key and not self.groq_client:
                    if self.set_groq_api_key(groq_api_key):
                        self.use_groq = True
                
                if self.groq_client:
                    return await self._generate_groq_response(prompt, context, retrieved_docs)
            except Exception as e:
                logger.error(f"Groq generation failed: {e}")
                # Fall through to transformer backup
        
        # Fallback to transformers
        if self.model and self.tokenizer:
            try:
                # Build context-aware prompt
                full_prompt = self._build_prompt(prompt, context, retrieved_docs)
                
                # Tokenize with proper attention mask
                inputs = self.tokenizer(
                    full_prompt, 
                    return_tensors="pt", 
                    truncation=True, 
                    max_length=1536,  # Leave room for response
                    padding=True
                )
                
                # Generate response with better parameters
                generation_config = {
                    "max_new_tokens": 512,
                    "temperature": self.model_config["temperature"],
                    "do_sample": True,
                    "top_p": 0.9,
                    "top_k": 40,
                    "repetition_penalty": 1.1,
                    "pad_token_id": self.model_config.get("pad_token_id"),
                    "eos_token_id": self.tokenizer.eos_token_id,
                    "num_return_sequences": 1
                }
                
                with torch.no_grad():
                    outputs = self.model.generate(
                        input_ids=inputs["input_ids"],
                        attention_mask=inputs.get("attention_mask"),
                        **generation_config
                    )
                
                # Extract only the new tokens (response)
                response = self.tokenizer.decode(
                    outputs[0][inputs["input_ids"].shape[1]:], 
                    skip_special_tokens=True
                )
                
                return self._post_process_response(response.strip())
            
            except Exception as e:
                logger.error(f"Transformer generation failed: {e}")
                return self._generate_fallback_response(prompt, context, retrieved_docs)
        
        # Final fallback
        return self._generate_fallback_response(prompt, context, retrieved_docs)
    
    async def _generate_groq_response(self, prompt: str, context: Dict, retrieved_docs: List[Dict]) -> str:
        """Generate response using Groq API"""
        full_prompt = self._build_groq_prompt(prompt, context, retrieved_docs)
        
        try:
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": full_prompt["system"]
                    },
                    {
                        "role": "user", 
                        "content": full_prompt["user"]
                    }
                ],
                model=self.model_config["model_name"],
                max_tokens=self.model_config["max_tokens"],
                temperature=self.model_config["temperature"],
                top_p=self.model_config["top_p"],
                stop=None,
            )
            
            response = chat_completion.choices[0].message.content.strip()
            return self._post_process_response(response)
            
        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            raise e
    
    def _build_groq_prompt(self, user_message: str, context: Dict, retrieved_docs: List[Dict]) -> Dict[str, str]:
        """Build a context-aware prompt for Groq API"""
        
        # Enhanced system prompt for better zoning responses
        system_prompt = """You are an expert AI assistant specializing in Oakville, Ontario real estate zoning regulations and PDF document analysis. You have comprehensive knowledge of the Town of Oakville Zoning By-law 2014-014 and help users with property analysis, building requirements, and zoning compliance.

EXPERTISE AREAS:
- Zoning classifications: RL1-RL11 (Residential Low), RUC (Residential Urban Core), RM1-RM4 (Residential Medium), RH (Residential High)
- Building requirements: setbacks, height limits, lot coverage, floor area ratios
- Special provisions (SP) and property-specific modifications
- Heritage properties and conservation area restrictions
- Calculation methods for building envelopes and compliance
- PDF document analysis and content extraction
- Task-related questions and analysis

RESPONSE GUIDELINES:
- Provide specific, accurate information based on official regulations and uploaded documents
- Reference exact zone requirements when available
- Include relevant calculations and formulas
- If the question is not related to zoning, real estate, or uploaded PDF content, politely decline with: "Sorry, I can't help with that. I'm designed to assist only with Oakville zoning and real estate questions, or questions related to uploaded PDF documents and task analysis."
- Always add disclaimer about consulting professionals for official decisions
- Stay strictly within real estate, zoning, PDF analysis, and task-related topics
- Be clear, concise, and helpful"""
        
        # Build user message with context
        user_prompt = user_message
        
        # Add analysis context if available
        if context and context.get("analysis_context"):
            analysis = context["analysis_context"]
            user_prompt += f"\n\nPROPERTY CONTEXT:\n- Address: {analysis.get('address', 'Not available')}\n- Zone: {analysis.get('zone_id', 'Unknown')} - {analysis.get('zone_name', 'Unknown')}\n- Lot Area: {analysis.get('lot_area', 'Unknown')} m²\n- Special Considerations: {analysis.get('special_considerations', {})}"
        
        # Add relevant documents
        if retrieved_docs:
            user_prompt += "\n\nRELEVANT REGULATIONS:\n"
            for i, doc in enumerate(retrieved_docs[:3], 1):
                user_prompt += f"{i}. {doc['content'][:400]}\n"
        
        # Add conversation history for context
        if context and context.get("recent_messages"):
            user_prompt += "\n\nRECENT CONVERSATION:\n"
            for msg in context["recent_messages"][-3:]:
                if msg['content']:
                    user_prompt += f"{msg['role'].title()}: {msg['content'][:150]}\n"
        
        return {
            "system": system_prompt,
            "user": user_prompt
        }
    
    def _build_prompt(self, user_message: str, context: Dict, retrieved_docs: List[Dict]) -> str:
        """Build a context-aware prompt for transformer models"""
        
        # Enhanced system prompt for better zoning responses
        system_prompt = """<|system|>
You are an expert AI assistant specializing in Oakville, Ontario real estate zoning regulations and PDF document analysis. You have comprehensive knowledge of the Town of Oakville Zoning By-law 2014-014 and help users with property analysis, building requirements, and zoning compliance.

EXPERTISE AREAS:
- Zoning classifications: RL1-RL11 (Residential Low), RUC (Residential Urban Core), RM1-RM4 (Residential Medium), RH (Residential High)
- Building requirements: setbacks, height limits, lot coverage, floor area ratios
- Special provisions (SP) and property-specific modifications
- Heritage properties and conservation area restrictions
- Calculation methods for building envelopes and compliance
- PDF document analysis and content extraction
- Task-related questions and analysis

RESPONSE GUIDELINES:
- Provide specific, accurate information based on official regulations and uploaded documents
- Reference exact zone requirements when available
- Include relevant calculations and formulas
- If the question is not related to zoning, real estate, or uploaded PDF content, politely decline with: "Sorry, I can't help with that. I'm designed to assist only with Oakville zoning and real estate questions, or questions related to uploaded PDF documents and task analysis."
- Always add disclaimer about consulting professionals for official decisions
- Stay strictly within real estate, zoning, PDF analysis, and task-related topics
- Be clear, concise, and helpful

CURRENT CONTEXT:"""
        
        # Add analysis context if available
        if context and context.get("analysis_context"):
            analysis = context["analysis_context"]
            system_prompt += f"""

PROPERTY ANALYSIS CONTEXT:
- Address: {analysis.get('address', 'Not available')}
- Zone: {analysis.get('zone_id', 'Unknown')} - {analysis.get('zone_name', 'Unknown')}
- Lot Area: {analysis.get('lot_area', 'Unknown')} m²
- Special Considerations: {analysis.get('special_considerations', {})}"""
        
        # Add relevant documents
        if retrieved_docs:
            system_prompt += f"\n\nRELEVANT REGULATIONS:\n"
            for i, doc in enumerate(retrieved_docs[:3], 1):
                system_prompt += f"{i}. {doc['content'][:400]}\n"
        
        # Add conversation history for context
        if context and context.get("recent_messages"):
            system_prompt += f"\n\nRECENT CONVERSATION:\n"
            for msg in context["recent_messages"][-3:]:
                if msg['content']:
                    system_prompt += f"{msg['role'].title()}: {msg['content'][:150]}\n"
        
        # Format for instruction-following models
        if "instruct" in self.model_config.get("model_name", "").lower():
            full_prompt = f"{system_prompt}\n<|user|>\n{user_message}\n<|assistant|>\n"
        else:
            full_prompt = f"{system_prompt}\n\nUser: {user_message}\nAssistant:"
        
        return full_prompt
    
    def _post_process_response(self, response: str) -> str:
        """Post-process the generated response"""
        # Remove any unwanted prefixes/suffixes
        response = response.strip()
        
        # Ensure response ends properly
        if not response.endswith(('.', '!', '?', ':')):
            response += '.'
        
        # Add disclaimer for zoning advice
        if any(keyword in response.lower() for keyword in ['zone', 'building', 'permit', 'regulation']):
            response += "\n\n*Please consult with the Town of Oakville Planning Department for official guidance.*"
        
        return response
    
    def _generate_fallback_response(self, prompt: str, context: Dict, retrieved_docs: List[Dict]) -> str:
        """Generate smart fallback response with comprehensive pattern matching"""
        prompt_lower = prompt.lower()
        
        # Use retrieved documents first if available
        if retrieved_docs:
            best_doc = retrieved_docs[0]
            doc_content = best_doc['content']
            
            # Try to extract specific zone information
            if 'RL' in doc_content or 'RM' in doc_content or 'RUC' in doc_content:
                return f"Based on Oakville zoning regulations:\n\n{doc_content[:600]}\n\n**Key Points:**\n• This information is from official Town of Oakville zoning by-laws\n• Requirements may vary based on specific property conditions\n• Always verify with the Planning Department for official confirmation\n\n*Consult with the Town of Oakville Planning Department for official guidance.*"
        
        # Enhanced pattern-based responses with detailed information
        
        # Greetings
        if any(word in prompt_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
            return "Hello! I'm your AI Zoning Assistant specialized in Oakville real estate regulations. I can help you with:\n\n🏠 **Zoning Classifications** (RL1-RL11, RUC, RM1-RM4, RH)\n📏 **Building Requirements** (setbacks, height, coverage)\n🔢 **Calculations** (lot coverage, building envelopes)\n🏛️ **Special Provisions** (SP modifications)\n🌳 **Conservation & Heritage** areas\n\nWhat specific zoning question can I help you with today?"
        
        # Zone-specific questions
        zone_patterns = {
            'rl1': "**RL1 (Residential Low 1)** - Low density residential:\n• Min. lot area: 1,393 m²\n• Min. frontage: 31.0m\n• Setbacks: Front 9.0m, Side 3.0m each, Rear 10.0m\n• Max. height: 12.0m (3 storeys)\n• Max. coverage: 25%\n• Dwelling types: Single detached only",
            
            'rl2': "**RL2 (Residential Low 2)** - Standard residential zone:\n• Min. lot area: 836 m²\n• Min. frontage: 22.5m\n• Setbacks: Front 9.0m, Side 2.4m each, Rear 7.5m\n• Max. height: 12.0m (3 storeys)\n• Max. coverage: 30%\n• Dwelling types: Single detached, semi-detached",
            
            'rl3': "**RL3 (Residential Low 3)** - Medium density low residential:\n• Min. lot area: 465 m²\n• Min. frontage: 15.0m\n• Setbacks: Front 6.0m, Side 1.2m each, Rear 7.5m\n• Max. height: 12.0m (3 storeys)\n• Max. coverage: 35%",
            
            'ruc': "**RUC (Residential Urban Core)** - Urban intensification:\n• Min. lot area: 280 m²\n• Min. frontage: 7.0m\n• Setbacks: Variable based on building type\n• Max. height: 14.0m (4 storeys)\n• Max. coverage: 60%\n• Allows: Single, semi, townhouses, apartments",
            
            'rm1': "**RM1 (Residential Medium 1)** - Medium density:\n• Min. lot area: 2,880 m²\n• Min. frontage: 48.0m\n• Max. height: 14.0m (4 storeys)\n• Max. coverage: 35%\n• Allows: Multiple dwelling types"
        }
        
        for zone, info in zone_patterns.items():
            if zone in prompt_lower:
                return f"{info}\n\n*These are general requirements. Special provisions may apply to specific properties. Always consult with the Town of Oakville Planning Department for official confirmation.*"
        
        # Building requirements
        if any(word in prompt_lower for word in ['setback', 'setbacks']):
            if any(zone in prompt_lower for zone in ['rl2', 'rl-2']):
                return "**RL2 Setback Requirements:**\n• **Front yard**: 9.0m minimum from front property line\n• **Side yards**: 2.4m minimum from each side property line\n• **Rear yard**: 7.5m minimum from rear property line\n• **Corner lots**: Additional flankage setback may apply\n\n**How to measure:** Setbacks are the shortest perpendicular distance from the property line to any part of the building.\n\n*Special provisions may modify these requirements for specific properties.*"
            else:
                return "**Setbacks** are minimum distances between buildings and property lines:\n\n📏 **Purpose**: Create space for utilities, emergency access, privacy, and light/air circulation\n\n📐 **Measurement**: Perpendicular distance from property line to nearest building wall\n\n🏠 **Varies by zone**: RL1 has larger setbacks than RL3\n\n⚠️ **Important**: Corner lots may have additional flankage setbacks\n\nWhich specific zone are you asking about? (RL1, RL2, RL3, etc.)"
        
        elif any(word in prompt_lower for word in ['coverage', 'lot coverage']):
            return "**Lot Coverage** is the percentage of your lot covered by buildings:\n\n🔢 **Formula**: (Total building footprint area ÷ Total lot area) × 100\n\n📊 **Examples by zone**:\n• RL1: Maximum 25% coverage\n• RL2: Maximum 30% coverage\n• RL3: Maximum 35% coverage\n• RUC: Maximum 60% coverage\n\n📐 **What counts**: All buildings, garages, covered porches\n**What doesn't count**: Uncovered decks, driveways, landscaping\n\n*Coverage limits help control building density and maintain neighbourhood character.*"
        
        elif any(word in prompt_lower for word in ['height', 'building height']):
            return "**Building Height Limits** in Oakville residential zones:\n\n🏠 **Standard Limits**:\n• RL1-RL3: 12.0m maximum (typically 3 storeys)\n• RUC: 14.0m maximum (typically 4 storeys)\n• RM zones: 14.0m+ depending on specific zone\n\n📏 **Measurement**: From average grade to highest point of roof\n\n⚠️ **Exceptions**: Chimneys, antennas, and mechanical equipment may exceed height limits with restrictions\n\n*Height limits ensure compatibility with neighbourhood character and infrastructure capacity.*"
        
        elif any(word in prompt_lower for word in ['special provision', 'sp:', 'special provisions']):
            return "**Special Provisions (SP)** are property-specific zoning modifications:\n\n📋 **Purpose**: Allow variations from standard zoning rules for specific properties\n\n🏠 **Common examples**:\n• Modified setback requirements\n• Different building types permitted\n• Adjusted height or coverage limits\n• Specific design requirements\n\n🔍 **How to find**: Listed on zoning maps as 'SP:' followed by a number (e.g., SP:15, SP:142)\n\n📖 **Details**: Full text available in the zoning by-law appendices\n\n*Special provisions take precedence over base zone requirements.*"
        
        elif 'conservation' in prompt_lower:
            return "**Conservation Areas** in Oakville (managed by Conservation Halton):\n\n🌳 **Purpose**: Protect environmentally sensitive lands and water resources\n\n🏠 **Building implications**:\n• May require Conservation Authority permits\n• Environmental impact assessments\n• Restrictions on tree removal\n• Stormwater management requirements\n\n📍 **Common areas**: Near creeks, ravines, wetlands\n\n⚠️ **Important**: Always check with Conservation Halton before planning construction\n\n*Conservation restrictions are separate from municipal zoning requirements.*"
        
        elif 'heritage' in prompt_lower:
            return "**Heritage Properties** in Oakville have special protection:\n\n🏛️ **Designation types**:\n• Individual heritage designation\n• Heritage Conservation Districts (HCD)\n• Listed properties (non-designated)\n\n🏠 **Building requirements**:\n• Heritage permits required for exterior changes\n• Must maintain heritage character\n• Specific design guidelines apply\n• Professional heritage assessment may be needed\n\n📋 **Process**: Contact Heritage Oakville before planning changes\n\n*Heritage requirements are in addition to standard zoning compliance.*"
        
        elif any(word in prompt_lower for word in ['calculate', 'calculation', 'formula']):
            return "**Zoning Calculations** - Key formulas:\n\n📏 **Lot Coverage**:\n(Building footprint area ÷ Total lot area) × 100 = Coverage %\n\n📐 **Floor Area Ratio (FAR)**:\nTotal floor area ÷ Lot area = FAR\n\n📊 **Density** (for apartments):\nNumber of units ÷ Lot area (hectares) = Units per hectare\n\n🏠 **Building Envelope**:\nDefined by setbacks (horizontal) + height limits (vertical)\n\n*Need help with a specific calculation? Please provide your lot dimensions and zone.*"
        
        elif any(word in prompt_lower for word in ['permit', 'building permit']):
            return "**Building Permits** in Oakville require:\n\n✅ **Zoning Compliance**: Property must meet all zoning requirements\n\n📋 **Required documents**:\n• Site plan showing setbacks\n• Architectural drawings\n• Zoning compliance report\n• Tree preservation plan (if required)\n• Heritage permit (for heritage properties)\n\n🏛️ **Process**: Submit to Building Services Department\n\n⚠️ **Note**: Zoning compliance must be confirmed before permit issuance\n\n*Contact Oakville Building Services: 905-845-6601*"
        
        else:
            # Check analysis context for personalized response
            if context and context.get("analysis_context"):
                analysis = context["analysis_context"]
                return f"I can help you with zoning questions related to your property at **{analysis.get('address', 'your address')}** in zone **{analysis.get('zone_id', 'Unknown')}**.\n\nSome specific things I can explain:\n• Zone requirements and restrictions\n• Building envelope calculations\n• Setback measurements\n• Lot coverage calculations\n• Special provisions (if any apply)\n• Heritage or conservation considerations\n\nWhat specific aspect would you like to know about?"
            else:
                return "I'm your Oakville Zoning AI Assistant! I can help you understand:\n\n🏠 **Zoning Classifications**: RL1-RL11, RUC, RM1-RM4, RH zones\n📏 **Building Requirements**: Setbacks, heights, lot coverage limits\n🔢 **Calculations**: How to measure compliance\n📋 **Special Provisions**: Property-specific modifications\n🌳 **Environmental**: Conservation and heritage restrictions\n📄 **Process**: Permits and approvals\n\n**Ask me specific questions like:**\n• 'What are the setback requirements for RL2?'\n• 'How do I calculate lot coverage?'\n• 'What is a special provision?'\n\nWhat would you like to know?"

class ZoningChatbot:
    """Main chatbot class that orchestrates all components"""
    
    def __init__(self, zoning_database=None, analyzer=None):
        self.zoning_db = zoning_database
        self.analyzer = analyzer
        
        # Initialize components
        self.intent_classifier = IntentClassifier()
        self.safety_filter = SafetyFilter()
        self.context_manager = ContextManager()
        self.knowledge_base = ZoningKnowledgeBase(zoning_database)
        self.llm_manager = LLMManager()
        
        # Initialize knowledge base
        self.knowledge_base.initialize_knowledge_base()
        
        logger.info("ZoningChatbot initialized successfully")
    
    async def process_message(self, user_message: str, session_id: str = None, analysis_context: Dict = None, groq_api_key: str = None) -> Dict:
        """Process a user message and return response"""
        
        # Create session if not exists
        if not session_id:
            session_id = self.context_manager.create_session()
        elif session_id not in self.context_manager.sessions:
            self.context_manager.create_session(session_id)
        
        # Set analysis context if provided
        if analysis_context:
            self.context_manager.set_analysis_context(session_id, analysis_context)
        
        # Create user message object
        user_msg = ChatMessage(
            id=str(uuid.uuid4()),
            role="user",
            content=user_message,
            timestamp=datetime.now().isoformat()
        )
        
        try:
            # Step 1: Safety filtering
            if not self.safety_filter.is_allowed_topic(user_message):
                response_content = self.safety_filter.get_restriction_message()
                response_msg = ChatMessage(
                    id=str(uuid.uuid4()),
                    role="assistant",
                    content=response_content,
                    timestamp=datetime.now().isoformat(),
                    intent="restriction"
                )
                
                self.context_manager.add_message(session_id, user_msg)
                self.context_manager.add_message(session_id, response_msg)
                
                return {
                    "response": response_content,
                    "session_id": session_id,
                    "intent": "restriction",
                    "confidence": 1.0
                }
            
            # Step 2: Intent classification
            intent, confidence = self.intent_classifier.classify_intent(user_message)
            user_msg.intent = intent
            user_msg.confidence = confidence
            
            # Step 3: Get conversation context
            context = self.context_manager.get_context(session_id)
            
            # Step 4: Knowledge retrieval
            retrieved_docs = self.knowledge_base.search_knowledge(user_message, intent)
            
            # Step 5: Generate response
            response_content = await self.llm_manager.generate_response(
                user_message, context, retrieved_docs, groq_api_key
            )
            
            # Step 6: Create response message
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                role="assistant",
                content=response_content,
                timestamp=datetime.now().isoformat(),
                intent=intent,
                confidence=confidence
            )
            
            # Step 7: Update conversation history
            self.context_manager.add_message(session_id, user_msg)
            self.context_manager.add_message(session_id, response_msg)
            
            return {
                "response": response_content,
                "session_id": session_id,
                "intent": intent,
                "confidence": confidence,
                "retrieved_docs": len(retrieved_docs)
            }
        
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            
            # Fallback error response
            error_response = "I apologize, but I encountered an error processing your question. Please try rephrasing your question about Oakville zoning regulations."
            
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                role="assistant",
                content=error_response,
                timestamp=datetime.now().isoformat(),
                intent="error"
            )
            
            self.context_manager.add_message(session_id, user_msg)
            self.context_manager.add_message(session_id, response_msg)
            
            return {
                "response": error_response,
                "session_id": session_id,
                "intent": "error",
                "confidence": 0.0
            }
    
    def get_session_history(self, session_id: str) -> List[Dict]:
        """Get chat history for a session"""
        if session_id not in self.context_manager.sessions:
            return []
        
        session = self.context_manager.sessions[session_id]
        return [asdict(msg) for msg in session.messages]
    
    def clear_session(self, session_id: str):
        """Clear a chat session"""
        self.context_manager.clear_session(session_id)
    
    def get_suggested_questions(self, context: Dict = None) -> List[str]:
        """Get suggested questions based on context"""
        base_questions = [
            "What is the minimum lot size for RL2 zone?",
            "How do I calculate building setbacks?",
            "What are special provisions?",
            "Tell me about heritage properties in Oakville",
            "How does lot coverage calculation work?",
            "What documents do I need for a building permit?"
        ]
        
        # Add context-specific questions if analysis is available
        if context and context.get("analysis_context"):
            analysis = context["analysis_context"]
            zone_id = analysis.get("zone_id", "")
            
            context_questions = [
                f"Tell me more about {zone_id} zone requirements",
                "What can I build on my property?",
                "Are there any special restrictions for my property?",
                "How do I maximize my building potential?"
            ]
            
            return context_questions + base_questions
        
        return base_questions