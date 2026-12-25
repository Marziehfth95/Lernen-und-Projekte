
from fastapi import FastAPI
from backend.app.definitions import router as definitions_router

app = FastAPI(
    title="GovernanceFlow AI",
    description=(
        "AI-powered regulatory compliance, document intelligence "
        "and governance workflow platform."
    ),
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "project": "GovernanceFlow AI",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "governanceflow-backend"
    }

app.include_router(definitions_router)
