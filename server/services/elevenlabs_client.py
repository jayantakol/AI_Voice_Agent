import os
import uuid
import requests
from typing import Optional

BASE_URL = "https://api.elevenlabs.io/v1"


class ElevenLabsClient:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise RuntimeError("Missing ELEVENLABS_API_KEY environment variable")
        self.headers = {
            "xi-api-key": self.api_key
        }

    def create_voice_clone(self, name: str, audio_path: str) -> str:
        url = f"{BASE_URL}/voices/add"
        files = {
            "files": open(audio_path, "rb"),
        }
        data = {
            "name": name,
            "description": "Cloned via AI Voice Agent",
        }
        resp = requests.post(url, headers=self.headers, files=files, data=data, timeout=120)
        if resp.status_code >= 300:
            raise RuntimeError(f"Clone failed: {resp.status_code} {resp.text}")
        body = resp.json()
        return body.get("voice_id")

    def text_to_speech(self, voice_id: str, text: str, language: Optional[str] = None) -> str:
        # ElevenLabs supports multilingual synthesis; we pass text directly.
        url = f"{BASE_URL}/text-to-speech/{voice_id}"
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.6,
                "similarity_boost": 0.8,
                "style": 0.2,
                "use_speaker_boost": True
            }
        }
        headers = {
            **self.headers,
            "accept": "audio/mpeg",
            "content-type": "application/json",
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        if resp.status_code >= 300:
            raise RuntimeError(f"TTS failed: {resp.status_code} {resp.text}")

        # Save MP3 then convert to WAV via simple re-encode using soundfile/librosa path
        tmp_dir = os.path.join(os.path.dirname(__file__), "..", "tmp", "outputs")
        os.makedirs(tmp_dir, exist_ok=True)
        mp3_path = os.path.abspath(os.path.join(tmp_dir, f"tts_{uuid.uuid4().hex}.mp3"))
        with open(mp3_path, "wb") as f:
            f.write(resp.content)

        # Convert to wav for consistent post-process
        wav_path = mp3_path.replace(".mp3", ".wav")
        try:
            import librosa
            import soundfile as sf
            y, sr = librosa.load(mp3_path, sr=24000, mono=True)
            sf.write(wav_path, y, sr)
        finally:
            try:
                os.remove(mp3_path)
            except Exception:
                pass
        return wav_path 