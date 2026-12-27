import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


def extract_errors(log_text: str) -> list:
    error_keywords = [
        "error",
        "failed",
        "failure",
        "exception",
        "fatal",
        "traceback"
    ]

    error_lines = []

    for line in log_text.splitlines():
        if any(keyword in line.lower() for keyword in error_keywords):
            error_lines.append(line.strip())

    return error_lines


def analyze_log(log_text: str) -> dict:
    errors = extract_errors(log_text)

    if not errors:
        return {
            "status": "success",
            "message": "No obvious errors found in the logs.",
            "errors": []
        }

    return {
        "status": "failure",
        "message": "Potential pipeline errors detected.",
        "errors": errors
    }


def analyze_with_ai(log_text: str) -> str:
    if not client:
        return "Gemini API key is not configured."

    prompt = f"""
    You are an experienced DevOps engineer.

    Analyze the following CI/CD pipeline logs.

    Explain:
    1. The probable root cause.
    2. Why the pipeline failed.
    3. Step-by-step recommended solution.
    4. How to prevent this issue in future.

    Keep the explanation beginner-friendly.

    Pipeline logs:
    {log_text}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or "Gemini returned an empty response."

    except Exception as error:
        return f"AI analysis failed: {error}"
