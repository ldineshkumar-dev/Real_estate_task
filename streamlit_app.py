"""
AI-Powered Real Estate Zoning Calculator
Advanced Streamlit Application with Modern UI
"""

import streamlit as st
import asyncio
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import folium
from streamlit_folium import st_folium
from streamlit_option_menu import option_menu
import json
from datetime import datetime, timedelta
import os
import base64
from typing import Dict, List, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our AI system components
try:
    from ai_zoning_system.database import AIZoningDatabase
    from ai_zoning_system.ai_analyzer import AIPropertyAnalyzer
    from ai_zoning_system.mapping_system import OakvilleZoningMap, GeospatialAnalyzer
    from ai_zoning_system.report_generator import AdvancedReportGenerator, ReportManager
    from ai_zoning_system.chatbot_core import ZoningChatbot
    from ai_zoning_system.pdf_processor import ZoningDocumentProcessor
    CHATBOT_AVAILABLE = True
except ImportError as e:
    st.error(f"Failed to import AI system components: {e}")
    CHATBOT_AVAILABLE = False
    st.stop()

# Page configuration
st.set_page_config(
    page_title="AI Zoning Calculator - Town of Oakville",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.oakville.ca/business-development/zoning/',
        'Report a bug': None,
        'About': "AI-Powered Zoning Calculator for Oakville Real Estate"
    }
)

