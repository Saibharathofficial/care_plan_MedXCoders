import os
import json
from pathlib import Path
from dotenv import load_dotenv
from adaption import Adaption
from languages import get_language

# Load environment variables from .env file next to this module
load_dotenv(Path(__file__).resolve().parent / ".env")

# Load the deployed model ID from .env, or fall back to the default stack
MODEL_ID = os.getenv("ADAPTION_MODEL_ID", "stack/gemma-4-26b-a4b-it-1")


def _get_client() -> Adaption:
    return Adaption(api_key=os.getenv("ADAPTION_API_KEY"))

VALID_FORMS = {"tablet", "capsule", "syrup", "drops", "ointment", "injection"}
VALID_SLOTS = {"morning", "afternoon", "evening", "night"}
VALID_FOODS = {"before_food", "after_food", "with_food", "any"}


def _normalize_parsed_data(data: dict) -> dict:
    """Normalize enum fields defensively in case the LLM varies casing or format."""
    if not isinstance(data, dict):
        return {}

    form = str(data.get("form", "tablet")).strip().lower()
    if form not in VALID_FORMS:
        form = "tablet"
    data["form"] = form

    raw_slots = data.get("slots", [])
    slots: list[str] = []
    if isinstance(raw_slots, list):
        if len(raw_slots) in (3, 4) and all(isinstance(x, (int, float)) for x in raw_slots):
            slot_names = ["morning", "afternoon", "night"] if len(raw_slots) == 3 else ["morning", "afternoon", "evening", "night"]
            slots = [name for flag, name in zip(raw_slots, slot_names) if flag]
        else:
            for item in raw_slots:
                s = str(item).strip().lower()
                if s in VALID_SLOTS and s not in slots:
                    slots.append(s)
    data["slots"] = slots

    raw_food = str(data.get("food", "any")).strip().lower().replace(" ", "_")
    if raw_food not in VALID_FOODS:
        if "before" in raw_food:
            raw_food = "before_food"
        elif "after" in raw_food:
            raw_food = "after_food"
        elif "with" in raw_food:
            raw_food = "with_food"
        else:
            raw_food = "any"
    data["food"] = raw_food

    spoken = data.get("spoken_instruction") or data.get("spoken_tamil") or ""
    data["spoken_instruction"] = str(spoken).strip()
    return data


def parse_prescription_line(raw_line: str, language: str = "ta") -> dict:
    """
    Sends a single raw prescription line to the Adaption Labs model
    and returns a structured Python dictionary with dosage details and spoken audio text
    in the requested target language.
    """
    lang = get_language(language)

    prompt = f"""You are a medical prescription shorthand parser.
Convert the following prescription line into ONLY a valid JSON object. Do not include any extra text, explanations, or markdown formatting.

Use these exact keys:
- "medicine_name": string (the name and strength of the medicine)
- "is_home_medication": boolean (true if taken at home, false if administered only in a clinic/hospital)
- "form": string (must be one of: "tablet", "capsule", "syrup", "drops", "ointment", "injection")
- "slots": list of strings (choose from: "morning", "afternoon", "evening", "night"; empty list [] if SOS / as needed)
- "pills_or_spoons_per_dose": number (int or float, e.g., 1, 0.5, 2)
- "food": string (must be one of: "before_food", "after_food", "with_food", "any")
- "duration_days": integer or null (number of days, or null if not specified)
- "spoken_instruction": string (a short, warm, simple, polite spoken instruction in {lang.name} ({lang.native_name}) written in {lang.script_hint} for a patient who cannot read. Avoid medical jargon or abbreviations, mention when to take it, meal timing, dose quantity, and duration clearly so text-to-speech sounds natural.)

Prescription line: {raw_line}
"""

    print(f"Parsing line with {MODEL_ID} [{lang.code}]: '{raw_line}'...")
    client = _get_client()
    response = client.responses.create(
        model=MODEL_ID,
        input=prompt,
    )

    raw_output = response.output_text.strip()

    if raw_output.startswith("```"):
        lines = raw_output.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw_output = "\n".join(lines).strip()

    try:
        parsed_data = json.loads(raw_output)
        return _normalize_parsed_data(parsed_data)
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON from model output: {e}")
        print("Raw model output was:\n", raw_output)
        return {}


if __name__ == "__main__":
    if not os.getenv("ADAPTION_API_KEY"):
        print("Setup required: Please add ADAPTION_API_KEY to your .env file.")
    else:
        test_line = "T. Razo 1-0-1 (BF) x 3 days"
        result = parse_prescription_line(test_line, language="hi")

        print("\n--- Step 2B Output: Parsed Prescription ---")
        print(json.dumps(result, indent=2, ensure_ascii=False))
