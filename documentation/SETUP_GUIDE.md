# OmniBot - Complete Setup and Usage Guide

## 📋 Table of Contents

1. [Architecture Overview](#1-architecture-overview)
   - 1.1. [Enterprise Integration Model](#11-enterprise-integration-model)
   - 1.2. [Service Architecture](#12-service-architecture-this-repository)
   - 1.3. [GraphQL Integration Contract](#13-graphql-integration-contract)
   - 1.4. [Company Data Sources](#14-company-data-sources-flexible)
   - 1.5. [Environment Configuration](#15-environment-configuration)
2. [Onboarding a New Company](#2-onboarding-a-new-company)
3. [Starting the Services](#3-starting-the-services)
4. [Complete Initial Setup (From Scratch)](#4-complete-initial-setup-from-scratch)
5. [Create New Tenant](#5-create-new-tenant)
6. [Update Existing Tenant Data](#6-update-existing-tenant-data)
7. [Frontend Usage](#7-frontend-usage)
8. [Console Usage (cURL)](#8-console-usage-curl)
9. [GraphQL Playground Usage](#9-graphql-playground-usage)
10. [Verification and Debugging](#10-verification-and-debugging)
11. [Available Scripts](#11-available-scripts)
12. [Complete Data Flow (Two-Service Architecture)](#12-complete-data-flow-two-service-architecture)
13. [Verification Checklist](#13-verification-checklist)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Architecture Overview

### 1.1. Enterprise Integration Model

**⚠️ Important Concept:**

The `business_backend` folder in this repository is a **reference implementation** showing how a company's existing backend system should expose data to OmniBot. It is **NOT part of the OmniBot product** - it simulates any company's existing infrastructure.

**OmniBot is the product that adapts to any company's backend system.**

```
┌─────────────────────────────────────────────┐
│  COMPANY'S BACKEND SYSTEM                   │
│  (Their existing infrastructure)            │
│  ⚠️ NOT part of OmniBot                     │
│                                             │
│  - MySQL/PostgreSQL/MongoDB/etc.            │
│  - Google Drive / SharePoint / Confluence   │
│  - CRM / ERP systems                        │
│  - Internal APIs                            │
│  - CSV/JSON/XML files                       │
│                                             │
│  Must expose:                               │
│  ├─ GraphQL API with:                       │
│  │  ├─ getFaqs(tenant: String!): [FAQ!]!    │
│  │  └─ getDocuments(tenant: String!): [...] │
│  └─ Future: business functions              │
└─────────────────────────────────────────────┘
                  ▲
                  │ HTTP/GraphQL
                  │ BUSINESS_BACKEND_URL
                  │
┌─────────────────┼───────────────────────────┐
│  OMNIBOT AGENT (THE PRODUCT)                │
│  :8000                                      │
│                                             │
│  - Connects to company's GraphQL endpoint   │
│  - Builds tenant-isolated KB (DB + Redis)   │
│  - Generates embeddings (PGVector)          │
│  - Serves AI chat interface                 │
│  - Handles authentication (Firebase JWT)    │
│  - Provides frontend                        │
└─────────────────────────────────────────────┘
```

**Integration Flow:**

1. **Company provides**: GraphQL API endpoint exposing FAQs and Documents
2. **OmniBot connects**: Via `BUSINESS_BACKEND_URL` environment variable
3. **Company controls**: Where data comes from (DB, Google Drive, CRM, etc.)
4. **OmniBot builds**: Tenant-isolated knowledge base with embeddings
5. **Future**: OmniBot executes company's business functions via GraphQL

### 1.2. Service Architecture (This Repository)

In this repository, you'll find **two services** to demonstrate the integration:

```
┌─────────────────────────────────┐
│  business_backend:9000          │
│  (Reference Implementation)     │
│  - Reads CSVs                   │
│  - Exposes GraphQL API          │
│  - Stateless data provider      │
└─────────────────────────────────┘
                ▲
                │ HTTP/GraphQL
                │
┌───────────────┼─────────────────┐
│  agent:8000   │                 │
│  (OmniBot Product)              │
│  - Consumes GraphQL             │
│  - Builds KB in DB + Redis      │
│  - Generates embeddings         │
│  - Serves frontend              │
└─────────────────────────────────┘
```

**What each service is:**

| Directory           | What It Is                   | Purpose                                                |
|---------------------|------------------------------|--------------------------------------------------------|
| `agent/`            | **OmniBot Product**          | The actual product that companies deploy               |
| `business_backend/` | **Reference Implementation** | Example showing how companies should expose their data |
| `frontend/`         | **OmniBot Product**          | User interface for the AI assistant                    |

### 1.3. GraphQL Integration Contract

Companies must implement a GraphQL API with these required queries:

```graphql
type Query {
  # Returns company's frequently asked questions
  # Data can come from: CRM, knowledge base, internal docs, etc.
  getFaqs(tenant: String!): [FAQ!]!

  # Returns knowledge base documents/chunks
  # Data can come from: Google Drive, Confluence, SharePoint,
  # internal documentation, product manuals, etc.
  getDocuments(tenant: String!): [Document!]!

  # Future: Execute business operations
  # executeFunction(name: String!, params: JSON): FunctionResult
}

type FAQ {
  type: String!
  patterns: String!
  response: String!
  category: String!
}

type Document {
  id: String!
  title: String!
  content: String!
  category: String!
  metadata: JSON
}
```

### 1.4. Company Data Sources (Flexible)

Companies can retrieve data from **any source** as long as they expose it via GraphQL:

**Example Integrations:**

| Data Source          | Implementation Example                                           |
|----------------------|------------------------------------------------------------------|
| **Google Drive**     | `getDocuments()` queries Google Drive API, returns file contents |
| **Confluence**       | `getDocuments()` queries Confluence API, returns pages as chunks |
| **MySQL/PostgreSQL** | Direct database queries in `getFaqs()` and `getDocuments()`      |
| **SharePoint**       | Microsoft Graph API integration                                  |
| **Salesforce CRM**   | Salesforce API for customer FAQs                                 |
| **CSV/JSON files**   | Read from disk (like reference implementation)                   |
| **NoSQL (MongoDB)**  | Query collections, transform to GraphQL types                    |
| **REST APIs**        | Aggregate data from multiple internal APIs                       |

**The key**: Companies control their data sources. OmniBot only requires the GraphQL contract to be fulfilled.

### 1.5. Environment Configuration

The `BUSINESS_BACKEND_URL` environment variable tells OmniBot where to find the company's GraphQL API:

```bash
# For local development (using reference implementation)
BUSINESS_BACKEND_URL=http://localhost:9000/graphql

# For production (company's actual backend)
BUSINESS_BACKEND_URL=https://api.company.com/omnibot/graphql
```

**Production Setup:**

When deploying OmniBot to a company:
1. Company implements GraphQL API at their infrastructure
2. Company provides the endpoint URL
3. OmniBot is configured with `BUSINESS_BACKEND_URL`
4. OmniBot connects to company's endpoint
5. Knowledge base is built from company's data

---

## 2. Onboarding a New Company

When integrating OmniBot with a new company's backend system, follow this process:

### 2.1. Company Requirements

The company must:

1. **Implement GraphQL API** with required queries: `getFaqs(tenant)` and `getDocuments(tenant)`
2. **Provide endpoint URL** for OmniBot to connect to
3. **Expose data sources** (DB, Google Drive, Confluence, CRM, etc.) through GraphQL
4. **Assign tenant identifier** (e.g., "acme_corp", "techsupport")

### 2.2. Integration Steps

**Step 1: Company implements GraphQL endpoint**

The company exposes a GraphQL API at their infrastructure with the required queries. They can use any technology (Python, Node.js, Java, Go, etc.) and any GraphQL framework.

**What the company implements:**

```
GraphQL Endpoint: https://api.company.com/omnibot/graphql

Query: getFaqs(tenant: String!)
  └─ Company retrieves FAQs from their sources
     (MySQL, CRM, knowledge base, CSV, etc.)
  └─ Returns list of FAQ objects

Query: getDocuments(tenant: String!)
  └─ Company retrieves documents from their sources
     (Google Drive, Confluence, SharePoint, etc.)
  └─ Returns list of Document objects
```

See [Section 1.3](#13-graphql-integration-contract) for the GraphQL schema specification.

**Step 2: Configure OmniBot**

Add company to `config/tenants.yaml`:

```yaml
tenants:
  - name: acme_corp
    display_name: ACME Corporation
    database: db_acme_corp
```

Set `BUSINESS_BACKEND_URL` in `.env`:

```bash
# Production: Company's actual GraphQL endpoint
BUSINESS_BACKEND_URL=https://api.acme.com/omnibot/graphql
```

**Step 3: Create tenant database and tables**

```bash
# Create PostgreSQL database
CREATE DATABASE db_acme_corp;

# Create tenant record
poetry run python -m scripts.setup_tenants_db

# Migrate table structure
poetry run python -m scripts.migrate_tenant --tenant acme_corp
```

**Step 4: Create admin users**

```bash
# Add to config/omnibot-admins.csv
email,password,tenant,role,full_name
admin@acme.com,SecurePass123!,acme_corp,admin,ACME Admin

# Create in Firebase
poetry run python -m scripts.setup_firebase_users --csv_path config/omnibot-admins.csv
```

**Step 5: Build knowledge base**

Admin logs in and clicks "Build Knowledge Base" button, which:
1. OmniBot calls `https://api.acme.com/omnibot/graphql`
2. Queries `getFaqs(tenant: "acme_corp")` and `getDocuments(tenant: "acme_corp")`
3. Receives data from company's sources (DB, Google Drive, etc.)
4. Builds tenant-isolated knowledge base with embeddings

**Step 6: Users can now chat**

End users log in with their credentials and start chatting with the AI assistant powered by their company's data.

### 2.3. Data Flow Example

```
Company's Google Drive
  └─ "Product Manual.pdf"
  └─ "FAQ Document.docx"
       ↓
Company's GraphQL endpoint
  └─ getDocuments(tenant: "acme_corp")
     └─ Reads files, chunks content
     └─ Returns as Document[] objects
          ↓
OmniBot calls endpoint
  └─ Receives documents
  └─ Saves to PostgreSQL
  └─ Generates embeddings
  └─ Stores in PGVector
       ↓
User asks: "What are the product features?"
  └─ OmniBot searches embeddings
  └─ Finds relevant chunks from manual
  └─ LLM generates answer
```

---

## 3. Starting the Services

Both services must be running for the system to work properly.

### 3.1. Terminal 1: Start business_backend

```bash
# Start business_backend on port 9000
poetry run python -m business_backend.main --port 9000
```

**Expected output:**
```
🚀 Starting Business Backend on 0.0.0.0:9000
📊 GraphiQL UI: http://localhost:9000/graphql
📖 API Docs: http://localhost:9000/docs
```

### 3.2. Terminal 2: Start agent

```bash
# Start agent on port 8000
poetry run python main.py --port 8000
```

**Expected output:**
```
🚀 Starting OmniBot Agent on 0.0.0.0:8000
📡 Using business_backend at: http://localhost:9000/graphql
```

### 3.3. Environment Configuration

Make sure your `.env.dev` or `.env` file includes:

```bash
# Business Backend URL (GraphQL endpoint)
BUSINESS_BACKEND_URL=http://localhost:9000/graphql

# Agent Database
PG_URL=postgresql+asyncpg://postgres:password@localhost:5432/app
POOLER_PG_URL=postgresql+asyncpg://postgres:password@localhost:5432/app

# Redis
REDIS_URL=redis://localhost:6381/0

# AI Providers
ANTHROPIC_API_KEY=sk-ant-your-key
OPENAI__API_KEY=sk-proj-your-key

# Firebase
FIREBASE_CREDENTIALS_PATH=config/secrets/firebase-adminsdk.json
FIREBASE_API_KEY=your-api-key
FIREBASE_PROJECT_ID=your-project
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
```

---

## 4. Complete Initial Setup (From Scratch)

This assumes you've deleted all databases and are starting from scratch.

**Important:** Make sure both services (business_backend and agent) are running before proceeding with the setup steps below. See [Section 3: Starting the Services](#3-starting-the-services).

### 4.1. Create Main Database (app)

```bash
# Create main database
createdb app

# Migrate table structure (alembic)
poetry run alembic -c alembic.chat.ini upgrade head
```

**Expected result:**
- `app` DB with tables: `tenants`, `enterprise_users`, `faqs`, `documents`, `langchain_pg_collection`, `langchain_pg_embedding`, etc.

### 4.2. Create Tenant Records

```bash
# Create records in 'tenants' table from config/tenants.yaml
poetry run python -m scripts.setup_tenants_db
```

**Expected result:**
```
✅ Created: 3
   - app
   - supermart
   - coralmart
```

### 4.3. Create Tenant Databases

```bash
# Create database for each tenant in app database
CREATE DATABASE db_coralmart;
CREATE DATABASE db_supermart;

# Migrate table structure to each tenant
poetry run python -m scripts.migrate_tenant --all
```

**Expected result:**
```
✅ Success: 2 (supermart, coralmart)
⏭️  Skipped: 1 (app - uses main DB)
```

### 4.4. Build Knowledge Base

The knowledge base is built through the `/api/build-knowledge-base` endpoint, which:
1. Agent calls business_backend's GraphQL API to fetch FAQs and Documents from CSVs
2. Agent saves FAQs and Documents to its database and Redis
3. Agent generates embeddings and stores them in PGVector

**Prerequisites:** Both business_backend (port 9000) and agent (port 8000) must be running.

**Option 1: Use the Admin UI (Recommended)**
- Log in with an admin account
- Click the "Build Knowledge Base" button in the admin panel

**Option 2: Use curl**
```bash
# Get admin JWT token first, then:
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

**Expected result:**
```
✅ app: 14 FAQs, 6 documents
✅ supermart: 15 FAQs, 6 documents
✅ coralmart: 15 FAQs, 6 documents
```

**Updated tables:**
- `faqs` (in app DB): Consolidated FAQs
- `documents` (in app DB): Context chunks

### 4.5. Create Users in Firebase

```bash
# Create users (admin and regular) from CSV
poetry run python -m scripts.setup_firebase_users --csv_path config/omnibot-admins.csv
```

**Expected result:**
```
✅ Created: admin@techmart.com (tenant: app, role: admin)
✅ Created: user@techmart.com (tenant: app, role: user)
✅ Created: admin@supermart.com (tenant: supermart, role: admin)
✅ Created: user.supermart@supermart.com.ec (tenant: supermart, role: user)
✅ Created: admin@coralmart.com (tenant: coralmart, role: admin)
... (additional users per CSV)
```

### 4.6. Build Knowledge Base (Embeddings)

**Option A: From Frontend**
1. Open `http://localhost:3000`
2. Login with `admin@techmart.com`
3. Click yellow button 🗄️ (Build Knowledge Base)
4. Repeat for each tenant

**Option B: From Console**

```bash
# 1. Get admin token
TOKEN=$(poetry run python -m scripts.get_token --tenant app | grep '"token"' | cut -d'"' -f4)

# 2. Build KB
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"

# 3. Repeat for supermart
TOKEN=$(poetry run python -m scripts.get_token --tenant supermart | grep '"token"' | cut -d'"' -f4)
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"

# 4. Repeat for coralmart
TOKEN=$(poetry run python -m scripts.get_token --tenant coralmart | grep '"token"' | cut -d'"' -f4)
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

**Expected result:**
```json
{
  "faqs_loaded": 14,
  "chunks_loaded": 6,
  "message": "Knowledge base built successfully for tenant: app"
}
```

**Updated table:**
- `langchain_pg_embedding`: 6 embeddings per tenant in collection `{tenant}_context`

### 4.7. Knowledge Base Status Verification

OmniBot includes a KB status checking system to ensure users don't encounter errors when the knowledge base hasn't been initialized.

**How It Works:**

```
1. User logs in → Frontend calls GET /api/kb-status
   ↓
2. Backend checks:
   - FAQs exist in Redis/Database
   - Embeddings collection exists in PGVector
   ↓
3. Returns status:
   - is_ready: true/false
   - Role-specific messages (admin vs user)
   ↓
4. Frontend behavior:
   - if is_ready: Enable chat, auto-send "hi"
   - if !is_ready: Show warning banner, disable inputs
```

**Check KB Status Manually:**

```bash
# Get token first
TOKEN=$(poetry run python -m scripts.get_token --tenant supermart)

# Check status
curl -X GET http://localhost:8000/api/kb-status \
  -H "Authorization: Bearer $TOKEN"
```

**Response when KB is ready:**
```json
{
  "status": "ready",
  "is_ready": true,
  "has_faqs": true,
  "has_embeddings": true,
  "message_admin": "Knowledge base is ready.",
  "message_user": "Knowledge base is ready."
}
```

**Response when KB is NOT initialized:**
```json
{
  "status": "not_initialized",
  "is_ready": false,
  "has_faqs": false,
  "has_embeddings": false,
  "message_admin": "Knowledge base not initialized. Click 'Build Knowledge Base' button to get started.",
  "message_user": "Assistant under maintenance. Please contact your administrator.",
  "admin_email": "admin@supermart.com"
}
```

**User Experience:**

Before KB is built:
- ⚠️ **Yellow warning banner** appears with role-specific message
- 🔒 **Chat inputs disabled** (text input, send button, microphone)
- ❌ **No auto-greeting** sent

After admin clicks "Build Knowledge Base":
- ✅ **KB built** (FAQs + embeddings saved)
- ✅ **Status automatically rechecked**
- ✅ **Banner disappears**
- 🟢 **Chat enabled**
- 👋 **Auto-sends "hi"** to initialize conversation

**Troubleshooting:**

If status shows `is_ready: false` after building KB:
1. Verify both services are running (business_backend:9000, agent:8000)
2. Check backend logs for errors
3. Verify database has embeddings: `SELECT COUNT(*) FROM langchain_pg_embedding;`
4. Verify Redis has FAQs: `redis-cli GET faqs:supermart`
5. Try rebuilding KB with curl command above

---

## 5. Create New Tenant

### Example: Create tenant "techsupport"

#### 5.1. Add to config/tenants.yaml

```yaml
tenants:
  # ... existing tenants ...
  - name: techsupport
    display_name: TechSupport Inc.
    database: db_techsupport
```

#### 5.2. Create PostgreSQL Database

```bash
CREATE DATABASE db_techsupport
```

#### 5.3. Create Record in tenants Table

```bash
poetry run python -m scripts.setup_tenants_db
```

**Result:**
```
✅ Created: 1
   - techsupport (generated-uuid)
⏭️  Skipped: 3 (app, supermart, coralmart already exist)
```

#### 5.4. Migrate Table Structure

```bash
poetry run python -m scripts.migrate_tenant --tenant techsupport
```

#### 5.5. Create Data CSV Files

Create folder and CSVs:

```bash
mkdir -p business_backend/data/techsupport
touch business_backend/data/techsupport/faqs.csv
touch business_backend/data/techsupport/chunks.csv
```

Edit `faqs.csv` with structure:
```csv
type,patterns,response,category
greeting,"^(hi|hello).*","Welcome to TechSupport!",greeting
assistant_info,".*who are you.*","I'm TechSupport assistant!",assistant_info
...
```

Edit `chunks.csv` with structure:
```csv
category,text
departments,"IT Services, Cloud Support, Network Management..."
locations_hours,"Location: 123 Main St. Hours: 24/7..."
...
```

#### 5.6. Create Admin User in Firebase

Option 1 - Manual:
```bash
poetry run python -m scripts.setup_firebase_users
# Enter: admin@techsupport.com, password, tenant: techsupport, role: admin
```

Option 2 - CSV:
Add to `config/omnibot-admins.csv`:
```csv
email,password,tenant,role,full_name
admin@techsupport.com,TechSupport2024!,techsupport,admin,TechSupport Admin
```

```bash
poetry run python -m scripts.setup_firebase_users --csv_path config/omnibot-admins.csv
```

#### 5.7. Build Knowledge Base

**Prerequisites:** Ensure both business_backend and agent services are running.

After logging in as admin, use the "Build Knowledge Base" button in the admin panel, or use the API:

```bash
# Get token
TOKEN=$(poetry run python -m scripts.get_token --tenant techsupport | grep '"token"' | cut -d'"' -f4)

# Build KB
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

---

## 6. Update Existing Tenant Data

### Scenario: Modify SuperMart FAQs

#### 6.1. Edit CSV

```bash
# Edit FAQs
vim business_backend/data/supermart/faqs.csv

# Add/modify/delete rows as needed
```

#### 6.2. Update Tables from CSV

**Important:** Ensure both business_backend and agent services are running.

```bash
# Build knowledge base for supermart tenant
# Use the admin panel "Build Knowledge Base" button, or:
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

**Result:**
```
✅ Successfully populated tenant 'supermart': 10 FAQs, 6 documents
  ✅ FAQs saved to DB for tenant: supermart
  ✅ FAQs cached in Redis for tenant: supermart
```

#### 6.3. Update Embeddings

**Option A: Frontend**
1. Login as `admin@supermart.com`
2. Click button 🗄️ (Build Knowledge Base)

**Option B: Console**
```bash
TOKEN=$(poetry run python -m scripts.get_token --tenant supermart | grep '"token"' | cut -d'"' -f4)

curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

**Result:**
- `faqs` table: Updated data
- `langchain_pg_embedding` table: Regenerated embeddings

---

## 7. Frontend Usage

**Prerequisites:** Before using the frontend, ensure both services are running:
- business_backend on port 9000
- agent on port 8000

See [Section 3: Starting the Services](#3-starting-the-services) for details.

### 7.1. Start Frontend

```bash
# Terminal 2: Frontend
cd frontend/react_avatar
npm run dev
```

**Expected result:**
```
VITE ready in 500 ms
Local: http://localhost:3000
```

### 7.2. Use Application

1. Open `http://localhost:3000`
2. Login with admin user:
   - `admin@techmart.com`
   - `admin@supermart.com`
   - `admin@coralmart.com`
3. Available features:
   - Normal chat
   - 🗄️ Yellow button: Build Knowledge Base (admin only)
   - 🟣 Purple button: Toggle audio ON/OFF
   - 🔴 Red button: Reset session

### 7.3. Simple Chat (Standalone HTML)

For quick testing without React build step:

**Features:**
- No build step required (pure HTML + JavaScript)
- WebSocket GraphQL subscription
- JWT token authentication
- Streaming message display
- Lightweight and fast

**Usage:**

1. Navigate to simple_chat directory:
```bash
cd frontend/simple_chat
```

2. Open in browser:
```bash
# macOS
open chat.html

# Linux
xdg-open chat.html

# Windows
start chat.html

# Or open directly: http://localhost:8080/chat.html (if serving via HTTP server)
```

3. Configure connection:
   - Click "Settings" button (⚙️)
   - Enter JWT token (generate with: `poetry run python -m scripts.get_token --tenant app`)
   - Configure WebSocket URL (default: `ws://localhost:8000/graphql`)
   - Click "Connect"

4. Start chatting:
   - Type messages in the input field
   - Press Enter or click "Send"
   - See streaming responses in real-time

**Use cases:**
- Quick testing without React environment
- Demos and presentations
- Integration examples for developers
- Debugging WebSocket connections

---

## 8. Console Usage (cURL)

### 8.1. Get JWT Token

```bash
# Get admin token
TOKEN=$(poetry run python -m scripts.get_token --tenant supermart | grep '"token"' | cut -d'"' -f4)

# View token
echo $TOKEN
```

### 8.2. Test Chat

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are your business hours?",
    "text_only_mode": true
  }'
```

**Expected response:**
```json
{
  "content": "Our stores are open Monday to Saturday...",
  "audio_wav": null,
  "lipsync": null,
  "facial_expression": "default",
  "animation": "Idle",
  "context": {}
}
```

### 8.3. Build Knowledge Base

```bash
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

### 8.4. Verify Permissions (Role-Based Access)

```bash
# Regular user (should fail with 403)
TOKEN_USER=$(poetry run python -m scripts.get_token --tenant supermart --email user.supermart@supermart.com.ec --password 'SuperMart2024!User' | grep '"token"' | cut -d'"' -f4)

curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN_USER"

# Result: 403 Forbidden
```

---

## 9. GraphQL Playground Usage

You can test both GraphQL endpoints:

### 9.1. Business Backend GraphQL (Port 9000)

Navigate to: `http://localhost:9000/graphql`

This endpoint exposes CSV data directly from the business_backend.

**Query FAQs:**

```graphql
query {
  getFaqs(tenant: "supermart") {
    type
    patterns
    response
    category
  }
}
```

**Query Documents:**

```graphql
query {
  getDocuments(tenant: "supermart") {
    id
    title
    content
    category
  }
}
```

**Query Both:**

```graphql
query {
  getFaqs(tenant: "app") {
    type
    response
    category
  }
  getDocuments(tenant: "app") {
    id
    title
    category
  }
}
```

### 9.2. Agent GraphQL (Port 8000)

Navigate to: `http://localhost:8000/graphql`

This endpoint is used by the frontend for chat interactions.

**Important:** Subscriptions require WebSocket authentication. Configure the connection parameters in your GraphQL client:

```json
{
  "Authorization": "Bearer YOUR_FIREBASE_TOKEN"
}
```

Get a token using:
```bash
poetry run python -m scripts.get_token --tenant supermart
```

**Example Health Query:**
```graphql
query {
  health
}
```

**Example Subscription:**
```graphql
subscription {
  flowAssistant(query: "thank you") {
    ... on FinalQueryChunk {
      context
    }
  }
}
```

---

## 10. Verification and Debugging

### 10.1. Verify Both Services Are Running

```bash
# Check business_backend
curl http://localhost:9000/health
# Expected: {"status":"ok","service":"business_backend","version":"1.0.0"}

# Check agent
curl http://localhost:8000/health
# Expected: {"status":"healthy","version":"2.0.0"}
```

### 10.2. Verify Tables in PostgreSQL

```bash
# Connect to app DB
PGPASSWORD=remigio psql -h localhost -U postgres -d app

# View FAQs
SELECT * FROM faqs;

# View documents
SELECT * FROM documents;

# View collections
SELECT * FROM langchain_pg_collection;

# View embeddings per tenant
SELECT
  c.name as collection,
  COUNT(e.id) as embeddings_count
FROM langchain_pg_collection c
LEFT JOIN langchain_pg_embedding e ON c.uuid = e.collection_id
GROUP BY c.name;

# View embedding contents
SELECT id, document FROM langchain_pg_embedding;

# View chat metrics
SELECT firebase_uid, created_at, query, query_cost, response_time_seconds
FROM chatassistant;

# View enterprise users
SELECT * FROM enterprise_users;
```

### 10.3. Verify Redis Cache

```bash
# Connect to Redis
redis-cli -p 6381

# View cached FAQs
GET faqs:app
GET faqs:supermart
GET faqs:coralmart

# View all keys
KEYS *
```

### 10.4. Verify Server Logs

**business_backend logs:**

```bash
# View business_backend logs in real-time
poetry run python -m business_backend.main --port 9000 2>&1 | grep -E "(INFO|ERROR|WARNING)"
```

**agent logs:**
```bash
# View agent logs in real-time
poetry run python main.py --port 8000 2>&1 | grep -E "(INFO|ERROR|WARNING)"

# View logs for specific tenant
poetry run python main.py --port 8000 2>&1 | grep "supermart"
```

### 10.5. Common Debugging

**Problem: "Connection refused to localhost:9000"**
```bash
# Solution: Start business_backend first
poetry run python -m business_backend.main --port 9000
```

**Problem: "No FAQs in DB"**
```bash
# Solution: Build knowledge base using the admin panel button
# Or use curl with admin JWT token:
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

**Problem: "langchain_pg_embedding empty"**
```bash
# Solution: Build KB
TOKEN=$(poetry run python -m scripts.get_token --tenant app | grep '"token"' | cut -d'"' -f4)
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer $TOKEN"
```

**Problem: "Invalid token"**
```bash
# Verify server is running
curl http://localhost:8000/health

# Regenerate token
poetry run python -m scripts.get_token --tenant app
```

---

## 11. Available Scripts

### 11.1. Setup Scripts (One Time)

| Script                    | Purpose                           | Command                                                  |
|---------------------------|-----------------------------------|----------------------------------------------------------|
| `migrate_tenant.py`       | Migrate table structure to tenant | `poetry run python -m scripts.migrate_tenant --tenant X` |
| `setup_tenants_db.py`     | Create records in tenants table   | `poetry run python -m scripts.setup_tenants_db`          |
| `setup_firebase_users.py` | Create users in Firebase          | `poetry run python -m scripts.setup_firebase_users`      |

**Note:** Knowledge base building is done through the `/api/build-knowledge-base` endpoint (admin panel button or API call).

### 11.2. Regular Use Scripts

| Script                     | Purpose                   | Command                                                           |
|----------------------------|---------------------------|-------------------------------------------------------------------|
| `get_token.py`             | Get JWT token for testing | `poetry run python -m scripts.get_token --tenant X`               |
| `pregenerate_faq_audio.py` | Pre-generate FAQ audios   | `PYTHONPATH=. poetry run python scripts/pregenerate_faq_audio.py` |

### 11.3. Utility Scripts

| Script               | Purpose         | Command                        |
|----------------------|-----------------|--------------------------------|
| `shutdown_server.sh` | Shutdown server | `./scripts/shutdown_server.sh` |

---

## 12. Complete Data Flow (Two-Service Architecture)

```
1. CSVs (business_backend/data/{tenant}/)
   ├── faqs.csv
   └── chunks.csv
        ↓
2. Business Backend Service (Port 9000)
   - Reads CSVs from disk
   - Exposes GraphQL API
        ↓
3. User clicks "Build Knowledge Base" button
   (or calls API: POST /api/build-knowledge-base)
        ↓
4. Agent Service (Port 8000)
   - HTTP request → http://localhost:9000/graphql
   - Queries: getFaqs(tenant), getDocuments(tenant)
        ↓
5. Agent processes the data:
   ├── Save FAQs → PostgreSQL (app DB) + Redis
   ├── Save Documents → PostgreSQL (app DB)
   └── Generate Embeddings → PGVector
        ↓
6. Knowledge Base Ready
   ├── faqs table (PostgreSQL + Redis cache)
   ├── documents table (PostgreSQL)
   └── langchain_pg_embedding (PGVector)
```

---

## 13. Verification Checklist

After complete setup, verify:

**Databases:**
- [ ] `app` DB exists and has tables
- [ ] `db_supermart` DB exists and has tables
- [ ] `db_coralmart` DB exists and has tables

**Tables in app DB:**
- [ ] `tenants` table has 3 records (app, supermart, coralmart)
- [ ] `faqs` table has data (14 FAQs for app, 15 for supermart, 15 for coralmart)
- [ ] `documents` table has data (6 docs for app, 6 for supermart, 6 for coralmart)
- [ ] `langchain_pg_collection` table has 1 collection: `app_context`
- [ ] `langchain_pg_embedding` table has ~6 embeddings (from app tenant)

**Tables in db_supermart DB:**
- [ ] `langchain_pg_collection` table has 1 collection: `supermart_context`
- [ ] `langchain_pg_embedding` table has ~6 embeddings (from supermart tenant)

**Tables in db_coralmart DB:**
- [ ] `langchain_pg_collection` table has 1 collection: `coralmart_context`
- [ ] `langchain_pg_embedding` table has ~6 embeddings (from coralmart tenant)

**Redis:**
- [ ] Keys: `faqs:app`, `faqs:supermart`, `faqs:coralmart`

**Firebase:**
- [ ] Admin users: admin@techmart.com, admin@supermart.com, admin@coralmart.com
- [ ] Regular users as configured in CSV

**Services:**
- [ ] business_backend works at http://localhost:9000
- [ ] business_backend GraphQL works at http://localhost:9000/graphql
- [ ] agent works at http://localhost:8000
- [ ] agent GraphQL works at http://localhost:8000/graphql
- [ ] Frontend works at http://localhost:3000
- [ ] Chat responds correctly per tenant

---

## 14. Troubleshooting

### Error: "Module not found"
```bash
# Add PYTHONPATH
PYTHONPATH=. poetry run python scripts/script.py
```

### Error: "Database does not exist"
```bash
# Create DB 
CREATE DATABASE db_tenant_name
```

### Error: "Relation does not exist"
```bash
# Run migrations
poetry run alembic -c alembic.chat.ini upgrade head
```

### Error: "No FAQs loaded"
```bash
# Build knowledge base using the admin panel button, or:
curl -X POST http://localhost:8000/api/build-knowledge-base \
  -H "Authorization: Bearer YOUR_ADMIN_JWT_TOKEN"
```

---

**Last updated:** 2025-12-29
