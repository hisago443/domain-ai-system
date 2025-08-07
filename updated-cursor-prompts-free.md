# Updated Cursor Pro Prompts - 100% Free/Open Source Stack

This document contains updated Cursor Pro prompts specifically for building the domain-specific conversational AI system using **exclusively free and open source technologies**.

## 1. Project Initialization - Free/Open Source Setup

### Complete Free Stack Project Setup
```
Create a full-stack TypeScript project for a domain-specific expert conversational AI assistant using ONLY free and open source technologies:

**Frontend Stack (100% Free):**
1. **Next.js 14** with TypeScript and App Router
2. **Tailwind CSS** for styling
3. **shadcn/ui** components (copy-paste, no licensing)
4. **Framer Motion** for animations
5. **Zustand** for state management

**Backend Stack (100% Free):**
1. **FastAPI** with Python 3.11+
2. **PostgreSQL 16** as primary database
3. **Redis 7** for caching and sessions
4. **Qdrant** as vector database (open source version)

**AI/ML Stack (100% Free):**
1. **Ollama** for local LLM management
2. **sentence-transformers** for embeddings
3. **LangChain** for RAG orchestration

**Infrastructure (100% Free):**
1. **Docker & Docker Compose** for containerization
2. **Nginx** as reverse proxy
3. **Prometheus & Grafana** for monitoring

Project structure:
```
domain-ai-system/
├── frontend/               # Next.js app
├── backend/               # FastAPI app
├── ai-models/             # Ollama models and configs
├── infrastructure/        # Docker, Nginx configs
├── monitoring/           # Prometheus, Grafana
├── scripts/              # Setup and utility scripts
├── docker-compose.yml    # All services
└── .env.example         # Environment template
```

Include proper TypeScript configurations, ESLint, Prettier, and development setup scripts.
```

### Docker Compose Environment Setup
```
Create a comprehensive docker-compose.yml for the free/open source AI stack:

**Services to include:**
1. **PostgreSQL 16** with pgvector extension
2. **Redis 7** for caching
3. **Qdrant** vector database
4. **Ollama** container for LLM management
5. **Nginx** reverse proxy
6. **Prometheus** metrics collection
7. **Grafana** dashboards

**Requirements:**
- All services must be open source versions
- Proper volume mounts for data persistence
- Health checks for all services
- Network isolation between services
- Environment variable configuration
- Development and production profiles

Example structure:
```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: domain_ai
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  qdrant:
    image: qdrant/qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage
    environment:
      QDRANT__SERVICE__HTTP_PORT: 6333
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      OLLAMA_HOST: 0.0.0.0
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

volumes:
  postgres_data:
  redis_data:
  qdrant_data:
  ollama_data:
```

Add proper environment variables, networking, and startup dependencies.
```

## 2. Backend Development - Free/Open Source

### FastAPI Backend with Free AI Stack
```
Build a production-ready FastAPI backend using only free and open source technologies:

**Core Architecture:**
1. **Database Integration**: PostgreSQL with SQLAlchemy ORM and pgvector
2. **Vector Database**: Qdrant Python client
3. **Local LLM**: Ollama API integration
4. **Embeddings**: sentence-transformers models
5. **RAG Framework**: LangChain with local components only
6. **Caching**: Redis for performance
7. **Authentication**: JWT with PyJWT (no external services)

**Key Features to Implement:**

1. **Domain Management API**:
```python
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid

app = FastAPI(title="Domain AI System", version="1.0.0")

class DomainService:
    def __init__(self, db: Session, qdrant_client, ollama_client):
        self.db = db
        self.qdrant = qdrant_client
        self.ollama = ollama_client
    
    async def create_domain(self, domain_data: DomainCreate) -> Domain:
        # Create domain in PostgreSQL
        domain = Domain(
            id=uuid.uuid4(),
            name=domain_data.name,
            description=domain_data.description,
            config=domain_data.config
        )
        self.db.add(domain)
        
        # Create collection in Qdrant
        await self.qdrant.create_collection(
            collection_name=f"domain_{domain.id}",
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        
        self.db.commit()
        return domain

@app.post("/api/domains/", response_model=Domain)
async def create_domain(
    domain: DomainCreate,
    service: DomainService = Depends(get_domain_service)
):
    return await service.create_domain(domain)
```

2. **Local LLM Integration**:
```python
import httpx
from typing import AsyncGenerator

class OllamaService:
    def __init__(self, base_url: str = "http://ollama:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient()
    
    async def chat_stream(
        self, 
        model: str, 
        messages: List[dict],
        context: List[str] = None
    ) -> AsyncGenerator[str, None]:
        # Prepare prompt with RAG context
        system_prompt = self._build_system_prompt(context)
        
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                *messages
            ],
            "stream": True
        }
        
        async with self.client.stream(
            "POST", 
            f"{self.base_url}/api/chat", 
            json=payload
        ) as response:
            async for chunk in response.aiter_lines():
                if chunk:
                    data = json.loads(chunk)
                    if "message" in data:
                        yield data["message"]["content"]
    
    def _build_system_prompt(self, context: List[str]) -> str:
        if not context:
            return "You are a helpful domain expert assistant."
        
        return f"""You are a domain expert assistant. Use the following context to answer questions accurately:

CONTEXT:
{chr(10).join(context)}

Instructions:
- Always cite the source information when providing answers
- If you cannot find relevant information in the context, say so
- Be conversational and friendly while maintaining accuracy
- Provide detailed explanations when appropriate
"""
```

3. **Free Embedding Pipeline**:
```python
from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np

