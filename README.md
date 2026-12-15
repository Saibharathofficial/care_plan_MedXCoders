# Care Plan — Zero-Word Medication Plan (Prototype)

> **Status:** 🚧 **Prototype** — Early working prototype built for **MedXCoders**.

A prototype web application and AI pipeline that converts handwritten medical prescriptions into a visual, color-coded medication schedule with spoken Tamil voice instructions for patients and caregivers.

## How It Works

1. **Prescription OCR (`gemini_ocr.py`)**  
   Reads a handwritten prescription image using Google Gemini (`google-genai`) with structured JSON output (`Pydantic`) to extract raw medicine lines.
2. **Shorthand Parsing & Tamil Translation (`adaption_parser.py`)**  
   Uses an Adaption Labs model (`ADAPTION_MODEL_ID`, defaulting to `stack/gemma-4-26b-a4b-it-1`) to convert prescription shorthand into structured fields (`medicine_name`, `is_home_medication`, `form`, `slots`, `pills_or_spoons_per_dose`, `food`, `duration_days`) and a plain spoken Tamil instruction (`spoken_tamil`).
3. **Voice Generation (`voice_gen.py`)**  
   Converts the spoken Tamil instruction into an `.mp3` audio clip using ElevenLabs (`eleven_multilingual_v2`).
4. **Pipeline Orchestration (`pipeline.py`)**  
   Runs OCR, parsing, filtering of clinic-only medications, audio generation, and color-coding (`run_pipeline`).
5. **Web App (`server.py` & `index.html`)**  
   A FastAPI server serving a single-file mobile-style web UI (`index.html`) with endpoints to analyze prescription photos (`POST /api/analyze`) and attach real medicine strip/bottle photos (`POST /api/strip-photo/{med_id}`).

## Repository Contents

- `server.py` — FastAPI backend serving `index.html`, `/api/analyze`, `/api/strip-photo/{med_id}`, `/audio`, and `/uploads`
- `index.html` — Single-file mobile-oriented caregiver and patient UI
- `pipeline.py` — End-to-end prescription processing pipeline
- `gemini_ocr.py` — Prescription image extraction using Gemini
- `adaption_parser.py` — Prescription shorthand parser using Adaption Labs
- `voice_gen.py` — Spoken Tamil audio generator using ElevenLabs
- `seed_rx.jsonl` — Seed/training examples mapping Indian prescription shorthand to structured JSON and spoken Tamil
- `sample_rx.jpeg` — Sample prescription image for local testing
- `.env.example` — Template for required environment variables

## Quick Start (Local Prototype)

1. Create and activate a Python virtual environment, then install dependencies (`fastapi`, `uvicorn`, `python-multipart`, `python-dotenv`, `google-genai`, `pydantic`, `pillow`, `adaption`, `elevenlabs`).
2. Copy `.env.example` to `.env` and set your API keys:
   - `GEMINI_API_KEY`
   - `ADAPTION_API_KEY`
   - `ADAPTION_MODEL_ID`
   - `ELEVENLABS_API_KEY`
3. Run the server from the project directory:
   ```bash
   uvicorn server:app --reload
   ```
4. Open `http://127.0.0.1:8000` in your browser.
