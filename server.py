import shutil
import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from languages import DEFAULT_LANGUAGE_CODE, get_language, list_languages_payload
from voice_gen import generate_voice

# Import from pipeline.py (supports either process_prescription or run_pipeline)
try:
    from pipeline import process_prescription
except ImportError:
    from pipeline import run_pipeline as process_prescription

UPLOAD_DIR = Path("uploads")
AUDIO_DIR = Path("audio")
UPLOAD_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Zero-Word Medication Plan")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


class RegenerateVoiceRequest(BaseModel):
    med_id: str
    text: str
    language: str = DEFAULT_LANGUAGE_CODE


def normalize_web_path(file_path: str) -> str:
    """Converts OS paths like 'audio\\med_1.mp3' into '/audio/med_1.mp3'."""
    if not file_path:
        return ""
    clean = file_path.replace("\\", "/").lstrip("/")
    return f"/{clean}"


def _format_meds_response(meds: list[dict]) -> list[dict]:
    for med in meds:
        med["audio_path"] = normalize_web_path(med.get("audio_path", ""))
        med["strip_image_path"] = normalize_web_path(med.get("strip_image_path", ""))
    return meds


@app.get("/")
async def serve_frontend():
    """Serves the single-file mobile & desktop responsive web app."""
    return FileResponse("index.html")


@app.get("/api/languages")
async def get_languages():
    """Returns supported Indian and international languages."""
    return {
        "default": DEFAULT_LANGUAGE_CODE,
        "languages": list_languages_payload(),
    }


@app.post("/api/analyze")
async def analyze_prescription(
    file: UploadFile = File(...),
    language: str = Form(DEFAULT_LANGUAGE_CODE),
):
    """
    Accepts a prescription photo and target language, saves the photo to uploads/,
    runs the AI pipeline, normalizes paths for the browser, and returns the JSON schedule.
    """
    ext = Path(file.filename or "rx.jpg").suffix or ".jpg"
    saved_name = f"rx_{uuid.uuid4().hex[:8]}{ext}"
    saved_path = UPLOAD_DIR / saved_name

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    lang = get_language(language)
    run_id = uuid.uuid4().hex[:6]

    try:
        meds = process_prescription(str(saved_path), language=lang.code, run_id=run_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")

    return _format_meds_response(meds)


@app.post("/api/analyze-sample")
async def analyze_sample_prescription(language: str = Form(DEFAULT_LANGUAGE_CODE)):
    """Runs the pipeline on the bundled sample_rx.jpeg for quick testing."""
    sample_path = Path("sample_rx.jpeg")
    if not sample_path.exists():
        raise HTTPException(status_code=404, detail="Sample prescription image not found.")

    lang = get_language(language)
    run_id = uuid.uuid4().hex[:6]

    try:
        meds = process_prescription(str(sample_path), language=lang.code, run_id=run_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")

    return _format_meds_response(meds)


@app.post("/api/regenerate-voice")
async def regenerate_voice(payload: RegenerateVoiceRequest):
    """Regenerates spoken audio for an edited instruction or updated language."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Instruction text cannot be empty.")

    lang = get_language(payload.language)
    filename = f"{payload.med_id}_{uuid.uuid4().hex[:6]}.mp3"
    output_path = AUDIO_DIR / filename

    try:
        generate_voice(text=text, output_path=str(output_path), language=lang.code)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice generation failed: {e}")

    return {
        "med_id": payload.med_id,
        "audio_path": normalize_web_path(str(output_path)),
        "language": lang.code,
    }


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
