from google import genai

from app.core.config import settings
from app.core.prompts import build_prompt

client = genai.Client(api_key=settings.GOOGLE_API_KEY)

def generate_answer(context: str, question: str, history: str= "") -> str:

    prompt = build_prompt(context=context, question=question, history=history)
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)

    return response.text