#!/usr/bin/env python3
"""
FastAPI server to analyze uploaded audio:
POST /analyze (multipart/form-data: audio=<file>, location?, google_maps_url?)
Returns transcript, classification, lexicon/priority, dispatch routing.
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import helper functions (make sure app.py is pure helper functions, no Flask!)
from app import transcribe_audio, classify_text, analyze_lexicon, build_routing_for_label


app = FastAPI(title="Emergency Analysis Server")

# Allow CORS for Expo app / frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> Dict[str, str]:
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/analyze")
async def analyze(
    audio: UploadFile = File(...),
    location: Optional[str] = Form(None),
    google_maps_url: Optional[str] = Form(None),
):
    """Analyze uploaded audio file + optional location"""

    if not audio.filename:
        raise HTTPException(status_code=400, detail="Empty audio filename")

    suffix = os.path.splitext(audio.filename)[1] or ".wav"
    temp_path = None

    try:
        # Save uploaded file to temp
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            temp_path = Path(tmp.name)
            content = await audio.read()
            tmp.write(content)

        # Run analysis pipeline
        transcript = transcribe_audio(str(temp_path))
        classification = classify_text(transcript.get("original", ""))
        lexicon = analyze_lexicon(transcript.get("original", ""))

        final_score = float(classification.get("score", 0.0)) * (
            0.5 + 0.5 * float(lexicon.get("urgency_score", 0.0))
        )
        final_label = classification.get("label", "unknown")
        routing = build_routing_for_label(final_label)

        if google_maps_url:
            print(f"🌍 Google Maps Link: {google_maps_url}")

        return JSONResponse(
            {
                "transcript": transcript,
                "classification": classification,
                "lexicon_analysis": lexicon,
                "ensemble_result": {
                    "final_label": final_label,
                    "final_score": final_score,
                    "routing": routing,
                },
                "location": location,
                "google_maps_url": google_maps_url,
            }
        )

    finally:
        if temp_path and temp_path.exists():
            try:
                os.remove(temp_path)
            except Exception:
                pass


def main() -> None:
    """Entry point for local run"""
    import uvicorn
    port = int(os.getenv("PORT", "8001"))  # default 8001 for your Expo app
    uvicorn.run("analysis_server:app", host="0.0.0.0", port=port, reload=False)


if __name__ == "__main__":
    main()
