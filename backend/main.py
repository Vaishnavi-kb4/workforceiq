"""
WorkforceIQ Backend — FastAPI Application
Hiring Intelligent Agent powered by OpenAI GPT-4o
"""
import os
from dotenv import load_dotenv

# Load environment variables FIRST before importing any routers which might evaluate env vars
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import hiring, agents

app = FastAPI(
    title="WorkforceIQ Hiring Agent API",
    description="AI-powered hiring intelligence using OpenAI GPT-4o for resume analysis and candidate evaluation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
# Use a regex to allow any localhost / 127.0.0.1 port, plus the configured
# production frontend URL if one is ever set.
_extra_origins = [
    o for o in [
        os.getenv("FRONTEND_URL"),
        os.getenv("FRONTEND_URL_ALT"),
    ] if o and not o.startswith("http://localhost") and not o.startswith("http://127.0.0.1")
]

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_origins=_extra_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(hiring.router)
app.include_router(agents.router)



# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    api_key_set = bool(os.getenv("OPENAI_API_KEY", "").startswith("sk-"))
    return {
        "status": "healthy",
        "openai_configured": api_key_set,
        "model": os.getenv("OPENAI_MODEL", "gpt-4o"),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True,
    )
