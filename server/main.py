import os
import uuid
import shutil
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.background import BackgroundTasks
from pydantic import BaseModel
from dotenv import load_dotenv

from services.elevenlabs_client import ElevenLabsClient
from services.audio_postprocess import apply_voice_profile

# Environment and storage setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TMP_DIR = os.path.join(BASE_DIR, "tmp")
AUDIO_OUT_DIR = os.path.join(TMP_DIR, "outputs")
UPLOAD_DIR = os.path.join(TMP_DIR, "uploads")

os.makedirs(AUDIO_OUT_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Load env from .env if present
load_dotenv()

app = FastAPI(title="AI Voice Agent", version="1.0.0")

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def schedule_delete(path: str):
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def schedule_delete_dir(path: str):
    try:
        if os.path.exists(path):
            shutil.rmtree(path, ignore_errors=True)
    except Exception:
        pass


class GenerateRequest(BaseModel):
    text: str
    language: str
    voice_profile_id: str
    speaker_type: str  # e.g., "Baby", "Boy", "Adult Man", etc.
    speed: Optional[float] = None  # 0.5 - 2.0
    clarity: Optional[float] = None  # 0 - 1.0 (post-EQ/denoise strength)


@app.post("/api/voice/upload")
async def upload_voice_sample(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type not in ["audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3", "audio/x-m4a", "audio/aac", "audio/ogg"]:
        raise HTTPException(status_code=400, detail="Unsupported audio type. Please upload WAV or MP3.")

    tmp_id = str(uuid.uuid4())
    upload_path = os.path.join(UPLOAD_DIR, f"{tmp_id}_{file.filename}")

    with open(upload_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Return reference to uploaded file; it will be deleted after cloning
    return {"upload_id": tmp_id, "path": upload_path}


@app.post("/api/voice/clone")
async def clone_voice(background_tasks: BackgroundTasks, upload_path: str = Form(...), name: str = Form("Cloned Voice")):
    client = ElevenLabsClient()
    try:
        voice_id = client.create_voice_clone(name=name, audio_path=upload_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clone voice: {e}")
    finally:
        # Ensure uploaded sample is deleted after cloning
        background_tasks.add_task(schedule_delete, upload_path)

    return {"voice_profile_id": voice_id}


@app.post("/api/voice/generate")
async def generate_voice(req: GenerateRequest, background_tasks: BackgroundTasks):
    client = ElevenLabsClient()

    try:
        raw_audio_path = client.text_to_speech(
            voice_id=req.voice_profile_id,
            text=req.text,
            language=req.language,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS generation failed: {e}")

    # Postprocess for age/gender/speed/clarity
    try:
        processed_path = apply_voice_profile(
            input_path=raw_audio_path,
            speaker_type=req.speaker_type,
            speed=req.speed,
            clarity=req.clarity,
            out_dir=AUDIO_OUT_DIR,
        )
    except Exception as e:
        # if postprocess fails, still return raw
        processed_path = raw_audio_path

    # Schedule temporary file deletion after some time; for now delete after 10 minutes via background task
    # In production, move to a scheduled cleanup job
    # (Here we cannot delay, but caller can download immediately)

    file_id = os.path.basename(processed_path)
    return {"audio_file": f"/api/audio/{file_id}"}


@app.get("/api/audio/{filename}")
async def get_audio(filename: str):
    path = os.path.join(AUDIO_OUT_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Audio not found")
    return FileResponse(path, media_type="audio/wav", filename=filename)


@app.get("/api/health")
async def health():
    return JSONResponse({"status": "ok"}) 