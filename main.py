"""
FastAPI server for LLM Quiz Solver
Handles incoming POST requests and triggers the autonomous agent
"""

import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import uvicorn
from agent import run_agent

# Environment variables
EMAIL = os.getenv("EMAIL", "")
SECRET = os.getenv("SECRET", "")

# Track server uptime
start_time = time.time()


class QuizRequest(BaseModel):
    email: str
    secret: str
    url: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for the FastAPI app"""
    print("🚀 Server starting up...")
    print(f"📧 Configured email: {EMAIL}")
    print(f"🔑 Secret configured: {'Yes' if SECRET else 'No'}")
    yield
    print("👋 Server shutting down...")


app = FastAPI(
    title="LLM Quiz Solver",
    description="Autonomous agent for solving data analysis quizzes",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "LLM Quiz Solver API",
        "status": "running",
        "endpoints": {
            "health": "/healthz",
            "solve": "/solve (POST)",
        },
    }


@app.get("/healthz")
async def health_check():
    """Health check endpoint"""
    uptime = time.time() - start_time
    return {
        "status": "ok",
        "uptime_seconds": round(uptime, 2),
    }


@app.post("/solve")
async def solve_quiz(request: QuizRequest, background_tasks: BackgroundTasks):
    """
    Main endpoint for receiving quiz tasks
    Validates credentials and starts the agent in background
    """
    # Validate secret
    if request.secret != SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret")

    # Validate email
    if request.email != EMAIL:
        raise HTTPException(status_code=403, detail="Invalid email")

    # Start agent in background to avoid timeout
    background_tasks.add_task(run_agent, request.url, request.email, request.secret)

    # Return immediately
    return {"status": "ok"}


if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        log_level="info",
    )