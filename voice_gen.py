import os
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

# Load environment variables from .env file (automatically finds ELEVENLABS_API_KEY)
load_dotenv()

# Initialize the ElevenLabs client
# It automatically picks up the ELEVENLABS_API_KEY from your environment variables
client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

def generate_voice(text: str, output_path: str = "audio/test_med.mp3", voice_id: str = "JBFqnCBsd6RMkjVDRZzb") -> str:
    """
    Converts translated instruction text to natural-sounding speech using ElevenLabs 
    and saves the output as an MP3 file.
    """
    # 1. Automatically create the parent directory if it doesn't exist (e.g., 'audio/')
    # os.path.dirname gets the folder part of the path (e.g., 'audio' from 'audio/test_med.mp3')
    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
        
    print(f"Generating audio for: '{text}'...")

    # 2. Call the ElevenLabs API
    # We use multilingual_v2 because it supports Tamil, Hindi, and many other languages natively
    audio_stream = client.text_to_speech.convert(
        text=text,
        voice_id=voice_id,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128"
    )

    # 3. Write the audio stream chunks to a file
    # The API returns a generator of byte chunks. We open the file in "wb" (write binary) mode.
    with open(output_path, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)
                
    return output_path

# Test block runs only if this script is executed directly
if __name__ == "__main__":
    # Test sentence in Tamil: "Take one tablet morning and night after food."
    test_text = "சாப்பிட்ட பிறகு காலை மற்றும் இரவு ஒரு மாத்திரை போடவும்."
    test_output = "audio/test_tamil.mp3"
    
    # Simple check to ensure the API key is set before trying the test
    if not os.getenv("ELEVENLABS_API_KEY"):
        print("Setup required: Please add ELEVENLABS_API_KEY to your .env file.")
    else:
        try:
            result_path = generate_voice(text=test_text, output_path=test_output)
            print(f"Saved audio to: {result_path}")
        except Exception as e:
            print(f"An error occurred during audio generation: {e}")
