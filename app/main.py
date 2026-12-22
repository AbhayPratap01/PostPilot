
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app = FastAPI(
    title="Automated Multi-Platform Posting System",
    description="Automated social media publishing API",
    version="1.0.0"
)

# Comma-separated list; defaults cover the deployed site and local Vite dev server
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "https://post-pilot-lac.vercel.app,http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Multi-Platform Posting API is running",
        "status": "healthy"
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(router)
