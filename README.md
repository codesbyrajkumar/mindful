# Mindful — Enterprise AI Knowledge & Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-orange)

Mindful is an enterprise AI intelligence platform that transforms unstructured documents and structured business data into actionable, evidence-grounded insights through custom multi-agent orchestration, hybrid retrieval and secure natural language SQL.

Built from scratch without LangChain, LangGraph, CrewAI or AutoGen, Mindful combines document intelligence, financial analytics, compliance monitoring and automated reporting in a unified application.

## Key Features

- Multi-agent orchestration with specialized research, analytics, compliance and reporting agents.
- Retrieval-augmented generation with validated document citations.
- Hybrid semantic and keyword search using FAISS, BM25 and Reciprocal Rank Fusion.
- PDF, DOCX, TXT and CSV document ingestion.
- Natural language to SQL with AST validation and read-only database execution.
- Gemini and Groq integration with automatic provider fallback.
- Bounded response repair and transient provider retries.
- Persistent document storage, embeddings and execution history.
- Financial analytics and automated intelligence reports.
- Responsive React and TypeScript dashboard.
- Docker deployment and GitHub Actions CI configuration.
- CPU-only embedding inference using ONNX Runtime.

## Architecture

```mermaid
flowchart TD
    U[User] --> F[React TypeScript Dashboard]
    F --> API[FastAPI Backend]
    API --> O[Workflow Orchestrator]
    O --> R[Research Agent]
    O --> D[Data Analyst Agent]
    O --> C[Compliance Agent]
    O --> P[Report Agent]
    R --> T[Authorized Tool Registry]
    D --> T
    C --> T
    P --> T
    T --> H[Hybrid Retrieval]
    T --> S[Secure SQL Engine]
    T --> G[Report Generator]
    H --> V[FAISS and BM25]
    H --> E[ONNX Embeddings]
    S --> DB[SQLite Business Database]
    O --> AI[AI Gateway]
    AI --> GEM[Gemini]
    AI --> GROQ[Groq]
    API --> APP[Application Database]
```

## Specialized AI Agents

| Agent | Responsibilities |
|---|---|
| Research | Document retrieval, summarization and cited findings |
| Data Analyst | Database exploration, SQL generation and statistical analysis |
| Compliance | Policy interpretation and business-record verification |
| Report | Consolidation of verified findings into intelligence reports |

The orchestration engine implements intent classification, agent selection, structured tool calls, shared execution context, per-agent permissions, resource budgets and execution tracing.

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Visualization | Recharts, Lucide |
| AI providers | Google Gemini, Groq |
| Embeddings | all-MiniLM-L6-v2, ONNX Runtime |
| Retrieval | FAISS, BM25, Reciprocal Rank Fusion |
| Database | SQLite |
| SQL security | SQLGlot, SQLite Authorizer |
| Document processing | PyMuPDF, python-docx |
| Testing | Pytest, HTTPX, Ruff |
| Deployment | Docker, Docker Compose, GitHub Actions |

## Evaluation Results

### System evaluation

The latest evaluation contains 21 cases covering SQL execution, security and agent workflows.

| Metric | Result |
|---|---:|
| SQL execution accuracy | 100% |
| Unsafe SQL rejection | 100% |
| Agent routing accuracy | 100% |
| Agent workflow completion | 100% |
| Expected answer matching | 75% |
| Workflow budget compliance | 100% |
| Tool execution success | 100% |
| Average agent latency | 9.01 seconds |
| Average AI requests per workflow | 3.25 |
| Total evaluation runtime | 36.25 seconds |

### Retrieval evaluation

| Metric | Result |
|---|---:|
| Evaluation queries | 12 |
| Recall@1 | 91.67% |
| Recall@3 | 91.67% |
| Recall@5 | 100% |
| Mean Reciprocal Rank | 0.9333 |
| Mean retrieval latency | 66.28 ms |

### Agent performance

| Workflow | Latency | Tokens | Tool calls |
|---|---:|---:|---:|
| Data Analyst | 6.57 s | 3,705 | 2 |
| Research | 5.46 s | 2,259 | 1 |
| Compliance | 10.66 s | 5,749 | 3 |
| Compliance and Report | 13.35 s | 5,684 | 4 |

These results represent controlled evaluations using synthetic enterprise data and a small document corpus. They are not guarantees of production performance or general-purpose accuracy. Answer matching uses expected text matching rather than comprehensive semantic evaluation.

## Enterprise Dataset

Mindful includes a reproducible synthetic business database.

| Table | Records |
|---|---:|
| Customers | 300 |
| Departments | 6 |
| Expenses | 2,000 |
| Revenue | 1,440 |
| Transactions | 5,000 |
| Risk events | 150 |
| **Total** | **8,896** |

Synthetic enterprise documents cover expense reimbursement, risk management, financial reporting, information security, procurement and customer policies.

## Security and Reliability

- Agent-specific tool permissions.
- Read-only SQLite connections.
- SQL abstract syntax tree validation.
- Authorized table and function allowlists.
- Database execution timeouts and row limits.
- Document upload validation.
- Prompt injection mitigation.
- Exact quotation and source identifier validation.
- Sanitized provider error logging.
- Bounded response repair.
- Persistent workflow execution traces.
- API credentials excluded from version control.

### Workflow limits

| Resource | Default limit |
|---|---:|
| AI requests | 6 |
| Tool calls | 5 |
| Workflow token budget | 12,000 |
| Workflow timeout | 90 seconds |
| Provider timeout | 25 seconds |
| Document upload size | 20 MB |
| SQL result rows | 500 |
| SQL execution timeout | 3 seconds |

