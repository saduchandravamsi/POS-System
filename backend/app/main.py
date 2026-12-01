from fastapi import FastAPI

app = FastAPI(
    title="POS System API",
    description="Backend API for the POS application",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "POS System API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }