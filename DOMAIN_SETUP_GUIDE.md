# 🎯 Domain-Specific RAG Application Setup Guide

Your RAG application is designed to be an **expert in different domains** like medical, legal, and finance. This guide shows you how to set up domain-specific knowledge bases and have intelligent conversations about any topic.

## 🏥 Medical Domain Expert

### Setting Up Medical Knowledge Base

1. **Create Medical Domain**
   ```bash
   # Access your application
   curl -X POST "http://localhost:8000/domains/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Medical Expert",
       "description": "Comprehensive medical knowledge base for healthcare professionals",
       "domain_type": "medical",
       "config": {
         "specialization": "general_medicine",
         "compliance": "HIPAA",
         "language": "professional_medical",
         "confidence_threshold": 0.8
       }
     }'
   ```

2. **Upload Medical Documents**
   ```bash
   # Upload medical textbooks, guidelines, research papers
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@medical_guidelines.pdf" \
     -F "domain_id=medical_domain_id"
   ```

3. **Medical Conversation Examples**
   ```
   User: "What are the symptoms of diabetes?"
   AI: "Based on medical guidelines, diabetes symptoms include:
   - Increased thirst and frequent urination
   - Extreme hunger despite eating
   - Unexplained weight loss
   - Fatigue and irritability
   - Blurred vision
   - Slow-healing sores
   
   However, I recommend consulting a healthcare professional for proper diagnosis."

   User: "What are the treatment options for hypertension?"
   AI: "According to medical literature, hypertension treatment includes:
   1. Lifestyle modifications (diet, exercise, stress management)
   2. Medications: ACE inhibitors, calcium channel blockers, diuretics
   3. Regular monitoring and follow-up
   
   Treatment should be personalized based on individual factors."
   ```

## ⚖️ Legal Domain Expert

### Setting Up Legal Knowledge Base

1. **Create Legal Domain**
   ```bash
   curl -X POST "http://localhost:8000/domains/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Legal Expert",
       "description": "Comprehensive legal knowledge base for legal professionals",
       "domain_type": "legal",
       "config": {
         "jurisdiction": "general",
         "practice_areas": ["contracts", "employment", "intellectual_property"],
         "language": "legal_technical",
         "disclaimer_required": true
       }
     }'
   ```

2. **Upload Legal Documents**
   ```bash
   # Upload case law, statutes, contracts, legal guides
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@contract_law.pdf" \
     -F "domain_id=legal_domain_id"
   ```

3. **Legal Conversation Examples**
   ```
   User: "What are the key elements of a valid contract?"
   AI: "Based on contract law, the essential elements of a valid contract are:
   1. Offer and Acceptance
   2. Consideration (something of value exchanged)
   3. Legal capacity of parties
   4. Legal purpose
   5. Mutual assent (meeting of the minds)
   
   Note: This is general information. Consult a qualified attorney for specific legal advice."

   User: "What are the requirements for filing a patent?"
   AI: "According to intellectual property law, patent requirements include:
   - Novelty (new and not previously disclosed)
   - Non-obviousness (not obvious to skilled practitioners)
   - Utility (useful and operable)
   - Written description and enablement
   
   The application process involves detailed documentation and examination."
   ```

## 💰 Finance Domain Expert

### Setting Up Finance Knowledge Base

1. **Create Finance Domain**
   ```bash
   curl -X POST "http://localhost:8000/domains/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Finance Expert",
       "description": "Comprehensive financial knowledge base for investment and business",
       "domain_type": "financial",
       "config": {
         "specialization": "investment_analysis",
         "regulations": "SEC_compliance",
         "language": "financial_technical",
         "risk_disclosure": true
       }
     }'
   ```

2. **Upload Financial Documents**
   ```bash
   # Upload financial reports, investment guides, market analysis
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@investment_guide.pdf" \
     -F "domain_id=finance_domain_id"
   ```

3. **Finance Conversation Examples**
   ```
   User: "What are the different types of investment portfolios?"
   AI: "Based on financial literature, common portfolio types include:
   1. Conservative: 60% bonds, 40% stocks
   2. Moderate: 50% stocks, 40% bonds, 10% alternatives
   3. Aggressive: 80% stocks, 15% bonds, 5% alternatives
   4. Income-focused: High dividend stocks and bonds
   
   Portfolio allocation should match your risk tolerance and goals."

   User: "How do I calculate ROI for an investment?"
   AI: "ROI (Return on Investment) is calculated as:
   ROI = (Current Value - Initial Investment) / Initial Investment × 100
   
   Example: If you invested $1,000 and it's now worth $1,200:
   ROI = ($1,200 - $1,000) / $1,000 × 100 = 20%
   
   Consider time period and risk factors in your analysis."
   ```

## 🔄 Switching Between Domains

### Using the Chat Interface

1. **Domain Selection**
   ```javascript
   // In your frontend, users can select domains
   const domains = [
     { id: "medical", name: "Medical Expert", icon: "🏥" },
     { id: "legal", name: "Legal Expert", icon: "⚖️" },
     { id: "finance", name: "Finance Expert", icon: "💰" },
     { id: "technical", name: "Technical Expert", icon: "💻" }
   ];
   ```