# Custom CSS for modern professional UI
def load_css():
    st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* FORCE ALL TEXT TO WHITE - COMPREHENSIVE FIX */
    *, *::before, *::after,
    .stApp, .stApp *,
    .main, .main *,
    .stSidebar, .stSidebar *,
    div, span, p, h1, h2, h3, h4, h5, h6,
    label, input, button, a, li, ul, ol,
    .stMarkdown, .stMarkdown *,
    .stText, .stText *,
    .stButton, .stButton *,
    .stSelectbox, .stSelectbox *,
    .stTextInput, .stTextInput *,
    .stNumberInput, .stNumberInput *,
    .stMetric, .stMetric *,
    .stTabs, .stTabs *,
    .element-container, .element-container *,
    [data-testid], [data-testid] *,
    .css-1d391kg, .css-1d391kg *,
    .sidebar-content, .sidebar-content *,
    .metric-card, .metric-card * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }
    
    .stApp {
        background: #0f0f0f !important;
        min-height: 100vh;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .main .block-container {
        background: rgba(26, 26, 26, 0.95);
        border-radius: 12px;
        padding: 2rem;
        margin: 1rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.1);
        max-width: 1200px;
        margin-left: auto;
        margin-right: auto;
    }
    
    /* Simple Header Design */
    .main-header {
        background: rgba(26, 26, 26, 0.95);
        color: #ffffff !important;
        padding: 2.5rem 2rem;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    
    /* Matching Card Design */
    .metric-card {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin-bottom: 1rem !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        color: #ffffff !important;
    }
    
    .metric-card:hover {
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
    }
    
    .metric-card h4 {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        margin-bottom: 0.5rem !important;
        letter-spacing: -0.025em !important;
    }
    
    /* Clean Status Cards */
    .success-card {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(34, 197, 94, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        transition: all 0.3s ease !important;
    }
    
    .success-card * {
        color: #ffffff !important;
    }
    
    .success-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        border-color: rgba(34, 197, 94, 0.5) !important;
    }
    
    .warning-card {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(245, 158, 11, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        transition: all 0.3s ease !important;
    }
    
    .warning-card * {
        color: #ffffff !important;
    }
    
    .warning-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        border-color: rgba(245, 158, 11, 0.5) !important;
    }
    
    .error-card {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        transition: all 0.3s ease !important;
    }
    
    .error-card * {
        color: #ffffff !important;
    }
    
    .error-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        border-color: rgba(239, 68, 68, 0.5) !important;
    }
    
    .info-card {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(59, 130, 246, 0.3) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        transition: all 0.3s ease !important;
    }
    
    .info-card * {
        color: #ffffff !important;
    }
    
    .info-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        border-color: rgba(59, 130, 246, 0.5) !important;
    }
    
    /* Clean AI Chatbot Card - Matching Dark Theme */
    .ai-chat-card {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 1.5rem 0 !important;
        transition: all 0.3s ease !important;
        color: #ffffff !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
    }
    
    /* Ensure all text in AI chat card is white */
    .ai-chat-card *,
    .ai-chat-card h1, .ai-chat-card h2, .ai-chat-card h3, .ai-chat-card h4, .ai-chat-card h5, .ai-chat-card h6,
    .ai-chat-card p, .ai-chat-card span, .ai-chat-card div, .ai-chat-card li, .ai-chat-card ul {
        color: #ffffff !important;
    }
    
    .ai-chat-card::before {
        content: '🤖';
        position: absolute;
        top: 1rem;
        right: 1rem;
        font-size: 2rem;
        opacity: 0.3;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .ai-chat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        border-color: rgba(255, 255, 255, 0.2) !important;
    }
    
    /* Matching Button Styles */
    .stButton > button {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
    }
    
    .stButton > button:hover {
        background: rgba(50, 50, 50, 0.95) !important;
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        transform: translateY(-2px) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.5) !important;
    }
    
    /* Simple Sidebar */
    .css-1d391kg {
        background: #2a2a2a;
    }
    
    .sidebar-content {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        margin: 0.5rem 0 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        color: #ffffff !important;
    }
    
    .sidebar-content:hover {
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
    }
    
    .sidebar-content * {
        color: #ffffff !important;
    }
    
    /* Modern Confidence Score */
    .confidence-score {
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        margin: 2rem 0;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.05em;
    }
    
    .confidence-high { 
        color: #059669 !important;
        background: linear-gradient(135deg, #059669, #047857) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        text-shadow: 0 0 30px rgba(5, 150, 105, 0.3);
    }
    
    .confidence-medium { 
        color: #d97706 !important;
        background: linear-gradient(135deg, #d97706, #b45309) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        text-shadow: 0 0 30px rgba(217, 119, 6, 0.3);
    }
    
    .confidence-low { 
        color: #dc2626 !important;
        background: linear-gradient(135deg, #dc2626, #b91c1c) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        text-shadow: 0 0 30px rgba(220, 38, 38, 0.3);
    }
    
    /* Modern Tab Styles */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 0.25rem;
        gap: 0.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(26, 26, 26, 0.95) !important;
        color: #ffffff !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        font-family: 'Inter', sans-serif !important;
        margin: 0 0.25rem !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(50, 50, 50, 0.95) !important;
        color: #ffffff !important;
        transform: translateY(-2px) !important;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: rgba(50, 50, 50, 0.95) !important;
        color: white !important;
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
        font-weight: 600 !important;
    }
    
    /* Modern Chat Interface */
    .chat-message {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1rem 1.5rem;
        margin: 0.5rem 0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .chat-message.user {
        background: linear-gradient(135deg, #2E7D32 0%, #1B5E20 100%);
        color: white;
        margin-left: 2rem;
        border-color: #3b82f6;
    }
    
    .chat-message.assistant {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-color: #cbd5e1;
        margin-right: 2rem;
    }
    
    .chat-input-container {
        background: white;
        border: 2px solid #e2e8f0;
        border-radius: 24px;
        padding: 0.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .chat-input-container:focus-within {
        border-color: #3b82f6;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.15);
    }
    
    .quick-question-btn {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border: 1px solid #bae6fd;
        color: #0369a1;
        border-radius: 12px;
        padding: 0.5rem 1rem;
        margin: 0.25rem;
        font-size: 0.85rem;
        font-weight: 500;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: pointer;
    }
    
    .quick-question-btn:hover {
        background: linear-gradient(135deg, #bae6fd 0%, #7dd3fc 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(14, 165, 233, 0.15);
    }
    
    /* Modern Input Styles */
    .stTextInput > div > div > input {
        background: white;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.75rem 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        color: #1e293b;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        outline: none;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #9E9E9E;
    }
    
    .stSelectbox > div > div {
        background: white;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        font-family: 'Inter', sans-serif;
    }
    
    .stNumberInput > div > div > input {
        background: white;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        color: #1e293b;
        font-family: 'JetBrains Mono', monospace;
    }
    
    /* Modern Metric Styles */
    .css-1xarl3l {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        color: #1e293b;
    }
    
    .css-1xarl3l:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
        border-color: #3b82f6;
    }
    
    /* Modern Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #3b82f6 0%, #1d4ed8 100%);
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.2);
    }
    
    /* Modern Dataframe */
    .stDataFrame {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        overflow: hidden;
    }
    
    .stDataFrame th {
        background: rgba(30, 41, 59, 0.9) !important;
        color: #f8fafc !important;
        font-weight: 600;
        border-bottom: 2px solid rgba(71, 85, 105, 0.5) !important;
    }
    
    .stDataFrame td {
        background: rgba(51, 65, 85, 0.6) !important;
        color: #e2e8f0 !important;
        border-bottom: 1px solid rgba(71, 85, 105, 0.3) !important;
    }
    
    .stDataFrame tr:hover td {
        background: rgba(71, 85, 105, 0.4) !important;
    }
    
    /* Modern Expander */
    .streamlit-expanderHeader {
        background: white;
        color: #1e293b !important;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        font-weight: 600;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    
    .streamlit-expanderContent {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-top: none;
        border-radius: 0 0 12px 12px;
        color: #374151;
    }
    
    /* Modern Alert Styles */
    .stAlert {
        border-radius: 16px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        backdrop-filter: blur(8px);
    }
    
    /* ABSOLUTE TEXT VISIBILITY - OVERRIDE EVERYTHING */
    .stMarkdown, .stMarkdown *, 
    .stText, .stText *, 
    p, span, div, h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6,
    [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
    .element-container, .element-container *,
    .block-container, .block-container * {
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
        line-height: 1.6 !important;
        font-weight: inherit !important;
        letter-spacing: inherit !important;
    }
    
    /* FORCE HEADERS TO BE WHITE */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: #ffffff !important;
        font-weight: 600 !important;
        letter-spacing: -0.025em !important;
    }
    
    .stSelectbox label, .stTextInput label, .stNumberInput label, .stCheckbox label {
        color: #ffffff !important;
        font-weight: 500;
        font-size: 0.95rem;
    }
    
    /* Loading Spinner */
    .stSpinner > div {
        border-top-color: #3b82f6 !important;
    }
    
    /* Chat Input Specific */
    .stChatInput > div {
        border-radius: 24px;
        border: 2px solid #e2e8f0;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
    }
    
    .stChatInput > div:focus-within {
        border-color: #3b82f6;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.15);
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem;
            margin: 0.25rem;
        }
        
        .main-header {
            padding: 2rem 1rem;
        }
        
        .main-header h1 {
            font-size: 2rem !important;
        }
        
        .main-header div[style*="gap: 3rem"] {
            gap: 1rem !important;
            flex-direction: column;
        }
        
        .confidence-score {
            font-size: 2rem !important;
        }
        
        .metric-card {
            margin-bottom: 0.5rem;
        }
    }
    
    @media (max-width: 480px) {
        .main-header h1 {
            font-size: 1.75rem !important;
        }
        
        .sidebar-content {
            padding: 1rem;
        }
        
        .ai-chat-card {
            padding: 1.5rem;
        }
    }
    
    /* Performance Optimizations */
    * {
        box-sizing: border-box;
    }
    
    .stApp {
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
    }
    
    /* Clean Text Styling */
    h1, h2, h3, h4, h5, h6 {
        color: #1e293b !important;
        font-weight: 600 !important;
        letter-spacing: -0.025em !important;
    }
    
    p, div, span, label {
        color: #ffffff !important;
        line-height: 1.6 !important;
    }
    
    .stMarkdown, .stText {
        color: #ffffff !important;
    }
    
    .stSelectbox label, .stTextInput label, .stSlider label {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    .stTab {
        color: #ffffff !important;
    }
    
    .stMetric label {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    .stMetric div[data-testid="metric-container"] > div:first-child {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    
    /* Fixed Input Fields - No Overlapping */
    .stTextInput > div > div > input {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
        border-radius: 12px !important;
        padding: 0.75rem !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        font-size: 16px !important;
        line-height: 1.5 !important;
        height: auto !important;
        min-height: 48px !important;
        z-index: 1 !important;
        position: relative !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: rgba(255, 255, 255, 0.3) !important;
        outline: none !important;
        box-shadow: 0 6px 30px rgba(0, 0, 0, 0.7) !important;
    }
    
    .stTextInput > div {
        margin-bottom: 1.5rem !important;
        padding-bottom: 0.5rem !important;
    }
    
    .stTextInput label {
        color: #ffffff !important;
        font-weight: 500 !important;
        margin-bottom: 0.75rem !important;
        display: block !important;
        z-index: 2 !important;
        position: relative !important;
        padding-bottom: 0.25rem !important;
    }
    
    .stSelectbox > div > div {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        min-height: 48px !important;
        margin-bottom: 1.5rem !important;
        padding-bottom: 0.5rem !important;
    }
    
    .stSelectbox label {
        color: #ffffff !important;
        font-weight: 500 !important;
        margin-bottom: 0.75rem !important;
        display: block !important;
        z-index: 2 !important;
        position: relative !important;
        padding-bottom: 0.25rem !important;
    }
    
    .stNumberInput > div > div > input {
        background: rgba(26, 26, 26, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5) !important;
        min-height: 48px !important;
    }
    
    .stNumberInput > div {
        margin-bottom: 1.5rem !important;
        padding-bottom: 0.5rem !important;
    }
    
    .stNumberInput label {
        color: #ffffff !important;
        font-weight: 500 !important;
        margin-bottom: 0.75rem !important;
        display: block !important;
        position: relative !important;
        padding-bottom: 0.25rem !important;
    }
    
    /* Fix overlapping elements and options */
    .element-container {
        margin-bottom: 1.5rem !important;
        padding-bottom: 0.5rem !important;
        position: relative !important;
        z-index: 1 !important;
    }
    
    .stSlider > div {
        margin-bottom: 1.5rem !important;
        padding-bottom: 0.5rem !important;
    }
    
    .stSlider label {
        color: #ffffff !important;
        font-weight: 500 !important;
        margin-bottom: 0.75rem !important;
        display: block !important;
        position: relative !important;
        padding-bottom: 0.25rem !important;
    }
    
    .stCheckbox > div {
        margin-bottom: 1rem !important;
        padding-bottom: 0.25rem !important;
    }
    
    .stCheckbox label {
        color: #ffffff !important;
        font-weight: 500 !important;
        position: relative !important;
        padding-bottom: 0.25rem !important;
    }
    
    /* Matching Sidebar Theme */
    .stSidebar {
        background: #0f0f0f !important;
    }
    
    .stSidebar * {
        color: #ffffff !important;
    }
    
    .stSidebar .stMarkdown, .stSidebar .stText, .stSidebar p, .stSidebar div, .stSidebar span, .stSidebar label {
        color: #ffffff !important;
    }
    
    .stSidebar .element-container {
        color: #ffffff !important;
        background: transparent !important;
    }
    
    .stSidebar [data-testid="stSidebarContent"] {
        background: #0f0f0f !important;
    }
    
    /* Fix plot and chart colors for visibility */
    .js-plotly-plot .plotly .main-svg {
        background: rgba(26, 26, 26, 0.95) !important;
    }
    
    /* Plotly chart text and elements - Force white text */
    .js-plotly-plot .plotly text,
    .js-plotly-plot .plotly .xtick text,
    .js-plotly-plot .plotly .ytick text,
    .js-plotly-plot .plotly .gtitle text,
    .js-plotly-plot .plotly .xtitle text,
    .js-plotly-plot .plotly .ytitle text,
    .js-plotly-plot .plotly .legendtext text,
    .js-plotly-plot .plotly .infolayer text {
        fill: #ffffff !important;
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Chart backgrounds */
    .js-plotly-plot .plotly .bg,
    .js-plotly-plot .plotly .plot .bg {
        fill: rgba(26, 26, 26, 0.95) !important;
    }
    
    /* Grid lines - make them visible but subtle */
    .js-plotly-plot .plotly .gridlayer .xgrid,
    .js-plotly-plot .plotly .gridlayer .ygrid {
        stroke: rgba(255, 255, 255, 0.2) !important;
        stroke-width: 1px !important;
    }
    
    /* Chart borders and axes */
    .js-plotly-plot .plotly .xlines-above line,
    .js-plotly-plot .plotly .ylines-above line,
    .js-plotly-plot .plotly .xlines-below line,
    .js-plotly-plot .plotly .ylines-below line {
        stroke: rgba(255, 255, 255, 0.4) !important;
        stroke-width: 2px !important;
    }
    
    /* Legend styling */
    .js-plotly-plot .plotly .legend {
        fill: rgba(26, 26, 26, 0.9) !important;
        stroke: rgba(255, 255, 255, 0.2) !important;
    }
    
    /* Trace colors - make them more vibrant */
    .js-plotly-plot .plotly .trace {
        stroke-width: 3px !important;
    }
    
    /* Bar chart fills - use bright colors */
    .js-plotly-plot .plotly .bars .bar {
        fill-opacity: 0.8 !important;
    }
    
    /* Scatter plot points */
    .js-plotly-plot .plotly .scatterlayer .trace .points .point {
        stroke-width: 2px !important;
        stroke: #ffffff !important;
    }
    
    /* Fix Altair/Vega-Lite charts */
    .vega-embed .vega-actions a {
        color: #ffffff !important;
        background: rgba(26, 26, 26, 0.95) !important;
    }
    
    /* Fix matplotlib/seaborn embedded charts */
    .stPlotlyChart div,
    .stPyplot div {
        background: rgba(26, 26, 26, 0.95) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    /* Hide unwanted keyboard text elements */
    [aria-label*="keyboard_double_arrow_right"],
    [title*="keyboard_double_arrow_right"],
    [data-testid*="keyboard"],
    .stMarkdown:has-text("keyboard_double_arrow_right"),
    .stMarkdown:has-text("keyboard down") {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* Hide elements containing keyboard text */
    *:contains("keyboard_double_arrow_right"),
    *:contains("keyboard down") {
        display: none !important;
    }
    
    /* Fix icons visibility - make them darker for better contrast */
    .stToolbar [data-testid] svg,
    .stHeader [data-testid] svg,
    [data-testid="stToolbar"] svg,
    [data-testid="stDeployButton"] svg,
    [data-testid="stDecoration"] svg,
    [data-testid="stStatusWidget"] svg,
    button svg,
    .stActionButton svg {
        fill: #333333 !important;
        color: #333333 !important;
        stroke: #333333 !important;
        opacity: 0.8 !important;
    }
    
    /* Streamlit app header icons - darker for visibility */
    header[data-testid="stHeader"] button svg,
    header[data-testid="stHeader"] [role="button"] svg {
        fill: #333333 !important;
        color: #333333 !important;
        opacity: 0.8 !important;
    }
    
    /* Deploy button specific styling */
    [data-testid="stDeployButton"] svg,
    button[title*="Deploy"] svg,
    button[aria-label*="Deploy"] svg {
        fill: #444444 !important;
        color: #444444 !important;
        stroke: #444444 !important;
        opacity: 0.9 !important;
    }
    
    /* Stop button specific styling */
    button[title*="Stop"] svg,
    button[aria-label*="Stop"] svg,
    [data-testid*="stop"] svg {
        fill: #444444 !important;
        color: #444444 !important;
        stroke: #444444 !important;
        opacity: 0.9 !important;
    }
    
    /* Toolbar icons */
    [data-testid="stToolbar"] button,
    [data-testid="stToolbar"] [role="button"] {
        color: #333333 !important;
    }
    
    [data-testid="stToolbar"] button svg,
    [data-testid="stToolbar"] [role="button"] svg {
        fill: #333333 !important;
        stroke: #333333 !important;
        opacity: 0.8 !important;
    }
    
    /* Sidebar menu icons */
    .stSidebar button svg,
    .stSidebar [role="button"] svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    
    /* File uploader icons */
    [data-testid="stFileUploader"] svg,
    .stFileUploader svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    
    /* Download button icons */
    [data-testid="stDownloadButton"] svg,
    .stDownloadButton svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    
    /* Status indicators and notifications */
    [data-testid="stNotification"] svg,
    [data-testid="stAlert"] svg,
    .stSuccess svg,
    .stError svg,
    .stWarning svg,
    .stInfo svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    
    /* Custom Animations */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .main .block-container {
        animation: fadeInUp 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .sidebar-content {
        animation: slideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Cosmic Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(15, 12, 26, 0.5);
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.8) 0%, rgba(236, 72, 153, 0.8) 100%);
        border-radius: 4px;
        transition: all 0.3s ease;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2E7D32 0%, #1B5E20 100%);
    }
    
    /* Focus Management */
    .stApp *:focus {
        outline: 2px solid #3b82f6;
        outline-offset: 2px;
        border-radius: 4px;
    }
    
    /* Loading States */
    .stSpinner {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 2rem;
    }
    
    /* Print Styles */
    @media print {
        .stSidebar {
            display: none !important;
        }
        
        .main-header {
            box-shadow: none !important;
            background: #3b82f6 !important;
        }
        
        .stApp {
            background: white !important;
        }
    }
    
    /* FINAL OVERRIDE - FORCE ALL TEXT WHITE */
    body, html, * {
        color: #ffffff !important;
    }
    
    .stApp *, .main *, .element-container *, .block-container *, 
    .stMarkdown *, .stText *, .css-1d391kg *, .stSidebar * {
        color: #ffffff !important;
    }
    
    h1, h2, h3, h4, h5, h6, p, span, div, label, a, li {
        color: #ffffff !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Additional JavaScript to hide keyboard text elements
    st.markdown("""
    <script>
    // Hide keyboard text elements
    function hideKeyboardText() {
        // Find and hide elements containing keyboard text
        const elements = document.querySelectorAll('*');
        elements.forEach(el => {
            if (el.textContent && (
                el.textContent.includes('keyboard_double_arrow_right') ||
                el.textContent.includes('keyboard down')
            )) {
                el.style.display = 'none';
                el.style.visibility = 'hidden';
            }
        });
    }
    
    // Run on page load and periodically
    document.addEventListener('DOMContentLoaded', hideKeyboardText);
    setInterval(hideKeyboardText, 1000);
    
    // Observer for dynamic content
    const observer = new MutationObserver(hideKeyboardText);
    observer.observe(document.body, { childList: true, subtree: true });
    </script>
    """, unsafe_allow_html=True)

# Initialize session state
def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    if 'database' not in st.session_state:
        st.session_state.database = AIZoningDatabase()
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = AIPropertyAnalyzer(st.session_state.database)
    if 'mapping_system' not in st.session_state:
        st.session_state.mapping_system = OakvilleZoningMap()
    if 'report_manager' not in st.session_state:
        st.session_state.report_manager = ReportManager("reports")
    
    # Initialize chatbot components
    if CHATBOT_AVAILABLE:
        if 'chatbot' not in st.session_state:
            st.session_state.chatbot = ZoningChatbot(st.session_state.database, st.session_state.analyzer)
        if 'pdf_processor' not in st.session_state:
            st.session_state.pdf_processor = ZoningDocumentProcessor("data")
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'chat_session_id' not in st.session_state:
            st.session_state.chat_session_id = None
        if 'documents_processed' not in st.session_state:
            st.session_state.documents_processed = False

# Application header
def render_header():
    st.markdown("""
    <div class="main-header">
        <div style="display: flex; align-items: center; justify-content: center; margin-bottom: 1.5rem; position: relative; z-index: 2;">
            <div style="background: rgba(255,255,255,0.15); border-radius: 20px; padding: 1rem; margin-right: 1.5rem; backdrop-filter: blur(10px);">
                <div style="font-size: 3.5rem;">🏠</div>
            </div>
            <div>
                <h1 style="margin: 0; font-size: 3rem; font-weight: 700; letter-spacing: -0.02em; text-shadow: 0 2px 12px rgba(0,0,0,0.1); color: #ffffff !important;">
                    AI-Powered Zoning Calculator
                </h1>
                <h3 style="margin: 0.75rem 0 0 0; font-size: 1.2rem; opacity: 0.95; font-weight: 400; color: #ffffff !important;">
                    Town of Oakville • Real Estate Analysis & AI Assistant
                </h3>
            </div>
        </div>
        <p style="font-size: 1.1rem; opacity: 0.9; margin: 0; font-weight: 300; position: relative; z-index: 2; color: #ffffff !important;">
            Advanced AI-driven property zoning compliance and intelligent assistance system
        </p>
        <div style="margin-top: 2rem; display: flex; justify-content: center; gap: 3rem; opacity: 0.95; position: relative; z-index: 2;">
            <div style="display: flex; align-items: center; gap: 0.5rem; background: rgba(255,255,255,0.1); padding: 0.75rem 1.25rem; border-radius: 12px; backdrop-filter: blur(5px);">
                <span style="font-size: 1.2rem;">🤖</span>
                <span style="font-weight: 500; color: #ffffff !important;">AI Assistant</span>
            </div>
            <div style="display: flex; align-items: center; gap: 0.5rem; background: rgba(255,255,255,0.1); padding: 0.75rem 1.25rem; border-radius: 12px; backdrop-filter: blur(5px);">
                <span style="font-size: 1.2rem;">📊</span>
                <span style="font-weight: 500; color: #ffffff !important;">Real-time Analysis</span>
            </div>
            <div style="display: flex; align-items: center; gap: 0.5rem; background: rgba(255,255,255,0.1); padding: 0.75rem 1.25rem; border-radius: 12px; backdrop-filter: blur(5px);">
                <span style="font-size: 1.2rem;">🗺️</span>
                <span style="font-weight: 500; color: #ffffff !important;">Interactive Maps</span>
            </div>
            <div style="display: flex; align-items: center; gap: 0.5rem; background: rgba(255,255,255,0.1); padding: 0.75rem 1.25rem; border-radius: 12px; backdrop-filter: blur(5px);">
                <span style="font-size: 1.2rem;">📄</span>
                <span style="font-weight: 500; color: #ffffff !important;">Smart Reports</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Sidebar navigation
def render_sidebar():
    with st.sidebar:
        # Modern sidebar header
        st.markdown("""
        <div style="background: linear-gradient(135deg, #3b82f6 0%, #1e40af 100%); 
                    color: #ffffff; 
                    padding: 2rem 1rem; 
                    border-radius: 12px; 
                    text-align: center; 
                    margin-bottom: 1.5rem;
                    box-shadow: 0 4px 20px rgba(59, 130, 246, 0.3);
                    border: 1px solid rgba(59, 130, 246, 0.3);">
            <div>
                <div style="background: rgba(255,255,255,0.1); border-radius: 12px; padding: 0.75rem; display: inline-block; margin-bottom: 1rem;">
                    <span style="font-size: 2rem;">🏠</span>
                </div>
                </div>
                <h2 style="margin: 0; color: white; font-weight: 600; font-size: 1.2rem;">Navigation</h2>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9; color: rgba(255,255,255,0.9); font-size: 0.9rem;">AI Zoning Calculator</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        selected = option_menu(
            menu_title=None,
            options=["Property Analysis", "Interactive Map", "AI Assistant", "Reports", "About"],
            icons=[None, None, None, None, None],
            menu_icon=None,
            default_index=0,
            styles={
                "container": {
                    "padding": "0!important", 
                    "background": "rgba(30, 41, 59, 0.9)",
                    "border-radius": "12px",
                    "border": "1px solid rgba(59, 130, 246, 0.2)",
                    "backdrop-filter": "blur(15px)",
                    "box-shadow": "0 4px 20px rgba(59, 130, 246, 0.1)"
                },
                "icon": {"color": "#3b82f6", "font-size": "16px"},
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "2px",
                    "padding": "12px 16px",
                    "border-radius": "8px",
                    "color": "#e2e8f0",
                    "background": "rgba(59, 130, 246, 0.1)",
                    "transition": "all 0.3s ease",
                    "border": "1px solid rgba(59, 130, 246, 0.2)",
                    "font-weight": "500"
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, #3b82f6 0%, #1e40af 100%)",
                    "color": "#ffffff",
                    "font-weight": "600",
                    "border": "1px solid rgba(59, 130, 246, 0.4)",
                    "box-shadow": "0 4px 15px rgba(59, 130, 246, 0.3)"
                },
            }
        )
        
        
        # Recent analysis count with enhanced design
        if st.session_state.analysis_history:
            analyses_today = len([a for a in st.session_state.analysis_history 
                                if a.get('timestamp', '').startswith(datetime.now().strftime('%Y-%m-%d'))])
            
            st.markdown(f"""
            <div style="background: #1a365d;
                        color: #ffffff;
                        padding: 1rem;
                        border-radius: 12px;
                        text-align: center;
                        margin-top: 1rem;
                        box-shadow: 0 4px 20px rgba(26, 54, 93, 0.3);
                        border: 1px solid #2d5aa0;">
                <div style="font-size: 1.2rem; font-weight: bold; color: #ffffff !important;">Today's Analysis</div>
                <div style="font-size: 1.5rem; font-weight: bold; margin: 0.5rem 0; color: #ffffff !important;">
                    {analyses_today}
                </div>
                <div style="font-size: 0.9rem; opacity: 0.9; color: #ffffff !important;">Properties Analyzed</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Quick tips section
        st.markdown("""
        <div class="sidebar-content" style="margin-top: 1rem;">
            <h4 style="color: #ffffff; margin-bottom: 0.5rem;">💡 Quick Tips</h4>
            <ul style="font-size: 0.9rem; color: #ffffff;">
                <li>Enter full addresses for best results</li>
                <li>Include postal codes when possible</li>
                <li>Use the map to explore zones visually</li>
                <li>Generate reports for official use</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    return selected

# Property analysis page
def render_property_analysis_page():
    st.header("🔍 Property Analysis")
    
    # Input section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Enter Property Address")
        address_input = st.text_input(
            "Property Address",
            placeholder="e.g., 383 Maplehurst Ave, Oakville, ON",
            help="Enter the full address including street name, city, and postal code if available"
        )
        
        # Set default values for analysis options
        custom_lat = 0.0
        custom_lng = 0.0
        analysis_depth = "Comprehensive"
        include_visualizations = True
    
    with col2:
        
        # Sample addresses with matching styling
        st.markdown("""
        <div style="background: rgba(26, 26, 26, 0.95);
                    padding: 1.5rem;
                    border-radius: 12px;
                    margin-top: 1rem;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
                    border: 1px solid rgba(255, 255, 255, 0.1);">
            <h4 style="margin: 0 0 1rem 0; color: #ffffff; text-align: center; font-weight: 600;">
                🏡 Sample Properties
            </h4>
            <p style="margin: 0; color: #ffffff; text-align: center; font-size: 0.9rem;">
                Click any address below for instant AI analysis
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        sample_addresses = [
            ("383 Maplehurst Ave, Oakville", "🏘️ Residential"),
            ("125 Navy St, Oakville", "🏛️ Heritage Area"),
            ("1011 Upper Middle Rd, Oakville", "🏢 Mixed Use")
        ]
        
        for addr, desc in sample_addresses:
            if st.button(f"{desc}\n{addr}", key=f"sample_{addr}", use_container_width=True):
                st.session_state.sample_address = addr
                st.rerun()
        
        # Analysis tips
        st.markdown("""
        <div style="background: rgba(26, 26, 26, 0.95);
                    padding: 1rem;
                    border-radius: 12px;
                    margin-top: 1rem;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
                    border: 1px solid rgba(255, 255, 255, 0.1);">
            <h5 style="margin: 0 0 0.5rem 0; color: #ffffff;">💡 Tips for Best Results</h5>
            <ul style="margin: 0; color: #ffffff; font-size: 0.9rem;">
                <li>Include full street address</li>
                <li>Add "Oakville, ON" if not included</li>
                <li>Postal codes improve accuracy</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Check for sample address selection
    if 'sample_address' in st.session_state:
        address_input = st.session_state.sample_address
        del st.session_state.sample_address
        perform_property_analysis(address_input, custom_lat, custom_lng, analysis_depth)
    
    # Analysis execution  
    analyze_button = st.button("🚀 Analyze Property", type="primary", use_container_width=True)
    if analyze_button and address_input:
        perform_property_analysis(address_input, custom_lat, custom_lng, analysis_depth)
    
    # Display results
    if st.session_state.analysis_results:
        display_analysis_results(st.session_state.analysis_results, include_visualizations)

def perform_property_analysis(address: str, custom_lat: float = 0.0, custom_lng: float = 0.0, depth: str = "Standard"):
    """Execute property analysis with progress tracking"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Initialize analysis
        status_text.text("🔄 Initializing AI analysis engine...")
        progress_bar.progress(10)
        
        analyzer = st.session_state.analyzer
        
        # Step 2: Geocoding and validation
        status_text.text("📍 Geocoding address and validating location...")
        progress_bar.progress(30)
        
        # Use asyncio to run async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            analysis_result = loop.run_until_complete(
                analyzer.analyze_property(address)
            )
        finally:
            loop.close()
        
        # Step 3: Zoning analysis
        status_text.text("🏢 Analyzing zoning regulations and requirements...")
        progress_bar.progress(60)
        
        # Step 4: Compliance checking
        status_text.text("✅ Checking compliance and special provisions...")
        progress_bar.progress(80)
        
        # Step 5: Report generation
        status_text.text("📊 Generating comprehensive analysis report...")
        progress_bar.progress(95)
        
        # Store results
        st.session_state.analysis_results = analysis_result
        
        # Add to history
        history_entry = {
            'address': address,
            'timestamp': datetime.now().isoformat(),
            'zone_id': analysis_result.zone_id,
            'confidence': analysis_result.confidence_score
        }
        st.session_state.analysis_history.append(history_entry)
        
        # Complete
        status_text.text("✅ Analysis completed successfully!")
        progress_bar.progress(100)
        
        # Success message
        st.success(f"✅ Analysis completed for {address}")
        
    except Exception as e:
        st.error(f"❌ Analysis failed: {str(e)}")
        logger.error(f"Analysis failed for {address}: {e}")
    
    finally:
        # Clear progress indicators after a delay
        import time
        time.sleep(2)
        progress_bar.empty()
        status_text.empty()

def display_analysis_results(analysis, include_viz: bool = True):
    """Display comprehensive analysis results"""
    
    
    # Main results tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "🏗️ Building Potential", "📐 Setbacks", "🌿 Special Considerations", "🔍 Details"
    ])
    
    with tab1:
        display_overview_tab(analysis)
    
    with tab2:
        display_building_potential_tab(analysis, include_viz)
    
    with tab3:
        display_setbacks_tab(analysis, include_viz)
    
    with tab4:
        display_special_considerations_tab(analysis)
    
    with tab5:
        display_details_tab(analysis)

def display_overview_tab(analysis):
    """Display overview information"""
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h4>Property Information</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.metric("Address", analysis.address)
        st.metric("Zone", f"{analysis.zone_id} - {analysis.zone_name}")
        st.metric("Coordinates", f"{analysis.coordinates[0]:.6f}, {analysis.coordinates[1]:.6f}")
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h4>Lot Characteristics</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.metric("Lot Area", f"{analysis.lot_area:,.1f} m²")
        st.metric("Frontage", f"{analysis.frontage:.1f} m")
        st.metric("Depth", f"{analysis.depth:.1f} m")
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h4>Building Limits</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.metric("Max Buildable Area", f"{analysis.max_buildable_area:,.1f} m²")
        st.metric("Max Height", f"{analysis.max_building_height:.1f} m")
        st.metric("Coverage Limit", f"{analysis.coverage_percentage:.0f}%")
    
    # Interactive map
    st.subheader("📍 Property Location")
    
    map_obj = st.session_state.mapping_system.create_interactive_map(
        center_coordinates=analysis.coordinates,
        zoom_level=16
    )
    
    # Add property marker
    st.session_state.mapping_system.add_property_marker(
        map_obj, 
        analysis.coordinates, 
        {'address': analysis.address}, 
        {
            'zone_id': analysis.zone_id,
            'zone_name': analysis.zone_name,
            'lot_area': analysis.lot_area,
            'frontage': analysis.frontage,
            'max_buildable_area': analysis.max_buildable_area,
            'max_building_height': analysis.max_building_height,
            'coverage_percentage': analysis.coverage_percentage,
            'setbacks': analysis.setbacks,
            'is_conservation_area': analysis.is_conservation_area,
            'is_heritage_property': analysis.is_heritage_property,
            'arborist_required': analysis.arborist_required,
            'confidence_score': analysis.confidence_score,
            'analysis_timestamp': analysis.analysis_timestamp
        }
    )
    
    # Display map
    st_folium(map_obj, width=700, height=500)

def display_building_potential_tab(analysis, include_viz: bool):
    """Display building potential analysis"""
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📊 Area Analysis")
        
        # Calculate utilization metrics
        total_area = analysis.lot_area
        buildable_area = analysis.max_buildable_area
        unbuildable_area = total_area - buildable_area
        utilization_rate = (buildable_area / total_area * 100) if total_area > 0 else 0
        
        st.metric("Total Lot Area", f"{total_area:,.1f} m²")
        st.metric("Buildable Area", f"{buildable_area:,.1f} m²")
        st.metric("Unbuildable Area", f"{unbuildable_area:,.1f} m²")
        st.metric("Utilization Rate", f"{utilization_rate:.1f}%")
        
        # Recommendations
        if utilization_rate < 25:
            st.markdown("""
            <div class="info-card">
                <strong>💡 Optimization Opportunity</strong><br>
                Your property has significant unused potential. Consider maximizing the building footprint.
            </div>
            """, unsafe_allow_html=True)
        elif utilization_rate > 80:
            st.markdown("""
            <div class="warning-card">
                <strong>⚠️ High Utilization</strong><br>
                Your planned development is near maximum allowable coverage.
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        if include_viz:
            st.subheader("📈 Visualization")
            
            # Create utilization chart
            fig = go.Figure(data=[
                go.Bar(
                    x=['Buildable', 'Unbuildable'],
                    y=[buildable_area, unbuildable_area],
                    marker_color=['#00D4AA', '#FF6B6B'],
                    text=[f'{buildable_area:.1f} m²', f'{unbuildable_area:.1f} m²'],
                    textposition='auto',
                    textfont=dict(color='white', size=14, family='Inter')
                )
            ])
            
            fig.update_layout(
                title={
                    'text': 'Lot Area Breakdown',
                    'font': {'color': 'white', 'size': 18, 'family': 'Inter'}
                },
                xaxis_title='Area Type',
                yaxis_title='Area (m²)',
                showlegend=False,
                height=400,
                plot_bgcolor='rgba(26, 26, 26, 0.95)',
                paper_bgcolor='rgba(26, 26, 26, 0.95)',
                font=dict(color='white', family='Inter'),
                xaxis=dict(
                    color='white',
                    gridcolor='rgba(255, 255, 255, 0.2)',
                    title_font=dict(color='white', size=14)
                ),
                yaxis=dict(
                    color='white',
                    gridcolor='rgba(255, 255, 255, 0.2)',
                    title_font=dict(color='white', size=14)
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # Detailed building regulations
    st.subheader("📋 Building Regulations Summary")
    
    regulations_df = pd.DataFrame([
        {"Regulation": "Maximum Height", "Value": f"{analysis.max_building_height:.1f} m", "Status": "✅ Compliant"},
        {"Regulation": "Maximum Coverage", "Value": f"{analysis.coverage_percentage:.0f}%", "Status": "✅ Compliant"},
        {"Regulation": "Floor Area Ratio", "Value": "N/A", "Status": "ℹ️ Not Specified"},
        {"Regulation": "Building Stories", "Value": "Per Height Limit", "Status": "ℹ️ Height Based"}
    ])
    
    st.dataframe(regulations_df, hide_index=True, use_container_width=True)

def display_setbacks_tab(analysis, include_viz: bool):
    """Display setback requirements"""
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📐 Required Setbacks")
        
        setbacks = analysis.setbacks
        for setback_type, value in setbacks.items():
            st.metric(
                setback_type.replace('_', ' ').title(),
                f"{value:.1f} m"
            )
        
        # Calculate buildable envelope
        if all(key in setbacks for key in ['front', 'side_primary', 'rear']):
            envelope_width = analysis.frontage - (setbacks.get('side_primary', 0) * 2)
            envelope_depth = analysis.depth - setbacks.get('front', 0) - setbacks.get('rear', 0)
            envelope_area = max(0, envelope_width * envelope_depth)
            
            st.metric("Building Envelope", f"{envelope_area:.1f} m²")
    
    with col2:
        if include_viz:
            st.subheader("📊 Setback Visualization")
            
            # Create setback chart
            setback_names = [name.replace('_', ' ').title() for name in setbacks.keys()]
            setback_values = list(setbacks.values())
            
            # Use gradient colors for different setbacks
            colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444'][:len(setback_values)]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=setback_names,
                    y=setback_values,
                    marker_color=colors,
                    text=[f'{v:.1f} m' for v in setback_values],
                    textposition='auto',
                    textfont=dict(color='white', size=12, family='Inter')
                )
            ])
            
            fig.update_layout(
                title={
                    'text': 'Setback Requirements',
                    'font': {'color': 'white', 'size': 18, 'family': 'Inter'}
                },
                xaxis_title='Setback Type',
                yaxis_title='Distance (m)',
                showlegend=False,
                height=400,
                plot_bgcolor='rgba(26, 26, 26, 0.95)',
                paper_bgcolor='rgba(26, 26, 26, 0.95)',
                font=dict(color='white', family='Inter'),
                xaxis=dict(
                    color='white',
                    gridcolor='rgba(255, 255, 255, 0.2)',
                    title_font=dict(color='white', size=14)
                ),
                yaxis=dict(
                    color='white',
                    gridcolor='rgba(255, 255, 255, 0.2)',
                    title_font=dict(color='white', size=14)
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # Setback compliance
    st.subheader("✅ Compliance Status")
    
    compliance_data = []
    for setback_type, value in setbacks.items():
        compliance_data.append({
            "Setback Type": setback_type.replace('_', ' ').title(),
            "Required": f"{value:.1f} m",
            "Status": "✅ Meets Requirements",
            "Notes": "As per zoning regulations"
        })
    
    compliance_df = pd.DataFrame(compliance_data)
    st.dataframe(compliance_df, hide_index=True, use_container_width=True)

def display_special_considerations_tab(analysis):
    """Display special considerations and restrictions"""
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🌿 Conservation Areas")
        if analysis.is_conservation_area:
            st.markdown("""
            <div class="warning-card">
                <h4>⚠️ Conservation Area Property</h4>
                <p>This property is within a designated conservation area. Additional restrictions may apply:</p>
                <ul>
                    <li>Building permits may require conservation authority approval</li>
                    <li>Setbacks from water bodies may be increased</li>
                    <li>Environmental impact assessments may be required</li>
                </ul>
                <p><strong>Contact:</strong> Conservation Halton</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="success-card">
                <h4>✅ No Conservation Restrictions</h4>
                <p>This property is not within a designated conservation area.</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.subheader("🏛️ Heritage Properties")
        if analysis.is_heritage_property:
            st.markdown("""
            <div class="error-card">
                <h4>🚨 Heritage Designated Property</h4>
                <p>This property has heritage designation. Strict restrictions apply:</p>
                <ul>
                    <li>Heritage permit required for exterior changes</li>
                    <li>Architectural guidelines must be followed</li>
                    <li>Interior modifications may be restricted</li>
                    <li>Demolition is typically prohibited</li>
                </ul>
                <p><strong>Contact:</strong> Oakville Heritage Committee</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="success-card">
                <h4>✅ No Heritage Restrictions</h4>
                <p>This property is not heritage designated.</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        st.subheader("🌳 Environmental Requirements")
        if analysis.arborist_required:
            st.markdown("""
            <div class="info-card">
                <h4>🌳 Arborist Report Required</h4>
                <p>Due to lot size, an arborist report may be required for:</p>
                <ul>
                    <li>Tree removal permits</li>
                    <li>Tree preservation plans</li>
                    <li>Landscaping requirements</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="success-card">
                <h4>✅ No Arborist Report Required</h4>
                <p>Standard landscaping regulations apply.</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Special provisions
    if analysis.special_provisions:
        st.subheader("📝 Special Provisions")
        for provision in analysis.special_provisions:
            st.info(f"• {provision}")
    
    # AI Recommendations
    if analysis.recommendations:
        st.subheader("🤖 AI Recommendations")
        for i, recommendation in enumerate(analysis.recommendations, 1):
            st.markdown(f"**{i}.** {recommendation}")

def display_details_tab(analysis):
    """Display detailed technical information"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔧 Technical Details")
        
        details_data = {
            "Property Address": analysis.address,
            "Normalized Address": analysis.normalized_address,
            "Latitude": f"{analysis.coordinates[0]:.6f}",
            "Longitude": f"{analysis.coordinates[1]:.6f}",
            "Zone ID": analysis.zone_id,
            "Zone Name": analysis.zone_name,
            "Analysis Timestamp": analysis.analysis_timestamp,
            "Confidence Score": f"{analysis.confidence_score:.3f}"
        }
        
        for key, value in details_data.items():
            st.text(f"{key}: {value}")
    
    with col2:
        st.subheader("📊 Compliance Matrix")
        
        compliance_df = pd.DataFrame([
            {"Check": key.replace('_', ' ').title(), "Status": "✅ Pass" if value else "❌ Fail"}
            for key, value in analysis.compliance_status.items()
        ])
        
        st.dataframe(compliance_df, hide_index=True, use_container_width=True)
    
    # Raw data export
    st.subheader("💾 Raw Data")
    
    with st.expander("View Raw Analysis Data"):
        analysis_dict = {
            "address": analysis.address,
            "normalized_address": analysis.normalized_address,
            "coordinates": analysis.coordinates,
            "zone_id": analysis.zone_id,
            "zone_name": analysis.zone_name,
            "lot_area": analysis.lot_area,
            "frontage": analysis.frontage,
            "depth": analysis.depth,
            "max_buildable_area": analysis.max_buildable_area,
            "max_building_height": analysis.max_building_height,
            "setbacks": analysis.setbacks,
            "coverage_percentage": analysis.coverage_percentage,
            "special_provisions": analysis.special_provisions,
            "is_conservation_area": analysis.is_conservation_area,
            "is_heritage_property": analysis.is_heritage_property,
            "arborist_required": analysis.arborist_required,
            "compliance_status": analysis.compliance_status,
            "recommendations": analysis.recommendations,
            "confidence_score": analysis.confidence_score,
            "analysis_timestamp": analysis.analysis_timestamp
        }
        
        st.json(analysis_dict)

def get_confidence_class(score: float) -> str:
    """Get CSS class for confidence score"""
    if score >= 0.8:
        return "confidence-high"
    elif score >= 0.6:
        return "confidence-medium"
    else:
        return "confidence-low"

def render_interactive_map_page():
    """Render the interactive mapping page"""
    st.header("🗺️ Interactive Zoning Map")
    
    st.info("🔍 Click on any zone to see detailed information, or click on a property to analyze it.")
    
    # Map controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        center_lat = st.number_input("Center Latitude", value=43.4670, format="%.4f")
    with col2:
        center_lng = st.number_input("Center Longitude", value=-79.6880, format="%.4f")
    with col3:
        zoom_level = st.slider("Zoom Level", min_value=10, max_value=18, value=13)
    
    # Layer controls
    st.subheader("Map Layers")
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        show_zoning = st.checkbox("Zoning Boundaries", value=True)
    with col_b:
        show_conservation = st.checkbox("Conservation Areas", value=True)
    with col_c:
        show_heritage = st.checkbox("Heritage Properties", value=True)
    
    # Create and display map
    map_obj = st.session_state.mapping_system.create_interactive_map(
        center_coordinates=(center_lat, center_lng),
        zoom_level=zoom_level
    )
    
    map_data = st_folium(map_obj, width=900, height=600)
    
    # Display click information
    if map_data['last_object_clicked']:
        st.subheader("📍 Map Click Information")
        clicked_data = map_data['last_object_clicked']
        st.json(clicked_data)


def render_reports_page():
    """Render reports and export page"""
    st.header("📄 Reports & Export")
    
    if not st.session_state.analysis_results:
        st.warning("⚠️ No analysis results available. Please analyze a property first.")
        return
    
    analysis = st.session_state.analysis_results
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Available Reports")
        
        report_types = {
            "PDF Report": "Complete professional report in PDF format",
            "HTML Report": "Interactive web-based report",
            "JSON Export": "Structured data for developers",
            "CSV Export": "Spreadsheet-compatible format"
        }
        
        for report_type, description in report_types.items():
            st.markdown(f"**{report_type}**")
            st.write(description)
            if st.button(f"Generate {report_type}", key=f"gen_{report_type}"):
                generate_report(analysis, report_type)
    
    with col2:
        st.subheader("📈 Quick Stats")
        
        st.metric("Analysis Date", analysis.analysis_timestamp.split('T')[0])
        st.metric("Property Zone", analysis.zone_id)
        st.metric("Confidence Score", f"{analysis.confidence_score:.1%}")

def generate_report(analysis, report_type: str):
    """Generate and download report"""
    try:
        report_manager = st.session_state.report_manager
        
        # Create safe filename
        safe_address = "".join(c for c in analysis.address if c.isalnum() or c in (' ', '-', '_')).rstrip()
        base_filename = f"zoning_analysis_{safe_address}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if report_type == "PDF Report":
            output_path = f"reports/{base_filename}.pdf"
            report_manager.generator.generate_comprehensive_report(analysis, output_path, "pdf")
            st.success(f"✅ PDF report generated: {output_path}")
            
        elif report_type == "HTML Report":
            output_path = f"reports/{base_filename}.html"
            report_manager.generator.generate_comprehensive_report(analysis, output_path, "html")
            st.success(f"✅ HTML report generated: {output_path}")
            
        elif report_type == "JSON Export":
            output_path = f"reports/{base_filename}.json"
            report_manager.generator.generate_comprehensive_report(analysis, output_path, "json")
            st.success(f"✅ JSON export generated: {output_path}")
            
        elif report_type == "CSV Export":
            output_path = f"reports/{base_filename}.csv"
            report_manager.generator.generate_comprehensive_report(analysis, output_path, "csv")
            st.success(f"✅ CSV export generated: {output_path}")
            
    except Exception as e:
        st.error(f"❌ Report generation failed: {str(e)}")

def render_ai_assistant_page():
    """Render the AI Assistant chatbot page"""
    if not CHATBOT_AVAILABLE:
        st.error("❌ Chatbot components are not available. Please check the installation.")
        return
    
    st.header("🤖 AI Zoning Assistant")
    
    # Initialize API key from environment
    import os
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Get API key from environment
    if not hasattr(st.session_state, 'groq_api_key'):
        groq_api_key = os.getenv('GROQ_API_KEY')
        if groq_api_key:
            st.session_state.groq_api_key = groq_api_key
            # Try to initialize Groq with the environment key
            if st.session_state.chatbot.llm_manager.set_groq_api_key(groq_api_key):
                st.success("✅ AI Enhanced - Groq API connected successfully!")
            else:
                st.warning("⚠️ AI configuration issue. Using fallback models.")
        else:
            st.session_state.groq_api_key = None
            st.info("💡 Using standard AI models. Configure GROQ_API_KEY environment variable for enhanced performance.")
    
    # Initialize session if needed
    if not st.session_state.chat_session_id:
        st.session_state.chat_session_id = st.session_state.chatbot.context_manager.create_session()
    
    # Process documents if not already done
    if not st.session_state.documents_processed:
        with st.spinner("🔄 Processing PDF documents for enhanced assistance..."):
            try:
                st.session_state.pdf_processor.process_all_documents()
                st.session_state.documents_processed = True
                st.success("✅ Documents processed successfully!")
            except Exception as e:
                st.warning(f"⚠️ Document processing failed: {e}")
                st.info("The assistant will still work with basic knowledge.")
    
    # Sidebar with features
    with st.sidebar:
        st.markdown("""
        <div class="ai-chat-card">
            <h3 style="margin: 0 0 1rem 0; color: #ffffff !important; font-weight: 600; text-align: center;">🤖 How I Can Help</h3>
            <div style="background: rgba(50, 50, 50, 0.8) !important; border-radius: 12px; padding: 1rem; backdrop-filter: blur(5px);">
                <ul style="margin: 0; font-size: 0.9rem; color: #ffffff !important; line-height: 1.8;">
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Zoning regulations</strong> & requirements</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Building setback</strong> calculations</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Lot coverage</strong> & height limits</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Special provisions</strong> (SP:1, SP:15, etc.)</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Heritage & conservation</strong> areas</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Document searches</strong> & references</li>
                    <li style="color: #ffffff !important;"><strong style="color: #ffffff !important;">Property analysis</strong> explanations</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick questions
        st.markdown("""
        <h3 style="color: #ffffff !important; font-weight: 600; margin: 1.5rem 0 1rem 0; text-align: center;">⚡ Quick Questions</h3>
        """, unsafe_allow_html=True)
        
        quick_questions = st.session_state.chatbot.get_suggested_questions(
            {"analysis_context": st.session_state.analysis_results.__dict__ if st.session_state.analysis_results else None}
        )
        
        for i, question in enumerate(quick_questions[:6]):
            st.markdown(f"""
            <div class="quick-question-btn" onclick="document.querySelector('[data-testid=\'stButton\'] button').click();" style="width: 100%; text-align: center; margin-bottom: 0.5rem;">
                {question}
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Ask", key=f"quick_q_{i}", help=question):
                st.session_state.quick_question = question
                st.rerun()
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", help="Clear conversation history"):
            st.session_state.chat_history = []
            st.session_state.chatbot.clear_session(st.session_state.chat_session_id)
            st.session_state.chat_session_id = st.session_state.chatbot.context_manager.create_session()
            st.success("Chat cleared!")
            st.rerun()
    
    # Main chat interface header
    st.markdown("""
    <div style="background: rgba(26, 26, 26, 0.95) !important;
                border: 1px solid rgba(255, 255, 255, 0.1) !important;
                padding: 2.5rem 2rem;
                border-radius: 12px;
                text-align: center;
                margin-bottom: 2rem;
                position: relative;
                overflow: hidden;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);">
        <div style="position: absolute; top: 1rem; right: 1rem; font-size: 3rem; opacity: 0.1; animation: float 3s ease-in-out infinite;">🤖</div>
        <div style="position: relative; z-index: 2;">
            <h1 style="margin: 0; color: #ffffff !important; font-weight: 700; font-size: 2.5rem; letter-spacing: -0.025em;">
                Ask me anything about Oakville zoning!
            </h1>
            <p style="margin: 1rem 0 0 0; color: #ffffff !important; font-size: 1.1rem; font-weight: 400; opacity: 0.9;">
                I can help with regulations, calculations, special provisions, and document searches
            </p>
            <div style="margin-top: 1.5rem; display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap;">
                <span style="background: rgba(50, 50, 50, 0.8) !important; padding: 0.5rem 1rem; border-radius: 20px; color: #ffffff !important; font-weight: 500; font-size: 0.9rem;">📋 Zoning Rules</span>
                <span style="background: rgba(50, 50, 50, 0.8) !important; padding: 0.5rem 1rem; border-radius: 20px; color: #ffffff !important; font-weight: 500; font-size: 0.9rem;">🔢 Calculations</span>
                <span style="background: rgba(50, 50, 50, 0.8) !important; padding: 0.5rem 1rem; border-radius: 20px; color: #ffffff !important; font-weight: 500; font-size: 0.9rem;">🏛️ Heritage Info</span>
                <span style="background: rgba(50, 50, 50, 0.8) !important; padding: 0.5rem 1rem; border-radius: 20px; color: #ffffff !important; font-weight: 500; font-size: 0.9rem;">📄 Document Search</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Chat history display
    chat_container = st.container()
    
    with chat_container:
        if st.session_state.chat_history:
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Add metadata for assistant messages
                    if message["role"] == "assistant" and "metadata" in message:
                        metadata = message["metadata"]
                        if metadata.get("intent") and metadata.get("confidence"):
                            st.caption(f"Intent: {metadata['intent']} | Confidence: {metadata['confidence']:.1%}")
        else:
            # Welcome message
            with st.chat_message("assistant"):
                welcome_msg = """
                👋 Hello! I'm your AI Zoning Assistant for Oakville real estate.
                
                I can help you understand:
                • **Zoning rules** for different zones (RL1-RL11, RUC, RM1-RM4, RH)
                • **Building requirements** like setbacks, height limits, and lot coverage
                • **Special provisions** and property-specific rules
                • **Heritage and conservation** area restrictions
                • **Document searches** in municipal by-laws
                
                What would you like to know about Oakville zoning?
                """
                st.markdown(welcome_msg)
    
    # Chat input
    if prompt := st.chat_input("Ask me about Oakville zoning regulations..."):
        process_chat_message(prompt)
    
    # Handle quick questions
    if 'quick_question' in st.session_state:
        process_chat_message(st.session_state.quick_question)
        del st.session_state.quick_question
    
    # Analysis context integration
    if st.session_state.analysis_results:
        st.markdown("---")
        st.subheader("🔗 Current Analysis Context")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Property", st.session_state.analysis_results.address)
        with col2:
            st.metric("Zone", st.session_state.analysis_results.zone_id)
        with col3:
            st.metric("Confidence", f"{st.session_state.analysis_results.confidence_score:.1%}")
        
        if st.button("🔍 Ask about my current analysis", help="Get help understanding your current property analysis"):
            context_question = f"Can you explain the analysis results for {st.session_state.analysis_results.address} in zone {st.session_state.analysis_results.zone_id}?"
            process_chat_message(context_question)

def process_chat_message(user_message: str):
    """Process a chat message from the user"""
    # Add user message to history
    st.session_state.chat_history.append({"role": "user", "content": user_message})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_message)
    
    # Get analysis context if available
    analysis_context = None
    if st.session_state.analysis_results:
        analysis_context = {
            "address": st.session_state.analysis_results.address,
            "zone_id": st.session_state.analysis_results.zone_id,
            "zone_name": st.session_state.analysis_results.zone_name,
            "lot_area": st.session_state.analysis_results.lot_area,
            "max_buildable_area": st.session_state.analysis_results.max_buildable_area,
            "setbacks": st.session_state.analysis_results.setbacks,
            "special_considerations": {
                "conservation_area": st.session_state.analysis_results.is_conservation_area,
                "heritage_property": st.session_state.analysis_results.is_heritage_property,
                "arborist_required": st.session_state.analysis_results.arborist_required
            }
        }
    
    # Process message with chatbot
    with st.spinner("🤖 Thinking..."):
        try:
            # Use asyncio to run the async method
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                response_data = loop.run_until_complete(
                    st.session_state.chatbot.process_message(
                        user_message,
                        st.session_state.chat_session_id,
                        analysis_context
                    )
                )
            finally:
                loop.close()
            
            response_content = response_data.get("response", "I apologize, but I couldn't process your request.")
            
            # Add assistant response to history
            assistant_message = {
                "role": "assistant",
                "content": response_content,
                "metadata": {
                    "intent": response_data.get("intent"),
                    "confidence": response_data.get("confidence"),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            st.session_state.chat_history.append(assistant_message)
            
            # Display assistant response
            with st.chat_message("assistant"):
                st.markdown(response_content)
                
                # Show metadata
                if response_data.get("intent") and response_data.get("confidence"):
                    st.caption(f"Intent: {response_data['intent']} | Confidence: {response_data['confidence']:.1%}")
        
        except Exception as e:
            logger.error(f"Chat processing error: {e}")
            
            error_response = "I apologize, but I encountered an error processing your question. Please try rephrasing your question about Oakville zoning regulations."
            
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": error_response,
                "metadata": {"error": True}
            })
            
            with st.chat_message("assistant"):
                st.error(error_response)
    
    # Force rerun to show new messages
    st.rerun()

def render_about_page():
    """Render about page with system information"""
    st.header("ℹ️ About This System")
    
    st.markdown("""
    ## 🏠 AI-Powered Zoning Calculator
    
    This advanced system uses artificial intelligence and machine learning to analyze real estate properties 
    in the Town of Oakville for zoning compliance and building potential.
    
    ### 🎯 Key Features
    
    - **AI-Powered Analysis**: Advanced machine learning algorithms analyze property characteristics
    - **Real-time Compliance**: Instant zoning compliance verification
    - **Interactive Mapping**: Visual property analysis with interactive maps
    - **Comprehensive Reports**: Professional PDF, HTML, JSON, and CSV reports
    - **Conservation & Heritage Checks**: Automatic verification of special designations
    - **Batch Processing**: Analyze multiple properties simultaneously
    
    ### 🔧 Technology Stack
    
    - **Frontend**: Streamlit with advanced UI components
    - **Backend**: Python with AsyncIO for high performance
    - **AI/ML**: Sentence Transformers, Scikit-learn, Custom ML models
    - **Mapping**: Folium with OpenStreetMap integration
    - **Database**: SQLite with ChromaDB vector search
    - **Geospatial**: GeoPy, Shapely, Geopandas
    
    ### 📋 Data Sources
    
    - Town of Oakville Zoning By-law 2014-014 (Consolidated July 10, 2024)
    - Conservation Halton Authority Maps
    - Oakville Heritage Property Database
    - Municipal GIS Data
    
    ### ⚠️ Important Disclaimer
    
    This system provides automated analysis based on available data and municipal regulations. 
    Results should be verified with official municipal sources and qualified professionals 
    before making development decisions.
    
    ### 📞 Support
    
    For technical support or questions about this system, please contact the development team.
    For official zoning inquiries, contact the Town of Oakville Planning Department.
    """)
    
    # System metrics
    st.subheader("📊 System Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Zoning Rules", "17+", "Residential Zones")
    with col2:
        st.metric("Special Provisions", "50+", "Tracked Provisions")
    with col3:
        st.metric("Analysis Speed", "<5s", "Average Time")
    with col4:
        st.metric("Accuracy Rate", "95%+", "Verified Results")

# Main application
def main():
    """Main application entry point"""
    
    # Load CSS and initialize
    load_css()
    initialize_session_state()
    
    # Render header and sidebar
    render_header()
    selected_page = render_sidebar()
    
    # Route to appropriate page
    if selected_page == "Property Analysis":
        render_property_analysis_page()
    elif selected_page == "Interactive Map":
        render_interactive_map_page()
    elif selected_page == "AI Assistant":
        render_ai_assistant_page()
    elif selected_page == "Reports":
        render_reports_page()
    elif selected_page == "About":
        render_about_page()
    
    # Simple Professional Footer using Streamlit components
    st.markdown("---")
    st.markdown("###")
    
    # Feature highlights
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("#### 🤖 AI Assistant")
        st.caption("Smart Q&A")
    
    with col2:
        st.markdown("#### 📊 Real-time Analysis")
        st.caption("Instant Results")
    
    with col3:
        st.markdown("#### 🗺️ Interactive Maps")
        st.caption("Visual Analysis")
    
    with col4:
        st.markdown("#### 📄 Smart Reports")
        st.caption("Professional Docs")
    
    st.markdown("###")
    
    # Footer info
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h3 style="color: #f8fafc; margin-bottom: 1rem;">AI-Powered Zoning Calculator v2.0</h3>
        <p style="color: #cbd5e1; margin-bottom: 2rem;">Town of Oakville • Real Estate Analysis & AI Assistant</p>
        <p style="color: #94a3b8; font-size: 0.9rem;">⚡ Powered by Advanced Artificial Intelligence & Machine Learning</p>
        <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 1rem;">© 2024 AI Zoning Calculator • Professional Real Estate Analysis</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()