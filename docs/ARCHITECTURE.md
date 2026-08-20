# SENTINEL-X System Architecture

## 1. Overview

SENTINEL-X is designed as a modern, decoupled platform for AI-driven SOC investigation and security testing.

```
+-----------------------------------------------------------------------+
|                         Frontend (Next.js 14)                         |
|    Dashboard  |  Investigations  |  Network  |  Evidence  |  Reports   |
+-----------------------------------+-----------------------------------+
                                    |
                                REST API (HTTP)
                                    |
v-----------------------------------v-----------------------------------v
|                          Backend (FastAPI)                            |
|                                                                       |
|  +-------------------+   +--------------------+   +----------------+  |
|  |   API Routes      |   | AI Provider Abstr. |   | Tool Registry  |  |
|  | (/api/investig...) |   | (Mock/Gemini/OpenAI|   |  & Validator   |  |
|  +---------+---------+   +---------+----------+   +-------+--------+  |
|            |                       |                      |           |
|            +-----------------------+----------------------+           |
|                                    |                                  |
|                         SQLAlchemy ORM / Core                         |
+------------------------------------+----------------------------------+
                                     |
                                 PostgreSQL
```

## 2. Component Architecture

### Frontend (Next.js / TypeScript)
- Built with React, Next.js App Router, and TypeScript.
- Pure black high-contrast theme (`#000000`) optimized for SOC operations.
- Interacts with backend API endpoints for real-time status and investigation tracking.

### Backend (Python / FastAPI)
- Asynchronous FastAPI framework providing REST APIs.
- Domain models built using Pydantic V2 for runtime validation.
- Database access managed through SQLAlchemy ORM with PostgreSQL.
- Provider-agnostic AI abstraction interface (`AIProvider`) allowing seamless swapping between mock providers, Google Gemini, OpenAI, or local models.

### Database Layer (PostgreSQL)
- Relational schema storing telemetry events, evidence, investigations, findings, attack graphs, and audit logs.
- Containerized via Docker Compose.
