## AI Voice Generation Agent

Production-ready voice cloning and multilingual TTS with age/gender styling.

### Features
- Upload short voice sample (WAV/MP3) and clone a custom voice
- Synthesize text in multiple languages (Hindi, Bengali, Oriya, English, Spanish)
- Age/Gender styles: Baby → Elderly with pitch/speed/clarity controls
- Privacy: uploaded samples deleted after cloning; generated audio stored temporarily
- REST API (FastAPI) + React UI (Vite + TypeScript)

### Backend (FastAPI)

1. Prereqs: Python 3.10+
2. Setup:
   - `cd server`
   - `python -m venv .venv && .venv/Scripts/activate` (Windows PowerShell) or `source .venv/bin/activate` (macOS/Linux)
   - `pip install -r requirements.txt`
   - Copy `.env.example` to `.env` and set `ELEVENLABS_API_KEY`
3. Run:
   - `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
4. API:
   - `POST /api/voice/upload` (multipart file)
   - `POST /api/voice/clone` (form: `upload_path`, `name`)
   - `POST /api/voice/generate` (JSON: `text`, `language`, `voice_profile_id`, `speaker_type`, `speed?`, `clarity?`)
   - `GET /api/audio/{filename}` (serve wav)

### Frontend (React + Vite + TS)

1. Prereqs: Node 18+
2. Setup:
   - `cd client`
   - `npm install`
3. Run dev:
   - `npm run dev`
4. Configure API base URL in `src/config.ts` if needed

### Security & Privacy
- Uploaded samples are deleted after cloning completes
- Generated audio kept in temp folder; set up a periodic cleanup in production
- Add authentication and storage policies before internet exposure

### Notes
- Language selection is passed to TTS model (multilingual). Provide text in selected language for best quality.
- Age/Gender styles are post-processing DSP adjustments; tune in `services/audio_postprocess.py`. 