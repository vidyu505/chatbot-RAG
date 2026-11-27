from google import genai
from app.core.config import settings
import base64

speech_client = genai.Client(
    api_key=settings.GOOGLE_API_KEY,
    http_options={"api_version": "v1beta"}
)


def transcribe_audio(file_path: str) -> str :
    audio_file = speech_client.files.upload(file=file_path, config={"mime_type": "audio/m4a"})

    response = speech_client.interactions.create(
        model="gemini-3.5-transcribe",
        input=[
            {
                "type": "audio",
                "uri": audio_file.uri
            }
        ]
    )

    return response.output_text


def generate_speech(text: str) -> bytes :
    response = speech_client.interactions.create(
        model="gemini-3.8-flash-tts",
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                    }
                ]
            }
        ],
        response_format = {"type": "audio"},
            generation_config={
                "speech_config":[
                    {"voice": "Kore"}
                ]
            }    
    )
    return base64.b64decode(response.output_audio.data)