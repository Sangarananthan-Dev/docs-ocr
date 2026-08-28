import os
import shutil
import uuid
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Disable Hugging Face symlinks on Windows to avoid privilege issues
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

from backend.src.extractor import TrustDocumentExtractor
from backend.src.glm_extractor import GLMDocumentExtractor

extractor = TrustDocumentExtractor()
glm_extractor = GLMDocumentExtractor()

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

# Initialize the extractor
extractor = TrustDocumentExtractor()

# Directory for storing uploaded files temporarily
UPLOAD_DIR = Path("backend/data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@app.get("/")
async def root():
    return {"message": "Welcome to the Trust Fund OCR API. Go to /docs for interactive Swagger UI."}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    engine: str = "docling"
):
    if engine == "glm":
        # GLM visual OCR supports formats convertible to images
        allowed_extensions = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif"}
    else:
        # Docling supports all parsed document types
        allowed_extensions = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".docx", ".xlsx", ".pptx"}

    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type for {engine} engine. Supported: {', '.join(allowed_extensions)}"
        )

    # Generate a unique filename to avoid collisions and allow side-by-side viewing
    file_id = f"{uuid.uuid4()}_{file.filename}"
    temp_file_path = UPLOAD_DIR / file_id

    try:
        # Save the uploaded file to disk
        with temp_file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Run extraction based on selected engine
        if engine == "glm":
            extraction_result = glm_extractor.extract(temp_file_path)
        else:
            extraction_result = extractor.extract(temp_file_path)
        
        # Return the extraction result along with the file_id so frontend can fetch the PDF
        return {
            "file_id": file_id,
            "filename": file.filename,
            "data": extraction_result
        }

    except ValueError as ve:
        # Clean up file in case of validation failure
        if temp_file_path.exists():
            temp_file_path.unlink()
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        # Clean up file in case of extraction failure
        if temp_file_path.exists():
            temp_file_path.unlink()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pdf/{file_id}")
async def get_pdf(file_id: str):
    file_path = UPLOAD_DIR / file_id
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    # Return the PDF file directly to be rendered in the browser/iframe
    return FileResponse(file_path, media_type="application/pdf", content_disposition_type="inline")
