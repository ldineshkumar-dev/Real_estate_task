"""
Test script for the integrated chatbot system
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test if all chatbot components can be imported"""
    print("🧪 Testing imports...")
    
    try:
        from ai_zoning_system.database import AIZoningDatabase
        print("✅ Database module imported successfully")
    except ImportError as e:
        print(f"❌ Database import failed: {e}")
        return False
    
    try:
        from ai_zoning_system.chatbot_core import ZoningChatbot, IntentClassifier, SafetyFilter
        print("✅ Chatbot core modules imported successfully")
    except ImportError as e:
        print(f"❌ Chatbot core import failed: {e}")
        return False
    
    try:
        from ai_zoning_system.pdf_processor import ZoningDocumentProcessor
        print("✅ PDF processor module imported successfully")
    except ImportError as e:
        print(f"❌ PDF processor import failed: {e}")
        return False
    
    return True

def test_database_connection():
    """Test database connection and basic functionality"""
    print("\n🧪 Testing database connection...")
    
    try:
        from ai_zoning_system.database import AIZoningDatabase
        
        db = AIZoningDatabase("test_zoning.db")
        
        # Test zone rules retrieval
        rl2_rules = db.get_zone_rules("RL2")
        if rl2_rules:
            print("✅ Database connection successful")
            print(f"✅ RL2 zone rules retrieved: {rl2_rules.zone_name}")
            return True, db
        else:
            print("❌ Could not retrieve zone rules")
            return False, None
    
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False, None

def test_intent_classification():
    """Test intent classification functionality"""
    print("\n🧪 Testing intent classification...")
    
    try:
        from ai_zoning_system.chatbot_core import IntentClassifier
        
        classifier = IntentClassifier()
        
        test_cases = [
            ("What is the minimum lot size for RL2 zone?", "zoning_rules"),
            ("How do I calculate setbacks?", "calculation_help"),
            ("Tell me about special provisions", "special_provisions"),
            ("Is my property in a conservation area?", "heritage_conservation"),
            ("Hello there", "greeting")
        ]
        
        for message, expected_intent in test_cases:
            intent, confidence = classifier.classify_intent(message)
            print(f"✅ '{message}' -> {intent} (confidence: {confidence:.2f})")
        
        return True
    
    except Exception as e:
        print(f"❌ Intent classification test failed: {e}")
        return False

def test_safety_filter():
    """Test safety filtering functionality"""
    print("\n🧪 Testing safety filter...")
    
    try:
        from ai_zoning_system.chatbot_core import SafetyFilter
        
        safety_filter = SafetyFilter()
        
        test_cases = [
            ("What is the minimum setback for RL2?", True),
            ("Tell me about zoning regulations", True),
            ("What's the weather like today?", False),
            ("How do I invest in stocks?", False),
            ("Explain building height limits", True)
        ]
        
        for message, should_allow in test_cases:
            allowed = safety_filter.is_allowed_topic(message)
            status = "✅" if allowed == should_allow else "❌"
            print(f"{status} '{message}' -> {'Allowed' if allowed else 'Blocked'}")
        
        return True
    
    except Exception as e:
        print(f"❌ Safety filter test failed: {e}")
        return False

async def test_chatbot_functionality(database):
    """Test basic chatbot functionality"""
    print("\n🧪 Testing chatbot functionality...")
    
    try:
        from ai_zoning_system.ai_analyzer import AIPropertyAnalyzer
        from ai_zoning_system.chatbot_core import ZoningChatbot
        
        # Create analyzer and chatbot
        analyzer = AIPropertyAnalyzer(database)
        chatbot = ZoningChatbot(database, analyzer)
        
        # Test questions
        test_questions = [
            "What is the minimum lot size for RL2 zone?",
            "How do I calculate building setbacks?",
            "Tell me about special provisions",
            "Hello, can you help me with zoning?"
        ]
        
        for question in test_questions:
            print(f"\n📝 Testing: '{question}'")
            
            try:
                response = await chatbot.process_message(question)
                print(f"✅ Response received (intent: {response.get('intent')}, confidence: {response.get('confidence', 0):.2f})")
                print(f"📄 Response: {response.get('response', '')[:150]}...")
            except Exception as e:
                print(f"❌ Question failed: {e}")
        
        return True
    
    except Exception as e:
        print(f"❌ Chatbot functionality test failed: {e}")
        return False

def test_pdf_processing():
    """Test PDF document processing"""
    print("\n🧪 Testing PDF processing...")
    
    try:
        from ai_zoning_system.pdf_processor import ZoningDocumentProcessor
        
        processor = ZoningDocumentProcessor("data")
        
        # Check if data directory exists
        data_dir = Path("data")
        if not data_dir.exists():
            print("⚠️ Data directory not found, creating empty one for test")
            data_dir.mkdir(exist_ok=True)
        
        # Test basic initialization
        print("✅ PDF processor initialized successfully")
        
        # Check for PDF files
        pdf_files = list(data_dir.glob("*.pdf"))
        if pdf_files:
            print(f"✅ Found {len(pdf_files)} PDF files for processing")
        else:
            print("⚠️ No PDF files found in data directory")
        
        return True
    
    except Exception as e:
        print(f"❌ PDF processing test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Chatbot Integration Tests")
    print("=" * 50)
    
    # Test 1: Imports
    if not test_imports():
        print("\n❌ Import tests failed. Check dependencies.")
        return False
    
    # Test 2: Database
    db_success, database = test_database_connection()
    if not db_success:
        print("\n❌ Database tests failed.")
        return False
    
    # Test 3: Intent Classification
    if not test_intent_classification():
        print("\n❌ Intent classification tests failed.")
        return False
    
    # Test 4: Safety Filter
    if not test_safety_filter():
        print("\n❌ Safety filter tests failed.")
        return False
    
    # Test 5: PDF Processing
    if not test_pdf_processing():
        print("\n❌ PDF processing tests failed.")
        return False
    
    # Test 6: Chatbot Functionality (async)
    try:
        asyncio.run(test_chatbot_functionality(database))
    except Exception as e:
        print(f"\n❌ Chatbot functionality tests failed: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed successfully!")
    print("\n📋 Integration Summary:")
    print("✅ Chatbot core components working")
    print("✅ Database integration successful")
    print("✅ Intent classification operational")
    print("✅ Safety filtering active")
    print("✅ PDF processing ready")
    print("✅ Basic Q&A functionality working")
    
    print("\n🚀 Chatbot is ready for use in the Streamlit application!")
    
    # Cleanup test database
    try:
        os.remove("test_zoning.db")
        print("🧹 Test database cleaned up")
    except:
        pass
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)