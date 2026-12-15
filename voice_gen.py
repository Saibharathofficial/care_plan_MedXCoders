import os
from pathlib import Path
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from languages import get_language

# Load environment variables from .env file next to this module
load_dotenv(Path(__file__).resolve().parent / ".env")

DEFAULT_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")


def _get_client() -> ElevenLabs:
    return ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))


def generate_voice(
    text: str,
    output_path: str = "audio/test_med.mp3",
    voice_id: str = DEFAULT_VOICE_ID,
    language: str = "ta",
) -> str:
    """
    Converts translated instruction text to natural-sounding speech using ElevenLabs
    and saves the output as an MP3 file.
    """
    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    lang = get_language(language)
    model_id = os.getenv("ELEVENLABS_MODEL_ID") or lang.elevenlabs_model

    print(f"Generating {lang.name} ({model_id}) audio for: '{text}'...")

    convert_kwargs = {
        "text": text,
        "voice_id": voice_id,
        "model_id": model_id,
        "output_format": "mp3_44100_128",
    }
    if lang.pass_language_code and model_id != "eleven_multilingual_v2":
        convert_kwargs["language_code"] = lang.code

    client = _get_client()
    try:
        audio_stream = client.text_to_speech.convert(**convert_kwargs)
    except Exception as exc:
        # Fallback if a specific model/language_code is unavailable on the current API tier
        if model_id != "eleven_multilingual_v2":
            print(f"Primary model {model_id} failed ({exc}); retrying with eleven_multilingual_v2...")
            convert_kwargs["model_id"] = "eleven_multilingual_v2"
            convert_kwargs.pop("language_code", None)
            audio_stream = client.text_to_speech.convert(**convert_kwargs)
        else:
            raise

    with open(output_path, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)

    return output_path


if __name__ == "__main__":
    test_text = "சாப்பிட்ட பிறகு காலை மற்றும் இரவு ஒரு மாத்திரை போடவும்."
    test_output = "audio/test_tamil.mp3"

    if not os.getenv("ELEVENLABS_API_KEY"):
        print("Setup required: Please add ELEVENLABS_API_KEY to your .env file.")
    else:
        try:
            result_path = generate_voice(text=test_text, output_path=test_output, language="ta")
            print(f"Saved audio to: {result_path}")
        except Exception as e:
            print(f"An error occurred during audio generation: {e}")
