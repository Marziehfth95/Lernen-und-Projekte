
from fastapi import FastAPI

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