2. **Domain-Specific Conversations**
   ```
   User: "Switch to medical domain"
   AI: "Switched to Medical Expert mode. I can now help with:
   - Medical conditions and symptoms
   - Treatment options and medications
   - Healthcare guidelines and protocols
   - Medical terminology and procedures
   
   How can I assist you with medical questions?"

   User: "Now switch to legal domain"
   AI: "Switched to Legal Expert mode. I can now help with:
   - Contract law and requirements
   - Employment law and regulations
   - Intellectual property rights
   - Legal procedures and documentation
   
   What legal matter can I assist you with?"
   ```

## 📚 Adding Your Own Documents

### Document Upload Process

1. **Prepare Your Documents**
   ```bash
   # Supported formats: PDF, DOCX, Excel, TXT
   # Organize by domain:
   medical_docs/
   ├── medical_guidelines.pdf
   ├── drug_interactions.xlsx
   └── treatment_protocols.docx
   
   legal_docs/
   ├── contract_templates.docx
   ├── case_law.pdf
   └── legal_forms.pdf
   
   finance_docs/
   ├── investment_guides.pdf
   ├── market_analysis.xlsx
   └── financial_reports.pdf
   ```

2. **Upload to Specific Domains**
   ```bash
   # Upload medical documents
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@medical_guidelines.pdf" \
     -F "domain_id=medical_domain_id"
   
   # Upload legal documents
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@contract_law.pdf" \
     -F "domain_id=legal_domain_id"
   
   # Upload finance documents
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@investment_guide.pdf" \
     -F "domain_id=finance_domain_id"
   ```

## 🎯 Using Your RAG Application

### Starting a Domain-Specific Conversation

1. **Access Your Application**
   ```
   URL: http://localhost:3000
   ```

2. **Select a Domain**
   - Click on the domain selector (Medical, Legal, Finance, etc.)
   - The AI will switch to that domain's knowledge base

3. **Ask Domain-Specific Questions**
   ```
   Medical: "What are the symptoms of diabetes?"
   Legal: "What are the requirements for a valid contract?"
   Finance: "How do I calculate compound interest?"
   Technical: "What are the best practices for API design?"
   ```

### Advanced Features

1. **Multi-Domain Conversations**
   ```
   User: "I need legal advice about a medical malpractice case"
   AI: "This involves both medical and legal domains. Let me provide:
   
   Medical aspects:
   - Standard of care requirements
   - Medical documentation standards
   
   Legal aspects:
   - Malpractice claim requirements
   - Statute of limitations
   - Evidence requirements"
   ```

2. **Document-Specific Queries**
   ```
   User: "What does the contract say about termination clauses?"
   AI: "Based on the uploaded contract documents, termination clauses typically include:
   1. Notice period requirements
   2. Grounds for termination
   3. Severance provisions
   4. Non-compete restrictions"
   ```

## 🔧 Configuration Options

### Domain-Specific Settings

```json
{
  "medical": {
    "confidence_threshold": 0.8,
    "disclaimer": "This is not medical advice. Consult a healthcare professional.",
    "specialization": "general_medicine",
    "compliance": "HIPAA"
  },
  "legal": {
    "confidence_threshold": 0.9,
    "disclaimer": "This is not legal advice. Consult a qualified attorney.",
    "jurisdiction": "general",
    "practice_areas": ["contracts", "employment"]
  },
  "finance": {
    "confidence_threshold": 0.7,
    "disclaimer": "This is not financial advice. Consult a financial advisor.",
    "specialization": "investment_analysis",
    "regulations": "SEC_compliance"
  }
}
```

## 📊 Monitoring Domain Performance

### Check Domain Statistics
```bash
# Get domain-specific statistics
curl -X GET "http://localhost:8001/rag/statistics?domain_id=medical_domain_id"

# Response includes:
{
  "total_queries": 150,
  "average_confidence": 0.85,
  "top_questions": ["symptoms", "treatment", "diagnosis"],
  "document_coverage": 0.92,
  "user_satisfaction": 4.5
}
```

## 🎯 Best Practices

### For Medical Domain
- ✅ Upload clinical guidelines and protocols
- ✅ Include drug interaction databases
- ✅ Add medical terminology references
- ✅ Include patient education materials

### For Legal Domain
- ✅ Upload relevant case law and statutes
- ✅ Include contract templates and forms
- ✅ Add legal procedure guides
- ✅ Include jurisdiction-specific regulations

### For Finance Domain
- ✅ Upload investment guides and analysis
- ✅ Include market research reports
- ✅ Add financial calculation tools
- ✅ Include regulatory compliance documents

## 🚀 Getting Started

1. **Start Your Application**
   ```bash
   cd domain-ai-system
   ./scripts/setup-hosting.sh
   ```

2. **Create Your First Domain**
   ```bash
   # Create a medical domain
   curl -X POST "http://localhost:8000/domains/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Medical Expert", "domain_type": "medical"}'
   ```

3. **Upload Documents**
   ```bash
   # Upload your domain-specific documents
   curl -X POST "http://localhost:8001/documents/process" \
     -F "file=@your_document.pdf" \
     -F "domain_id=your_domain_id"
   ```

4. **Start Chatting**
   - Go to http://localhost:3000
   - Select your domain
   - Ask domain-specific questions!

## 🎉 Success!

Your RAG application is now a **multi-domain expert** that can:
- ✅ Answer medical questions with clinical accuracy
- ✅ Provide legal guidance based on case law
- ✅ Give financial advice from investment literature
- ✅ Switch between domains seamlessly
- ✅ Learn from your uploaded documents
- ✅ Maintain context across conversations

**Start building your domain-specific knowledge bases and have intelligent conversations about any topic! 🚀** 