class EmbeddingService:
    def __init__(self):
        # Use free, high-quality embedding models
        self.models = {
            "general": SentenceTransformer("all-MiniLM-L6-v2"),
            "legal": SentenceTransformer("BAAI/bge-base-en-v1.5"),
            "medical": SentenceTransformer("sentence-transformers/all-mpnet-base-v2"),
            "financial": SentenceTransformer("sentence-transformers/all-MiniLM-L12-v2")
        }
    
    async def generate_embeddings(
        self, 
        texts: List[str], 
        domain: str = "general"
    ) -> List[List[float]]:
        model = self.models.get(domain, self.models["general"])
        
        # Generate embeddings
        embeddings = model.encode(texts, convert_to_tensor=False)
        
        # Normalize embeddings for better similarity search
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        
        return embeddings.tolist()
    
    def get_embedding_dimension(self, domain: str = "general") -> int:
        model = self.models.get(domain, self.models["general"])
        return model.get_sentence_embedding_dimension()
```

4. **Document Processing Pipeline**:
```python
import pypdf
from docx import Document
from typing import List, Dict, Any
import hashlib

class DocumentProcessor:
    def __init__(self, embedding_service: EmbeddingService, qdrant_client):
        self.embedding_service = embedding_service
        self.qdrant = qdrant_client
    
    async def process_document(
        self, 
        file_content: bytes, 
        filename: str, 
        domain_id: str,
        domain_type: str
    ) -> Dict[str, Any]:
        # Extract text based on file type
        text_content = await self._extract_text(file_content, filename)
        
        # Chunk the document
        chunks = self._chunk_text(text_content)
        
        # Generate embeddings
        embeddings = await self.embedding_service.generate_embeddings(
            chunks, domain_type
        )
        
        # Store in Qdrant
        points = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            point_id = hashlib.md5(f"{filename}_{i}".encode()).hexdigest()
            points.append({
                "id": point_id,
                "vector": embedding,
                "payload": {
                    "text": chunk,
                    "filename": filename,
                    "chunk_index": i,
                    "domain_id": domain_id
                }
            })
        
        await self.qdrant.upsert(
            collection_name=f"domain_{domain_id}",
            points=points
        )
        
        return {
            "chunks_processed": len(chunks),
            "filename": filename,
            "document_id": hashlib.md5(file_content).hexdigest()
        }
    
    async def _extract_text(self, content: bytes, filename: str) -> str:
        if filename.endswith('.pdf'):
            return self._extract_pdf_text(content)
        elif filename.endswith('.docx'):
            return self._extract_docx_text(content)
        elif filename.endswith('.txt'):
            return content.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file type: {filename}")
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind('.')
                if last_period > chunk_size * 0.7:  # Don't break too early
                    end = start + last_period + 1
                    chunk = text[start:end]
            
            chunks.append(chunk.strip())
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks
```

**Requirements:**
- Use only free, open source libraries
- Implement proper error handling and logging
- Add comprehensive API documentation with examples
- Include health check endpoints
- Support async operations throughout
- Implement proper connection pooling for databases
```

### Free RAG Implementation with LangChain
```
Implement a comprehensive RAG system using only free and open source components:

**LangChain Integration with Local Models:**
```python
from langchain.llms.base import LLM
from langchain.embeddings.base import Embeddings
from langchain.vectorstores import Qdrant as LangChainQdrant
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from typing import List, Optional, Any
import httpx

class OllamaLLM(LLM):
    """Custom LangChain wrapper for Ollama"""
    
    base_url: str = "http://ollama:11434"
    model: str = "llama3.2:1b"
    temperature: float = 0.7
    
    @property
    def _llm_type(self) -> str:
        return "ollama"
    
    def _call(
        self, 
        prompt: str, 
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> str:
        # Synchronous call to Ollama
        response = httpx.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "stop": stop or []
                }
            },
            timeout=60.0
        )
        
        result = response.json()
        return result.get("response", "")

class SentenceTransformerEmbeddings(Embeddings):
    """LangChain wrapper for sentence-transformers"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.model.encode(texts)
        return embeddings.tolist()
    
    def embed_query(self, text: str) -> List[float]:
        embedding = self.model.encode([text])
        return embedding[0].tolist()

class DomainRAGChain:
    """Domain-specific RAG chain with local models"""
    
    def __init__(
        self, 
        domain_id: str, 
        domain_type: str,
        qdrant_client,
        embedding_model: str = "all-MiniLM-L6-v2",
        llm_model: str = "llama3.2:1b"
    ):
        self.domain_id = domain_id
        self.domain_type = domain_type
        
        # Initialize embeddings
        self.embeddings = SentenceTransformerEmbeddings(embedding_model)
        
        # Initialize LLM
        self.llm = OllamaLLM(model=llm_model)
        
        # Initialize vector store
        self.vectorstore = LangChainQdrant(
            client=qdrant_client,
            collection_name=f"domain_{domain_id}",
            embeddings=self.embeddings
        )
        
        # Create retrieval chain
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5}
        )
        
        # Domain-specific prompts
        self.prompt_templates = {
            "legal": PromptTemplate(
                input_variables=["context", "question"],
                template="""You are a legal expert assistant. Use the following legal documents and context to answer the question accurately.

Context:
{context}

Question: {question}

Answer: Provide a detailed legal analysis based on the context. Include relevant citations and legal precedents where applicable. If the answer requires legal interpretation beyond the provided context, clearly state the limitations."""
            ),
            "medical": PromptTemplate(
                input_variables=["context", "question"],
                template="""You are a medical expert assistant. Use the following medical literature and context to answer the question accurately.

Context:
{context}

Question: {question}

Answer: Provide evidence-based medical information based on the context. Include relevant medical guidelines and research citations. Always include appropriate medical disclaimers and recommend consulting healthcare professionals."""
            ),
            "financial": PromptTemplate(
                input_variables=["context", "question"],
                template="""You are a financial expert assistant. Use the following financial documents and context to answer the question accurately.

Context:
{context}

Question: {question}

Answer: Provide detailed financial analysis based on the context. Include relevant financial principles, regulations, and market data where applicable. Include appropriate financial disclaimers."""
            ),
            "general": PromptTemplate(
                input_variables=["context", "question"],
                template="""You are a knowledgeable assistant. Use the following context to answer the question accurately and helpfully.

Context:
{context}

Question: {question}

Answer: Provide a comprehensive answer based on the context. Be friendly and conversational while maintaining accuracy. Cite specific sources when possible."""
            )
        }
        
        # Create QA chain
        prompt = self.prompt_templates.get(domain_type, self.prompt_templates["general"])
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt}
        )
    
    async def query(self, question: str) -> Dict[str, Any]:
        """Query the RAG system"""
        result = await self.qa_chain.acall({"query": question})
        
        # Format response with sources
        sources = []
        for doc in result.get("source_documents", []):
            sources.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "filename": doc.metadata.get("filename", "Unknown"),
                "chunk_index": doc.metadata.get("chunk_index", 0)
            })
        
        return {
            "answer": result["result"],
            "sources": sources,
            "domain_id": self.domain_id,
            "domain_type": self.domain_type
        }
    
    async def add_documents(self, documents: List[str], metadatas: List[dict]):
        """Add new documents to the vector store"""
        await self.vectorstore.aadd_texts(documents, metadatas)
```

**Advanced RAG Features:**
```python
class AdvancedRAGService:
    """Advanced RAG features using free components"""
    
    def __init__(self):
        self.domain_chains = {}
        self.conversation_memory = {}
    
    async def get_or_create_chain(self, domain_id: str, domain_type: str) -> DomainRAGChain:
        """Get existing chain or create new one"""
        chain_key = f"{domain_id}_{domain_type}"
        
        if chain_key not in self.domain_chains:
            self.domain_chains[chain_key] = DomainRAGChain(
                domain_id=domain_id,
                domain_type=domain_type,
                qdrant_client=get_qdrant_client()
            )
        
        return self.domain_chains[chain_key]
    
    async def multi_domain_query(
        self, 
        question: str, 
        domains: List[Dict[str, str]],
        user_id: str
    ) -> Dict[str, Any]:
        """Query multiple domains and aggregate results"""
        results = []
        
        for domain in domains:
            chain = await self.get_or_create_chain(
                domain["id"], 
                domain["type"]
            )
            
            result = await chain.query(question)
            result["domain_name"] = domain.get("name", f"Domain {domain['id']}")
            results.append(result)
        
        # Aggregate and rank results
        aggregated = self._aggregate_results(results, question)
        
        # Store in conversation memory
        self._update_conversation_memory(user_id, question, aggregated)
        
        return aggregated
    
    def _aggregate_results(
        self, 
        results: List[Dict[str, Any]], 
        question: str
    ) -> Dict[str, Any]:
        """Aggregate results from multiple domains"""
        # Simple aggregation - can be enhanced with ranking algorithms
        all_sources = []
        domain_answers = []
        
        for result in results:
            domain_answers.append({
                "domain": result["domain_name"],
                "answer": result["answer"],
                "confidence": self._calculate_confidence(result, question)
            })
            all_sources.extend(result["sources"])
        
        # Sort by confidence
        domain_answers.sort(key=lambda x: x["confidence"], reverse=True)
        
        return {
            "question": question,
            "domain_answers": domain_answers,
            "all_sources": all_sources,
            "primary_answer": domain_answers[0] if domain_answers else None
        }
    
    def _calculate_confidence(self, result: Dict[str, Any], question: str) -> float:
        """Simple confidence calculation based on source similarity"""
        # This can be enhanced with more sophisticated metrics
        if not result.get("sources"):
            return 0.0
        
        # Basic confidence based on number of sources and answer length
        source_count = len(result["sources"])
        answer_length = len(result["answer"])
        
        confidence = min(1.0, (source_count * 0.2) + (answer_length / 1000))
        return confidence
```

**Integration Requirements:**
- Use only free, open source libraries
- Support streaming responses for real-time chat
- Implement conversation memory with Redis
- Add comprehensive error handling
- Support multiple embedding models per domain
- Include performance monitoring and logging
```

## 3. Frontend Development - Free/Open Source

### Next.js Frontend with Free UI Components
```
Create a modern Next.js 14 frontend using exclusively free and open source components:

**Technology Stack:**
- **Next.js 14** with App Router and TypeScript
- **Tailwind CSS** for styling
- **shadcn/ui** components (copy-paste, no licensing fees)
- **Framer Motion** for animations
- **Zustand** for state management
- **React Hook Form** for form handling
- **Lucide React** for icons

**Project Structure:**
```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── chat/
│   │   │   ├── [domain]/
│   │   │   └── page.tsx
│   │   ├── admin/
│   │   └── layout.tsx
│   ├── components/             # Reusable components
│   │   ├── ui/                # shadcn/ui components
│   │   ├── chat/              # Chat-specific components
│   │   ├── domain/            # Domain management
│   │   └── common/            # Common components
│   ├── hooks/                 # Custom React hooks
│   ├── lib/                   # Utilities and configurations
│   ├── store/                 # Zustand stores
│   └── types/                 # TypeScript definitions
├── public/
└── tailwind.config.js
```

**Core Chat Interface Components:**
```typescript
// components/chat/ChatContainer.tsx
'use client'

import { useState, useEffect, useRef } from 'react'
import { useChat } from '@/hooks/useChat'
import { useDomain } from '@/store/domainStore'
import { ChatMessage } from './ChatMessage'
import { ChatInput } from './ChatInput'
import { DomainSwitcher } from '../domain/DomainSwitcher'
import { VoiceRecorder } from './VoiceRecorder'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import { Mic, MicOff, Download } from 'lucide-react'

interface ChatContainerProps {
  conversationId: string
  initialDomain?: string
}

export function ChatContainer({ 
  conversationId, 
  initialDomain 
}: ChatContainerProps) {
  const {
    messages,
    isLoading,
    isConnected,
    sendMessage,
    connect,
    disconnect
  } = useChat(conversationId)
  
  const {
    currentDomain,
    availableDomains,
    switchDomain,
    loadDomains
  } = useDomain()
  
  const [isVoiceMode, setIsVoiceMode] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  
  useEffect(() => {
    loadDomains()
    connect()
    
    return () => disconnect()
  }, [])
  
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])
  
  const handleSendMessage = async (content: string) => {
    if (!content.trim() || isLoading) return
    
    await sendMessage({
      content: content.trim(),
      domainId: currentDomain?.id,
      conversationId
    })
  }
  
  const handleDomainSwitch = async (domainId: string) => {
    await switchDomain(domainId, conversationId)
  }
  
  const handleVoiceTranscript = (transcript: string) => {
    handleSendMessage(transcript)
  }
  
  const exportConversation = () => {
    const content = messages
      .map(msg => `${msg.role}: ${msg.content}`)
      .join('\n\n')
    
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `conversation-${conversationId}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }
  
  return (
    <div className="flex flex-col h-screen bg-background">
      {/* Header */}
      <div className="border-b p-4 flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <DomainSwitcher
            currentDomain={currentDomain}
            domains={availableDomains}
            onSwitch={handleDomainSwitch}
            disabled={isLoading}
          />
          <div className="flex items-center space-x-2">
            <div className={`w-2 h-2 rounded-full ${
              isConnected ? 'bg-green-500' : 'bg-red-500'
            }`} />
            <span className="text-sm text-muted-foreground">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsVoiceMode(!isVoiceMode)}
          >
            {isVoiceMode ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={exportConversation}
          >
            <Download className="w-4 h-4" />
          </Button>
        </div>
      </div>
      
      {/* Messages */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4 max-w-4xl mx-auto">
          {messages.map((message) => (
            <ChatMessage
              key={message.id}
              message={message}
              domain={currentDomain}
            />
          ))}
          {isLoading && (
            <div className="flex justify-center">
              <div className="animate-pulse text-muted-foreground">
                AI is thinking...
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>
      
      {/* Input */}
      <div className="border-t p-4">
        <div className="max-w-4xl mx-auto">
          {isVoiceMode ? (
            <VoiceRecorder
              onTranscript={handleVoiceTranscript}
              onError={(error) => console.error('Voice error:', error)}
              disabled={isLoading}
            />
          ) : (
            <ChatInput
              onSendMessage={handleSendMessage}
              disabled={isLoading || !isConnected}
              placeholder={`Ask ${currentDomain?.name || 'AI'} a question...`}
            />
          )}
        </div>
      </div>
    </div>
  )
}
```

**Voice Integration (Free Web Speech API):**
```typescript
// components/chat/VoiceRecorder.tsx
'use client'

import { useState, useEffect, useRef } from 'react'
import { Button } from '@/components/ui/button'
import { Mic, Square, Volume2, VolumeX } from 'lucide-react'
import { motion } from 'framer-motion'

interface VoiceRecorderProps {
  onTranscript: (text: string) -> void
  onError: (error: string) -> void
  disabled?: boolean
  language?: string
  continuous?: boolean
}

export function VoiceRecorder({
  onTranscript,
  onError,
  disabled = false,
  language = 'en-US',
  continuous = false
}: VoiceRecorderProps) {
  const [isRecording, setIsRecording] = useState(false)
  const [isSupported, setIsSupported] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [isSpeaking, setIsSpeaking] = useState(false)
  
  const recognitionRef = useRef<SpeechRecognition | null>(null)
  const interimTranscriptRef = useRef('')
  
  useEffect(() => {
    // Check for browser support
    const SpeechRecognition = 
      window.SpeechRecognition || window.webkitSpeechRecognition
    
    if (!SpeechRecognition) {
      setIsSupported(false)
      onError('Speech recognition not supported in this browser')
      return
    }
    
    setIsSupported(true)
    
    // Initialize speech recognition
    const recognition = new SpeechRecognition()
    recognition.continuous = continuous
    recognition.interimResults = true
    recognition.lang = language
    recognition.maxAlternatives = 1
    
    recognition.onstart = () => {
      setIsRecording(true)
    }
    
    recognition.onresult = (event) => {
      let interimTranscript = ''
      let finalTranscript = ''
      
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript
        
        if (event.results[i].isFinal) {
          finalTranscript += transcript
        } else {
          interimTranscript += transcript
        }
      }
      
      interimTranscriptRef.current = interimTranscript
      setTranscript(finalTranscript + interimTranscript)
      
      if (finalTranscript) {
        onTranscript(finalTranscript.trim())
        setTranscript('')
      }
    }
    
    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error)
      onError(`Speech recognition error: ${event.error}`)
      setIsRecording(false)
    }
    
    recognition.onend = () => {
      setIsRecording(false)
    }
    
    recognitionRef.current = recognition
    
    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
    }
  }, [language, continuous, onTranscript, onError])
  
  const startRecording = () => {
    if (!recognitionRef.current || disabled) return
    
    try {
      recognitionRef.current.start()
    } catch (error) {
      console.error('Failed to start recording:', error)
      onError('Failed to start recording')
    }
  }
  
  const stopRecording = () => {
    if (!recognitionRef.current) return
    
    recognitionRef.current.stop()
  }
  
  const speakText = (text: string) => {
    if (!('speechSynthesis' in window)) {
      onError('Text-to-speech not supported')
      return
    }
    
    // Stop any ongoing speech
    speechSynthesis.cancel()
    
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.rate = 0.9
    utterance.pitch = 1
    utterance.volume = 1
    
    utterance.onstart = () => setIsSpeaking(true)
    utterance.onend = () => setIsSpeaking(false)
    utterance.onerror = () => setIsSpeaking(false)
    
    speechSynthesis.speak(utterance)
  }
  
  const stopSpeaking = () => {
    speechSynthesis.cancel()
    setIsSpeaking(false)
  }
  
  if (!isSupported) {
    return (
      <div className="text-center p-4 text-muted-foreground">
        Voice input not supported in this browser
      </div>
    )
  }
  
  return (
    <div className="flex flex-col items-center space-y-4">
      {/* Recording Controls */}
      <div className="flex items-center space-x-4">
        <motion.div
          animate={isRecording ? { scale: [1, 1.1, 1] } : { scale: 1 }}
          transition={{ repeat: isRecording ? Infinity : 0, duration: 1 }}
        >
          <Button
            size="lg"
            variant={isRecording ? "destructive" : "default"}
            onClick={isRecording ? stopRecording : startRecording}
            disabled={disabled}
            className="rounded-full w-16 h-16"
          >
            {isRecording ? (
              <Square className="w-6 h-6" />
            ) : (
              <Mic className="w-6 h-6" />
            )}
          </Button>
        </motion.div>
        
        <Button
          variant="outline"
          onClick={isSpeaking ? stopSpeaking : () => speakText("Hello, I'm ready to help you!")}
          disabled={disabled}
        >
          {isSpeaking ? (
            <VolumeX className="w-4 h-4" />
          ) : (
            <Volume2 className="w-4 h-4" />
          )}
        </Button>
      </div>
      
      {/* Transcript Display */}
      {transcript && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center p-3 bg-muted rounded-lg max-w-md"
        >
          <p className="text-sm">{transcript}</p>
        </motion.div>
      )}
      
      {/* Status */}
      <div className="text-xs text-muted-foreground text-center">
        {isRecording ? (
          <span className="text-red-500">🔴 Recording... Click stop when done</span>
        ) : (
          <span>Click microphone to start voice input</span>
        )}
      </div>
    </div>
  )
}
```

**Free State Management with Zustand:**
```typescript
// store/chatStore.ts
import { create } from 'zustand'
import { devtools } from 'zustand/middleware'

interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: Date
  sources?: Array<{
    filename: string
    content: string
    relevance: number
  }>
}

interface ChatState {
  // Connection state
  isConnected: boolean
  isLoading: boolean
  error: string | null
  
  // Messages
  messages: Message[]
  currentConversation: string | null
  
  // WebSocket
  ws: WebSocket | null
  
  // Actions
  connect: (conversationId: string) => void
  disconnect: () => void
  sendMessage: (message: { content: string; domainId?: string; conversationId: string }) => Promise<void>
  addMessage: (message: Message) => void
  clearMessages: () => void
  setError: (error: string | null) => void
}

export const useChatStore = create<ChatState>()(
  devtools(
    (set, get) => ({
      // Initial state
      isConnected: false,
      isLoading: false,
      error: null,
      messages: [],
      currentConversation: null,
      ws: null,
      
      // Actions
      connect: (conversationId: string) => {
        const { ws } = get()
        
        // Close existing connection
        if (ws) {
          ws.close()
        }
        
        const wsUrl = `${process.env.NEXT_PUBLIC_WS_URL}/ws/chat/${conversationId}`
        const token = localStorage.getItem('auth_token')
        
        const newWs = new WebSocket(`${wsUrl}?token=${token}`)
        
        newWs.onopen = () => {
          set({ isConnected: true, error: null, currentConversation: conversationId })
        }
        
        newWs.onmessage = (event) => {
          const data = JSON.parse(event.data)
          
          switch (data.type) {
            case 'message':
              set((state) => ({
                messages: [...state.messages, {
                  id: data.id,
                  role: data.role,
                  content: data.content,
                  timestamp: new Date(data.timestamp),
                  sources: data.sources
                }],
                isLoading: false
              }))
              break
            
            case 'error':
              set({ error: data.message, isLoading: false })
              break
            
            case 'typing':
              set({ isLoading: data.isTyping })
              break
            
            case 'domain_switched':
              // Handle domain switch notification
              set((state) => ({
                messages: [...state.messages, {
                  id: `system-${Date.now()}`,
                  role: 'system',
                  content: `Switched to ${data.domainName} domain`,
                  timestamp: new Date()
                }]
              }))
              break
          }
        }
        
        newWs.onerror = (error) => {
          console.error('WebSocket error:', error)
          set({ error: 'Connection failed', isConnected: false })
        }
        
        newWs.onclose = () => {
          set({ isConnected: false })
          
          // Attempt to reconnect after 3 seconds
          setTimeout(() => {
            const { currentConversation } = get()
            if (currentConversation) {
              get().connect(currentConversation)
            }
          }, 3000)
        }
        
        set({ ws: newWs })
      },
      
      disconnect: () => {
        const { ws } = get()
        if (ws) {
          ws.close()
        }
        set({ ws: null, isConnected: false, currentConversation: null })
      },
      
      sendMessage: async (messageData) => {
        const { ws, isConnected } = get()
        
        if (!ws || !isConnected) {
          throw new Error('Not connected')
        }
        
        // Add user message immediately
        const userMessage: Message = {
          id: `user-${Date.now()}`,
          role: 'user',
          content: messageData.content,
          timestamp: new Date()
        }
        
        set((state) => ({
          messages: [...state.messages, userMessage],
          isLoading: true,
          error: null
        }))
        
        // Send to server
        ws.send(JSON.stringify({
          type: 'message',
          content: messageData.content,
          domainId: messageData.domainId,
          conversationId: messageData.conversationId
        }))
      },
      
      addMessage: (message) => {
        set((state) => ({
          messages: [...state.messages, message]
        }))
      },
      
      clearMessages: () => {
        set({ messages: [] })
      },
      
      setError: (error) => {
        set({ error })
      }
    }),
    { name: 'chat-store' }
  )
)

// Custom hook for easier usage
export const useChat = (conversationId: string) => {
  const store = useChatStore()
  
  useEffect(() => {
    if (conversationId) {
      store.connect(conversationId)
    }
    
    return () => store.disconnect()
  }, [conversationId])
  
  return {
    messages: store.messages,
    isLoading: store.isLoading,
    isConnected: store.isConnected,
    error: store.error,
    sendMessage: store.sendMessage,
    connect: store.connect,
    disconnect: store.disconnect
  }
}
```

**Requirements:**
- Use only free, open source components and libraries
- Implement responsive design that works on all devices
- Add proper TypeScript types throughout
- Include accessibility features (WCAG 2.1 AA compliance)
- Implement proper error boundaries and loading states
- Add comprehensive testing with Jest and React Testing Library
- Support PWA features for offline functionality
```

## 4. Deployment & Infrastructure - 100% Free

### Complete Docker Deployment Stack
```
Create a production-ready deployment using only free and open source infrastructure:

**Docker Compose Production Configuration:**
```yaml
# docker-compose.prod.yml
version: '3.9'

services:
  # Nginx Reverse Proxy (Free)
  nginx:
    image: nginx:alpine
    container_name: nginx-proxy
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./nginx/logs:/var/log/nginx
      - static_files:/var/www/static
    depends_on:
      - frontend
      - backend
    networks:
      - web
    healthcheck:
      test: ["CMD", "nginx", "-t"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Frontend (Next.js - Free)
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    container_name: nextjs-frontend
    restart: unless-stopped
    environment:
      NODE_ENV: production
      NEXT_PUBLIC_API_URL: ${API_URL}
      NEXT_PUBLIC_WS_URL: ${WS_URL}
    volumes:
      - static_files:/app/.next/static
    networks:
      - web
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Backend API (FastAPI - Free)
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    container_name: fastapi-backend
    restart: unless-stopped
    environment:
      ENVIRONMENT: production
      DATABASE_URL: postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      REDIS_URL: redis://redis:6379
      QDRANT_URL: http://qdrant:6333
      OLLAMA_URL: http://ollama:11434
      JWT_SECRET: ${JWT_SECRET}
      CORS_ORIGINS: ${CORS_ORIGINS}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      qdrant:
        condition: service_healthy
    networks:
      - web
      - internal
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # PostgreSQL Database (Free)
  postgres:
    image: pgvector/pgvector:pg16
    container_name: postgres-db
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_INITDB_ARGS: "--encoding=UTF-8"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
      - ./backups:/backups
    networks:
      - internal
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Redis Cache (Free)
  redis:
    image: redis:7-alpine
    container_name: redis-cache
    restart: unless-stopped
    command: redis-server --appendonly yes --maxmemory 1gb --maxmemory-policy allkeys-lru
    volumes:
      - redis_data:/data
      - ./redis/redis.conf:/etc/redis/redis.conf:ro
    networks:
      - internal
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Qdrant Vector Database (Free)
  qdrant:
    image: qdrant/qdrant:latest
    container_name: qdrant-vector
    restart: unless-stopped
    environment:
      QDRANT__SERVICE__HTTP_PORT: 6333
      QDRANT__SERVICE__GRPC_PORT: 6334
      QDRANT__LOG_LEVEL: INFO
    volumes:
      - qdrant_data:/qdrant/storage
      - ./qdrant/config.yaml:/qdrant/config/production.yaml:ro
    networks:
      - internal
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Ollama LLM Server (Free)
  ollama:
    image: ollama/ollama:latest
    container_name: ollama-llm
    restart: unless-stopped
    environment:
      OLLAMA_HOST: 0.0.0.0
      OLLAMA_ORIGINS: "*"
      OLLAMA_MODELS: /root/.ollama/models
    volumes:
      - ollama_data:/root/.ollama
      - ./ollama/models:/models:ro
    networks:
      - internal
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 60s
      timeout: 30s
      retries: 3

  # Prometheus Monitoring (Free)
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus-monitor
    restart: unless-stopped
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=30d'
      - '--web.enable-lifecycle'
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus_data:/prometheus
    networks:
      - internal
      - monitoring
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost:9090/-/healthy"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Grafana Dashboards (Free)
  grafana:
    image: grafana/grafana:latest
    container_name: grafana-dashboard
    restart: unless-stopped
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASSWORD}
      GF_USERS_ALLOW_SIGN_UP: false
      GF_INSTALL_PLUGINS: grafana-piechart-panel
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards:ro
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources:ro
    depends_on:
      - prometheus
    networks:
      - monitoring
      - web
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  qdrant_data:
    driver: local
  ollama_data:
    driver: local
  prometheus_data:
    driver: local
  grafana_data:
    driver: local
  static_files:
    driver: local

networks:
  web:
    driver: bridge
  internal:
    driver: bridge
    internal: true
  monitoring:
    driver: bridge
```

**Nginx Configuration (Free):**
```nginx
# nginx/nginx.conf
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                   '$status $body_bytes_sent "$http_referer" '
                   '"$http_user_agent" "$http_x_forwarded_for"';
    access_log /var/log/nginx/access.log main;

    # Performance
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 100M;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/javascript
        application/xml+rss
        application/json;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=uploads:10m rate=1r/s;

    # Upstream servers
    upstream frontend {
        server frontend:3000 max_fails=3 fail_timeout=30s;
    }

    upstream backend {
        server backend:8000 max_fails=3 fail_timeout=30s;
    }

    upstream grafana {
        server grafana:3000 max_fails=3 fail_timeout=30s;
    }

    # Main server block
    server {
        listen 80;
        server_name localhost;

        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header Referrer-Policy "no-referrer-when-downgrade" always;
        add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
            proxy_read_timeout 300s;
            proxy_connect_timeout 75s;
        }

        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
            proxy_read_timeout 300s;
            proxy_connect_timeout 75s;
        }

        # WebSocket connections
        location /ws/ {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 86400;
            proxy_send_timeout 86400;
        }

        # File uploads
        location /api/upload/ {
            limit_req zone=uploads burst=5 nodelay;
            client_max_body_size 100M;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 600s;
            proxy_connect_timeout 75s;
        }

        # Monitoring (Grafana)
        location /monitoring/ {
            auth_basic "Monitoring";
            auth_basic_user_file /etc/nginx/.htpasswd;
            proxy_pass http://grafana/;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Static files caching
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
            add_header X-Content-Type-Options nosniff;
        }

        # Health check
        location /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }
    }
}
```

**Monitoring Setup (Free Prometheus + Grafana):**
```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'fastapi-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'nginx'
    static_configs:
      - targets: ['nginx:80']
    metrics_path: '/nginx_status'

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']

  - job_name: 'qdrant'
    static_configs:
      - targets: ['qdrant:6333']
    metrics_path: '/metrics'

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093
```

**Deployment Scripts (Free):**
```bash
#!/bin/bash
# scripts/deploy.sh

set -e

echo "🚀 Starting deployment of Domain AI System..."

# Load environment variables
if [ -f .env.prod ]; then
    export $(cat .env.prod | xargs)
else
    echo "❌ .env.prod file not found!"
    exit 1
fi

# Pre-deployment checks
echo "🔍 Running pre-deployment checks..."

# Check Docker and Docker Compose
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed!"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed!"
    exit 1
fi

# Check GPU availability (optional)
if command -v nvidia-smi &> /dev/null; then
    echo "✅ NVIDIA GPU detected"
    GPU_AVAILABLE=true
else
    echo "⚠️ No GPU detected - Ollama will run on CPU"
    GPU_AVAILABLE=false
fi

# Build images
echo "🏗️ Building Docker images..."
docker-compose -f docker-compose.prod.yml build --no-cache

# Pull latest images
echo "📥 Pulling latest images..."
docker-compose -f docker-compose.prod.yml pull

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down

# Start core services first
echo "🚀 Starting core services..."
docker-compose -f docker-compose.prod.yml up -d postgres redis qdrant

# Wait for databases to be ready
echo "⏳ Waiting for databases to be ready..."
sleep 30

# Run database migrations
echo "📊 Running database migrations..."
docker-compose -f docker-compose.prod.yml exec -T backend python -m alembic upgrade head

# Start Ollama and download models
echo "🤖 Starting Ollama and downloading models..."
docker-compose -f docker-compose.prod.yml up -d ollama
sleep 30

# Download LLM models
echo "📥 Downloading LLM models..."
docker-compose -f docker-compose.prod.yml exec -T ollama ollama pull llama3.2:1b
docker-compose -f docker-compose.prod.yml exec -T ollama ollama pull mistral:7b
docker-compose -f docker-compose.prod.yml exec -T ollama ollama pull nomic-embed-text

# Start application services
echo "🚀 Starting application services..."
docker-compose -f docker-compose.prod.yml up -d backend frontend

# Start monitoring
echo "📊 Starting monitoring services..."
docker-compose -f docker-compose.prod.yml up -d prometheus grafana

# Start reverse proxy
echo "🔄 Starting reverse proxy..."
docker-compose -f docker-compose.prod.yml up -d nginx

# Health checks
echo "🏥 Performing health checks..."
sleep 60

services=("postgres" "redis" "qdrant" "ollama" "backend" "frontend" "nginx")
for service in "${services[@]}"; do
    if docker-compose -f docker-compose.prod.yml ps | grep -q "$service.*Up"; then
        echo "✅ $service is running"
    else
        echo "❌ $service failed to start"
        exit 1
    fi
done

# Test API endpoints
echo "🧪 Testing API endpoints..."
if curl -f http://localhost/api/health; then
    echo "✅ API health check passed"
else
    echo "❌ API health check failed"
    exit 1
fi

# Display status
echo "📊 Deployment completed successfully!"
echo ""
echo "🌐 Application URLs:"
echo "   Frontend: http://localhost"
echo "   API: http://localhost/api"
echo "   Monitoring: http://localhost/monitoring"
echo ""
echo "📊 Service Status:"
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "🎉 Domain AI System is now running!"
echo "💡 Check logs with: docker-compose -f docker-compose.prod.yml logs -f"
```

**Backup and Recovery (Free):**
```bash
#!/bin/bash
# scripts/backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

echo "🔄 Starting backup process..."

# Backup PostgreSQL
echo "📊 Backing up PostgreSQL..."
docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump -U $DB_USER -d $DB_NAME > "$BACKUP_DIR/postgres_$DATE.sql"

# Backup Qdrant
echo "🔍 Backing up Qdrant..."
docker-compose -f docker-compose.prod.yml exec -T qdrant tar -czf - /qdrant/storage > "$BACKUP_DIR/qdrant_$DATE.tar.gz"

# Backup Ollama models
echo "🤖 Backing up Ollama models..."
docker-compose -f docker-compose.prod.yml exec -T ollama tar -czf - /root/.ollama > "$BACKUP_DIR/ollama_$DATE.tar.gz"

# Backup Redis (if needed)
echo "🔴 Backing up Redis..."
docker-compose -f docker-compose.prod.yml exec -T redis redis-cli --rdb - > "$BACKUP_DIR/redis_$DATE.rdb"

# Cleanup old backups (keep last 7 days)
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
find $BACKUP_DIR -name "*.rdb" -mtime +7 -delete

echo "✅ Backup completed successfully!"
```

**Requirements:**
- All components must be open source with permissive licenses
- Support horizontal scaling with load balancing
- Include comprehensive monitoring and alerting
- Implement proper security hardening
- Support SSL/TLS termination (Let's Encrypt compatible)
- Include automated backup and recovery procedures
- Support blue-green deployment strategies
```

This updated guide provides comprehensive Cursor Pro prompts for building a 100% free and open source domain-specific conversational AI system. Every technology used is free, open source, and allows commercial use without licensing fees.

The stack provides enterprise-grade capabilities while eliminating vendor lock-in and recurring costs, making it perfect for organizations that want full control over their AI infrastructure.