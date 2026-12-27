from fastapi import FastAPI
from pydantic import BaseModel
from app.analyzer import analyze_log, analyze_with_ai

app = FastAPI(
    title="AI CI/CD Failure Analyzer",
    description="An AI-powered DevOps troubleshooting application",
    version="1.0.0"
)


class LogRequest(BaseModel):
    log_text: str


@app.get("/")
def home():
    return {
        "message": "AI CI/CD Failure Analyzer is running!",
        "status": "healthy"
    }


@app.get("/health")
def health():
    return {"status": "UP"}


@app.get("/api/info")
def project_info():
    return {
        "project": "AI CI/CD Failure Analyzer",
        "language": "Python",
        "ai_provider": "Google Gemini",
        "ci_cd": "Jenkins",
        "containerization": "Docker"
    }


@app.post("/api/analyze")
def analyze_pipeline(request: LogRequest):
    result = analyze_log(request.log_text)

    ai_result = None

    if result["status"] == "failure":
        ai_result = analyze_with_ai(request.log_text)

    return {
        "basic_analysis": result,
        "ai_analysis": ai_result
    }
