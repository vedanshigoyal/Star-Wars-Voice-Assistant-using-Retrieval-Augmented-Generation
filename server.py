# server.py  — drop this in your starwars-voice-rag root
# Bridges the new voice frontend to your existing STT / RAG / TTS pipeline.
# Run with: uvicorn server:app --reload --port 8000

import os
import json
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from dotenv import load_dotenv
load_dotenv()

# ── your existing modules ──────────────────────────────────────────────────
from voice.stt import transcribe
from rag.generator import answer
from voice.tts import generate_audio   # see note below

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve TTS audio files temporarily
AUDIO_DIR = Path("./tmp_audio")
AUDIO_DIR.mkdir(exist_ok=True)
app.mount("/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")

# Serve the frontend
@app.get("/")
def index():
    return FileResponse("index.html")


@app.post("/chat")
async def chat(
    audio: UploadFile = File(...),
    history: str = Form(default="[]"),
):
    # 1. Save uploaded audio to temp file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name

    try:
        # 2. STT  →  transcript
        transcript = transcribe(tmp_path)
        os.unlink(tmp_path)

        if not transcript.strip():
            return {"transcript": "", "reply": "", "audio_url": ""}

        # 3. RAG + LLM  →  reply
        chat_history = json.loads(history)
        reply, updated_history = answer(transcript, chat_history)

        # 4. TTS  →  audio file
        audio_id = str(uuid.uuid4())
        audio_path = AUDIO_DIR / f"{audio_id}.mp3"
        generate_audio(reply, str(audio_path))   # saves file, doesn't play

        return {
            "transcript": transcript,
            "reply": reply,
            "audio_url": f"/audio/{audio_id}.mp3",
            "history": updated_history,
        }

    except Exception as e:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise e


# ── Cleanup old audio files (keep last 20) ────────────────────────────────
@app.on_event("startup")
async def cleanup():
    files = sorted(AUDIO_DIR.glob("*.mp3"), key=lambda f: f.stat().st_mtime)
    for f in files[:-20]:
        f.unlink(missing_ok=True)