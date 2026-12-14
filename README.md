# API Diagnostics Copilot
[![License: Source Available](https://img.shields.io/badge/License-Source_Available-blue.svg)](LICENSE)
[![Continuous Integration](https://github.com/akshaymathur21292-pixel/api-diagnostics-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/akshaymathur21292-pixel/api-diagnostics-copilot/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24817289.svg)](https://doi.org/10.5281/zenodo.24817289)
### Agentic AI for API Integration Troubleshooting and Transaction Diagnostics

An end-to-end AI-powered reference platform that combines reliable payment APIs, asynchronous transaction processing, webhook delivery, operational observability, Retrieval-Augmented Generation (RAG), and autonomous AI agents using the Model Context Protocol (MCP).

Built with Python, FastAPI, Streamlit, ChromaDB, Ollama, and Docker.

> This project is an educational reference implementation using simulated financial transactions. It is not a production payment processing platform.

## Product Demonstration — v1.0.2

[![Watch API Diagnostics Copilot Demo](https://img.youtube.com/vi/f2p6bO__njU/hqdefault.jpg)](https://www.youtube.com/watch?v=f2p6bO__njU)

[▶ Watch the full product demonstration](https://www.youtube.com/watch?v=f2p6bO__njU)

Explore simulated payment failure diagnostics, webhook delivery observability, traditional RAG, agentic AI powered by MCP, and evidence-grounded remediation recommendations.

---

## 1. Problem Statement

Enterprise API integrations are complex to operate and troubleshoot.

When a transaction fails or a webhook is not delivered, integration teams often need to:

- Investigate multiple systems and services.
- Search through API logs and transaction records.
- Understand authentication and authorization failures.
- Identify webhook delivery failures.
- Consult technical documentation.
- Escalate issues to engineering or support teams.

This fragmented troubleshooting experience increases operational overhead, integration friction, and mean time to resolution (MTTR).

## 2. Product Vision

Enable integration teams to investigate API and transaction issues through a natural language interface that combines live operational data with technical documentation.

The platform is designed to support:

- Faster transaction investigation.
- Self-service integration troubleshooting.
- Reduced dependency on engineering support.
- Improved operational visibility.
- Documentation-grounded recommendations.
- Autonomous, multi-step diagnostic investigations.

### Target Users

- API integration engineers
- Technical support teams
- Platform operations teams
- Solutions engineers
- Technical product managers
- Enterprise integration partners

### Proposed Product Success Metrics

| Metric | Measurement |
|---|---|
| Mean Time to Resolution | Time required to resolve an integration issue |
| Self-Service Resolution Rate | Percentage of issues resolved without escalation |
| Diagnostic Accuracy | Percentage of diagnostic conclusions supported by evidence |
| Investigation Completion Rate | Percentage of investigations satisfying requested requirements |
| Webhook Delivery Success Rate | Percentage of webhook events successfully delivered |
| AI Response Latency | Time required to complete an AI investigation |
| Support Escalation Rate | Percentage of issues requiring human intervention |

These are proposed product KPIs, not measured business outcomes.

---

## 3. Core Capabilities

### API Platform and Security

- REST APIs built with FastAPI
- OpenAPI and Swagger documentation
- API key authentication
- OAuth 2.0 client credentials flow
- JWT-based access tokens
- Scope-based authorization
- Tenant-level data isolation
- Request validation
- Idempotent payment creation
- Idempotency conflict detection
- Request correlation IDs

### Transaction Processing

- Persistent SQLite storage
- Asynchronous payment processing
- Payment lifecycle management
- Worker-based transaction processing
- Lease-based transaction claiming
- Claim-token validation
- Transactional outbox pattern
- Recovery of expired processing claims
- Structured payment failure codes and reasons
- Atomic persistence of payment outcomes and failure evidence
- Backward-compatible database schema migration

### Reliable Webhook Delivery

- Automated webhook delivery
- HMAC-SHA256 signature verification
- Timestamp-based replay protection
- Receiver-side event deduplication
- Exponential backoff with jitter
- Retryable and non-retryable error classification
- Dead-letter handling
- Persistent delivery state
- At-least-once delivery semantics

### Operational Observability

- API request volume
- API success rate
- Average and P95 response latency
- HTTP status distribution
- Payment completion rate
- Payment status distribution
- Webhook delivery success rate
- Webhook retry attempts
- Webhook delivery latency
- Transaction-level diagnostics

### Applied Artificial Intelligence

- Local LLM inference
- Document ingestion and chunking
- Semantic embeddings
- Persistent vector storage
- Similarity-based document retrieval
- Traditional Retrieval-Augmented Generation
- Live transaction data augmentation
- Model Context Protocol integration
- Autonomous tool selection
- Multi-step transaction investigation
- Conversational context
- Tool execution transparency
- Programmatic tool failure handling
- Failure-aware semantic documentation retrieval
- Application-level documentation retrieval enforcement
- Deterministic transaction evidence classification
- Application-generated evidence limitation disclosures
---

## 4. System Architecture

```mermaid
flowchart TD

    Client[API Integration Client]
    User[Integration Engineer]

    API[FastAPI Payment API]
    Auth[API Key / OAuth 2.0 / JWT]
    DB[(SQLite Payments and Outbox)]
    Processor[Payment Processor]
    Worker[Webhook Delivery Worker]
    Receiver[Webhook Receiver]
    ReceiverDB[(Receiver Database)]
    Logs[Structured API Logs]

    Dashboard[Streamlit Dashboard]
    RAG[Traditional RAG]
    Agent[AI Diagnostics Agent]
    MCP[MCP Server]
    VectorDB[(ChromaDB)]
    Indexer[Document Indexer]
    Docs[Knowledge Base]
    LLM[Ollama - Qwen3 8B]

    Client --> API
    API --> Auth
    API --> DB
    API --> Logs

    Processor --> DB
    Worker --> DB
    Worker --> Receiver
    Receiver --> ReceiverDB

    User --> Dashboard
    Dashboard --> DB
    Dashboard --> Logs
    Dashboard --> API

    Dashboard --> RAG
    Dashboard --> Agent

    RAG --> VectorDB
    RAG --> API
    RAG --> LLM

    Agent --> LLM
    Agent --> MCP

    MCP --> API
    MCP --> VectorDB

    Docs --> Indexer
    Indexer --> VectorDB
```

---

## 5. Payment and Webhook Lifecycle

```mermaid
sequenceDiagram

    participant C as API Client
    participant A as Payment API
    participant D as Database
    participant P as Payment Processor
    participant W as Webhook Worker
    participant R as Webhook Receiver

    C->>A: POST /payments
    A->>A: Authenticate and validate
    A->>D: Persist payment
    A-->>C: Payment accepted

    P->>D: Claim pending payment
    P->>P: Process simulated payment
    P->>D: Update status and create outbox event atomically

    W->>D: Claim webhook event
    W->>R: Deliver signed webhook

    alt Successful delivery
        R->>R: Verify signature and deduplicate
        R-->>W: HTTP 200
        W->>D: Mark DELIVERED
    else Retryable failure
        W->>D: Schedule retry with backoff
    else Permanent failure or exhausted retries
        W->>D: Mark DEAD_LETTER
    end
```

The transactional outbox ensures that payment finalization and creation of the corresponding webhook event occur within the same database transaction.

Webhook delivery is performed asynchronously, independently of the original payment API request.

---

## 6. AI Architecture

The platform provides two complementary AI investigation modes.

### Traditional RAG

Traditional RAG follows a predefined retrieval and generation workflow.

```mermaid
flowchart LR

    Q[User Question]
    E[Embedding Model]
    V[(ChromaDB)]
    C[Retrieved Context]
    P[Prompt Construction]
    L[Local LLM]
    A[Grounded Response]
    D[Optional Live Diagnostics]

    Q --> E
    E --> V
    V --> C
    C --> P
    Q --> P
    D --> P
    P --> L
    L --> A
```

Capabilities:

- Semantic documentation search
- Source attribution
- Retrieval scores
- Optional live payment diagnostics
- Conversational question rewriting
- Inference latency and token metrics
- Failure-code and failure-reason enriched retrieval
- Independent evaluation of payment and webhook outcomes
- Evidence-aware root cause analysis

### Agentic RAG with MCP

Unlike traditional RAG, the agent dynamically determines which tools to use and in what sequence.

```mermaid
flowchart TD

    Q[User Question]
    A[AI Agent]
    L[Local LLM]
    M[MCP Server]
    T1[Search Payments]
    T2[Get Payment Diagnostics]
    T3[Search Documentation]
    V[Tool Result Validation]
    F[Final Answer]
    E[Investigation Failure Response]

    Q --> A
    A --> L
    L --> A
    A --> M

    M --> T1
    M --> T2
    M --> T3

    T1 --> V
    T2 --> V
    T3 --> V

    V -->|Success| A
    V -->|Tool Failure| E
    A -->|Investigation Complete| F
```

The agent can discover transactions, retrieve detailed diagnostics, search documentation, and combine results into a natural language response.

### Available MCP Tools

| Tool | Purpose |
|---|---|
| search_payments | Discover transactions using operational filters |
| get_payment_diagnostics | Retrieve transaction and webhook details |
| search_documentation | Retrieve relevant technical documentation |

### AI Safety and Reliability

The agent includes baseline safeguards:

- Bounded investigation iterations
- Bounded tool execution count
- Explicit tool allowlisting
- Programmatic detection of tool failures
- Deterministic failure responses
- Instructions to distinguish facts from possible causes
- Instructions to avoid unsupported transaction claims
- Read-only diagnostic tools
- Visible tool execution history
- Documentation retrieval enforcement for recognized
  troubleshooting requests
- Deterministic classification of transaction evidence
- Application-generated disclosures when recorded
  failure evidence is incomplete

These controls reduce specific failure modes but do not guarantee factual accuracy or eliminate hallucinations.

---

## 7. Traditional RAG vs. Agentic RAG

| Capability | Traditional RAG | Agentic RAG |
|---|---|---|
| Documentation retrieval | Yes | Yes |
| Semantic search | Yes | Yes |
| Live transaction data | Optional payment ID | Autonomous discovery |
| Dynamic tool selection | No | Yes |
| Multi-step investigations | Limited | Yes |
| MCP integration | No | Yes |
| Execution transparency | Retrieved sources | Tool execution history |
| Conversation context | Yes | Yes |
| Local LLM inference | Yes | Yes |

Traditional RAG is suitable for documentation-oriented questions and predefined diagnostic workflows.

Agentic RAG is suitable for investigations requiring multiple data sources, transaction discovery, and dynamic tool orchestration.

---

## 8. Example Investigations

### Documentation

- How does webhook signature verification work?
- What happens when webhook retries are exhausted?
- How does payment idempotency prevent duplicate transactions?
- What causes an HTTP 401 response?
- How does OAuth client credentials authentication work?

### Live Transaction Diagnostics

- Find all failed payments.
- Find payments with multiple webhook delivery attempts.
- Find completed payments with unsuccessful webhook deliveries.
- Investigate a specific payment and explain its webhook status.
- Identify transactions matching a recipient and investigate their delivery attempts.
- Identify the recorded root cause of a failed payment,
  independently verify webhook delivery, and recommend
  documentation-supported remediation.
- Investigate historical failed payments with incomplete
  failure evidence.

### Multi-Step Investigation

Example prompt:

> Find the payment made to docker-test-recipient. Investigate its payment status, webhook delivery status and number of delivery attempts. Explain whether any corrective action is needed.

The agent can:

1. Search for matching transactions.
2. Identify the relevant payment.
3. Retrieve detailed payment diagnostics.
4. Inspect webhook delivery information.
5. Retrieve supporting documentation when needed.
6. Generate an investigation summary.

Results depend on the available transaction data, retrieved documentation, and model behavior.

---

## 9. Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.12 |
| API Framework | FastAPI |
| API Documentation | OpenAPI / Swagger |
| Authentication | API Keys, OAuth 2.0, JWT |
| Transaction Storage | SQLite |
| Asynchronous Processing | Python Workers |
| Reliability Pattern | Transactional Outbox |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas |
| LLM Runtime | Ollama |
| Language Model | Qwen3 8B |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Agent Tool Protocol | MCP |
| Containerization | Docker |
| Service Orchestration | Docker Compose |
| Continuous Integration | GitHub Actions |

---

## 10. Getting Started

### Prerequisites

- Git
- Docker and Docker Compose
- Python 3 for local credential generation
- Ollama installed on the host machine
- Sufficient memory and disk space for local AI models

The Docker configuration has been developed and tested on macOS with Docker Desktop.

### Step 1: Clone the Repository

```bash
git clone https://github.com/akshaymathur21292-pixel/api-diagnostics-copilot.git

cd api-diagnostics-copilot
```

### Step 2: Generate Local Credentials

```bash
bash setup_env.sh
```

The setup script generates local API keys, OAuth credentials, JWT signing secrets, and webhook signing secrets.

Existing configuration is preserved.

Never commit the generated `.env.local` file.

### Step 3: Prepare the Local LLM

Install Ollama from:

https://ollama.com

Download the model:

```bash
ollama pull qwen3:8b
```

Ensure Ollama is running.

```bash
ollama list
```

Ollama runs on the host machine rather than inside Docker, allowing the local runtime to take advantage of supported hardware acceleration.

### Step 4: Build and Start the Platform

```bash
docker compose build api

docker compose up -d --no-build
```

The initial build and embedding model download may take several minutes.

### Step 5: Verify Services

```bash
docker compose ps -a
```

The document indexer is a one-time initialization service and is expected to exit successfully after indexing the knowledge base.

### Step 6: Access the Platform

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| Swagger API Documentation | http://localhost:8000/docs |
| API Health Check | http://localhost:8000/health |
| Webhook Receiver Documentation | http://localhost:8001/docs |

### Step 7: Create a Sample Payment

```bash
source .env.local

curl -X POST http://localhost:8000/payments \
  -H "X-API-Key: $PAYMENTS_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: demo-$(uuidgen)" \
  -d '{
    "amount": 125.50,
    "currency": "USD",
    "recipient_id": "docker-test-recipient"
  }'
```

Allow several seconds for asynchronous payment processing and webhook delivery.

Open the dashboard to investigate the transaction.

### Stop the Platform

```bash
docker compose down
```

Persistent Docker volumes are retained when the platform is stopped.

To permanently remove local application data and cached models:

```bash
docker compose down -v
```

Warning: this deletes the project's Docker volumes.

---

## 11. Docker Deployment Architecture

```mermaid
flowchart TD

    subgraph Host[Host Machine]
        Browser[Web Browser]
        Ollama[Ollama LLM Runtime]
    end

    subgraph Docker[Docker Compose Network]

        API[API Service]
        Processor[Payment Processor]
        Worker[Webhook Worker]
        Receiver[Webhook Receiver]
        Dashboard[Streamlit Dashboard]
        Indexer[Document Indexer]

        subgraph Storage[Persistent Volumes]
            Data[(Application Data)]
            Cache[(Model Cache)]
        end

        API --> Data
        Processor --> Data
        Worker --> Data
        Receiver --> Data
        Dashboard --> Data
        Indexer --> Data

        Dashboard --> Cache
        Indexer --> Cache

        Worker --> Receiver
        Dashboard --> API

    end

    Browser --> Dashboard
    Browser --> API
    Dashboard --> Ollama
```

The application services share a common Docker image while running independent processes.

Persistent volumes retain transaction data, webhook records, API logs, vector indexes, and downloaded embedding models.

---

## 12. API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service health |
| POST | /oauth/token | Obtain OAuth access token |
| POST | /payments | Create a payment |
| GET | /payments/{payment_id} | Retrieve payment |
| GET | /diagnostics/payments | Search transactions |
| GET | /diagnostics/payments/{payment_id} | Retrieve transaction diagnostics |
| POST | /webhooks/payments | Receive signed webhook events |

The webhook endpoint is hosted by the separate receiver service.

Interactive API documentation is available through Swagger.

---

## 13. Testing and Continuous Integration

The project includes 22 automated validation scenarios:
17 API smoke tests and 5 webhook receiver tests.

### API Smoke Tests

- API health
- Unauthorized access rejection
- OAuth authentication
- Payment creation
- Idempotency
- Idempotency conflict
- Payment tenant isolation
- Authorized payment retrieval
- Transaction diagnostics
- Diagnostics tenant isolation
- Authorized payment search
- Payment search tenant isolation
- Successful payment failure-field validation
- Simulated invalid recipient failure
- Recorded failure code and reason validation
- Failed payment webhook delivery validation
- Failed payment diagnostics tenant isolation

### Webhook Receiver Tests

- Valid signed webhook acceptance
- Duplicate event detection
- Tampered payload rejection
- Expired timestamp rejection
- Mismatched event ID rejection

### Manual AI Scenario Validation

Both Traditional RAG and Agentic MCP have been manually
evaluated against the following simulated scenarios:

| Scenario | Traditional RAG | Agentic MCP |
|---|---|---|
| Failed payment with recorded failure evidence | Pass | Pass |
| Historical failed payment with missing evidence | Pass | Partial pass |
| Successful payment with delivered webhook | Partial pass | Pass |

The partial passes reflect remaining limitations in
uncertainty communication and unnecessary troubleshooting
recommendations.

These scenarios are qualitative functional checks,
not comprehensive AI accuracy benchmarks.

### Run Tests Locally

With the Docker services running:

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt

source .env.local

python smoke_test.py
python test_webhook_receiver.py
```

### Continuous Integration

GitHub Actions is configured to perform:

- Python environment setup
- Dependency installation
- Dependency consistency checks
- Python syntax validation
- Temporary credential generation
- API and webhook receiver startup
- Asynchronous payment processor startup
- Webhook delivery worker startup
- Automated API smoke tests
- Automated webhook receiver tests

The initial CI workflow does not require an LLM runtime or embedding model downloads.

Comprehensive AI evaluation, expanded asynchronous worker
integration testing, and Docker build validation are planned
enhancements.
---

## 14. Product Screenshots

The following screenshots demonstrate the platform using simulated payment transactions in a local Docker environment. The displayed metrics are illustrative and do not represent production performance benchmarks.

### 14.1 API Operational Dashboard

Monitor API request volume, success rates, response latency, and HTTP status distribution.

![API Operational Dashboard](screenshots/01-API-Operational-Dashboard.png)

### 14.2 Payment Processing Dashboard

Monitor payment completion rates, transaction lifecycle states, and processing outcomes.

![Payment Processing Dashboard](screenshots/02-Payment-Processing-Dashboard.png)

### 14.3 Webhook Delivery Dashboard

Monitor webhook delivery success rates, delivery latency, retry states, and dead-letter events.

![Webhook Delivery Dashboard](screenshots/03-Webhook-Dashboard.png)

### 14.4 Transaction Diagnostics

Investigate individual transactions, payment lifecycle timestamps, processing attempts, webhook delivery status, and recommended corrective actions.

![Transaction Diagnostics](screenshots/04-Transaction-Diagnostic.png)

### 14.5 Traditional RAG

Generate documentation-grounded responses augmented with live transaction diagnostics, retrieved sources, and semantic similarity scores.

![Traditional RAG](screenshots/05-Traditional-RAG.png)

### 14.6 Agentic AI and MCP Execution

Investigate transactions using natural language, autonomous tool selection, live operational data, and transparent MCP tool execution history.

![Agentic AI and MCP Execution](screenshots/06-Agentic-MCP-Execution.png)

---

## 15. Key Architecture Decisions

| Decision | Rationale | Trade-off |
|---|---|---|
| SQLite | Simple local deployment and persistent storage | Limited horizontal scalability |
| Transactional outbox | Atomic transaction and event persistence | Additional worker complexity |
| Local LLM | Local inference without external AI API dependency | Hardware requirements and model latency |
| MCP | Standardized AI tool interfaces | Additional integration layer |
| Traditional and agentic RAG | Compare predefined and dynamic investigations | Multiple execution paths to maintain |
| Docker Compose | Reproducible multi-service deployment | Not a production orchestration platform |
| Fail-closed tool handling | Prevent conclusions after explicit tool failures | Reduced ability to recover automatically |
| Documentation retrieval enforcement | Prevent premature answers for recognized troubleshooting requests | Additional inference iterations and heuristic intent detection |
| Deterministic evidence classification | Identify missing transaction evidence independently of the LLM | Does not validate all generated claims |
| Application-generated evidence disclosure | Communicate missing failure evidence regardless of model compliance | Generated responses may still contain contradictory conclusions |
---

## 16. Limitations

This project is intentionally scoped as a local reference implementation.

- All payments are simulated.
- SQLite is not intended for large-scale distributed transaction processing.
- The dashboard is a trusted local administration interface without production authentication or tenant isolation.
- Webhook configuration uses a simplified shared destination and signing secret.
- Production TLS and centralized secrets management are not implemented.
- The AI agent can produce incorrect or incomplete responses.
- Empty retrieval results and unsupported claims are not comprehensively validated programmatically.
- Retrieval and agent evaluation coverage remains limited.
- The vector index does not implement comprehensive document lifecycle management.
- Comprehensive load, resilience, and security testing has not been performed.
- Docker deployment has primarily been validated on macOS.
- Historical payments processed before failure tracking
  was introduced may not contain recorded failure codes
  or reasons.
- Agentic responses may overstate inferred root causes
  despite application-generated evidence disclosures.
- Traditional RAG may recommend unnecessary investigations
  for successfully processed transactions.
- Documentation retrieval enforcement uses keyword-based
  intent detection and does not guarantee retrieval relevance.
- Comprehensive AI output validation is not implemented.

Do not expose this application publicly or use real financial, customer, or sensitive data.

---

## 17. Product Roadmap

### v1.0 — Foundation

- API platform and authentication
- Persistent payment processing
- Transactional outbox
- Reliable webhook delivery
- Operational dashboard
- Traditional RAG
- Agentic AI with MCP
- Conversational context
- Docker deployment
- Baseline automated testing
- Basic AI failure handling

### v1.0.2 — Evidence-Grounded Diagnostics and Agentic Reliability

- Structured payment failure evidence capture
- Backward-compatible database migration
- Failure-aware documentation retrieval
- Independent payment and webhook outcome analysis
- Application-level tool orchestration guardrails
- Deterministic transaction evidence classification
- Application-enforced evidence limitation disclosures
- Expanded automated regression coverage
- Manual AI scenario validation

### v1.1 — AI Observability

- Agent execution latency
- Token consumption tracking
- Tool execution metrics
- Retrieval effectiveness
- Investigation completion metrics
- Structured AI execution traces

### v1.2 — AI Evaluation

- Expanded retrieval evaluation dataset
- Agent task completion evaluation
- Tool selection accuracy
- Groundedness evaluation
- Multi-step investigation regression tests
- Automated AI evaluation pipeline

### v1.3 — AI Guardrails

- Evidence validation
- Unsupported claim detection
- Prompt injection resilience
- Improved empty-result handling
- Automatic tool failure recovery
- Stronger investigation completion validation

### Future Enhancements

- PostgreSQL and distributed processing
- Kafka-based event streaming
- Distributed tracing with OpenTelemetry
- Production-grade secrets management
- Tenant-aware administration dashboard
- Hybrid retrieval and reranking
- Cloud deployment
- Load and resilience testing

---

## 18. Learning Objectives

This project explores the intersection of technical product management, API platform engineering, distributed system reliability, and applied artificial intelligence.

It demonstrates how an AI-powered product can evolve from a deterministic API platform into a documentation-grounded diagnostic assistant and subsequently into an autonomous, tool-enabled investigation agent.

The emphasis is on end-to-end product development, architectural trade-offs, operational reliability, and responsible AI integration rather than model training.

---

## Author

Akshay Mathur

Technical Product Leader | API Platforms | Interoperability | Applied AI


## License

API Diagnostics Copilot is source-available software.

Starting with v1.0.1, the software is distributed under a
proprietary Source-Available License.

The source code is publicly accessible for educational,
professional and technical evaluation.

Unauthorized copying, modification, redistribution and
commercial use are prohibited, subject to the terms
specified in the LICENSE file.

Version 1.0.0 remains subject to its previously granted
MIT license permissions.

Copyright © 2026 Akshay Mathur. All rights reserved.

For licensing and collaboration inquiries:
amathur21292@gmail.com


## Citation

If you use API Diagnostics Copilot in academic research,
technical publications, presentations, or derivative projects,
please consider citing this work.

### Cite Version 1.0.0

Mathur, A. (2026). *API Diagnostics Copilot (Version 1.0.0)*
[Computer software]. Zenodo.

https://doi.org/10.5281/zenodo.24817290

### Cite Version 1.0.1

Mathur, A. (2026). *API Diagnostics Copilot (Version 1.0.1)*
[Computer software]. Zenodo.

https://doi.org/10.5281/zenodo.25072552

### Cite All Versions

To reference the project across all current and future releases,
use the concept DOI:

https://doi.org/10.5281/zenodo.24817289

Machine-readable citation metadata is available in
[CITATION.cff](CITATION.cff).