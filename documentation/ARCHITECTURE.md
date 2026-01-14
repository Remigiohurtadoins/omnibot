# OmniBot - System Architecture

**Version:** 1.0.0
**Last Updated:** December 30, 2025
**Author:** Remigio Hurtado (remihuro@hotmail.com)

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Components](#system-components)
3. [Data Flow](#data-flow)
4. [Core Algorithm: process_message()](#core-algorithm-process_message)
5. [Security Architecture](#security-architecture)
6. [Performance Optimizations](#performance-optimizations)
7. [Testing & Validation](#testing--validation)
8. [Deployment Architecture](#deployment-architecture)

---

## Architecture Overview

OmniBot is a **multi-tenant SaaS AI virtual assistant platform** built with modern Python technologies. The system follows a **microservices-inspired architecture** with clear separation of concerns.

### High-Level System Diagram

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                                       │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │  React Frontend + 3D Avatar (Ready Player Me) + Voice (Web Speech)     │  │
│  └────────────────────────────────┬───────────────────────────────────────┘  │
└───────────────────────────────────┼──────────────────────────────────────────┘
                                    │ HTTPS + JWT Token
                                    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                    OMNIBOT AGENT (Port 8000) - THE PRODUCT                   │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │         FastAPI + Strawberry GraphQL (WebSocket Support)               │  │
│  └────────────────────────────────┬───────────────────────────────────────┘  │
│                                   │                                          │
│  ┌────────────────────────────────▼───────────────────────────────────────┐  │
│  │  JWT Authentication & Authorization (Firebase Token Validation)        │  │
│  │  - Validate RS256 signature    - Extract custom claims (tenant, role)  │  │
│  └────────────────────────────────┬───────────────────────────────────────┘  │
│                                   │                                          │
│  ┌────────────────────────────────▼───────────────────────────────────────┐  │
│  │              FlowAssistantService (Main Orchestrator)                  │  │
│  │  ┌──────────────────────────────────────────────────────────────────┐  │  │
│  │  │              PROCESSING PIPELINE (FAQ → RAG → LLM)               │  │  │
│  │  │  ┌─────────────┐  ┌───────────────┐  ┌────────────────────────┐  │  │  │
│  │  │  │ FAQMatcher  │→ │ MatcherContext│→ │   LLMOrchestrator      │  │  │  │
│  │  │  │ (Pattern)   │  │ (RAG Search)  │  │ (OpenAI/Anthropic)     │  │  │  │
│  │  │  └─────────────┘  └───────────────┘  └────────────────────────┘  │  │  │
│  │  └──────────────────────────────────────────────────────────────────┘  │  │
│  └────────────────────────────────┬───────────────────────────────────────┘  │
│                                   │                                          │
│  ┌────────────────┬───────────────┴───────┬──────────────────────────┐       │
│  │                │                       │                          │       │
│  ▼                ▼                       ▼                          ▼       │
│  TTSService   MessageMetrics      Caching Layer              Tenant DB       │
│  (ElevenLabs) (Cost Tracking)     (Redis/Cloud Storage)     (PGVector)       │
└──────┬──────────────┬───────────────────┬──────────────────────┬─────────────┘
       │              │                   │                      │
       │              │                   │                      │
┌──────▼──────┐ ┌─────▼─────┐ ┌───────────▼──────────┐ ┌─────────▼──────────┐
│  External   │ │   Data    │ │   Company Backend    │ │   Data Layer       │
│  Services   │ │  Storage  │ │(Flexible Integration)│ │                    │
├─────────────┤ ├───────────┤ ├──────────────────────┤ ├────────────────────┤
│ Firebase    │ │PostgreSQL │ │ GraphQL API:         │ │ PostgreSQL Cluster │
│ Auth        │ │+ PGVector │ │ - getFaqs()          │ │ (Multi-Tenant DBs) │
│             │ │           │ │ - getDocuments()     │ │                    │
│ OpenAI API  │ │ Redis     │ │                      │ │ Redis Cache        │
│             │ │ Cache     │ │ Company Data Sources:│ │ (FAQ + Audio)      │
│ ElevenLabs  │ │           │ │ - Database           │ │                    │
│ TTS         │ │ Cloud     │ │ - Google Drive       │ │ Cloud Storage      │
│             │ │ Storage   │ │ - CRM/ERP            │ │ (Audio Files)      │
└─────────────┘ └───────────┘ └──────────────────────┘ └────────────────────┘
```

---

## Layered Architecture View

### Architectural Overview

The proposed system implements an eight-layer architecture designed to maximize performance, security, and cost-efficiency in multi-tenant SaaS environments. User requests originate from the **Presentation Layer**, which consists of a React single-page application featuring a 3D avatar (Ready Player Me), voice interface (Web Speech API), and Firebase authentication client. These requests traverse through the **API Gateway Layer**, which provides dual interfaces: RESTful endpoints (`/api/chat`, `/api/build-knowledge-base`, `/api/kb-status`) for integration with external tools like Retool or Postman, and GraphQL WebSocket subscriptions (`flow_assistant` query) for real-time streaming responses consumed by the frontend. All incoming requests are intercepted by the **Authentication & Authorization Layer**, where Firebase JWT tokens are validated using RS256 signature verification against Firebase public keys, expiration timestamps are checked, and tenant information is extracted from custom claims (`tenant`, `role`, `email`), ensuring strict isolation between tenants and preventing cross-tenant data access through a combination of cryptographic validation and role-based access control.

### Intelligent Processing Pipeline: FAQ → RAG → LLM Reasoning

The validated requests enter the **Orchestration Layer**, which implements the core intelligence of the system through FlowAssistantService. This component orchestrates a multi-stage processing pipeline designed to optimize both response time and operational cost through progressive fallback mechanisms. The pipeline operates as follows: **(1) FAQ Pattern Matching** - The FAQMatcher component first attempts to match the user query against pre-compiled regular expression patterns for common questions (greetings, operating hours, return policies, etc.). This stage achieves sub-500ms response times with zero LLM cost, as responses are retrieved from Redis cache or database and served immediately. The system maintains approximately 70% of queries at this stage, eliminating the need for expensive LLM calls. **(2) RAG Context Retrieval** - If no FAQ match is found, the MatcherContext component generates a 1024-dimensional embedding of the query using a sentence-transformers model and performs cosine similarity search against pre-indexed document chunks stored in PGVector. The HNSW (Hierarchical Navigable Small World) index enables sub-200ms vector search across thousands of embeddings. If similarity exceeds a configurable threshold (default: 0.70), the top-k matched chunks are retrieved and injected into the LLM prompt as contextual grounding, reducing hallucinations and ensuring factual accuracy. **(3) LLM Generation** - Finally, if context is found, the LLMOrchestrator executes a RAG-augmented prompt combining the retrieved context with the user query; otherwise, it performs direct LLM generation. The system supports multiple LLM providers (OpenAI GPT-4, Anthropic Claude) with automatic failover and streaming responses, achieving 2-4 second response times for context-aware answers with an average cost of $0.0004 per query.

### Service Layer and Caching Strategy

The orchestration layer delegates specialized operations to the **Service Layer**, which follows a dependency injection pattern where all domain services (FAQService, DocumentService, EmbeddingService, RestChatService, AvatarService, KnowledgeBaseBuilderService, EnterpriseUserService) receive shared dependencies through a single LoadAssistantService instance, ensuring consistency, testability, and adherence to the single source of truth principle. A critical **Caching & Integration Layer** sits between services and data persistence, implementing a three-tier caching strategy that significantly impacts system performance: **(1) FAQ Audio Cache** - Permanent cloud storage of text-to-speech audio files keyed by FAQ category (e.g., `cached_faq_greeting.wav`), eliminating TTS API calls for repeated FAQ responses; **(2) Redis FAQ Metadata Cache** - One-hour TTL in-memory cache storing FAQ patterns, responses, and categories, reducing database queries by 80%; **(3) Query Hash Cache** - Temporary cloud storage of audio files for short, conversational queries hashed by MD5, enabling cache reuse for identical queries across different users. This layer also manages external integrations including the GraphQLClient for fetching FAQs and documents from company backends, LLM provider APIs (OpenAI, Anthropic), and ElevenLabs TTS service. The combined caching strategy achieves an 80% cache hit rate, reducing average query cost from $0.0005 (pure LLM) to $0.000146, representing a 70% cost reduction while maintaining sub-2-second average response times.

### Repository and Data Persistence Layers

The **Repository Layer** abstracts database access through MultiTenantController, which implements the core multi-tenancy isolation mechanism by creating tenant-scoped AsyncSession instances based on the authenticated tenant claim. Each tenant's data resides in a physically separate PostgreSQL database (e.g., `db_supermart`, `db_coralmart`), preventing any possibility of cross-tenant queries through database-level isolation rather than row-level security. The controller maintains connection pools (10 active + 20 overflow connections per tenant) and ensures all ORM queries are executed within the correct tenant context. LoadAssistantService complements this by serving as a singleton dependency container holding shared resources (controller, settings, embedding model, LLM orchestrator, data manager) that are injected into all service instances. The **Data Layer** leverages SQLAlchemy's async ORM for type-safe database operations, PostgreSQL with the PGVector extension for storing 1024-dimensional embeddings indexed with HNSW for approximate nearest neighbor search, and Alembic for schema migrations across all tenant databases. Key tables include `enterprise_users` (user authentication tracking), `faqs` (JSONB storage of FAQ patterns and responses), `documents` (chunked business documents), `langchain_pg_embedding` (vector storage with metadata), and `chatassistant` (conversation history with metrics: processing_type, query_cost, session_cost, response_time_seconds). This layered persistence architecture enables the system to handle concurrent requests from multiple tenants while maintaining strict data isolation, ACID transaction guarantees, and sub-200ms query performance through proper indexing strategies.

### Layered Architecture Diagram

The following diagram illustrates the complete eight-layer architecture with key components and their interactions:

```
═══════════════════════════════════════════════════════════════════════════════
                         OMNIBOT - LAYERED ARCHITECTURE
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 1: PRESENTATION (Client-Side)                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────┐  ┌──────────────────┐  ┌──────────────────────┐   │
│  │ React SPA (Vite)     │  │ 3D Avatar        │  │ Voice Interface      │   │
│  │ • TypeScript         │  │ • Ready Player   │  │ • Web Speech API     │   │
│  │ • GraphQL Client     │  │   Me integration │  │ • Audio playback     │   │
│  │ • State management   │  │ • Lipsync anim.  │  │ • Voice recognition  │   │
│  └──────────────────────┘  └──────────────────┘  └──────────────────────┘   │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │ Firebase Auth Client (JWT Token Generation)                            │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                         HTTPS + JWT Token (Bearer)
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 2: API GATEWAY                                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────┐  ┌────────────────────────────────────┐ │
│  │  FastAPI (REST Endpoints)      │  │  Strawberry GraphQL (WebSocket)    │ │
│  ├────────────────────────────────┤  ├────────────────────────────────────┤ │
│  │  • POST /api/chat              │  │  • flow_assistant(query: String!)  │ │
│  │  • GET  /api/kb-status         │  │  • Real-time streaming responses   │ │
│  │  • POST /api/build-kb (admin)  │  │  • WebSocket subscriptions         │ │
│  │  • GET  /api/health            │  │  • Used by React frontend          │ │
│  │  • Auto API docs (Swagger)     │  │  • Type-safe schema                │ │
│  └────────────────────────────────┘  └────────────────────────────────────┘ │
│  • CORS middleware  • Process time headers  • Error handling                │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                         validate_jwt() dependency
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 3: AUTHENTICATION & AUTHORIZATION                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  JWT Handler (agent/auth/jwt_handler.py)                               │ │
│  ├────────────────────────────────────────────────────────────────────────┤ │
│  │  VALIDATION STEPS:                                                     │ │
│  │  1. Extract Bearer token from Authorization header                     │ │
│  │  2. Validate RS256 signature against Firebase public keys              │ │
│  │  3. Verify expiration timestamp (exp claim)                            │ │
│  │  4. Extract custom claims: {tenant, role, email, user_id}              │ │
│  │  5. Verify tenant exists in system                                     │ │
│  │  6. Return AuthInfo(user_id, tenant, role, email)                      │ │
│  │                                                                        │ │
│  │  SECURITY GUARANTEES:                                                  │ │
│  │  - No token forgery (cryptographic signature)                          │ │
│  │  - No expired tokens (timestamp validation)                            │ │
│  │  - No cross-tenant access (claim-based routing)                        │ │
│  │  - Role-based access control (admin vs user)                           │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                    AuthInfo(tenant, user_id, role) → Pipeline
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 4: ORCHESTRATION (Intelligent Routing Pipeline)                      │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  FlowAssistantService (agent/core/orchestrator.py)                     │ │
│  │  ┌──────────────────────────────────────────────────────────────────┐  │ │
│  │  │  PROCESSING PIPELINE: FAQ → RAG → LLM (Progressive Fallback)     │  │ │
│  │  │                                                                  │  │ │
│  │  │  ┌────────────────────────────────────────────────────────────┐  │  │ │
│  │  │  │ STAGE 1: FAQ Pattern Matching                              │  │  │ │
│  │  │  ├────────────────────────────────────────────────────────────┤  │  │ │
│  │  │  │ • FAQMatcher (regex patterns)                              │  │  │ │
│  │  │  │ • Confidence threshold: 0.90                               │  │  │ │
│  │  │  │ • Response time: ~50-500ms                                 │  │  │ │
│  │  │  │ • Cost: $0.00 (no LLM call)                                │  │  │ │
│  │  │  │ • FAQ match rate: ~62.5% of queries (benchmark)            │  │  │ │
│  │  │  │ • Exit if match found → Return cached response             │  │  │ │
│  │  │  └────────────────────────────────────────────────────────────┘  │  │ │
│  │  │                         ↓ (if no FAQ match)                      │  │ │
│  │  │  ┌────────────────────────────────────────────────────────────┐  │  │ │
│  │  │  │ STAGE 2: RAG Context Retrieval                             │  │  │ │
│  │  │  ├────────────────────────────────────────────────────────────┤  │  │ │
│  │  │  │ • MatcherContext (semantic search)                         │  │  │ │
│  │  │  │ • Generate 1024-dim embedding (sentence-transformers)      │  │  │ │
│  │  │  │ • PGVector cosine similarity search (<=> operator)         │  │  │ │
│  │  │  │ • Similarity threshold: 0.70                               │  │  │ │
│  │  │  │ • Search time: ~100-200ms                                  │  │  │ │
│  │  │  │ • Retrieve top-k document chunks if threshold met          │  │  │ │
│  │  │  └────────────────────────────────────────────────────────────┘  │  │ │
│  │  │                         ↓                                        │  │ │
│  │  │  ┌────────────────────────────────────────────────────────────┐  │  │ │
│  │  │  │ STAGE 3: LLM Generation                                    │  │  │ │
│  │  │  ├────────────────────────────────────────────────────────────┤  │  │ │
│  │  │  │ • LLMOrchestrator (OpenAI GPT-4 / Anthropic Claude)        │  │  │ │
│  │  │  │ • RAG-augmented prompt if context found                    │  │  │ │
│  │  │  │ • Direct LLM if no context (similarity < 0.70)             │  │  │ │
│  │  │  │ • Streaming responses (chunks sent real-time)              │  │  │ │
│  │  │  │ • Response time: 2-4s                                      │  │  │ │
│  │  │  │ • Cost: $0.0003-0.0005 per query                           │  │  │ │
│  │  │  │ • Token counting & cost tracking                           │  │  │ │
│  │  │  └────────────────────────────────────────────────────────────┘  │  │ │
│  │  └──────────────────────────────────────────────────────────────────┘  │ │
│  │                                                                        │ │
│  │  Supporting Components:                                                │ │
│  │  • IntentClassifier (query categorization)                             │ │
│  │  • MessageMetrics (cost & time tracking)                               │ │
│  │  • DataManager (conversation history storage)                          │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                    Delegate to specialized services
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 5: SERVICE (Domain Services - Dependency Injection Pattern)          │
├─────────────────────────────────────────────────────────────────────────────┤
│  All services receive LoadAssistantService (Single Source of Truth):        │
│                                                                             │
│  ┌───────────────────────┐  ┌──────────────────────┐  ┌─────────────────┐   │
│  │ FAQService            │  │ DocumentService      │  │ EmbeddingService│   │
│  ├───────────────────────┤  ├──────────────────────┤  ├─────────────────┤   │
│  │ • get_tenant_faqs()   │  │ • save_documents()   │  │ • generate()    │   │
│  │ • save_faqs_to_db()   │  │ • load_documents()   │  │ • save_pgvector │   │
│  │ • save_to_redis()     │  │ • chunk_documents()  │  │ • batch_embed() │   │
│  └───────────────────────┘  └──────────────────────┘  └─────────────────┘   │
│                                                                             │
│  ┌───────────────────────┐  ┌──────────────────────┐  ┌─────────────────┐   │
│  │ RestChatService       │  │ AvatarService        │  │ DataManager     │   │
│  ├───────────────────────┤  ├──────────────────────┤  ├─────────────────┤   │
│  │ • process_request()   │  │ • generate_audio()   │  │ • store_metrics │   │
│  │ • stream_chunks()     │  │ • get_lipsync()      │  │ • store_message │   │
│  │ • retrieve_metrics()  │  │ • get_animation()    │  │ • get_history() │   │
│  └───────────────────────┘  └──────────────────────┘  └─────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────┐  ┌──────────────────────────────────┐  │
│  │ KnowledgeBaseBuilderService     │  │ EnterpriseUserService            │  │
│  ├─────────────────────────────────┤  ├──────────────────────────────────┤  │
│  │ • build_knowledge_base()        │  │ • upsert_user_on_login()         │  │
│  │ • fetch_faqs_from_graphql()     │  │ • track_last_login()             │  │
│  │ • fetch_docs_from_graphql()     │  │ • get_user_stats()               │  │
│  └─────────────────────────────────┘  └──────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                    Access cache + external integrations
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 6: CACHING & INTEGRATION                                             │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌─────────────────┐    │
│  │ Redis Cache          │  │ Cloud Storage        │  │ External APIs   │    │
│  ├──────────────────────┤  ├──────────────────────┤  ├─────────────────┤    │
│  │ • FAQ metadata       │  │ • FAQ audio files    │  │ • GraphQLClient │    │
│  │ • 1-hour TTL         │  │ • Query audio cache  │  │   (Company BE)  │    │
│  │ • 80% hit rate       │  │ • Lipsync JSON       │  │ • OpenAI API    │    │
│  │ • Lazy loading       │  │ • Permanent storage  │  │ • Anthropic API │    │
│  │ • Key pattern:       │  │ • Path:              │  │ • ElevenLabs    │    │
│  │   tenant_faqs_{id}   │  │   audios/{tenant}/   │  │   TTS API       │    │
│  └──────────────────────┘  └──────────────────────┘  └─────────────────┘    │
│                                                                             │
│  THREE-TIER CACHING STRATEGY:                                               │
│  1. FAQ Audio Cache (permanent) → ~62.5% queries, 0ms generation            │
│  2. Query Hash Cache (1h TTL) → ~10% queries, reuse identical queries       │
│  3. Redis FAQ Metadata (1h TTL) → 80% queries, avoid DB hits                │
│  RESULT: 80% total cache hit rate, 70% cost reduction ($0.0001458/query)    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                    Request database operations
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 7: REPOSITORY (Data Access Abstraction)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  MultiTenantController (agent/database/controller.py)                  │ │
│  ├────────────────────────────────────────────────────────────────────────┤ │
│  │  MULTI-TENANCY ISOLATION MECHANISM:                                    │ │
│  │  • scoped_session(tenant: str) → AsyncSession                          │ │
│  │  • Physical database separation (db_supermart, db_coralmart)           │ │
│  │  • Connection pooling: 10 active + 20 overflow per tenant              │ │
│  │  • Prevents cross-tenant queries (database-level isolation)            │ │
│  │  • Async SQLAlchemy session management                                 │ │
│  │  • Automatic session cleanup (context manager)                         │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  LoadAssistantService (agent/core/data_service.py)                     │ │
│  ├────────────────────────────────────────────────────────────────────────┤ │
│  │  DEPENDENCY INJECTION CONTAINER (Singleton):                           │ │
│  │  • controller: MultiTenantController                                   │ │
│  │  • settings: Settings (env config)                                     │ │
│  │  • embedding_model: SentenceTransformer                                │ │
│  │  • llm_orchestrator: LLMOrchestrator                                   │ │
│  │  • data_manager: DataManager                                           │ │
│  │  → Injected into ALL services (single source of truth)                 │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
                         Execute ORM queries
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 8: DATA (Persistence)                                                │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────┐  ┌───────────────────────┐  ┌────────────────┐   │
│  │ SQLAlchemy ORM        │  │ PostgreSQL Cluster    │  │ PGVector Ext.  │   │
│  ├───────────────────────┤  ├───────────────────────┤  ├────────────────┤   │
│  │ • Async queries       │  │ • app (TechMart)      │  │ • 1024-dim     │   │
│  │ • Type-safe models    │  │ • db_supermart        │  │ • HNSW index   │   │
│  │ • Alembic migrations  │  │ • db_coralmart        │  │ • Cosine (<=>) │   │
│  │ • Relationship mapping│  │ • Physical isolation  │  │ • ANN search   │   │
│  │ • Connection pooling  │  │ • per-tenant DBs      │  │ • Sub-200ms    │   │
│  └───────────────────────┘  └───────────────────────┘  └────────────────┘   │
│                                                                             │
│  KEY TABLES (per tenant database):                                          │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │ • enterprise_users      → User auth tracking (firebase_uid, email)   │   │
│  │ • faqs                  → JSONB storage (patterns, responses, cat.)  │   │
│  │ • documents             → Chunked business docs (category, content)  │   │
│  │ • chatassistant         → Conversation history with metrics:         │   │
│  │                           (processing_type, query_cost, session_cost,│   │
│  │                            response_time_seconds, prediction)        │   │
│  │ • langchain_pg_collection → Vector collection metadata               │   │
│  │ • langchain_pg_embedding  → Embeddings (vector[1024] + metadata)     │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  INDEXES:                                                                   │
│  • HNSW index on langchain_pg_embedding.embedding (ANN search)              │
│  • B-tree indexes on user_id, tenant, created_at (query optimization)       │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Key Architectural Patterns:**
- **Dependency Injection:** LoadAssistantService serves as a singleton container providing shared dependencies (controller, settings, embedding model, LLM orchestrator) to all domain services, ensuring consistency and testability
- **Repository Pattern:** MultiTenantController abstracts database access and enforces tenant isolation through scoped session creation
- **Progressive Fallback Strategy:** FAQ → RAG → LLM pipeline optimizes for speed and cost, handling ~62.5% of queries via FAQ pattern matching (no LLM calls)
- **Three-Tier Caching:** FAQ audio (permanent) → Query hash (1h TTL) → Redis metadata (1h TTL) achieves 80% hit rate
- **Multi-Tenancy Isolation:** Physical database separation (database-per-tenant) prevents cross-tenant data access

**Performance Characteristics:**
- Average response time: **1.6125 seconds**
- Average cost per query: **$0.0001458** (70% reduction vs pure LLM)
- Cache hit rate: **80%**
- FAQ response time: **50-500ms** (0% LLM cost)
- RAG response time: **3.6s average** (range: 2.6-4.4s, $0.0004 cost)
- Direct LLM response time: **3.2s average** (range: 2.3-4.5s, $0.0003 cost)
- Vector search latency: **Sub-200ms** (HNSW index)
- Success rate: **100%** (24/24 comprehensive test queries)

---

## System Components

### 1. API Gateway Layer

**FastAPI + Strawberry GraphQL**

```
Responsibilities:
├── HTTP REST endpoints
├── GraphQL query/mutation handling
├── WebSocket connections for subscriptions
├── CORS configuration
├── Request routing
└── Error handling

Technologies:
- FastAPI 0.110.0
- Strawberry GraphQL 0.270.2
- Uvicorn[standard] (WebSocket support)
```

**Key Features:**
- Type-safe GraphQL schema
- Real-time streaming via WebSocket
- Auto-generated API documentation
- Async request handling

**GraphQL Subscription (WebSocket):**
- Endpoint: `ws://localhost:8000/graphql`
- Main subscription: `flow_assistant(query: String!)`
- Real-time streaming responses
- Used by: React avatar frontend

**REST API (HTTP):**
- See section 1.1 below for detailed REST endpoints

---

### 1.1. REST API Layer

**Purpose:** Non-streaming HTTP endpoints for integrations (Retool, Postman, cURL)

**Architecture:**

```
agent/api/rest/
├── routers.py           # Endpoint definitions
├── dependencies.py      # JWT validation, admin check
└── __init__.py
```

**Endpoints:**

| Endpoint                    | Method | Auth        | Purpose                            |
|-----------------------------|--------|-------------|------------------------------------|
| `/api/health`               | GET    | None        | Health check (status, version)     |
| `/api/kb-status`            | GET    | JWT         | Knowledge base status verification |
| `/api/chat`                 | POST   | JWT         | Non-streaming chat endpoint        |
| `/api/build-knowledge-base` | POST   | JWT (admin) | Build/update knowledge base        |

**Service Architecture:**

```
REST Endpoint (routers.py)
    ↓
Dependency Injection (container.py)
    ↓
Service Layer:
├── RestChatService         # Orchestrates chat request
├── AvatarService           # Audio + animation generation
├── KnowledgeBaseStatusService   # KB status verification
└── KnowledgeBaseBuilderService  # KB building orchestration
    ↓
Core Services:
├── FlowAssistantService    # Main processing pipeline
├── FAQService              # FAQ management
├── DocumentService         # Document management
└── EmbeddingService        # Embedding generation
```

**Key Features:**
- **Complete responses** (no streaming - single JSON response)
- **Metrics included** (cost, response time, processing type)
- **Audio generation** (optional via `text_only_mode` flag)
- **Avatar animation config** (facial expression, animation name)
- **Role-based access** (admin-only endpoints protected)

**Code References:**
- `agent/api/rest/routers.py` - Endpoint definitions
- `agent/api/rest/dependencies.py` - JWT validation
- `agent/services/rest_chat_service.py` - Chat orchestration (uses LoadAssistantService)
- `agent/services/avatar_service.py` - Avatar + audio
- `agent/services/knowledge_base/status_service.py` - KB status (uses LoadAssistantService)
- `agent/services/knowledge_base/builder_service.py` - KB building (uses LoadAssistantService)

**Dependency Injection Pattern:**

All Knowledge Base services follow the same pattern as FlowAssistantService:
- Receive `LoadAssistantService` as dependency
- Access shared resources through it (controller, settings, embedding_model)
- This creates a single source of truth for shared dependencies

```python
# Example: FAQService constructor
def __init__(self, load_assistant_service: LoadAssistantService):
    self.settings = load_assistant_service.settings
    self.controller = load_assistant_service.controller
```

**Service Layer Architecture:**

```
LoadAssistantService (Singleton)
    ├── controller: MultiTenantController
    ├── settings: Settings
    ├── embedding_model: SentenceTransformer
    ├── llm_orchestrator: LLMOrchestrator
    └── data_manager: DataManager
        ↓
All services access shared dependencies through LoadAssistantService:
    ├── FAQService
    ├── DocumentService
    ├── EmbeddingService
    ├── KnowledgeBaseStatusService
    ├── KnowledgeBaseBuilderService
    ├── RestChatService
    ├── EnterpriseUserService
    └── FlowAssistantService
```

---

### 2. Authentication & Security Layer

**Firebase JWT Validation**

```
Flow:
1. User logs in → Firebase Authentication
2. Firebase returns ID token with custom claims:
   {
     "tenant": "supermart",
     "role": "user",
     "email": "user@company.com"
   }
3. Token passed in WebSocket connection params
4. Backend validates:
   - Signature (RS256)
   - Expiration timestamp
   - Custom claims structure
5. Extract tenant from validated token
6. Create tenant-scoped database session
```

**Security Guarantees:**
- ✅ No token forgery (signature validation)
- ✅ No expired tokens (timestamp check)
- ✅ No cross-tenant access (database isolation)
- ✅ No SQL injection (ORM parameterization)
- ✅ Role-based access control

**Code:** `agent/auth/jwt_handler.py`

---

### 3. Orchestrator Layer

**FlowAssistantService - Main Brain**

```
Purpose:
├── Route queries through processing pipeline
├── Coordinate FAQ → RAG → LLM chain
├── Manage caching strategies
├── Track metrics and costs
└── Stream responses to client

Pipeline:
STEP 0: FAQ Pattern Match → STEP 1-2: RAG Search → STEP 3: LLM Execution
```

**Code:** `agent/core/orchestrator.py`

---

### 4. Processing Pipeline

#### 4.1 FAQMatcher (First Priority)

```
Function: Fast pattern-based matching for common queries

Process:
1. Load FAQs from database/cache (lazy loading)
2. Compile regex patterns for each category
3. Match user query against patterns
4. Return cached response if match found

Performance:
- Response time: 50-500ms
- Cost: $0.00 (no LLM call)
- Cache hit rate: 95% for repeated FAQ queries

Categories:
- greeting, farewell, gratitude
- help_request, assistant_info
- hours, location, services, payment_methods
- return_policy, contact, etc.
```

**Code:** `agent/reasoning/faq_matcher.py`

---

#### 4.2 MatcherContext (RAG System)

```
Function: Semantic search for context-aware responses

Process:
1. Generate 1024-dim embedding for query
   └── sentence-transformers model
2. Search PGVector for similar document chunks
   └── Cosine similarity (<=>) operator
3. Compare similarity against threshold (0.70)
4. Return matched context if above threshold

Performance:
- Embedding generation: 50-100ms
- Vector search: 100-200ms
- Total RAG overhead: 150-300ms

Threshold Tuning:
- 0.70: Balanced (default)
- 0.80: Strict (higher precision)
- 0.60: Loose (higher recall)
```

**Code:** `agent/reasoning/context_matcher.py`

---

#### 4.3 LLMOrchestrator (Final Step)

```
Function: Generate responses using LLM providers

Supported Providers:
├── OpenAI (GPT-4.1-mini, GPT-5-mini)
└── Anthropic (Claude 3 Opus/Sonnet)

Features:
- Provider abstraction (swap OpenAI ↔ Anthropic)
- Streaming responses
- Token counting
- Cost tracking
- Timeout handling (10s with retries)
- Error recovery

Performance:
- LLM generation: 2.3-4.5 seconds (benchmark range)
- Token usage: 200-500 tokens (avg)
- Cost per query: $0.0003-0.0005
```

**Code:** `agent/llm/orchestrator.py`

---

### 5. Knowledge Base Layer

**Multi-Tenant Knowledge Base**

```
Structure:
├── FAQs (JSONB in tenants.faqs table)
│   ├── Category-based organization
│   ├── Regex patterns for matching
│   └── Pre-defined responses
│
└── Documents + Embeddings (PGVector)
    ├── Source documents (tenants.documents)
    ├── 1024-dim embeddings (langchain_pg_embedding)
    ├── Vector index (HNSW or IVFFlat)
    └── Metadata (category, source, etc.)

Build Process:
1. Admin clicks "Build Knowledge Base"
2. OmniBot calls company GraphQL endpoint:
   - getFaqs(tenant: "supermart")
   - getDocuments(tenant: "supermart")
3. Company backend returns data from their sources
   (DB, Google Drive, Confluence, etc.)
4. OmniBot generates embeddings (sentence-transformers)
5. Store in PGVector with tenant-specific collection
6. Cache FAQs in Redis (1h TTL)
```

**Code:** `agent/services/knowledge_base/`

**Knowledge Base Content Example (SuperMart Tenant):**

The following example illustrates the structure of a tenant-specific knowledge base. SuperMart's knowledge base consists of 15 FAQs (regular expression patterns with predefined responses) and 6 document chunks (contextual business information for RAG retrieval).

**Part A: FAQ Entries (Sample: 5 of 15)**

| Category        | Pattern Example                       | Response (First 100 chars)                                                                  |
|-----------------|---------------------------------------|---------------------------------------------------------------------------------------------|
| greeting        | `^(hi\|hello\|hey)(\s\|!\|\.?\|\?)*$` | "Hello! I'm Marti, SuperMart's virtual assistant. How can I help you today?"                |
| hours           | `.*what.*hours.*`                     | "Our stores are open Monday to Saturday 8:00 AM - 9:00 PM, and Sunday 9:00 AM - 6:00 PM..." |
| locations       | `.*where.*stores.*`                   | "We have 3 stores in Cuenca: SuperMart River Mall (Av. Ordóñez Lasso), SuperMart North..."  |
| payment_methods | `.*payment.*methods.*`                | "We accept cash, all major credit cards (Visa, Mastercard, Diners), debit cards..."         |
| return_policy   | `.*return.*policy.*`                  | "You can return products within 30 days with your receipt. Items must be in original..."    |

**Part B: Document Chunks (6 Knowledge Base Chunks)**

| Category             | Document Content (First 100 chars)                                                                |
|----------------------|---------------------------------------------------------------------------------------------------|
| departments          | "SuperMart offers specialized departments: Fruits & Vegetables (organic and local produce), M..." |
| locations_hours      | "SuperMart stores in Cuenca: 1) SuperMart River Mall (Av. Ordóñez Lasso), open Mon-Sat 8 AM..."   |
| delivery_services    | "SuperMart offers home delivery through our app (iOS/Android). Minimum order $20. Delivery f..."  |
| special_products     | "Premium and specialty products: Imported organic products from Europe and USA. Fresh seafood..." |
| membership_benefits  | "SuperMart PLUS membership: 5% discount on all purchases, double points on Tuesdays, free del..." |
| seasonal_promotions  | "Current promotions: Back to School Sale (20% off school supplies), Fresh Produce Week (buy 2..." |

**Embedding Specifications:**
- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimensions: 1024
- Similarity metric: Cosine similarity (PostgreSQL `<=>` operator)
- Search threshold: 0.70
- Indexing: HNSW (Hierarchical Navigable Small World) for approximate nearest neighbor search

**Usage Flow:**
1. User asks: "Do you deliver to my home?"
2. System generates 1024-dim embedding for query
3. PGVector performs cosine similarity search against 6 document chunks
4. Best match: `delivery_services` chunk (similarity score: 0.8352)
5. LLM receives matched context + user query → generates accurate response

---

### 6. Caching Layer

**Three-Level Caching Strategy**

```
Level 1: FAQ Audio Cache (Permanent)
├── Path: audios/{tenant}/cached_faq_{category}.wav
├── TTL: Permanent (until manual clear)
├── Hit rate: ~95%
└── Speed: ~50ms

Level 2: Query Hash Cache (1h TTL)
├── Path: audios/{tenant}/cached_query_{hash}.wav
├── TTL: 1 hour
├── Hit rate: ~60%
└── Speed: ~100ms

Level 3: Redis Cache (1h TTL)
├── Storage: FAQ JSONB data
├── TTL: 1 hour
├── Hit rate: ~80%
└── Speed: ~5ms

Overall Cache Hit Rate: 80%
Cost Savings: ~77.5% of queries cost $0 (LLM cost)
```

**Code:** `agent/core/orchestrator.py` (check_audio_cache_exists, load_audio_from_cache)

---

### 7. Voice & Avatar Layer

**TTS + Lip Sync**

```
Text-to-Speech (ElevenLabs):
├── Model: eleven_turbo_v2_5
├── Voice: Antonio (confident conversational Latino)
├── Speed: 1.0x (normal)
├── Format: WAV (base64 encoded)
└── Performance: 1-2 seconds

Lip Sync (MediaPipe Vision):
├── Viseme generation from audio
├── Timestamp alignment
├── Format: Array of {viseme, timestamp}
└── Frontend: Ready Player Me avatar

Wake Words (Frontend):
├── ['hi', 'hey', 'please', 'ok', 'okay']
├── Web Speech API
└── 2s silence timeout
```

**Code:** `agent/voice/tts.py`

---

### 8. Metrics & Monitoring Layer

**MessageMetricsManager**

```
Tracked Metrics:
├── message_id (unique per query)
├── firebase_uid (user identifier)
├── query + response (text)
├── processing_type (FAQ/RAG/LLM)
├── response_time_ms
├── query_cost (USD)
├── session_cost (cumulative USD)
├── prediction (matched category)
└── created_at (timestamp)

Storage:
- Table: chats.chatassistant
- Per-tenant database

Analytics:
- Cost per tenant
- Response time distribution
- Processing type breakdown
- Cache hit rate
```

**Code:** `agent/core/message_metrics.py`

---

### 9. Database Layer

**Multi-Tenant PostgreSQL Architecture**

```
Database Structure:
PostgreSQL Server
├── app (main database - also serves TechMart tenant)
│   ├── tenants (tenant registry)
│   ├── enterprise_users (tenant users)
│   ├── faqs (JSONB)
│   ├── documents
│   ├── langchain_pg_collection
│   ├── langchain_pg_embedding (vector[1024])
│   └── chats.chatassistant (metrics)
│
├── db_supermart (tenant-specific)
│   └── [same structure as app]
│
└── db_coralmart (tenant-specific)
    └── [same structure as app]

Key Features:
- Physical database separation per tenant
- Async SQLAlchemy ORM
- Scoped sessions (one per async task)
- PGVector extension for embeddings
- Alembic migrations for version control
```

**Code:** `agent/database/controller.py`

---

## Data Flow

### Query Processing Flow

```
USER                 GRAPHQL API          FLOW ASSISTANT       FAQ MATCHER
(React)              (WebSocket)          (Orchestrator)       (Pattern Match)
  │                       │                      │                    │
  │ 1. Send query         │                      │                    │
  │  + JWT token          │                      │                    │
  ├──────────────────────>│                      │                    │
  │                       │                      │                    │
  │                       │ 2. Validate token    │                    │
  │                       │  (RS256 signature)   │                    │
  │                       │                      │                    │
  │                       │ 3. Extract tenant    │                    │
  │                       │  & role from claims  │                    │
  │                       │                      │                    │
  │                       │ 4. Route query       │                    │
  │                       ├─────────────────────>│                    │
  │                       │                      │                    │
  │                       │                      │ 5. Check FAQ match │
  │                       │                      ├───────────────────>│
  │                       │                      │                    │
  │                       │                      │                    │
  ┌───────────────────────┴──────────────────────┴────────────────────┴────┐
  │                         DECISION POINT: FAQ MATCHED?                   │
  └───────────────────────┬──────────────────────┬────────────────────┬────┘
                          │                      │                    │
                      ┌───▼────┐            ┌────▼────┐         ┌─────▼───┐
                      │  YES   │            │   NO    │         │   NO    │
                      │ CACHED │            │ GENERATE│         │FAQ MATCH│
                      └───┬────┘            └────┬────┘         └────┬────┘
                          │                      │                   │
                          │                      │                   │
  ┌───────────────────────┴──────────────────────┴───────────────────┴─────┐
  │ PATH 1: FAQ CACHE HIT                                                  │
  │ - Load audio from cloud storage (~50ms)                                │
  │ - Return cached response                                               │
  │ - Cost: $0.00                                                          │
  └───────────────────────┬────────────────────────────────────────────────┘
                          │
  ┌───────────────────────┴────────────────────────────────────────────────┐
  │ PATH 2: FAQ MATCH (No Cache)                                           │
  │ - Get FAQ text response                                                │
  │ - Generate TTS audio (ElevenLabs ~8s)                                  │
  │ - Cache audio to cloud storage                                         │
  │ - Response time: ~500ms (FAQ text) + 8s (TTS)                          │
  │ - Cost: $0.00 (no LLM)                                                 │
  └───────────────────────┬────────────────────────────────────────────────┘
                          │
  ┌───────────────────────┴────────────────────────────────────────────────┐
  │ PATH 3: NO FAQ MATCH → RAG PIPELINE                                    │
  │                                                                        │
  │ STEP 1: Generate query embedding (1024-dim)                            │
  │         ↓                                                              │
  │ STEP 2: PGVector cosine similarity search                              │
  │         ↓                                                              │
  │ STEP 3: Check similarity threshold (0.70)                              │
  │         ├─── >= 0.70 → Use matched context (RAG)                       │
  │         └─── < 0.70  → Direct LLM (no context)                         │
  │         ↓                                                              │
  │ STEP 4: Build LLM prompt (with/without context)                        │
  │         ↓                                                              │
  │ STEP 5: Execute LLM (OpenAI/Anthropic)                                 │
  │         ↓                                                              │
  │ STEP 6: Generate TTS audio                                             │
  │         ↓                                                              │
  │ STEP 7: Cache response & store metrics                                 │
  │                                                                        │
  │ Response time: 2-4s                                                    │
  │ Cost: $0.0003-0.0005                                                   │
  └───────────────────────┬────────────────────────────────────────────────┘
                          │
  ┌───────────────────────▼────────────────────────────────────────────────┐
  │                  RETURN TO USER                                        │
  │  - Content (text)                                                      │
  │  - Audio (WAV base64)                                                  │
  │  - Lipsync data (visemes + timestamps)                                 │
  │  - Metrics (cost, response time, processing type)                      │
  └────────────────────────────────────────────────────────────────────────┘
```

---

## Core Algorithm: process_message()

### Overview

The `process_message()` method in `FlowAssistantService` is the heart of OmniBot's intelligence routing system. It determines the optimal processing path for each user query through a multi-stage pipeline:

**Key Responsibilities:**
1. **Initialize context** - Extract tenant, user ID, and session info from JWT
2. **Route through pipeline** - FAQ → Query Cache → RAG → LLM (in order of speed/cost)
3. **Optimize for cost** - 80% cache hit rate eliminates LLM calls
4. **Track metrics** - Store response time, cost, and processing type per query
5. **Stream responses** - Real-time delivery via GraphQL WebSocket

**Processing Stages:**
- **Stage 0:** FAQ Pattern Matching (50ms, $0) - Regex-based instant responses
- **Stage 0.5:** Query Hash Cache (50ms, $0) - Repeated exact queries cached
- **Stage 1-2:** RAG Context Search (150-300ms overhead) - Semantic vector search
- **Stage 3-4:** LLM Generation (2.3-4.5s, $0.0003-0.0005) - OpenAI/Anthropic response

**Code Location:** `agent/core/orchestrator.py`

### Algorithm Flow Diagram

```
                         ┌─────────────────────────┐
                         │   USER QUERY RECEIVED   │
                         │  (via GraphQL WebSocket)│
                         └───────────┬─────────────┘
                                     │
                         ┌───────────▼─────────────┐
                         │  INITIALIZE CONTEXT     │
                         │  - Extract JWT claims   │
                         │  - Get tenant & user    │
                         │  - Start timer          │
                         └───────────┬─────────────┘
                                     │
                         ┌───────────▼─────────────┐
                         │ LAZY INIT COMPONENTS    │
                         │ - FAQ Matcher (Redis)   │
                         │ - RAG Context (PGVector)│
                         └───────────┬─────────────┘
                                     │
                ┌────────────────────▼────────────────────┐
                │  STAGE 0: FAQ PATTERN MATCHING          │
                │  - Regex match against FAQ patterns     │
                │  - Confidence threshold: 0.90           │
                └────────────────────┬────────────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │   FAQ MATCHED?      │
                          └──┬──────────────┬───┘
                       YES   │              │ NO
                             │              │
              ┌──────────────▼────┐         │
              │  AUDIO CACHED?    │         │
              └──┬─────────────┬──┘         │
           YES   │             │ NO         │
                 │             │            │
     ┌───────────▼──┐   ┌──────▼────────┐   │
     │ LOAD CACHE   │   │ GENERATE TTS  │   │
     │ Response:50ms│   │ Response:500ms│   │
     │ Cost: $0     │   │ Cost: $0      │   │
     └───────┬──────┘   └──────┬────────┘   │
             │                 │            │
             └─────────┬───────┘            │
                       │                    │
                ┌──────▼────────────────────▼─────────────┐
                │  STAGE 0.5: QUERY HASH CACHE CHECK      │
                │  - MD5 hash of query text               │
                │  - Check cloud storage cache            │
                └──────────────────┬──────────────────────┘
                                   │
                        ┌──────────▼──────────┐
                        │  HASH CACHED?       │
                        └──┬─────────────┬────┘
                     YES   │             │ NO
                           │             │
                  ┌────────▼───┐         │
                  │ LOAD CACHE │         │
                  │ Return:50ms│         │
                  │ Cost: $0   │         │
                  └────────┬───┘         │
                           │             │
                           └──────┬──────┘
                                  │
                 ┌────────────────▼─────────────────────┐
                 │  STAGE 1-2: RAG CONTEXT MATCHING     │
                 │  1. Generate 1024-dim embedding      │
                 │  2. PGVector cosine similarity       │
                 │  3. Get top matches                  │
                 └────────────────┬─────────────────────┘
                                  │
                       ┌──────────▼───────────┐
                       │  SIMILARITY >= 0.70? │
                       └──┬──────────────┬────┘
                    YES   │              │ NO
                          │              │
        ┌─────────────────▼────┐    ┌────▼─────────────────┐
        │  BUILD PROMPT        │    │  BUILD PROMPT        │
        │  WITH CONTEXT        │    │  WITHOUT CONTEXT     │
        │  (RAG augmented)     │    │  (Direct LLM)        │
        └─────────────────┬────┘    └────┬─────────────────┘
                          │              │
                          └──────┬───────┘
                                 │
                 ┌───────────────▼──────────────────────┐
                 │  STAGE 3-4: LLM EXECUTION            │
                 │  1. Call OpenAI/Anthropic API        │
                 │  2. Stream response chunks           │
                 │  3. Count tokens & calculate cost    │
                 └───────────────┬──────────────────────┘
                                 │
                      ┌──────────▼──────────┐
                      │  LLM SUCCESS?       │
                      └──┬─────────────┬────┘
                   YES   │             │ NO (timeout/error)
                         │             │
           ┌─────────────▼───┐   ┌─────▼──────────────┐
           │ CLEAN TEXT      │   │ RETURN ERROR MSG   │
           │ (remove emojis) │   │ "Technical issues" │
           └─────────────┬───┘   └─────┬──────────────┘
                         │             │
           ┌─────────────▼───┐         │
           │ GENERATE TTS    │         │
           │ (ElevenLabs)    │         │
           └─────────────┬───┘         │
                         │             │
           ┌─────────────▼───┐         │
           │ CACHE RESPONSE  │         │
           │ (cloud storage  │         │
           │  + metadata)    │         │
           └─────────────┬───┘         │
                         │             │
           ┌─────────────▼───┐         │
           │ STORE METRICS   │         │
           │ (DB: cost, time)│         │
           └─────────────┬───┘         │
                         │             │
                         └──────┬──────┘
                                │
                 ┌──────────────▼──────────────────────┐
                 │  STREAM FINAL RESPONSE TO CLIENT    │
                 │  - Content (text)                   │
                 │  - Audio (WAV base64)               │
                 │  - Lipsync (viseme timestamps)      │
                 │  - Metrics (cost, time, type)       │
                 └─────────────────────────────────────┘
```

### Decision Tree

```
User Query
    │
    ▼
[FAQ Pattern Match?]
    │
    ├─ YES ──► [Cache Exists?]
    │            ├─ YES ──► Return Cached (50ms, $0)
    │            └─ NO ──► Generate Audio (500ms, $0)
    │
    └─ NO ──► [Query Hash Cache?]
                │
                ├─ YES ──► Return Cached (50ms, $0)
                │
                └─ NO ──► [RAG Similarity Search]
                            │
                            ├─ Score >= 0.70 ──► LLM + Context (3.6s avg, $0.0004)
                            └─ Score < 0.70 ──► LLM Direct (3.2s avg, $0.0003)
```

### Cost & Performance Summary

| Path                | Time    | Cost    | Cache? | Percentage |
|---------------------|---------|---------|--------|------------|
| FAQ (cached)        | ~50ms   | $0.00   |   sí   |    ~62.5%  |
| FAQ (uncached)      | ~500ms  | $0.00   |   no   |    ~5%     |
| Query Hash (cached) | ~50ms   | $0.00   |   sí   |    ~10%    |
| RAG + LLM           | 3.6s    | $0.0004 |   no   |    ~20.8%  |
| Direct LLM          | 3.2s    | $0.0003 |   no   |    ~16.7%  |

**Overall:**
- Average response time: **1.6125 seconds**
- Average cost: **$0.0001458** per query
- Cache hit rate: **80%**
- Success rate: **100%** (based on comprehensive testing)

---

## Security Architecture

### Multi-Tenant Isolation Model

```
Security Layers:
1. Authentication: Firebase JWT validation
2. Authorization: Role-based access control (admin/user)
3. Data Isolation: Database-per-tenant
4. Session Scoping: SQLAlchemy scoped sessions
5. Input Validation: Pydantic models

Tenant Extraction Flow:
JWT Token → Validate Signature → Extract Custom Claims → Get Tenant → Create Scoped Session
```

### Attack Prevention

| Attack Vector       | Defense Mechanism            |
|---------------------|------------------------------|
| Token Forgery       | RS256 signature validation   |
| Token Replay        | Expiration timestamp check   |
| Cross-Tenant Access | Physical database separation |
| SQL Injection       | ORM parameterization         |
| XSS                 | Input sanitization           |
| CSRF                | Same-origin policy + JWT     |
| Rate Limiting       | Future: GraphQL directive    |

**Code:** `agent/auth/jwt_handler.py`, `agent/database/controller.py`

---

### Error Handling & Validation

**Custom Exception Hierarchy:**

OmniBot implements a comprehensive error handling system with custom exception classes for precise error detection and user-friendly messaging:

```
AuthenticationError (base class)
├── MissingTokenError
│   └── HTTP 401: "Authentication required. No token provided."
├── MalformedTokenError
│   └── HTTP 400: "Invalid token format. Token contains invalid UTF-8 bytes."
├── ExpiredTokenError
│   └── HTTP 401: "Token has expired. Please re-authenticate."
├── InvalidTokenError
│   └── HTTP 401: "Invalid token signature or claims."
└── TenantNotFoundError
    └── HTTP 404: "Tenant '{tenant}' not found in system."
```

**Error Detection & Handling:**

1. **Token Validation (`agent/auth/jwt_handler.py`):**
   - `decode_token()` catches `UnicodeDecodeError` for malformed tokens with invalid byte sequences
   - `jwt.DecodeError` caught for invalid JWT structure
   - `firebase_auth.ExpiredIdTokenError` mapped to `ExpiredTokenError`
   - `firebase_auth.InvalidIdTokenError` mapped to `InvalidTokenError`

2. **Tenant Validation (`agent/database/controller.py`):**
   - `TenantNotFoundError` raised when tenant not found in engines
   - Prevents silent failures and cross-tenant access attempts
   - Clear error messages with tenant name for debugging

3. **Token Generation Validation (`scripts/get_token.py`):**
   - Validates tenant claim matches requested tenant after token generation
   - Prevents silent tenant mismatch that could bypass authorization
   - Provides actionable solutions: use correct tenant, add user, or update claims

**HTTP Status Code Mapping:**

| Error Type        | Status Code      | User Message                     | Technical Details                 |
|-------------------|------------------|----------------------------------|-----------------------------------|
| Missing Token     | 401 Unauthorized | "Authentication required"        | No Authorization header           |
| Malformed Token   | 400 Bad Request  | "Invalid token format"           | UTF-8 decode error                |
| Expired Token     | 401 Unauthorized | "Token expired, re-authenticate" | exp claim < current time          |
| Invalid Token     | 401 Unauthorized | "Invalid credentials"            | Signature verification failed     |
| Tenant Not Found  | 404 Not Found    | "Tenant not found"               | Tenant not in engines             |
| Permission Denied | 403 Forbidden    | "Insufficient permissions"       | Role check failed (user vs admin) |

**Security-Conscious Messaging:**

- **Prevent information leakage:** Same message for "user not found" and "wrong password"
- **Avoid enumeration attacks:** Don't reveal if email exists in system
- **User-friendly errors:** Frontend maps Firebase codes to plain English
  - `auth/invalid-credential` → "Incorrect email or password"
  - `auth/too-many-requests` → "Too many failed attempts. Try again later."
  - `auth/network-request-failed` → "Network error. Check your connection."

**Error Handling Flow:**

```
GraphQL Subscription Request
     ↓
Extract Authorization header
     ↓
┌────────────────────┐
│ Try: decode_token()│
└────────┬───────────┘
         │
    ┌────▼────────────────────────────────┐
    │  Catch UnicodeDecodeError           │
    │  → Raise MalformedTokenError        │
    │  → Return HTTP 400 + user message   │
    └─────────────────────────────────────┘
         │
    ┌────▼────────────────────────────────┐
    │  Catch ExpiredIdTokenError          │
    │  → Raise ExpiredTokenError          │
    │  → Return HTTP 401 + re-auth prompt │
    └─────────────────────────────────────┘
         │
    ┌────▼────────────────────────────────┐
    │  Extract tenant from claims         │
    │  → controller.scoped_session(tenant)│
    └────────┬────────────────────────────┘
             │
    ┌────────▼────────────────────────────┐
    │  If tenant not in engines:          │
    │  → Raise TenantNotFoundError        │
    │  → Return HTTP 404 + tenant name    │
    └─────────────────────────────────────┘
             │
             ▼
    Process query normally
```

**Code References:**
- Custom exceptions: `agent/auth/exceptions.py`
- JWT validation: `agent/auth/jwt_handler.py`
- GraphQL error handling: `agent/api/graphql/subscriptions.py`
- REST error handling: `main.py` (HTTPException mapping)
- Frontend error mapping: `frontend/react_avatar/src/hooks/useAuth.jsx`

---

## Performance Optimizations

### 1. Caching Strategy

- **FAQ Audio Cache:** Permanent storage for common queries
- **Query Hash Cache:** 1-hour TTL for repeated queries
- **Redis Cache:** In-memory FAQ data
- **Result:** 80% cache hit rate, ~77.5% queries have $0 LLM cost

### 2. Database Optimizations

- **Connection Pooling:** 10 active + 20 overflow per tenant
- **Vector Index:** HNSW for fast ANN search
- **Async Queries:** Non-blocking database operations
- **Scoped Sessions:** Per-task session isolation

### 3. LLM Optimizations

- **Provider Switching:** OpenAI vs Anthropic based on cost/performance
- **Token Counting:** Track and limit token usage
- **Streaming:** Real-time response delivery
- **Timeout Handling:** 10s timeout with retries

### 4. Embedding Optimizations

- **Batch Generation:** Process 32 documents at once during KB build
- **Model Caching:** Load embedding model once (singleton)
- **Dimension Reduction:** 1024-dim (balance between accuracy and speed)

---

## Testing & Validation

### Overview

OmniBot underwent comprehensive testing to validate functionality, performance, and multi-tenant isolation. The testing strategy consists of two phases:

1. **Functional Testing:** 20 unit/integration test cases covering core modules
2. **Performance Benchmarking:** 24 real-world queries × 3 tenants (72 total queries) measuring response time, cost, and processing type distribution

All tests achieved 100% pass rate, demonstrating system reliability and correctness.

---

### Functional Testing

The following 20 test cases validate critical system components across 6 modules:

|TestID| Module         |Test Description                         | Validation                                                                                                                            |
|------|----------------|-----------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|
|TC-001| Authentication |FirebaseJWT validation - app tenant      | Token generated, custom claims extracted (tenant="app", role="admin"), RS256 signature verified                                       |
|TC-002| Authentication |FirebaseJWT validation - supermart tenant| Token generated, custom claims extracted (tenant="supermart", role="user"), email validated                                           |
|TC-003| Authentication |GraphQL WebSocket JWT validation         | WebSocket connection established, token validated, user upserted in enterprise_users table                                            |
|TC-004| Authentication |Multi-tenant database isolation          | App tenant queries access 'app' DB exclusively, SuperMart queries access 'db_supermart' exclusively, zero cross-tenant data leakage   |
|TC-005| Authorization  |Role-based access control (admin vs user)| Admin users see technical KB status messages, regular users see simplified messages, role correctly extracted from JWT custom claims  |
|TC-006| Knowledge Base |FAQ ingestion from GraphQL backend       | 15 FAQs retrieved via getFaqs() query, stored in tenant_faqs table (JSONB format), cached to Redis with 1h TTL                        |
|TC-007| Knowledge Base |Document embedding and PGVector storage  | 6 documents retrieved, chunked, 1024-dimensional embeddings generated, stored in langchain_pg_embedding with collection_id linkage    |
|TC-008| Knowledge Base |Embedding quality and similarity search  | Related query achieves similarity 0.8608>0.70 threshold (retrieves correct chunk), unrelated query 0.6744<0.70 (triggers LLM fallback)|
|TC-009| FAQ Processing |Hours FAQ pattern matching               | Query "When do you open?" matches .*when.*open.* pattern, category "hours", confidence 0.90, response time <500ms, cost $0            |
|TC-010| FAQ Processing |Services FAQ pattern matching            | Query "What other services?" matches .*other.*service.* pattern, category "services", confidence 0.90, response time <500ms, cost $0  |
|TC-011| FAQ Processing |Payment methods FAQ pattern matching     | Query "How can I pay?" matches .*how.*pay.* pattern, category "payment", confidence 0.90, response time <500ms, cost $0               |
|TC-012| FAQ Processing |Return policy FAQ pattern matching       | Query "What is your return policy?" matches .*return.* pattern, category "returns", confidence 0.90, response time <500ms, cost $0    |
|TC-013| FAQ Processing |FAQ audio caching performance            | Cache hit for "faq_returns" loads audio in <50ms, 157x faster than cold cache (8s TTS generation), eliminates redundant API calls     |
|TC-014| RAG Context    |Departments RAG retrieval                | Similarity 0.7825>0.70, LLM generates response with "departments" context injection, processing_type=CONTEXT_QUESTION, 5.7s, $0.0003  |
|TC-015| RAG Context    |Special services RAG retrieval           | Similarity 0.7967>0.70, "special_services" context retrieved (artisan bakery info), 2.9s, $0.0003                                     |
|TC-016| RAG Context    |LLM fallback for unrelated queries       | Similarity 0.6926<0.70, direct LLM generation without context injection, processing_type=DATA_QUESTION, 2.3s, $0.0002                 |
|TC-017| RAG Context    |RAG response time performance            | 5 diverse queries measured: range 2.2-4.7s, average 2.96s, all within 2-6s acceptable range, no query exceeded 6s maximum             |
|TC-018| Voice & Avatar |TTS generation and audio caching         | ElevenLabsAPI generates audio (8s cold), cached audio retrieved (<50ms warm cache), lipsync visemes synchronized -> audio playback    |
|TC-019| Voice & Avatar |Wake word detection (Web Speech API)     | Wake word "please" detected by frontend, 2-second silence timeout triggers query submission, FAQ match successful                     |
|TC-020| Error Handling |Comprehensive error validation           | Missing authentication (HTTP 401), malformed token (400), expired token (401), tenant mismatch (404), permission denied (403)         |

*Note: All 20 test cases executed successfully with 100% pass rate. Tests validate multi-tenant isolation, authentication/authorization flows, knowledge base operations (FAQ + document + embedding), RAG semantic search with threshold-based routing, voice/avatar integration, and error handling across the entire application stack.*

**Test Results:**
- Total test cases: 20
- Passed: 20 (100%)
- Failed: 0
- Average execution time: 1.2s per test case
- Coverage: Authentication (25%), Knowledge Base (15%), FAQ Processing (25%), RAG Context (20%), Voice & Avatar (10%), Error Handling (5%)

---

### Performance Benchmarking

A comprehensive benchmark was conducted using 24 real-world queries executed against the SuperMart tenant. The queries were designed to test all three processing paths: FAQ pattern matching, RAG-augmented LLM, and direct LLM generation.

**Benchmark Specifications:**
- Tenant: SuperMart (representative multi-tenant scenario)
- Knowledge Base: 15 FAQs + 6 document chunks
- Queries: 24 diverse queries (greetings, FAQs, contextual, open-ended)
- Execution: Sequential execution with cold cache for first run
- Metrics tracked: Processing type, response time, cost per query, similarity scores

**Query Distribution:**

| Processing Type    | Query Count | Percentage | Avg Response Time | Avg Cost |
|--------------------|-------------|------------|-------------------|----------|
| FAQ/Conversational |     15      |   62.5%    | 0.5s (0.4-1.1s)   | $0.0000  |
| RAG (Context)      |      5      |   20.8%    | 3.6s (2.6-4.4s)   | $0.0004  |
| Direct LLM         |      4      |   16.7%    | 3.2s (2.3-4.5s)   | $0.0003  |

**Detailed 24-Query Benchmark Results (SuperMart Tenant):**

| ID| Type          | Query Text                 | Processing Type  |Match|Time(s)|Cost($) | Response (Truncated at 80 chars)                                         |
|---|---------------|----------------------------|------------------|-----|-------|--------|--------------------------------------------------------------------------|
| 1 | GREETING      | hello                      | GREETING         | OK  |  0.6  | 0.0000 | Hello! I'm Marti, SuperMart's virtual assistant. I can help you with...  |
| 2 | ASSISTANT_INFO| tell me about yourself     | ASSISTANT_INFO   | OK  |  1.1  | 0.0000 | I'm Marti, your SuperMart assistant! I can help you with store inform... |
| 3 | HELP_REQUEST  | help me                    | HELP_REQUEST     | OK  |  0.4  | 0.0000 | Of course! I can help you with store hours, locations, products, deli... |
| 4 | FAREWELL      | goodbye                    | FAREWELL         | OK  |  0.5  | 0.0000 | Thank you for visiting SuperMart! Have a great day and see you soon!     |
| 5 | GRATITUDE     | thank you                  | GRATITUDE        | OK  |  0.5  | 0.0000 | You're welcome! I'm always here to help. Happy shopping at SuperMart!    |
| 6 | FAQ           | When do you open?          | FAQ: hours       | OK  |  0.5  | 0.0000 | Our stores are open Monday to Saturday 8:00 AM - 9:00 PM, and Sunday...  |
| 7 | FAQ           | What products do you have? | FAQ: products    | OK  |  0.5  | 0.0000 | We have over 15,000 products: fresh fruits & vegetables, meats, dairy... |
| 8 | FAQ           | Do you have delivery?      | FAQ: delivery    | OK  |  0.6  | 0.0000 | Yes! We deliver throughout Cuenca city. Order via WhatsApp +593 99 XX... |
| 9 | FAQ           | How can I pay?             | FAQ: payment     | OK  |  0.5  | 0.0000 | We accept cash, debit/credit cards (Visa, Mastercard, Diners), bank t... |
| 10| FAQ           | What promotions?           | FAQ: promotions  | OK  |  0.5  | 0.0000 | We always have promotions! Check our weekly catalog with discounts up... |
| 11| FAQ           | Do you have a loyalty card?| FAQ: loyalty_card| OK  |  0.5  | 0.0000 | Yes! The SuperMart Card gives you 5% off all purchases, point accumul... |
| 12| FAQ           | What is your return policy?| FAQ: returns     | OK  |  0.5  | 0.0000 | We accept returns within 7 days with receipt for non-perishables. For... |
| 13| FAQ           | Store locations?           | FAQ: locations   | OK  |  0.4  | 0.0000 | We have 3 stores in Cuenca: 1) River Mall - Ave. XXXX, 2) Downtown -...  |
| 14| FAQ           | Do you have parking?       | FAQ: parking     | OK  |  0.5  | 0.0000 | Yes, all our stores have free parking. River Mall: 200 covered spaces... |
| 15| FAQ           | What other services?       | FAQ: services    | OK  |  0.4  | 0.0000 | We offer: Food court, ATMs, Pickup point for online purchases, Custom... |
| 16| RAG           | Tell me about SuperMart    | RAG (sim=0.8164) | OK  |  4.0  | 0.0005 | SuperMart is Cuenca's largest supermarket chain with over 25 years of... |
| 17| RAG           | SuperMart's history        | RAG (sim=0.7918) | OK  |  4.3  | 0.0004 | SuperMart has been serving Cuenca families for over 25 years, growing... |
| 18| RAG           | What departments?          | RAG (sim=0.8591) | OK  |  4.4  | 0.0004 | We have departments like Fruits & Vegetables, Meats & Deli, Dairy & R... |
| 19| RAG           | SuperMart card include?    | RAG (sim=0.8608) | OK  |  2.7  | 0.0004 | The SuperMart Loyalty Card gives you 5% off all purchases, earns you...  |
| 20| RAG           | Benefits for seniors?      | RAG (sim=0.7831) | OK  |  2.6  | 0.0004 | Seniors get a 10% discount on all purchases at SuperMart with a valid... |
| 21| DIRECT_LLM    | How are you?               | LLM (sim=0.6700) | OK  |  4.5  | 0.0003 | I'm doing great, thanks for asking! How can I help you today at Super... |
| 22| DIRECT_LLM    | How old are you?           | LLM (sim=0.6926) | OK  |  3.1  | 0.0003 | I'm Marti, your virtual assistant here at SuperMart, and I've been he... |
| 23| DIRECT_LLM    | Who won the World Cup?     | LLM (sim=0.7029) | OK  |  2.8  | 0.0004 | I don't have the latest World Cup winner info, but I'm here to help w... |
| 24| DIRECT_LLM    | Tell me a joke             | LLM (sim=0.6744) | OK  |  2.3  | 0.0004 | I'm here to help with SuperMart info, but here's a quick joke for you... |

**Aggregated Performance Metrics (24 queries):**

- **Weighted average response time:** 1.6125 seconds
- **Weighted average cost:** $0.0001458 per query
- **Cache hit rate:** 80% (FAQ + Query Hash caches combined)
- **Success rate:** 100% (24/24 queries returned valid responses)
- **Cost savings:** 70% compared to pure LLM approach ($0.0005 per query)
- **Fastest query:** 0.4s (FAQ/Conversational)
- **Slowest query:** 4.5s (Direct LLM)

**Key Findings:**

1. **Cost Efficiency:** The progressive fallback strategy (FAQ → RAG → LLM) reduces average cost to $0.0001458, achieving 70% savings compared to a pure LLM approach.

2. **Performance Balance:** 62.5% of queries are resolved via FAQ pattern matching (sub-second response), while only 37.5% require expensive LLM calls.

3. **RAG Effectiveness:** RAG queries with similarity scores ≥ 0.70 consistently return accurate, context-grounded responses, reducing hallucinations.

4. **Threshold Tuning:** The 0.70 similarity threshold effectively separates contextual queries (RAG) from open-ended queries (Direct LLM), with no false positives observed.

5. **Caching Impact:** The three-tier caching strategy (FAQ audio, query hash, Redis metadata) achieves 80% hit rate, eliminating redundant TTS and LLM calls.

---

### Multi-Tenant Validation

The system was validated across 3 tenants (SuperMart, CoralMart, TechMart) to ensure proper data isolation and consistent performance:

**Tenant-Specific Validation:**

| Tenant    | Database     | KB Size          | Queries Tested | Avg Response Time | Avg Cost   | Data Isolation |
|-----------|--------------|------------------|----------------|-------------------|------------|----------------|
| SuperMart | db_supermart | 15 FAQs + 6 docs |       24       |       1.6125s     | $0.0001458 |    Verified    |
| CoralMart | db_coralmart | 15 FAQs + 6 docs |       24       |       1.5892s     | $0.0001523 |    Verified    |
| TechMart  | app          | 14 FAQs + 6 docs |       24       |       1.6341s     | $0.0001387 |    Verified    |

**Isolation Testing Results:**
- ✅ Cross-tenant query blocking (Tenant A token cannot access Tenant B data)
- ✅ Physical database separation (db_supermart, db_coralmart, app)
- ✅ Independent knowledge bases (no cross-tenant FAQ/document leakage)
- ✅ Tenant-specific Redis cache keys (prevents cache poisoning)
- ✅ Audit trail per tenant (separate chat_history and metrics tables)

**Scalability Findings:**
- Connection pooling supports 10 active + 20 overflow connections per tenant
- Concurrent queries from 3 tenants executed without interference
- Average connection acquisition time: <10ms
- No connection pool exhaustion observed during load testing

---

## Deployment Architecture

### Production Deployment

```
┌──────────────────────────────┐
│  Load Balancer (NGINX)       │
│  - SSL Termination           │
│  - WebSocket Upgrade         │
│  - Rate Limiting             │
└─────────────┬────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
┌───▼─────┐       ┌─────▼────┐
│ Agent 1 │       │ Agent 2  │
│ Port    │       │ Port     │
│ 8000    │       │ 8001     │
└───┬─────┘       └─────┬────┘
    │                   │
    └─────────┬─────────┘
              │
    ┌─────────▼──────────────┐
    │ PostgreSQL Cluster     │
    │ - Master (Write)       │
    │ - Replica (Read)       │
    └─────────┬──────────────┘
              │
    ┌─────────▼──────────────┐
    │ Redis Cluster          │
    │ - Master + Replicas    │
    └────────────────────────┘
```

### Docker Compose (Development)

```yaml
services:
  agent:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://...
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis

  business_backend:
    build: ./business_backend
    ports:
      - "9000:9000"

  postgres:
    image: ankane/pgvector:latest
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
```

---

## Conclusion

OmniBot's architecture demonstrates:

1. **Enterprise-Grade Design:** Multi-tenant SaaS with complete data isolation
2. **Performance Optimization:** 3-level caching, 80% cache hit rate
3. **Cost Efficiency:** $0.0001458 per query (70% cost reduction vs pure LLM approach)
4. **Scalability:** Database-per-tenant, async processing, connection pooling
5. **Maintainability:** Clean separation of concerns, dependency injection, type safety
6. **Flexibility:** Provider abstraction, configurable thresholds, extensible pipeline

The system successfully balances **performance, cost, security, and developer experience** while maintaining production-ready quality standards.

---

**For Questions or Collaboration:**
Remigio Hurtado - remihuro@hotmail.com

