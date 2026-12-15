import os
import json
from gemini_ocr import extract_prescription
from adaption_parser import parse_prescription_line
from voice_gen import generate_voice
from languages import get_language

# Distinct, high-contrast colors for color-coded medicine card borders
CARD_COLORS = [
    "#2563EB",  # Blue
    "#16A34A",  # Green
    "#9333EA",  # Purple
    "#EA580C",  # Orange
    "#0D9488",  # Teal
    "#E11D48",  # Rose
]


def run_pipeline(
    image_path: str,
    audio_dir: str = "audio",
    language: str = "ta",
    run_id: str | None = None,
) -> list[dict]:
    """
    Runs the full Zero-Word Medication Plan pipeline:
    1. Extracts raw medicine lines from a prescription photo (Gemini OCR).
    2. Parses each line into structured dosage data + spoken text in the target language (Adaption Labs).
    3. Generates spoken audio files for each medicine (ElevenLabs).

    Returns a list of standardized medicine dictionaries ready for the web UI.
    """
    lang = get_language(language)
    medication_plan = []

    print(f"\n[Step 1/3] Reading prescription image: {image_path}")
    raw_lines = extract_prescription(image_path)

    if not raw_lines:
        print("No medicines were extracted from the image. Stopping pipeline.")
        return []

    print(f"Found {len(raw_lines)} medicine line(s). Target language: {lang.name} ({lang.code})")

    med_counter = 1
    for line in raw_lines:
        print(f"\n[Step 2/3] Parsing: {line}")
        parsed = parse_prescription_line(line, language=lang.code)

        if not parsed:
            print(f"Skipping line due to parsing error: {line}")
            continue

        if parsed.get("is_home_medication") is False:
            print(f"Skipping non-home medication: {parsed.get('medicine_name', line)}")
            continue

        med_id = f"med_{med_counter}"
        audio_filename = f"{med_id}_{run_id}.mp3" if run_id else f"{med_id}.mp3"
        spoken_text = parsed.get("spoken_instruction") or parsed.get("spoken_tamil") or ""
        audio_path = os.path.join(audio_dir, audio_filename)

        if spoken_text:
            print(f"[Step 3/3] Generating {lang.name} voice for {med_id}...")
            try:
                generate_voice(text=spoken_text, output_path=audio_path, language=lang.code)
            except Exception as e:
                print(f"Voice generation failed for {med_id}: {e}")
                audio_path = ""
        else:
            audio_path = ""

        card_color = CARD_COLORS[(med_counter - 1) % len(CARD_COLORS)]

        med_item = {
            "id": med_id,
            "raw_text": line,
            "medicine_name": parsed.get("medicine_name", "Unknown Medicine"),
            "form": parsed.get("form", "tablet"),
            "strip_image_path": "",
            "card_color": card_color,
            "slots": parsed.get("slots", []),
            "pills_per_dose": parsed.get("pills_or_spoons_per_dose", 1),
            "food": parsed.get("food", "any"),
            "duration_days": parsed.get("duration_days"),
            "spoken_instruction": spoken_text,
            "audio_path": audio_path,
            "language": lang.code,
            "language_name": lang.name,
            "language_native": lang.native_name,
        }

        medication_plan.append(med_item)
        med_counter += 1

    print(f"\nPipeline complete! Processed {len(medication_plan)} home medication(s).")
    return medication_plan


if __name__ == "__main__":
    test_image = "sample_rx.jpeg"

    if not os.path.exists(test_image):
        print(f"Setup required: Please place a prescription photo named '{test_image}' in this folder.")
    else:
        plan = run_pipeline(test_image, language="ta")

        print("\n--- Final Pipeline Output (JSON) ---")
        print(json.dumps(plan, indent=2, ensure_ascii=False))
