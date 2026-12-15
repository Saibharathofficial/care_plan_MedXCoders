# Care Plan — Zero-Word Medication Plan (Prototype)

> **Status:** 🚧 **Prototype** — Early working prototype built for **MedXCoders**.

A prototype web application and AI pipeline that converts handwritten medical prescriptions into a visual, color-coded, accessible medication schedule with spoken voice instructions across major Indian and international languages.

## How It Works

1. **Prescription OCR (`gemini_ocr.py`)**  
   Reads a handwritten prescription image using Google Gemini (`google-genai`) with structured JSON output (`Pydantic`) to extract raw medicine lines.
2. **Shorthand Parsing & Multilingual Translation (`adaption_parser.py`, `languages.py`)**  
   Uses an Adaption Labs model (`ADAPTION_MODEL_ID`, defaulting to `stack/gemma-4-26b-a4b-it-1`) to convert prescription shorthand into structured fields (`medicine_name`, `is_home_medication`, `form`, `slots`, `pills_or_spoons_per_dose`, `food`, `duration_days`) and a plain spoken instruction (`spoken_instruction`) in the selected language.
3. **Multilingual Voice Generation (`voice_gen.py`)**  
   Converts the spoken instruction into an `.mp3` audio clip using ElevenLabs (`eleven_multilingual_v2` for 29 core languages including Tamil, Hindi, and major international languages; `eleven_v3` with `language_code` for Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Urdu, Assamese; and `eleven_flash_v2_5` for Vietnamese).
4. **Pipeline Orchestration (`pipeline.py`)**  
   Runs OCR, parsing, filtering of clinic-only medications, audio generation, and color-coding (`run_pipeline`).
5. **Responsive Accessible Web App (`server.py` & `index.html`)**  
   A FastAPI server serving a responsive single-file web UI (`index.html`) with:
   - **Caregiver Setup**: Language picker (Indian & International), drag-and-drop/camera prescription upload, sample prescription test button, audio preview & editable spoken text regeneration, and medicine strip photo attachment.
   - **Zero-Word Patient Mode**: Designed for non-reading and low-vision users with large time-of-day icon tabs (with colored medicine dot indicators), a sequential **Play All** audio button, visual before/after-food pictograms, week-grouped duration dots, tap-to-zoom strip photos, a **"Taken" checkmark** adherence toggle, and a 2-second long-press lock for caregiver verification.

## Supported Languages

- **Indian Languages**: Tamil (`ta`), Hindi (`hi`), Telugu (`te`), Kannada (`kn`), Malayalam (`ml`), Bengali (`bn`), Marathi (`mr`), Gujarati (`gu`), Punjabi (`pa`), Urdu (`ur`), Assamese (`as`)
- **International Languages**: English (`en`), Spanish (`es`), French (`fr`), Arabic (`ar`), Mandarin Chinese (`zh`), Portuguese (`pt`), German (`de`), Japanese (`ja`), Korean (`ko`), Italian (`it`), Russian (`ru`), Indonesian (`id`), Malay (`ms`), Turkish (`tr`), Vietnamese (`vi`)

## Repository Contents

- `server.py` — FastAPI backend serving `index.html`, `/api/languages`, `/api/analyze`, `/api/analyze-sample`, `/api/regenerate-voice`, `/api/strip-photo/{med_id}`, `/audio`, and `/uploads`
- `index.html` — Responsive, accessible single-file caregiver and patient UI
- `languages.py` — Language registry and ElevenLabs model mapping
- `pipeline.py` — End-to-end prescription processing pipeline
- `gemini_ocr.py` — Prescription image extraction using Gemini
- `adaption_parser.py` — Multilingual prescription shorthand parser using Adaption Labs
- `voice_gen.py` — Multilingual audio generator using ElevenLabs
- `seed_rx.jsonl` — Seed/training examples mapping Indian prescription shorthand to structured JSON and spoken Tamil
- `sample_rx.jpeg` — Sample prescription image for local testing
- `requirements.txt` — Python dependencies for local setup or cloud deployment
- `.env.example` — Template for required environment variables

## Quick Start (Local Prototype)

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set your API keys:
   - `GEMINI_API_KEY`
   - `ADAPTION_API_KEY`
   - `ADAPTION_MODEL_ID`
   - `ELEVENLABS_API_KEY`
3. Run the server from `C:\Users\admin\care_plan`:
   ```bash
   uvicorn server:app --reload
   ```
4. Open `http://127.0.0.1:8000` in your browser.
