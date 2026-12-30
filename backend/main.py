from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.documents import router as documents_router
from backend.api.search import router as search_router
from backend.config import get_settings
from backend.database import (
    get_app_connection,
    get_business_connection,
    init_app_db,
)
from scripts.seed_business import seed_business


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.prepare_directories()
    init_app_db()
    seed_business()
    yield


app = FastAPI(
    title="Mindful Intelligence API",
    description="Multi-Agent Enterprise AI Intelligence Platform",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(documents_router)
app.include_router(search_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/")
def root():
    return {
        "name": "Mindful",
        "version": "0.1.0",
        "status": "running",
        "documentation": "/docs",
    }


@app.get("/api/health")
def health():
    settings = get_settings()

    with get_app_connection() as connection:
        connection.execute("SELECT 1").fetchone()

    with get_business_connection() as connection:
        connection.execute("SELECT 1").fetchone()

    return {
        "status": "healthy",
        "application": settings.app_name,
        "database": "connected",
        "business_database": "connected",
        "environment": settings.environment,
    }


@app.get("/api/settings")
def settings_status():
    settings = get_settings()

    return {
        "application": settings.app_name,
        "providers": {
            "gemini": {
                "configured": bool(settings.gemini_api_key.get_secret_value()),
                "model": settings.gemini_model,
            },
            "groq": {
                "configured": bool(settings.groq_api_key.get_secret_value()),
                "model": settings.groq_model,
            },
        },
        "limits": {
            "max_tool_calls": settings.max_tool_calls,
            "max_ai_requests": settings.max_ai_requests,
            "max_workflow_tokens": settings.max_workflow_tokens,
            "workflow_timeout": settings.workflow_timeout,
            "max_upload_mb": settings.max_upload_mb,
            "max_sql_rows": settings.max_sql_rows,
        },
    }


@app.get("/api/overview")
def overview():
    with get_app_connection() as connection:
        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in (
                "documents",
                "chunks",
                "conversations",
                "executions",
                "reports",
            )
        }

    with get_business_connection() as connection:
        business_counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in (
                "departments",
                "customers",
                "revenue",
                "expenses",
                "transactions",
                "risk_events",
            )
        }

    return {
        **counts,
        "business_records": sum(business_counts.values()),
        "business_tables": business_counts,
    }
