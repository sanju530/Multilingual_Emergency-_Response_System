## Server setup (Windows)

### 1) Install system deps
- Install FFmpeg and add it to PATH. Download from `https://www.gyan.dev/ffmpeg/builds/`.
- If you have an NVIDIA GPU and want acceleration, install CUDA Toolkit matching your PyTorch version.

### 2) Create venv
```powershell
cd projectserver
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Note: For Windows + GPU, install PyTorch/torchaudio from `https://pytorch.org/get-started/locally/` first, then run `pip install -r requirements.txt` to get the rest.

### 3) Run the server
```powershell
cd projectserver
set FLASK_DEBUG=1
python app.py
```

The API will listen on `http://localhost:8000`.

### 3b) Run the WebSocket server (FastAPI)
```powershell
# From project root
python -m uvicorn projectserver.ws_server:app --host 0.0.0.0 --port 8080 --reload

# Or from inside projectserver directory
cd projectserver
python -m uvicorn ws_server:app --host 0.0.0.0 --port 8080 --reload
```

Then open:
- `http://localhost:8080/health` → should return `{ "status": "ok" }`
- `http://localhost:8080/docs` → interactive API docs

WebSocket URL examples:
- Local dev: `ws://localhost:8080/ws/audio`
- HTTPS page / remote: use `wss://` via ngrok/localtunnel or your own TLS endpoint

Common errors:
- `ModuleNotFoundError: No module named 'server'` → use the correct module path:
  - From root: `projectserver.ws_server:app`
  - From `projectserver/`: `ws_server:app`

### 4) API endpoints
- POST `/upload`
  - form-data: `audio` (file), optional `location` (string)
  - returns JSON `{ transcript, classification, location }`
- GET `/health` → `{ status: "ok" }`

### 5) Environment variables
- `ROBERTA_MODEL_NAME` to choose a different zero-shot classifier (default: `joeddav/xlm-roberta-large-xnli`).
- `CANDIDATE_LABELS` comma-separated list to override default labels.

### 6) Client example (curl)
```bash
curl -X POST http://localhost:5000/upload \
  -F "audio=@path/to/audio.wav" \
  -F "location=Bengaluru"
```


