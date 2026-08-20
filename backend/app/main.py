from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger
from app.core.database import Base, engine
from app.api.routes import (
    health,
    investigations,
    events,
    evidence,
    findings,
    tools,
    reports,
    evaluations,
    scenarios,
    ingestion,
    correlation,
    guard
)

from contextlib import asynccontextmanager
from app.core.database import Base, engine, init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing SENTINEL-X FastAPI Backend...")
    try:
        init_db()
        logger.info("Database schemas verified successfully.")
    except Exception as e:
        logger.warning(f"Database schema initialization deferred: {str(e)}")
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="SENTINEL-X AI SOC Investigator & Adversarial Security Lab API",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router)
app.include_router(investigations.router)
app.include_router(events.router)
app.include_router(evidence.router)
app.include_router(findings.router)
app.include_router(tools.router)
app.include_router(reports.router)
app.include_router(evaluations.router)
app.include_router(scenarios.router)
app.include_router(ingestion.router)
app.include_router(correlation.router)
app.include_router(guard.router)

@app.get("/")
def root():
    return {
        "service": "SENTINEL-X AI SOC Platform API",
        "version": settings.VERSION,
        "docs_url": "/docs"
    }
