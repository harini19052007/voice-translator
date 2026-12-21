import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from google import genai
from pydantic import BaseModel, Field

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

client = genai.Client(api_key=API_KEY)
app = FastAPI(title="Voice Translator Backend")

BASE_DIR = Path(__file__).resolve().parent


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    source_lang: str = Field(default="en-US", min_length=2, max_length=20)
    target_lang: str = Field(default="ta-IN", min_length=2, max_length=20)


class TranslateResponse(BaseModel):
    translated_text: str


@app.get("/")
def serve_frontend():
    index_path = BASE_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found.")
    return FileResponse(index_path)


@app.post("/translate", response_model=TranslateResponse)
def translate_text(req: TranslateRequest):
    cleaned_text = req.text.strip()
    if not cleaned_text:
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    prompt = (
        f"Translate the following text from {req.source_lang} to {req.target_lang}. "
        "Return only the translated text with no quotes, notes, or explanations.\n\n"
        f"{cleaned_text}"
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Translation failed: {exc}") from exc

    translated = (response.text or "").strip()
    if not translated:
        raise HTTPException(status_code=502, detail="Empty translation returned.")

    return TranslateResponse(translated_text=translated)
