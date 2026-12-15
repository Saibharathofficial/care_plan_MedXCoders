import os
import shutil
import uuid
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Import from your pipeline.py (supports either process_prescription or run_pipeline)
try:
    from pipeline import process_prescription
except ImportError:
    from pipeline import run_pipeline as process_prescription

# Ensure required directories exist before mounting
UPLOAD_DIR = Path("uploads")
AUDIO_DIR = Path("audio")
UPLOAD_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Zero-Word Medication Plan")

# Allow local testing from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directories for audio files and uploaded images
app.mount("/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


def normalize_web_path(file_path: str) -> str:
    """Converts OS paths like 'audio\\med_1.mp3' into '/audio/med_1.mp3'."""
    if not file_path:
        return ""
    clean = file_path.replace("\\", "/").lstrip("/")
    return f"/{clean}"


@app.get("/")
async def serve_frontend():
    """Serves the single-file mobile web app."""
    return FileResponse("index.html")


@app.post("/api/analyze")
async def analyze_prescription(file: UploadFile = File(...)):
    """
    Accepts a prescription photo, saves it to uploads/, runs the AI pipeline,
    normalizes paths for the browser, and returns the JSON schedule.
    """
    ext = Path(file.filename or "rx.jpg").suffix or ".jpg"
    saved_name = f"rx_{uuid.uuid4().hex[:8]}{ext}"
    saved_path = UPLOAD_DIR / saved_name

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        meds = process_prescription(str(saved_path))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")

    # Normalize audio and image paths to forward-slash web URLs
    for med in meds:
        med["audio_path"] = normalize_web_path(med.get("audio_path", ""))
        med["strip_image_path"] = normalize_web_path(med.get("strip_image_path", ""))

    return meds


@app.post("/api/strip-photo/{med_id}")
async def upload_strip_photo(med_id: str, file: UploadFile = File(...)):
    """
    Allows the caregiver to attach a real photo of the medicine strip/bottle
    for a specific medicine card.
    """
    ext = Path(file.filename or "strip.jpg").suffix or ".jpg"
    saved_name = f"strip_{med_id}_{uuid.uuid4().hex[:6]}{ext}"
    saved_path = UPLOAD_DIR / saved_name

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "med_id": med_id,
        "strip_image_path": normalize_web_path(str(saved_path)),
    }
    