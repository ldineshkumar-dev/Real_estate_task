# AI Zoning Assistant - Chatbot Integration Guide

## 🤖 Overview

The AI-Powered Real Estate Zoning Calculator now includes an intelligent chatbot assistant that can help users understand Oakville zoning regulations, building requirements, and property analysis results.

## ✨ Features

### 🎯 Core Capabilities
- **Zoning Regulations**: Answers questions about zones RL1-RL11, RUC, RM1-RM4, RH
- **Building Requirements**: Explains setbacks, height limits, lot coverage, and floor area ratios
- **Special Provisions**: Interprets property-specific zoning modifications (SP:1, SP:15, etc.)
- **Heritage & Conservation**: Information about protected areas and restrictions
- **Document Search**: Searches through municipal by-laws and zoning documents
- **Calculation Help**: Explains how to calculate building envelopes, coverage, and setbacks
- **Context Awareness**: Understands current property analysis and provides relevant guidance

### 🧠 AI Intelligence
- **Intent Classification**: Automatically categorizes user questions for better responses
- **Safety Filtering**: Restricts responses to real estate and zoning topics only
- **Knowledge Base**: Built-in knowledge of Oakville zoning regulations and common questions
- **PDF Document Processing**: Searches through official municipal documents
- **Context Management**: Remembers conversation history and current analysis results

## 🚀 How to Use

### Access the Chatbot
1. Launch the application: `python run_app.py`
2. Navigate to the **"AI Assistant"** tab in the sidebar
3. Start asking questions about Oakville zoning regulations

### Example Questions

#### Zoning Rules
- "What is the minimum lot size for RL2 zone?"
- "Tell me about the height limits for RM4"
- "What dwelling types are allowed in RUC zone?"

#### Calculations
- "How do I calculate building setbacks?"
- "What is lot coverage and how is it calculated?"
- "How do I determine my building envelope?"

#### Special Provisions
- "What are special provisions?"
- "Explain SP:1 modifications"
- "How do corner lot provisions work?"

#### Heritage & Conservation
- "Is my property in a conservation area?"
- "What are heritage property restrictions?"
- "Do I need an arborist report?"

#### Context-Aware Questions
- "Explain my current property analysis" (when you have analyzed a property)
- "What can I build on my lot?" (uses your current analysis context)
- "Are there any restrictions for my property?"

### Quick Actions
- Use the **Quick Questions** buttons in the sidebar for common inquiries
- Click **"Ask about my current analysis"** to get help with your property results
- Use **"Clear Chat"** to start a fresh conversation

## 🔧 Technical Architecture

### Components
1. **Chatbot Core** (`ai_zoning_system/chatbot_core.py`)
   - Main chatbot logic and conversation management
   - Intent classification and safety filtering
   - Knowledge base integration

2. **PDF Processor** (`ai_zoning_system/pdf_processor.py`)
   - Processes municipal documents for search
   - Extracts and chunks text for efficient retrieval
   - Enables document-based Q&A

3. **Knowledge Base**
   - Built-in zoning rules and regulations
   - FAQ database with common questions
   - Vector search for semantic understanding

### LLM Integration
- **Primary**: Uses open-source transformers (DialoGPT) for response generation
- **Fallback**: Rule-based responses when LLM unavailable
- **Context-Aware**: Incorporates property analysis results into responses

## 📁 File Structure

```
ai_zoning_system/
├── chatbot_core.py          # Main chatbot logic
├── pdf_processor.py         # Document processing
├── database.py              # Enhanced with chatbot support
└── ...

data/                        # PDF documents for processing
├── Town of Oakville Zoning By-law 2014-014.pdf
├── Oakville Zoning Map (2) (1).pdf
└── doc 1.pdf

chroma_db/                   # Vector database for semantic search
└── ...
```

## 🛡️ Safety & Restrictions

### Domain Restrictions
The chatbot is designed to only answer questions related to:
- Real estate and property analysis
- Zoning regulations and building codes
- Municipal by-laws and regulations
- Property development and construction requirements
- Heritage and conservation area information

### Topics NOT Covered
- Legal advice or official interpretations
- Financial or investment advice
- Personal information or non-real estate topics
- Political or controversial subjects

### Disclaimers
All responses include appropriate disclaimers directing users to:
- Consult with the Town of Oakville Planning Department for official guidance
- Verify information with qualified professionals
- Use responses as informational guidance only

## 🎯 Best Practices

### For Users
1. **Be Specific**: Ask detailed questions for better responses
2. **Use Context**: Analyze a property first for context-aware help
3. **Check Sources**: Always verify important information officially
4. **Explore Features**: Try quick questions and document searches

### For Administrators
1. **Document Updates**: Regularly update PDF documents in the `data/` folder
2. **Monitor Usage**: Check logs for common questions and errors
3. **Knowledge Base**: Update FAQ and knowledge base as needed
4. **Dependencies**: Ensure all required libraries are installed

## 📊 Testing

Run the test script to validate chatbot functionality:

```bash
python test_chatbot.py
```

This tests:
- Component imports and initialization
- Database connectivity
- Intent classification accuracy
- Safety filtering effectiveness
- Basic Q&A functionality
- PDF processing capabilities

## 🔄 Integration with Existing Features

### Property Analysis Integration
- When you analyze a property, the chatbot gains context about:
  - Current property address and zone
  - Calculated setbacks and building limits
  - Special considerations (heritage, conservation)
  - Compliance status and recommendations

### Report Generation
- The chatbot can explain analysis results in detail
- Helps users understand complex zoning calculations
- Provides guidance on interpreting reports

### Interactive Maps
- Can explain zoning information visible on maps
- Provides context for different zone types and boundaries
- Helps users understand conservation and heritage overlays

## ❓ Troubleshooting

### Common Issues

**Chatbot not responding:**
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify PDF documents are in the `data/` folder
- Run the test script to identify issues

**Slow response times:**
- PDF processing happens on first use and may take time
- Subsequent responses should be faster
- Consider using lightweight mode if performance is critical

**Import errors:**
- Ensure all required Python packages are installed
- Check that the `ai_zoning_system` module is properly structured
- Verify PyTorch and transformers are compatible versions

### Support
- Check the application logs for detailed error messages
- Run `test_chatbot.py` to diagnose specific component issues
- Ensure the `data/` directory contains the required PDF documents

## 🚀 Future Enhancements

### Planned Features
- **Enhanced LLM**: Integration with more advanced open-source models
- **Voice Interface**: Speech-to-text and text-to-speech capabilities
- **Multi-language**: Support for French and other languages
- **API Access**: RESTful API for external integrations
- **Advanced Search**: More sophisticated document search and retrieval
- **Learning**: Ability to learn from user interactions and improve responses

### Integration Opportunities
- **Municipal Systems**: Direct integration with Oakville's planning databases
- **Real Estate Platforms**: API integration with property listing services
- **GIS Systems**: Enhanced mapping and spatial analysis integration
- **Mobile App**: Native mobile application with chatbot features

---

*The AI Zoning Assistant is designed to enhance your property analysis experience while maintaining accuracy and professional standards. Always consult with qualified professionals and official municipal sources for important decisions.*