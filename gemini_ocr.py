import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from PIL import Image

# Load environment variables from .env file (automatically finds GEMINI_API_KEY)
load_dotenv()

# Define the Pydantic schema for structured JSON output
class MedicineItem(BaseModel):
    raw_medicine_line: str = Field(
        description="The exact medicine name, strength, dosage shorthand (e.g., 1-0-1), meal timing (e.g., PC/AC), and duration."
    )

class PrescriptionExtract(BaseModel):
    medicines: list[MedicineItem]

def extract_prescription(image_path: str) -> list[str]:
    """
    Reads a prescription image and extracts raw medicine lines using Gemini 2.5 Flash.
    """
    # 1. Initialize the official Gemini client
    client = genai.Client()

    # 2. Open the image using PIL (Pillow)
    try:
        image = Image.open(image_path)
    except FileNotFoundError:
        print(f"Error: Could not find the image at '{image_path}'")
        return []

    # 3. Configure the API to return JSON structured by our Pydantic schema
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        # Using model_json_schema() to generate the JSON schema dictionary from Pydantic
        response_schema=PrescriptionExtract.model_json_schema(),
        temperature=0.1, # Keep temperature low for precise data extraction
    )

    prompt = (
        "You are reading a handwritten Indian medical prescription."
        "Carefully read this handwritten doctor's prescription. "
        "Extract every prescribed medicine, dosage frequency (e.g., OD, BD, TDS, 1-0-1), meal timing (BF/AF/PC/AC), route (Tab, Cap, Syp, Inj), and duration."
        "Use common Indian pharmaceutical brand and generic names (such as Para / Paracetamol, Azithro, Razo, Limcee, Dolo, Augmentin, Pan-D) to resolve ambiguous handwritten vowels.."
    )

    # 4. Call the Gemini 2.5 Flash model
    print("Analyzing prescription...")
    response = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=[image, prompt],
        config=config
    )

    # 5. Parse the returned JSON string and extract just the text lines
    try:
        # The model returns a JSON string matching our schema
        extracted_data = json.loads(response.text)
        
        # Pull out just the 'raw_medicine_line' from each dictionary in the list
        raw_lines = [item["raw_medicine_line"] for item in extracted_data.get("medicines", [])]
        return raw_lines
        
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Failed to parse the JSON response: {e}")
        print("Raw response was:", response.text)
        return []

# Test block runs only if this file is executed directly
if __name__ == "__main__":
    test_image = "sample_rx.jpeg"
    
    # Check if the sample image exists to prevent crashes
    if not os.path.exists(test_image):
        print(f"Setup required: Please place a prescription photo named '{test_image}' in this folder.")
    else:
        results = extract_prescription(test_image)
        
        print("\n--- Step 1 Output: Extracted Medicines ---")
        for idx, line in enumerate(results, start=1):
            print(f"{idx}. {line}")