Token accounting combines estimates and provider-reported usage.

## Application Preview

![Mindful Dashboard](docs/screenshots/overview.png)

## Application Screenshots

<h3 align="center">Enterprise Intelligence Dashboard</h3>

<p align="center">
  <img src="docs/screenshots/overview.png" width="100%">
</p>

<table>
  <tr>
    <td align="center">
      <b>AI Assistant</b>
      <img src="docs/screenshots/assistant.png" width="100%">
    </td>
    <td align="center">
      <b>Agent Playground</b>
      <img src="docs/screenshots/agent.png" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">
      <b>Document Management</b>
      <img src="docs/screenshots/documents.png" width="100%">
    </td>
    <td align="center">
      <b>Hybrid Search</b>
      <img src="docs/screenshots/search.png" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">
      <b>SQL Intelligence</b>
      <img src="docs/screenshots/sql.png" width="100%">
    </td>
    <td align="center">
      <b>Intelligence Reports</b>
      <img src="docs/screenshots/reports.png" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">
      <b>Analytics</b>
      <img src="docs/screenshots/analytics.png" width="100%">
    </td>
    <td align="center">
      <b>Execution History</b>
      <img src="docs/screenshots/history.png" width="100%">
    </td>
  </tr>
</table>

## Getting Started

### Option 1: Docker

Requirements:

- Docker
- Docker Compose
- Internet connection
- Gemini and Groq API keys

```bash
git clone https://github.com/codesbyrajkumar/mindful.git
cd mindful
cp .env.example .env
```

Configure your API keys in `.env`.

```env
MINDFUL_GEMINI_API_KEY=your_gemini_api_key
MINDFUL_GROQ_API_KEY=your_groq_api_key
```

Build and start the application:

```bash
docker compose up --build -d
```

Open:

```text
http://localhost:8000
```

Load the optional synthetic documents:

```bash
docker compose exec mindful python -m scripts.seed_documents
```

Stop the application:

```bash
docker compose down
```

Docker volumes preserve application data and generated reports.

### Option 2: Local development

Requirements:

- Python 3.12
- uv
- Node.js
- npm

```bash
git clone https://github.com/codesbyrajkumar/mindful.git
cd mindful
uv sync --frozen
cp .env.example .env
```

Configure your API keys and download the embedding model:

```bash
uv run python -m scripts.download_model
uv run python -m scripts.seed_business
```

Start the backend:

```bash
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Load the optional sample documents from another terminal:

```bash
uv run python -m scripts.seed_documents
```

Start the frontend:

```bash
cd frontend
npm ci
npm run dev
```

Open:

```text
http://localhost:5173
```

## Dashboard

The frontend includes ten application modules:

- Overview
- AI Assistant
- Agent Playground
- Documents
- Search Explorer
- SQL Intelligence
- Reports
- Analytics
- Execution History
- Settings

## Example Queries

**Research**

> Explain the expense reimbursement policy.

**Data Analytics**

> How many customers are in the database?

**Compliance**

> Count expenses with missing receipts above the policy threshold.

**Multi-Agent Reporting**

> Generate a report on expense receipt compliance.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/overview` | Application overview |
| GET | `/api/agents` | Agent catalogue |
| POST | `/api/agents/run` | Execute agent workflow |
| POST | `/api/documents/upload` | Upload document |
| GET | `/api/documents` | List documents |
| POST | `/api/search` | Hybrid document search |
| POST | `/api/chat` | Document intelligence chat |
| GET | `/api/sql/schema` | Database schema |
| POST | `/api/sql/ask` | Natural language SQL |
| POST | `/api/sql/execute` | Read-only SQL execution |
| GET | `/api/sql/financial-summary` | Financial summary |
| GET | `/api/reports` | Generated reports |
| GET | `/api/executions` | Workflow history |
| GET | `/api/executions/summary` | Execution analytics |

Interactive API documentation is available at `/docs`.

## Testing and Evaluation

```bash
uv run python -m pytest tests/ -q
uv run ruff check backend tests scripts
```

Retrieval evaluation:

```bash
uv run python -m scripts.evaluate_retrieval
```

System evaluation with the backend running:

```bash
uv run python -m evaluation.evaluate_system
```

Frontend verification:

```bash
cd frontend
npm run lint
npm run build
```

GitHub Actions is configured to automate backend testing, frontend builds, Docker image builds and container smoke tests.

## Project Structure

```text
mindful/
├── backend/
│   ├── agents/
│   ├── api/
│   ├── ingestion/
│   ├── intelligence/
│   ├── retrieval/
│   ├── security/
│   ├── services/
│   ├── sql/
│   ├── tools/
│   ├── config.py
│   ├── database.py
│   └── main.py
├── frontend/
├── evaluation/
├── scripts/
├── tests/
├── data/
├── reports/
├── docs/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Limitations

- Designed as a local enterprise intelligence demonstration.
- No production authentication or multi-tenant access control.
- AI responses depend on external provider availability and quotas.
- Citation validation verifies source references and quotations, not complete semantic entailment.
- Scanned PDFs requiring OCR are not supported.
- Evaluation uses synthetic data and a limited benchmark.
- Docker and CI configuration require successful build verification.

Do not expose the application publicly or upload confidential business documents without implementing appropriate security and data governance controls.

## Author

**Raj Kumar**

- GitHub: https://github.com/codesbyrajkumar
- LinkedIn: https://www.linkedin.com/in/raj-kumar15/

Built to demonstrate practical AI engineering, enterprise software development, financial intelligence, secure tool execution and multi-agent system design.