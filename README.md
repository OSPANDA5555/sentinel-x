# SENTINEL-X
### AI SOC Investigator & Adversarial Security Lab

SENTINEL-X is an autonomous AI-driven Security Operations Center (SOC) investigation platform and adversarial security testing environment designed to simulate enterprise network environments, correlate security telemetry, construct attack graphs, and evaluate AI analyst performance under adversarial conditions.

---

## 🏛️ High-Level Architecture

SENTINEL-X is built with a decoupled microservice-ready architecture:

- **Frontend:** Next.js (React 18+, TypeScript, Tailwind CSS) featuring a pure-black (`#000000`) high-contrast SOC dashboard.
- **Backend:** FastAPI (Python 3.11+), Pydantic V2 schemas, SQLAlchemy ORM, and structured JSON logging.
- **Database:** PostgreSQL 16 provisioned via Docker Compose.
- **AI Abstraction:** Provider-agnostic engine support (`AIProvider` interface with support for Google Gemini, OpenAI, Claude, or local offline mocks).
- **Security Boundary:** 7-stage tool invocation validator enforcing strict allowlist checks, input schema validation, read-only constraints, and prompt injection isolation.

---

## 🚀 Quick Start (Local Setup)

### Prerequisites

- Node.js `v18+` or `v26+`
- Python `3.11+`
- Docker & Docker Compose

### 1. Database Setup with Docker Compose

```bash
# Start PostgreSQL database
docker compose up -d db
```

### 2. Backend Setup (FastAPI)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (optional but recommended)
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
uvicorn app.main:app --reload --port 8000
```

Verify backend health:
```bash
curl http://localhost:8000/health
```

### 3. Frontend Setup (Next.js)

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## 🧪 Running Tests

### Backend Test Suite

```bash
cd backend
python3.11 -m pytest tests -v
```

---

## 📁 Repository Structure

```
sentinel-x/
├── backend/            # FastAPI Application & Tests
│   ├── app/
│   │   ├── api/        # REST API Routes
│   │   ├── core/       # Config, Database, Logging
│   │   ├── models/     # SQLAlchemy Database Models
│   │   ├── schemas/    # Pydantic V2 Domain Schemas
│   │   ├── security/   # Security Boundaries & Rules
│   │   ├── services/   # AI Provider & Business Services
│   │   └── tools/      # Safety Registry & Tool Validators
│   └── tests/          # Pytest Test Suite
├── frontend/           # Next.js / TypeScript SOC UI
├── ai/                 # Prompts & Model Schemas
├── data/               # Telemetry, PCAPs, Scenarios
├── docs/               # System & Security Specs
├── docker-compose.yml  # Local Container Setup
└── README.md
```
