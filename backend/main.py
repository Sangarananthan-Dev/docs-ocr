import os
# Disable Hugging Face symlinks on Windows to avoid privilege issues
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Trust Fund OCR API",
    description="Backend API for parsing trust fund statement PDFs using Docling",
    version="1.0.0"
)

# Enable CORS for Next.js frontend (default dev port is 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For POC, allow all. In production, restrict to frontend domain.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Trust Fund OCR API. Go to /docs for interactive Swagger UI."}

@app.get("/health")
async def health():
    return {"status": "healthy"}
