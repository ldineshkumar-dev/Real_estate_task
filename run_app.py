"""
AI-Powered Zoning Calculator - Application Launcher
Easy startup script for the Streamlit application
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'streamlit',
        'folium',
        'streamlit-folium',
        'streamlit-option-menu',
        'plotly',
        'pandas',
        'numpy',
        'geopy',
        'sqlite3',
        'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing required packages: {', '.join(missing_packages)}")
        logger.info("Please install missing packages using: pip install -r requirements.txt")
        return False
    
    return True

def setup_directories():
    """Create necessary directories"""
    directories = ['reports', 'temp', 'data', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        logger.info(f"Directory created/verified: {directory}")

def initialize_database():
    """Initialize the AI zoning database"""
    try:
        from ai_zoning_system.database import AIZoningDatabase
        
        logger.info("Initializing AI zoning database...")
        db = AIZoningDatabase()
        
        # Test database connection
        test_rules = db.get_zone_rules("RL2")
        if test_rules:
            logger.info("✅ Database initialized successfully")
            return True
        else:
            logger.warning("⚠️ Database initialized but test query returned no results")
            return True
            
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        return False

def run_streamlit_app():
    """Launch the Streamlit application"""
    try:
        logger.info("🚀 Starting AI-Powered Zoning Calculator...")
        logger.info("📍 Application will be available at: http://localhost:8501")
        
        # Run streamlit app
        subprocess.run([
            sys.executable, 
            "-m", 
            "streamlit", 
            "run", 
            "streamlit_app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--theme.base=light"
        ])
        
    except KeyboardInterrupt:
        logger.info("🛑 Application stopped by user")
    except Exception as e:
        logger.error(f"❌ Failed to start application: {e}")

def main():
    """Main application launcher"""
    
    print("""
    ===============================================================
    
          AI-Powered Zoning Calculator                   
            Town of Oakville Real Estate Analysis         
                                                           
                       Version 2.0                        
                                                           
    ===============================================================
    """)
    
    logger.info("Starting application initialization...")
    
    # Step 1: Check dependencies
    logger.info("📦 Checking dependencies...")
    if not check_dependencies():
        logger.error("❌ Dependency check failed. Please install required packages.")
        return
    
    logger.info("✅ All dependencies satisfied")
    
    # Step 2: Setup directories
    logger.info("📁 Setting up directories...")
    setup_directories()
    
    # Step 3: Initialize database
    logger.info("🗄️ Initializing database...")
    if not initialize_database():
        logger.error("❌ Database initialization failed")
        logger.info("🔄 Application will continue but some features may not work properly")
    
    # Step 4: Launch application
    logger.info("🌐 Launching web application...")
    run_streamlit_app()

if __name__ == "__main__":
    main()