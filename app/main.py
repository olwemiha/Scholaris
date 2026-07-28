from fastapi import FastAPI

app = FastAPI(
    title="Smart Campus Management System",
    description="A second-year IT portfolio project built with FastAPI.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Campus Management System API",
        "developer": "Your Name"
    }


@app.get("/health")
def health():
    return {
        "status": "Running"
    }