# OmniBot - Enterprise Multi-Tenant AI Virtual Assistant Platform

This documentation describes a generic multi-tenant AI system architecture developed independently and does not include proprietary code or confidential information from any client engagement.

This work reflects independent research and engineering experience.
It does not include proprietary source code, confidential information, or client-specific implementations.

> **Portfolio Documentation** - For inquiries about implementation, architecture consultation, or collaboration: **remihuro@hotmail.com**

---

## 👨‍💻 Professional Profile

**Full-Stack AI/ML Engineer | Python Backend Developer | AI Project Lead | Co-Founder at Softiva**

**Demonstrated expertise:**
- 🏗️ Multi-tenant SaaS architecture with database isolation
- 🤖 RAG (Retrieval-Augmented Generation) implementation
- 🔒 JWT authentication, type-safe validation (Pydantic)
- 📊 Performance optimization (1.6125s avg response, $0.0001458/query)
- 🎯 Design patterns: Factory, Strategy, DI, Repository
- 🧪 Strict type checking with basedpyright
- 🔌 Enterprise integration via GraphQL

📩 **Contact:** remihuro@hotmail.com

---

## 🎥 Video Demo

**Technical Demonstrations:**

1. **Medium Demo (6 min)** - Complete system showcase
   [![OmniBot Medium Demo](https://img.youtube.com/vi/EXXmMOdZaSs/maxresdefault.jpg)](https://youtu.be/EXXmMOdZaSs)

2. **Short Demo (3 min)** - Quick overview
   [![OmniBot Short Demo](https://img.youtube.com/vi/Vj2dCUQAX5U/maxresdefault.jpg)](https://youtu.be/Vj2dCUQAX5U)

3. **Technical Deep Dive (10 min)** - Complete setup and multi-tenant isolation
   [![OmniBot Technical Demo](https://img.youtube.com/vi/oYAnwt1OE5U/maxresdefault.jpg)](https://youtu.be/oYAnwt1OE5U)

### Video Structure:

**Videos 1 & 2 cover:**

**Functional Demo "The System in Action"**
- Voice activation with wake word detection
- FAQ instant response (300ms, $0.00 cost)
- RAG semantic search with 0.86 similarity score
- Multi-tenant database isolation demonstration

**Performance Metrics & Business Impact**
- 72 queries across 3 isolated tenant databases
- 1.6s average response time, 100% success rate
- $0.14 per 1,000 queries (85% cost reduction vs direct LLM)
- Progressive fallback: 70% FAQ (zero cost) → 27% RAG → 3% LLM
- 80% cache hit rate, 157x performance improvement

**Technical Architecture**
- 8-layer architecture with physical database-per-tenant isolation
- Progressive fallback pipeline (FAQ→RAG→LLM)
- 1024-dimensional embeddings with PGVector HNSW indexing
- 20 functional test cases, 72 benchmark queries validated
- Production stack: FastAPI, Strawberry GraphQL, PostgreSQL, Redis

**Value Proposition**
- Production-ready enterprise-grade system
- Complete data isolation with predictable scaling costs
- Integration capabilities via GraphQL
- Demonstrates multi-tenant SaaS, RAG, and cost optimization expertise

**Video 3 - Additional Technical Details:**
- Complete system setup from scratch
- Base app database creation and tenant registry configuration
- Additional tenant database creation (SuperMart, CoralMart)
- Database schema migrations (Alembic)
- Enterprise users table setup and user management
- Knowledge base construction from application interface
- Live demonstration of physical database isolation between tenants/companies

---

## 👨‍💻 Portfolio & Technical Background

This project demonstrates **enterprise-grade system architecture and production AI deployment**. For foundational work in **Machine Learning, Deep Learning, and MLOps**, see my complementary portfolio:

🔗 **[Machine Learning Engineering & Production Portfolio](https://github.com/Remigiohurtadoins/MachineLearning-Engineering-Production-Portfolio)**

**Demonstrated skills across both repositories:**

| OmniBot (Enterprise AI Systems)           | ML Engineering Portfolio (ML/DL Foundations)   |
|-------------------------------------------|------------------------------------------------|
| Multi-tenant SaaS architecture            | Classical ML (SVM, Random Forest, Neural Nets) |
| RAG + LLM orchestration (production)      | Deep Learning (CNN, RNN, LSTM)                 |
| Database isolation & GraphQL integration  | Model deployment (Flask, Django)               |
| Real-time WebSocket, async processing     | MLOps pipelines & continuous training          |
| Enterprise design patterns (DI, Factory)  | Dimensionality reduction, clustering, ensembles|
| Cost optimization ($0.0001458/query)      | Transfer learning, hyperparameter tuning       |

**Combined expertise:** From ML experimentation to production-grade AI systems at scale.

---

## 🎯 Problem & Solution

### The Challenge

Businesses need intelligent virtual assistants that can:
- ✅ Handle 24/7 customer inquiries without human intervention
- ✅ Provide accurate, business-specific information from **their existing systems**
- ✅ Support multimodal interaction (text, voice, 3D avatar)
- ✅ **Integrate with any company backend** (flexible data sources)
- ✅ Scale across multiple businesses with complete data isolation
- ✅ Deliver cost-effective automation

### The Solution: OmniBot

**Adaptive multi-tenant SaaS platform** that:
- **Integrates with any company's existing backend** via GraphQL
- Builds knowledge base from company's FAQs and documents
- Uses RAG for context-aware responses
- Provides database-per-tenant isolation
- Offers voice synthesis with real-time lip sync
- Implements 3-tier caching (500ms FAQ responses)
- **Future:** Executes business functions (planners, tracking, recovery)

**Real deployment:** SuperMart virtual assistant
- Integrated with SuperMart's backend system
- 10 FAQ categories + contextual knowledge base
- 100% success rate across 24 test queries
- Average cost: $0.000146 per query

---

## 📊 Performance & Results

### Benchmarks (24 Real-World Test Queries)

| Processing Type | Avg Response Time | Avg Cost      | Success Rate |
|-----------------|-------------------|---------------|--------------|
| **FAQ Queries** | 0.5s              | $0.0000       | 100% (15/15) |
| **RAG Context** | 3.3s              | $0.0004       | 100% (5/5)   |
| **LLM Direct**  | 3.5s              | $0.0003       | 100% (4/4)   |
| **Overall**     | **1.61s**         | **$0.000146** | **100%**     |

### ROI Analysis

```
Monthly cost (1000 queries):
┌──────────┬────────────┬─────────┐
│ Type     │ %          │ Cost    │
├──────────┼────────────┼─────────┤
│ FAQ      │ 70%        │ $0.00   │
│ RAG      │ 20%        │ $0.08   │
│ LLM      │ 10%        │ $0.03   │
├──────────┼────────────┼─────────┤
│ TOTAL    │ 100%       │ $0.11   │
└──────────┴────────────┴─────────┘

ROI: 99.97% cost reduction vs full LLM calls
```

### Test Coverage

**24 queries (English):**
- Greetings (0.6s avg)
- Assistant info (1.1s avg)
- Help requests (0.4s avg)
- Farewells (0.5s avg)
- Gratitude (0.5s avg)
- 10 FAQ categories (0.5s avg)
- RAG context queries (3.3s avg)
- Conversational (2.8s avg)

**Key highlights:**
- ⚡ Ultra-fast FAQ via caching
- 🎯 0.70 cosine similarity threshold
- 💰 70% queries cost $0
- ✅ 100% success rate
- 📈 Consistent 1.61s avg

---

## 📁 Project Structure & File Reference

### 🎯 Understanding the Flow

OmniBot follows a layered architecture with clear separation of concerns:

**Entry Point (main.py) → DI Setup (container.py) → API Layer → Service Layer → Data Layer**

This section explains **every file** in the project following the logical flow:
1. Entry points (main.py, container.py)
2. Root configuration (docker, dependencies)
3. Layers (API → Services → Domain → Database)

---

### 📂 Root Directory

| File                  |Lines | Purpose                                                                                   |
|-----------------------|------|-------------------------------------------------------------------------------------------|
| `main.py`             | 170  | **Application entry point**:                                                              |
- FastAPI app factory (`create_main_app()`) 
- GraphQL + REST router mounting
- CORS middleware configuration
- Tenant database auto-migration on startup
- Lifespan management (startup/shutdown)                                                                                   

| `container.py`        | ~200 | **Dependency injection setup**:                                                           |
- Service registration (Singleton/Scoped)
- Factory functions for all services
- Multi-tenant database engine creation
- aioinject container configuration                                                                                        

| `worker_container.py` | ~150 | **Background worker DI setup**:                                                           |
- Celery task dependencies
- Separate container for async workers                                                                                     

| `pyproject.toml`      | ~150 | **Project metadata & dependencies**:                                                      |
- Python 3.12+ requirement
- FastAPI, Strawberry GraphQL, SQLAlchemy
- LangChain, OpenAI, Anthropic
- Testing tools (pytest, basedpyright)                                                                                     

| `docker-compose.yml`  | ~80  | **Service orchestration**:                                                                |
- PostgreSQL + PGVector
- Redis cache
- Agent service
- Business backend (reference)                                                                                             

| `.env.dev` / `.env`   | ~40  | **Environment configuration**:                                                            |
- Database URLs (PG_URL, REDIS_URL)
- API keys (OpenAI, Anthropic, Firebase)
- Service endpoints (BUSINESS_BACKEND_URL)                                                                                 

---

### 📂 agent/ - OmniBot Core (THE PRODUCT)

#### agent/api/ - API Gateway Layer

**agent/api/graphql/** (WebSocket + GraphQL)

| File                  | Purpose                                                                               |
|-----------------------|---------------------------------------------------------------------------------------|
| `schema.py`           | GraphQL schema creation, Strawberry app setup                                         |
| `subscriptions.py`    | **Main GraphQL subscription**: `flow_assistant(query)` - Real-time chat via WebSocket |
| `queries.py`          | GraphQL queries (health check, etc.)                                                  |
| `types.py`            | GraphQL types: `QueryChunkGQL`, `FinalQueryChunkGQL` (streaming responses)            |
| `field_extensions.py` | Custom field extensions for schema                                                    |

**agent/api/rest/** (REST endpoints)

| File         | Purpose                                     |
|--------------|---------------------------------------------|
| `routers.py` | **REST endpoints**:                         |
- `/api/health` - Health check|
- `/api/chat` - Non-streaming chat
- `/api/kb-status` - KB status verification
- `/api/build-knowledge-base` - Build/update KB (admin only) 

| `dependencies.py` | **FastAPI dependencies**:              |
- `validate_jwt()` - JWT token validation
- `require_admin_role()` - Admin role check                  

---

#### agent/auth/ - Authentication Layer

| File             | Purpose                                      |
|------------------|----------------------------------------------|
| `jwt_handler.py` | **JWT validation and AuthInfo creation**:    |
- Firebase token validation (RS256)
- Custom claims extraction (tenant, role, email)
- AuthInfo object creation 

| `exceptions.py` | **Custom auth exceptions**:                   | 
- `MalformedTokenError` (HTTP 400)
- `ExpiredTokenError` (HTTP 401)
- `InvalidTokenError` (HTTP 401)
- `TenantNotFoundError` (HTTP 404) 

---

#### agent/core/ - Orchestration Layer

| File                 | Purpose                                                      |
|----------------------|--------------------------------------------------------------|
| `orchestrator.py`    | **FlowAssistantService** - Main brain                        |
 - Process pipeline: FAQ → Query Cache → RAG → LLM
 - 3-tier caching strategy (80% hit rate)
 - Streaming response generation
 - Metrics tracking and storage 

| `data_service.py`    | **LoadAssistantService** - Singleton service                 |
- LLM orchestrator initialization
- Embedding model loading
- Data manager setup 

| `message_helpers.py` | Streaming helpers for GraphQL responses                      |
| `message_metrics.py` | **MessageMetricsManager**                                    |
- Cost tracking (query_cost, session_cost)
- Response time measurement
- Processing type classification 

| `utils.py`           | Utility functions (save_query_to_excel, etc.)                |

---

#### agent/database/ - Data Layer

| File                | Purpose                                                 |
|---------------------|---------------------------------------------------------|
| `controller.py`     | **MultiTenantController** - Core database manager       |
- Dynamic DB connections per tenant
- Scoped session management
- Connection pooling (10 active + 20 overflow) 

| `base.py`           | SQLAlchemy declarative base                             |
| `session.py`        | Session factory, async engine setup                     |
| `secure_session.py` | Tenant-scoped session management                        |
| `providers.py`      | Database provider utilities                             |

**agent/database/models/** (SQLAlchemy ORM models)

| File                     | Purpose                                            |
|--------------------------|----------------------------------------------------|
| `chat_history.py`        | **ChatAssistant** - Conversations + metrics        |
- Query/response storage
- Cost tracking (query_cost, session_cost)
- Response time, processing type       

| `document.py`            | **Document** - Source documents for RAG            |
- Title, content, category
- Metadata (JSON) 

| `enterprise_user.py`     | **EnterpriseUser** - Multi-tenant users            |
- Firebase UID, email, tenant
- Last login tracking 

| `langchain_embedding.py` | **LangChain PGVector tables**                      |
- `langchain_pg_collection` - Collection metadata
- `langchain_pg_embedding` - 1024-dim vectors 

| `tenant.py`              | **Tenant** - Tenant registry                       |
- Name, database, display_name 

| `tenant_context.py`      | **TenantContext** - Business context chunks        |
| `tenant_faq.py`          | **TenantFAQ** - FAQs (JSONB format)                |

---

#### agent/domain/ - Domain Models (Pydantic)

| File                           | Purpose                                              |
|--------------------------------|------------------------------------------------------|
| `avatar_config.py`             | **Avatar animation mappings**                        |
- `FAQ_ANIMATION_MAP` (greeting → smile + greet)
- `RAG_ANIMATION_MAP` (category → expression)
- `PROCESSING_TYPE_ANIMATION_MAP` (ERROR → sad) 

| `rest_models.py`               | **REST API models**:                                 |
- `ChatRequest` (query, text_only_mode)
- `ChatResponse` (content, audio, lipsync, metrics) 

| `kb_status_models.py`          | **KB status models**:                                |
- `KnowledgeBaseStatusResponse` (is_ready, has_faqs, has_embeddings) 

| `llm_message.py`               | LLM message structures                               |
| `metrics_processing_type.py`   | **ProcessingType enum**:                             |
- FAQ, CONTEXT_QUESTION, DATA_QUESTION, ERROR 

| `context_matching_response.py` | RAG matching results (matched_chunk, confidence)     |
| `faq_match_result.py`          | FAQ matching results (category, response)            |

---

#### agent/services/ - Service Layer

**General Services:**

| File                          | Purpose                                                |
|-------------------------------|--------------------------------------------------------|
| `avatar_service.py`           | **Avatar animations + audio generation**               |
- TTS generation (ElevenLabs Turbo v2.5)
- Lip sync generation (MediaPipe Vision)
- Audio caching strategy (FAQ, chunk, query hash)
- Animation config mapping 

| `rest_chat_service.py`        | **REST chat orchestration**                            |
- Accumulate streaming chunks
- Retrieve metrics from database
- Generate audio/lipsync
- Assemble final ChatResponse 

| `data_manager.py`             | Data management utilities                              |
| `enterprise_user_service.py`  | **User management**                                    |
- Upsert user on login
- Last login tracking 

| `firebase_auth_service.py`    | Firebase Admin SDK initialization                      |

**agent/services/knowledge_base/** (Knowledge base management)

| File                   | Purpose                                                       |
|------------------------|---------------------------------------------------------------|
| `faq_service.py`       | **FAQ management**                                            |
- Load from database/Redis
- Cache with 1h TTL
- Save FAQs (DB + Redis) 

| `document_service.py`  | **Document management**                                       |
- Load documents from database
- Save documents to database 

| `embedding_service.py` | **Embedding generation**                                      |
- sentence-transformers model
- 1024-dim vectors
- Save to PGVector 

| `graphql_client.py`    | **GraphQL client** for business backend integration           |
- `getFaqs(tenant)` query
- `getDocuments(tenant)` query 

| `builder_service.py`   | **KB building orchestration**                                 |
- Fetch FAQs/Documents via GraphQL
- Transform to internal format
- Save to DB + Redis
- Generate embeddings 

| `status_service.py`    | **KB status verification**                                    |
- Check FAQs exist (DB/Redis)
- Check embeddings exist (PGVector)
- Return role-specific messages 

---

#### agent/llm/ - LLM Layer

| File              | Purpose                                                            |
|-------------------|--------------------------------------------------------------------|
| `orchestrator.py` | **LLMOrchestrator** - LLM provider abstraction                     |
- Provider switching (OpenAI ↔ Anthropic)
- Streaming responses
- Token counting, cost tracking
- Timeout handling (10s + retries) 

| `prompts.py`      | **Prompt builders**                                                |
- Context question prompts (RAG)
- Error message formatting 

**agent/llm/providers/** (LLM provider implementations)

| File                    | Purpose                                                      |
|-------------------------|--------------------------------------------------------------|
| `base.py`               | **Abstract LLMProvider base class**                          |
- execute_llm_request()
- get_cost_for_tokens() 

| `openai_provider.py`    | **OpenAI implementation**                                    |
- GPT-4.1-mini, GPT-5-mini
- Streaming support 

| `anthropic_provider.py` | **Anthropic implementation**                                 |
- Claude 3 Opus/Sonnet
- Streaming support 

| `config.py`             | Provider configuration (API keys, models)                    |

**agent/llm/metrics/**

| File                      | Purpose                                                    |
|---------------------------|------------------------------------------------------------|
| `optimization_tracker.py` | LLM usage metrics and cost tracking                        |

---

#### agent/reasoning/ - Intent Detection

| File                   | Purpose                                                       |
|------------------------|---------------------------------------------------------------|
| `faq_matcher.py`       | **FAQMatcher** - Regex pattern matching                       |
- Lazy loading of FAQs from Redis/DB
- Category-based matching (greeting, farewell, etc.)
- Confidence scoring 

| `context_matcher.py`   | **MatcherContext** - RAG semantic search                      |
- Generate query embedding (1024-dim)
- PGVector cosine similarity search
- Threshold: 0.70 (configurable) 

| `intent_classifier.py` | Intent classification utilities                               |

---

#### agent/voice/ - Voice & Audio

| File     | Purpose                                                                     |
|----------|-----------------------------------------------------------------------------|
| `tts.py` | **Text-to-Speech + Lip Sync**                                               |
- ElevenLabs Turbo v2.5 (Antonio voice - confident conversational Latino)
- MediaPipe Vision (viseme generation)
- Audio cleaning (remove emojis, URLs)
- WAV base64 encoding 

---

### 📂 business_backend/ - Reference Implementation (NOT THE PRODUCT)

**Purpose:** Demonstrates how companies should integrate their backend with OmniBot.

| File                              | Purpose                             |
|-----------------------------------|-------------------------------------|
| `main.py`                         | **Reference GraphQL server**        |
- Shows how to implement `getFaqs()` and `getDocuments()`
- Reads from CSV files (simplest approach)
- **Real companies:** Use their DB, Google Drive, CRM, etc. 

| `services/tenant_data_service.py` | Reads FAQs/Documents from CSV files |

**business_backend/data/** (Example data)

| Directory                          | Purpose                            |
|------------------------------------|------------------------------------|
| `app/`, `supermart/`, `coralmart/` | CSV files per tenant:              |
- `faqs.csv` (type, patterns, response, category)
- `chunks.csv` (category, text) 

---

### 📂 frontend/ - User Interfaces

**frontend/react_avatar/** (React + 3D Avatar + Voice)

| Directory/File    | Purpose                                                         |
|-------------------|-----------------------------------------------------------------|
| `src/components/` | React components:                                               |
- `Login.jsx` - Firebase authentication    
- `UI.jsx` - Main chat interface
- `TenantBadge.jsx` - Tenant selector
- `TokenConfig.jsx` - JWT token configuration 

| `src/hooks/`      | Custom hooks:                                                   |
- `useAuth.jsx` - Authentication state
- `useChat.jsx` - GraphQL subscription, message handling 

| `src/firebase/`   | Firebase client configuration                                   |
| `src/config/`     | Frontend configuration (tenants, etc.)                          |

**frontend/simple_chat/** (Standalone HTML - No build required)

| File                | Purpose                                                       |
|---------------------|---------------------------------------------------------------|
| `chat.html`         | **Standalone WebSocket chat client**                          |
- No build step required
- JWT token authentication
- GraphQL subscription
- Streaming message display
- **Use case:** Quick testing, demos, integration examples 

| `config-example.js` | Configuration template                                        |

---

### 📂 migrations/ - Database Migrations (Alembic)

**migrations/alembic_assistant/** (Multi-tenant migrations)

| File            | Purpose                             |
|-----------------|-------------------------------------|
| `env.py`        | Alembic environment configuration   |
| `versions/*.py` | Migration scripts:                  |
- `20251008_create_tenants_table.py`
- `20251009_adding_enterprise_users_table.py`
- `20251215_add_tenant_faqs_table.py`
- `20251217_create_documents_table.py`
- `20251217_create_langchain_tables.py` (PGVector)
- `20251217_create_graphql_executor_functions.py` 

---

### 📂 scripts/ - Utility Scripts

| File                       | Purpose                                                           |
|----------------------------|-------------------------------------------------------------------|
| `setup_tenants_db.py`      | **Create tenant records** from `config/tenants.yaml`              |
- Inserts into `tenants` table
- Generates UUIDs 

| `migrate_tenant.py`        | **Run migrations** for specific tenant or all tenants             |
- `--tenant app` (single tenant)
- `--all` (all tenants) 

| `setup_firebase_users.py`  | **Create Firebase users** from CSV                                |
- Sets custom claims (tenant, role)
- Creates users in Firebase Authentication 

| `get_token.py`             | **Generate JWT token for testing**                                |
- CLI tool: `--tenant app --email user@example.com`
- Returns valid JWT for API testing 

| `pregenerate_faq_audio.py` | **Pre-generate FAQ audio cache**                                  |
- Generates TTS for all FAQ categories
- Saves to `audios/{tenant}/cached_faq_{category}.wav` 

| `shutdown_server.sh`       | Gracefully shutdown server (sends SIGTERM)                        |

---

### 📂 shared/ - Common Code

| File                 | Purpose                                                                 |
|----------------------|-------------------------------------------------------------------------|
| `config/settings.py` | **Settings** - Pydantic settings                                        |
- Environment variable validation
- Database URLs, API keys
- Redis configuration 

| `utils/dto_mixin.py` | DTO conversion mixin (to_dict, from_dict)                               |

---

### 📂 config/ - Configuration Files

| File                             | Purpose                                                             |
|----------------------------------|---------------------------------------------------------------------|
| `tenants.yaml`                   | **Tenant registry** - name, database, display_name per tenant       |
| `company_integrations.yaml`      | Company integration configs                                         |
| `omnibot-admins.csv`             | **Admin user seed data** - email, password, tenant, role, full_name |
| `secrets/firebase-adminsdk.json` | Firebase service account key (private)                              |

---

### 📂 audios/ - Audio Cache (Generated at runtime)

```
audios/
├── {tenant}/
│   ├── cached_faq_{category}.wav        # FAQ audio cache (permanent)
│   ├── cached_faq_{category}.json       # Lipsync metadata
│   ├── cached_query_{hash}.wav          # Query hash cache (1h TTL)
│   └── cached_query_{hash}.json
```

**Purpose:** 3-tier caching system for audio generation
- **Level 1:** FAQ audio (95% hit rate, ~50ms)
- **Level 2:** Query hash (60% hit rate, ~100ms)
- **Level 3:** Redis (80% hit rate, ~5ms)

---

### 📂 documentation/ - Project Documentation

| File/Directory                | Purpose                                          |
|-------------------------------|--------------------------------------------------|
| `README.md`                   | **Complete project overview**                    |
- Architecture, features, usage
- Performance benchmarks
- Technology stack
- File structure reference

| `SETUP_GUIDE.md`              | **Setup instructions**                           |
- Complete initial setup (from scratch)
- Tenant onboarding
- Frontend usage
- Troubleshooting

| `ARCHITECTURE.md`             | **System architecture**                          |
- Design patterns
- Data flow diagrams
- Security architecture
- Performance optimizations

| `PAPER_REPORT/`               | **Paper report (PDF)**                  |
- `paper-report.pdf` - Complete technical paper
- Problem statement and introduction
- Related work and foundational theory
- System architecture with diagrams
- Progressive fallback algorithm (FAQ→RAG→LLM)
- Functional and benchmark test results
- Conclusions and future work

| `TEST_EXECUTION_REPORT/`      | **Testing documentation**                        |
- `TEST_EXECUTION_REPORT.pdf` - Detailed testing report
- 20 functional test cases with screenshots
- Multi-tenant isolation verification
- Voice, TTS, and integration testing
- `testing_results.xlsx` - SuperMart benchmark data
- 24 query responses with metrics
- Response times and cost analysis

| `CODE_SAMPLES_NO_REAL_IMPLEMENTATION/` | **Architectural code samples**   |
- Design pattern demonstrations
- RAG pipeline examples
- Pydantic models
- GraphQL schema examples
- **Note:** Samples only, not production code

---

### Files NOT Documented (Excluded by Design)

- `__pycache__/` - Python bytecode cache
- `.git/` - Git version control
- `node_modules/` - NPM dependencies
- `*.pyc` - Compiled Python files
- `.pytest_cache/` - Pytest cache
- `.mypy_cache/` - Type checking cache
- `*.log` - Log files

---

## 🛠️ Technology Stack

### Backend (Python 3.12)

| Component     | Technology   | Version | Purpose              |
|---------------|--------------|---------|----------------------|
| Web Framework | FastAPI      | 0.110.0 | REST + WebSocket     |
| GraphQL       | Strawberry   | 0.270.2 | GraphQL API          |
| Database      | PostgreSQL   | 16+     | Primary storage      |
| Vector Search | pgvector     | latest  | Semantic search      |
| ORM           | SQLAlchemy   | 2.0.17  | Async ORM            |
| Cache         | Redis        | 6.0.2   | FAQ/audio cache      |
| Migrations    | Alembic      | 1.13.1  | DB version control   |
| DI Container  | aioinject    | 0.34.0  | Dependency injection |
| Type Checking | basedpyright | latest  | Strict validation    |

### AI/ML

| Component  | Technology                            | Purpose                                  |
|------------|---------------------------------------|------------------------------------------|
| LLMs       | OpenAI GPT-4.1-mini, Anthropic Claude | Response generation                      |
| Framework  | LangChain 0.4.0+                      | LLM orchestration                        |
| Embeddings | sentence-transformers                 | 1024-dim vectors                         |
| TTS        | ElevenLabs Turbo v2.5                 | Voice synthesis                          |
| Lip Sync   | MediaPipe Vision                      | Viseme generation                        |
| **Future** | LangGraph, Neo4j                      | Function planning, dependency management |

### Frontend (React + 3D)

| Component | Technology       | Purpose     |
|-----------|------------------|-------------|
| Framework | React 18.2.0     | UI          |
| Build     | Vite 4.1.0       | Bundler     |
| 3D Engine | Three.js 0.153.0 | Rendering   |
| Avatar    | Ready Player Me  | 3D models   |
| Voice     | Web Speech API   | Recognition |
| State     | Zustand          | Management  |

### Security

| Component | Technology              | Purpose                |
|-----------|-------------------------|------------------------|
| Auth      | Firebase Authentication | JWT with custom claims |
| Admin SDK | firebase-admin 6.5.0    | Token validation       |
| Algorithm | RS256                   | Asymmetric signing     |

---

## 🏗️ System Architecture

### High-Level Overview

```
┌──────────────────────────────────────────────────────────┐
│  CLIENT (React + 3D Avatar + Voice)                      │
└────────────────────┬─────────────────────────────────────┘
                     │ HTTPS + JWT
┌────────────────────┼─────────────────────────────────────┐
│  OMNIBOT AGENT (Port 8000) - THE PRODUCT                 │
│                    │                                     │
│  ┌─────────────────▼──────────────────────────────────┐  │
│  │ FastAPI + Strawberry GraphQL                       │  │
│  │ - JWT validation (Firebase)                        │  │
│  │ - Multi-tenant routing                             │  │
│  └─────────────────┬──────────────────────────────────┘  │
│                    │                                     │
│  ┌─────────────────▼──────────────────────────────────┐  │
│  │ FlowAssistantService (Orchestrator)                │  │
│  │  ┌──────────┐  ┌───────────┐  ┌────────────┐       │  │
│  │  │FAQ Match │→ │RAG Search │→ │LLM Provider│       │  │
│  │  └──────────┘  └───────────┘  └────────────┘       │  │
│  │  ┌──────────┐  ┌───────────┐  ┌────────────┐       │  │
│  │  │TTS       │  │Lip Sync   │  │Metrics     │       │  │
│  │  └──────────┘  └───────────┘  └────────────┘       │  │
│  └─────────────────┬──────────────────────────────────┘  │
│                    │ GraphQL HTTP (consumes)             │
└────────────────────┼─────────────────────────────────────┘
                     │
┌────────────────────▼──────────────────────────────────────┐
│  COMPANY'S BACKEND SYSTEM (any existing system)           │
│   - NOT part of OmniBot - Company's own infrastructure    │
│  ┌──────────────────────────────────────────────────────┐ │
│  │ GraphQL API (company implements)                     │ │
│  │ - getFaqs(tenant) - company's FAQs                   │ │
│  │ - getDocuments(tenant) - knowledge base chunks       │ │
│  │ - Future: executeFunction() - business operations    │ │
│  └──────────────────┬───────────────────────────────────┘ │
│                     │                                     │
│  ┌──────────────────▼───────────────────────────────────┐ │
│  │ Company's Data Sources (flexible)                    │ │
│  │ - Database (MySQL, PostgreSQL, MongoDB, etc.)        │ │
│  │ - Files (CSV, JSON, XML, etc.)                       │ │
│  │ - Cloud Storage (Google Drive, SharePoint, etc.)     │ │
│  │ - APIs (CRM, ERP, custom systems)                    │ │
│  └──────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────┘
                     │
┌────────────────────▼──────────────────────────────────────┐
│  OMNIBOT DATA LAYER (tenant-isolated)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐       │
│  │ PostgreSQL  │  │  pgvector   │  │   Redis      │       │
│  │ (Multi-DB)  │  │ (Embeddings)│  │   (Cache)    │       │
│  └─────────────┘  └─────────────┘  └──────────────┘       │
└───────────────────────────────────────────────────────────┘
                     │
┌────────────────────▼──────────────────────────────────────┐
│  EXTERNAL AI SERVICES                                     │
│  Firebase Auth | OpenAI | Anthropic | ElevenLabs          │
└───────────────────────────────────────────────────────────┘
```

### 🔌 Enterprise Integration Model

**Key Concept:** The `business_backend` folder in this repo is a **reference implementation** showing how a company's backend should expose data. It's **NOT part of OmniBot** - it simulates any company's existing backend system.

**Integration flow:**

1. **Company implements** GraphQL API with required queries
2. **OmniBot connects** to company's GraphQL endpoint
3. **Company controls** data sources (DB, Google Drive, CRM, etc.)
4. **OmniBot builds** tenant-isolated knowledge base
5. **Future:** OmniBot executes company's business functions

### GraphQL Integration Contract

Companies must implement this GraphQL schema:

```graphql
type Query {
  # Returns company's frequently asked questions
  getFaqs(tenant: String!): [FAQ!]!

  # Returns knowledge base documents/chunks
  # Can come from: Google Drive, Confluence, internal docs, etc.
  getDocuments(tenant: String!): [Document!]!

  # Future: Execute business operations
  # executeFunction(name: String!, params: JSON): FunctionResult
}

type FAQ {
  question: String!
  answer: String!
  category: String
}

type Document {
  content: String!
  metadata: JSON
  category: String
}
```

### What OmniBot Does

- **Consumes** `getFaqs()` and `getDocuments()` via GraphQL HTTP
- **Generates** 1024-dimensional embeddings
- **Stores** in tenant-isolated PostgreSQL + PGVector
- **Caches** in Redis for performance
- **Serves** AI-powered assistant to company's users

### What Companies Provide

- **GraphQL endpoint** exposing required queries
- **FAQs data** from any source (DB, CMS, files, API)
- **Knowledge documents** from any repository:
  - Google Drive folders
  - Confluence pages
  - Internal documentation
  - Product catalogs
  - Policy documents
- **Future:** Business functions the assistant can execute:
  - Check inventory
  - Create orders
  - Update records
  - Generate reports

### Reference Implementation

The included `business_backend/` demonstrates:
- ✅ CSV-based data storage (simplest approach)
- ✅ GraphQL API implementation
- ✅ Stateless design (no database required)

**Real companies can:**
- Use their existing databases
- Connect to Google Drive API
- Integrate with Confluence/Notion
- Fetch from CRM/ERP systems
- Any data source accessible via code

---

## 🔐 Multi-Tenant Architecture

### Database-Per-Tenant Isolation

```
PostgreSQL Server
├── db_company_a   (physically isolated)
├── db_company_b   (physically isolated)
└── db_company_c   (physically isolated)
```

### Security Flow

```
1. User logs in → Firebase Auth
   ↓
2. JWT token with custom claims
   {
     "tenant": "company_a",
     "role": "admin",
     "email": "admin@company-a.com"
   }
   ↓
3. Backend validates signature
   ↓
4. Extract custom claims
   ↓
5. Create scoped DB session
   ↓
6. Session ONLY accesses tenant's database
```

### Onboarding New Company

**Process:**

1. **Create tenant** record in registry
2. **Create dedicated database** (e.g., `db_newcompany`)
3. **Run migrations** to create schema
4. **Create Firebase users** with custom claims (`tenant`, `role`)
5. **Company exposes** GraphQL endpoint with `getFaqs()` and `getDocuments()`
6. **Configure** `BUSINESS_BACKEND_URL` to company's endpoint
7. **Build knowledge base** via `/api/build-knowledge-base`

**Result:**
- Isolated database
- Isolated cache
- Custom knowledge base
- Company-specific users
- No cross-tenant access possible

### Security Guarantees

- ✅ Dedicated PostgreSQL database per tenant
- ✅ JWT custom claims enforce tenant binding
- ✅ Cross-tenant access physically impossible
- ✅ All queries auto-scoped to tenant DB

**Attack prevention:**
- ❌ Forged JWT: Signature fails
- ❌ Expired JWT: Timestamp check
- ❌ Cross-tenant: Session scoping
- ❌ SQL injection: ORM parameterization
- ❌ Privilege escalation: Role validation

**Error handling:**
- Custom exception hierarchy (`MalformedTokenError`, `ExpiredTokenError`, `InvalidTokenError`, `TenantNotFoundError`)
- Proper HTTP status codes (400, 401, 403, 404)
- Security-conscious messaging (no information leakage)
- User-friendly error translation in frontend

---

## 🤖 RAG Pipeline

### Knowledge Base Construction

```
1. Admin clicks "Build Knowledge Base"
   ↓
2. OmniBot calls company's GraphQL endpoint
   - getFaqs(tenant="company_a")
   - getDocuments(tenant="company_a")
   ↓
3. Company's backend returns data from their sources
   (DB, Google Drive, Confluence, etc.)
   ↓
4. OmniBot generates 1024-dim embeddings (sentence-transformers)
   ↓
5. Store in PGVector (langchain_pg_embedding)
   ↓
6. Cache FAQs in Redis (1h TTL)
```

### Query Processing Flow

```
User Query: "What are your store hours?"
   ↓
1. FAQ Pattern Match (regex)
   ├─ Match? → Return cached audio (~50ms)
   └─ No match? → Continue
   ↓
2. Generate query embedding
   ↓
3. PGVector semantic search (cosine similarity)
   ↓
4. Similarity ≥ 0.80?
   ├─ YES: RAG Flow
   │   ├─ Retrieve top 3 documents
   │   ├─ Build prompt with context
   │   ├─ LLM generates response
   │   └─ TTS + lip sync (~2s)
   └─ NO: Direct LLM fallback
```

### Vector Search (PGVector)

**Configuration:**
- Dimensions: 1024
- Index: IVFFlat
- Distance: Cosine (`<=>`)
- Threshold: 0.80
- Avg query: ~100ms (10k embeddings)

---

## 🔮 Future: Function Execution & Planning

### Planned Features

**LangGraph Integration:**
- Function dependency graphs
- Multi-step planning
- State management
- Conditional execution

**Neo4j Integration:**
- Knowledge graph
- Relationship mapping
- Complex query planning

**Business Function Execution:**
```graphql
type Mutation {
  executeFunction(
    name: String!
    params: JSON
  ): FunctionResult

  # Examples:
  # - checkInventory(productId: "123")
  # - createOrder(items: [...], customer: {...})
  # - updateRecord(id: "456", fields: {...})
  # - generateReport(type: "sales", period: "2025-01")
}

type FunctionResult {
  success: Boolean!
  data: JSON
  error: String
}
```

**Planning & Tracking:**
- Multi-step task planning
- Progress tracking
- Error recovery
- Rollback on failure
- Audit logging

**Example flow:**
```
User: "Order 5 laptops for the accounting department"
   ↓
1. Plan:
   - Check inventory (laptops available?)
   - Verify budget (department has funds?)
   - Create purchase order
   - Notify manager for approval
   ↓
2. Execute with tracking:
   ✅ Step 1: Inventory checked - 10 available
   ✅ Step 2: Budget verified - $15,000 available
   ⏳ Step 3: Creating order...
   ⏳ Step 4: Awaiting approval
   ↓
3. Recovery on errors:
   ❌ Step 3 failed: Insufficient stock
   🔄 Retry with alternative supplier
   ✅ Order created successfully
```

---

## 📁 Project Structure

### Root Directory

```
OmniBot/
├── agent/                  # OmniBot AI platform (THE PRODUCT)
├── business_backend/       # Reference implementation (NOT the product)
├── frontend/               # React apps
├── migrations/             # Alembic migrations
├── scripts/                # Utility scripts
├── shared/                 # Common code
├── audios/                 # TTS cache
├── config/                 # Configuration
├── main.py                 # Agent entrypoint
├── container.py            # DI setup
├── docker-compose.yml      # Orchestration
└── pyproject.toml          # Dependencies
```

### Key Directories Explained

| Directory           | Purpose                                | Part of Product?  |
|---------------------|----------------------------------------|-------------------|
| `agent/`            | OmniBot core (AI, multi-tenancy, auth) | YES               |
| `business_backend/` | **Reference** - shows how to integrate | NO (example only) |
| `frontend/`         | React 3D avatar UI                     | YES               |
| `migrations/`       | DB version control                     | YES               |
| `scripts/`          | Setup & utilities                      | YES               |

**Important:** `business_backend/` is included as a **reference implementation** to help companies understand the integration requirements. Companies use their own existing backends.

### Critical Files

**`main.py`** (OmniBot Agent)
- FastAPI entrypoint
- CORS configuration
- GraphQL + REST routing
- Lifespan events

**`business_backend/main.py`** (Reference Implementation)
- Example GraphQL server
- Shows how to expose getFaqs/getDocuments
- Uses CSV for simplicity
- **Real companies:** Replace with their DB/API

**`container.py`**
- Dependency injection (aioinject)
- Service registration
- Singleton management

**`agent/core/orchestrator.py`**
- FlowAssistantService (main brain)
- Query processing pipeline
- FAQ → RAG → LLM chain

**`agent/database/controller.py`**
- MultiTenantController
- Dynamic DB connections per tenant
- Session scoping

---

## 🎨 Design Patterns & Concepts

### Design Patterns Used

| Pattern                     | Implementation           | Purpose                           |
|-----------------------------|--------------------------|-----------------------------------|
| **Factory**                 | `LLMProviderFactory`     | Create providers without coupling |
| **Strategy**                | `LLMProvider` base class | Swap OpenAI ↔ Anthropic           |
| **Dependency Injection**    | `aioinject` container    | Loose coupling, testability       |
| **Repository**              | `MultiTenantController`  | Abstract data access              |
| **Template Method**         | `process_query()`        | Define algorithm skeleton         |
| **Chain of Responsibility** | FAQ → RAG → LLM          | Sequential processing             |
| **Adapter**                 | GraphQL client           | Adapt to any company backend      |

### Type Safety (Pydantic)

**Benefits:**
- Runtime validation
- Auto JSON serialization
- IDE autocomplete
- Self-documenting APIs
- Prevent null/undefined errors

**Example:**
```python
class KnowledgeBaseStatusResponse(BaseModel):
    status: KBStatus  # Enum validation
    is_ready: bool
    has_faqs: bool
    has_embeddings: bool
    message_admin: str
    message_user: str
```

### Multi-Tenant Pattern

**Core concept:** Database-per-tenant with auto session scoping

```python
# Get tenant-scoped session
scoped_session = controller.scoped_session("company_a")

async with scoped_session() as session:
    # ONLY accesses db_company_a
    faqs = await session.execute(select(TenantFAQ))
```

### Dependency Injection

**Architecture Pattern:**

All services follow a consistent dependency injection pattern using `LoadAssistantService` as the single source of truth for shared dependencies:

```
LoadAssistantService (Singleton)
    ├── controller: MultiTenantController
    ├── settings: Settings
    ├── embedding_model: SentenceTransformer
    ├── llm_orchestrator: LLMOrchestrator
    └── data_manager: DataManager
```

**Services registered:**
- `LoadAssistantService` (singleton) - Contains all shared dependencies
- `FAQService` (singleton) - Receives LoadAssistantService
- `DocumentService` (singleton) - Receives LoadAssistantService
- `EmbeddingService` (singleton) - Receives LoadAssistantService
- `KnowledgeBaseStatusService` (singleton) - Receives LoadAssistantService
- `KnowledgeBaseBuilderService` (singleton) - Receives LoadAssistantService
- `RestChatService` (singleton) - Receives LoadAssistantService
- `EnterpriseUserService` (singleton) - Receives LoadAssistantService
- `FlowAssistantService` (scoped) - Receives LoadAssistantService
- `AvatarService` (singleton)

**Pattern Example:**
```python
# All KB services follow this pattern
def __init__(self, load_assistant_service: LoadAssistantService):
    self.controller = load_assistant_service.controller
    self.settings = load_assistant_service.settings
    self.embedding_model = load_assistant_service.embedding_model
```

**Benefits:**
- Single source of truth for shared dependencies
- Consistent pattern across all services
- Easier to test (inject mocked LoadAssistantService)
- Clear dependency graph
- Follows GraphQL/Orchestrator pattern

---

## 🗄️ Database Architecture

### Multi-Tenant Schema

- `tenants` - Tenant registry (only app tenant)

Each tenant database contains:

**Business (`tenants`):**
- `enterprise_users` - Multi-tenant users
- `faqs` - FAQs
- `documents` - Source documents
- `langchain_pg_collection` - Vector collection metadata
- `langchain_pg_embedding` - 1024-dim embeddings
- `product_stocks` - Inventory data (future)

**Chat (`chats`):**
- `chats.chatassistant` - Conversations with metrics

### Key Tables

**`tenants`**
- `name` (varchar) - Unique identifier
- `certs` (varchar) - Cert
- `database` (varchar) - Database name
- `username` (varchar) - Username
- `created_at` (timestamp)

**`enterprise_users`**
- `firebase_uid` (varchar) - Firebase ID
- `email` (varchar)
- `is_active` (bool)
- `created_at` (timestamp)
- `last_login_at` (timestamp) 

**`faqs`**
- `faq_data` (texjsonbt - category, question, answer)
- `created_at` (timestamp)
- `updated_at` (timestamp) 

**`documents`**
- `title` (character varying)
- `content` (text)
- `category` (character varying)
- `created_at` (timestamp) 
- `updated_at` (timestamp) 

**`langchain_pg_embedding`**
- `embedding` (vector[1024])
- `document` (text)
- `cmetadata` (jsonb)
- `collection_id` (uuid) - FK

**`chatassistant`**
- `request_id` (varchar) - Unique per conversation turn
- `firebase_uid` (character varying)
- `message_id` (character varying)
- `previous_message_id` (character varying)
- `created_at` (timestamp)
- `query` (text)
- `response` (text)
- `response_time` (double precision)
- `query_cost` (numeric(10,4))
- `session_cost` (numeric(10,4))
- `processing_type` (varchar) - FAQ/RAG/LLM
- `prediction` (character varying)

---

## 🚀 Key Features

### 1. Knowledge Base Status Verification

**Problem:** Users get errors if KB not built

**Solution:** Proactive status checking

| KB State  | Admin View         | User View              |
|-----------|--------------------|------------------------|
| Not Ready | "Click 'Build KB'" | "Under maintenance"    |
| Ready     | Chat enabled       | Chat enabled           |

**Graceful errors:**
```python
try:
    collection_id = await self._get_collection_id()
except ValueError:
    return fallback_response("No info available yet...")
```

### 2. 3-Level Caching Strategy

**Level 1: FAQ Audio (permanent)**
- Path: `audios/{tenant}/cached_faq_{category}.wav`
- Hit rate: ~95%
- Speed: ~50ms

**Level 2: Query Hash (1h TTL)**
- Path: `audios/{tenant}/cached_chunk_{md5}.wav`
- Hit rate: ~60%
- Speed: ~100ms

**Level 3: Redis (1h TTL)**
- FAQs in JSONB
- Hit rate: ~80%
- Speed: ~5ms

**Result:** 80% overall hit rate

### 3. Voice & 3D Avatar

**TTS (ElevenLabs):**
- Model: eleven_turbo_v2_5
- Voice: Antonio (confident conversational Latino)
- Speed: 1.0x

**Lip Sync (MediaPipe):**
- Viseme timestamps
- Synchronized with audio
- Ready Player Me avatar

**Wake Words:**
- ['hi', 'hey', 'please', 'ok', 'okay']
- Continuous listening
- 2s silence timeout

### 4. Metrics Tracking

All queries → `chats.chatassistant`:
- firebase_uid, message_id, previous_message_id, created_at
- query + response
- processing type (FAQ/RAG/LLM)
- response time (ms)
- query_cost + session_cost (USD)

**Analytics:**
- Cost per tenant
- Type distribution
- Avg response time
- Cache hit rate

---

## 📝 Usage Examples

### Example 1: FAQ Query

**Input:**
```json
{
  "query": "What are your store hours?",
  "text_only_mode": false
}
```

**Processing:**
- FAQ match: category="hours"
- Cache hit: 50ms

**Output:**
```json
{
  "content": "We're open Mon-Sat 9 AM - 8 PM...",
  "processing_type": "FAQ",
  "query_cost": 0.0,
  "response_time_ms": 50,
  "audio_wav": "base64...",
  "lipsync": [...]
}
```

### Example 2: RAG Query

**Input:**
```json
{
  "query": "What gaming products do you have?",
  "text_only_mode": false
}
```

**Processing:**
- No FAQ match
- RAG similarity: 0.93
- LLM generates response
- TTS: 2.1s

**Output:**
```json
{
  "content": "At SuperMart we have PS5, Xbox...",
  "processing_type": "RAG",
  "query_cost": 0.0014,
  "response_time_ms": 2100,
  "tokens_used": 234,
  "audio_wav": "base64...",
  "context": {
    "matched_chunk_category": "gaming"
  }
}
```

---

## 🔮 Roadmap

### Short Term (1-2 months)
- [ ] GraphQL introspection automation
- [ ] Tenant admin panel (CRUD UI)
- [ ] Metrics dashboard
- [ ] CI/CD (GitHub Actions)

### Medium Term (3-6 months)
- [ ] OpenAPI/Swagger docs
- [ ] Function execution framework
- [ ] LangGraph integration (planning)
- [ ] Neo4j integration (knowledge graphs)
- [ ] Multi-language (Spanish, French, Portuguese, etc.)

### Long Term (6+ months)
- [ ] Fine-tuning per tenant
- [ ] Advanced function planning & tracking
- [ ] Error recovery & rollback
- [ ] Audit logging & compliance

---

## 📚 Additional Documentation

For detailed information, see the [documentation/](documentation/) directory which contains:

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design patterns
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup and deployment instructions
- **[PAPER_REPORT/paper-report.pdf](PAPER_REPORT/paper-report.pdf)** - Paper report with methodology and results
- **[TEST_EXECUTION_REPORT/](TEST_EXECUTION_REPORT/)** - Testing reports and benchmark data

---

## 📧 Contact & Collaboration

**For inquiries:**
- Technical consulting
- Architecture review
- Implementation assistance
- Enterprise integration
- Collaboration opportunities
- Job opportunities

📩 **remihuro@hotmail.com**

**Expertise:**
- Multi-tenant SaaS architecture
- Python backend development
- AI/LLM application engineering
- Enterprise system integration (GraphQL)
- System optimization & scalability
- Type-safe application design
- Database architecture & performance

---

## 📄 License & Code Availability

### 📖 Public Documentation & Code Samples

**This repository contains:**
- ✅ Technical documentation (architecture, setup guides, test reports)
- ✅ Code samples demonstrating design patterns (`documentation/code_samples/`)
- ✅ Performance benchmarks and evaluation metrics
- ✅ Architecture diagrams and specifications

**License:** Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)
- ✅ View, review, and reference for technical evaluation
- ✅ Use for educational and assessment purposes
- ❌ No commercial redistribution without permission
- ❌ No derivative works without permission

[License details](https://creativecommons.org/licenses/by-nc-nd/4.0/)

### 🔒 Production Source Code

The **complete production codebase** (agent services, orchestration logic, database controllers, etc.) is **proprietary and not publicly available**.

Code samples in `documentation/code_samples/` demonstrate architectural patterns but do not constitute the complete implementation.

### 🤝 Collaboration Opportunities

**The production system is available through:**
- Custom implementation for enterprise clients
- Architecture consulting and technical advisory
- Licensing agreements for commercial deployment
- Integration partnerships and white-label solutions
- Direct employment opportunities

**For inquiries:**
- 🏢 Enterprise integration and custom implementations
- 💼 Technical consulting engagements
- 🔧 Code review and architecture assessment
- 📋 Licensing and partnership discussions
- 💻 Full-time or contract opportunities

📩 **Contact:** remihuro@hotmail.com

---

© 2026 Remigio Hurtado. All rights reserved.


---

**Version:** 1.0.0
**Last Updated:** 2026-01-14

**Changelog:**
- ✅ KB status verification system
- ✅ Performance benchmarks (24 queries)
- ✅ Graceful error handling
- ✅ Role-based messaging
- ✅ Cost efficiency analysis
- ✅ Enterprise integration documentation
- ✅ GraphQL contract specification
- ✅ Future planning (LangGraph, Neo4j)

---

**Built with:**

FastAPI · Strawberry GraphQL · PostgreSQL · pgvector · LangChain · OpenAI · Anthropic · ElevenLabs · Ready Player Me · React · Three.js · Firebase · Pydantic · Alembic · SQLAlchemy · Redis

**Future integrations:**

LangGraph · Neo4j · Function Planning & Tracking

---

© 2026 OmniBot - Multi-Tenant AI Assistant Platform | Portfolio Documentation
