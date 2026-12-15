import os
import json
from dotenv import load_dotenv
from adaption import Adaption

# Load environment variables from .env file
load_dotenv()

# Initialize the Adaption Labs client using your API key
client = Adaption(api_key=os.getenv("ADAPTION_API_KEY"))

# Load the deployed model ID from .env, or fall back to the default stack
MODEL_ID = os.getenv("ADAPTION_MODEL_ID", "stack/gemma-4-26b-a4b-it-1")


def parse_prescription_line(raw_line: str) -> dict:
    """
    Sends a single raw prescription line to the fine-tuned Adaption Labs model
    and returns a structured Python dictionary with dosage details and spoken Tamil.
    """
    # 1. Build a strict prompt instructing the model to return ONLY valid JSON
    prompt = f"""You are a medical prescription shorthand parser.
Convert the following prescription line into ONLY a valid JSON object. Do not include any extra text, explanations, or markdown formatting.

Use these exact keys:
- "medicine_name": string (the name and strength of the medicine)
- "is_home_medication": boolean (true if taken at home, false if administered only in a clinic/hospital)
- "form": string (must be one of: "tablet", "capsule", "syrup", "drops", "ointment", "injection")
- "slots": list of strings (choose from: "morning", "afternoon", "evening", "night")
- "pills_or_spoons_per_dose": number (int or float, e.g., 1, 0.5, 2)
- "food": string (must be one of: "before_food", "after_food", "with_food", "any")
- "duration_days": integer or null (number of days, or null if not specified)
- "spoken_tamil": string (a simple, polite spoken Tamil instruction for a non-reading patient)

Prescription line: {raw_line}
"""

    # 2. Call the Adaption Labs Responses API
    print(f"Parsing line with {MODEL_ID}: '{raw_line}'...")
    response = client.responses.create(
        model=MODEL_ID,
        input=prompt
    )

    # 3. Extract the text output from the response
    raw_output = response.output_text.strip()

    # 4. Strip any accidental markdown code fences (e.g., ```json ... ```)
    if raw_output.startswith("```"):
        lines = raw_output.splitlines()
        # Remove the opening fence line (```json or ```)
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        # Remove the closing fence line (```)
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw_output = "\n".join(lines).strip()

    # 5. Parse the cleaned JSON string into a Python dictionary
    try:
        parsed_data = json.loads(raw_output)
        return parsed_data
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON from model output: {e}")
        print("Raw model output was:\n", raw_output)
        return {}


# Test block runs only if this file is executed directly
if __name__ == "__main__":
    if not os.getenv("ADAPTION_API_KEY"):
        print("Setup required: Please add ADAPTION_API_KEY to your .env file.")
    else:
        test_line = "T. Razo 1-0-1 (BF) x 3 days"
        result = parse_prescription_line(test_line)

        print("\n--- Step 2B Output: Parsed Prescription ---")
        # ensure_ascii=False prints Tamil characters cleanly instead of Unicode escape codes
        print(json.dumps(result, indent=2, ensure_ascii=False))
        