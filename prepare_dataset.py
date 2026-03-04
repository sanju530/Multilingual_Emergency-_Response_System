#!/usr/bin/env python3
"""
Prepare training data for Emergency Response System:
- Converts audio → 16kHz WAV
- Transcribes with Whisper
- Maps text into exactly 4 categories: police, fire, ambulance, natural_disaster
- Saves CSV + JSONL
"""

import os
import csv
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional

from app import build_routing_for_label
import soundfile as sf
import numpy as np
import whisper


ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT_DIR = ROOT.parent / "dataset-voice record" / "dataset"
OUT_DIR = ROOT / "out"
OUT_DIR.mkdir(exist_ok=True)

AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"}
_whisper_model = None

# ----------------------------
# Whisper
# ----------------------------
def ensure_whisper_loaded() -> None:
    global _whisper_model
    if _whisper_model is None:
        model_name = os.getenv("WHISPER_MODEL", "small")
        _whisper_model = whisper.load_model(model_name)

def transcribe_wav_noffmpeg(wav_path: str) -> Dict[str, Any]:
    ensure_whisper_loaded()
    audio, sr = sf.read(wav_path)
    if sr != 16000:
        raise RuntimeError(f"Expected 16kHz WAV, got {sr}")
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    audio = audio.astype(np.float32)
    result = _whisper_model.transcribe(audio=audio, fp16=False)
    text = (result or {}).get("text", "").strip()
    language = (result or {}).get("language")
    return {"original": text, "language": language}


# ----------------------------
# Label Mapping
# ----------------------------
def map_label(text: str) -> Optional[str]:
    tl = text.lower()
    if any(k in tl for k in ["police", "attack", "robbery", "theft", "fight", "kidnap", "law"]):
        return "police"
    if any(k in tl for k in ["fire", "burning", "explosion"]):
        return "fire"
    if any(k in tl for k in ["ambulance", "medical", "doctor", "injury", "hospital", "blood"]):
        return "ambulance"
    if any(k in tl for k in ["earthquake", "flood", "landslide", "storm", "collapse", "disaster", "drowning"]):
        return "natural_disaster"
    return None  # discard if it doesn't fit


# ----------------------------
# File Processing
# ----------------------------
def find_audio_files(folder: Path) -> List[Path]:
    return sorted([p for p in folder.rglob("*") if p.suffix.lower() in AUDIO_EXTS])

def process_file(audio_path: Path) -> Optional[Dict[str, Any]]:
    try:
        wav_path = str(audio_path)
        transcript = transcribe_wav_noffmpeg(wav_path)
        text = transcript.get("original", "").strip()
        if not text:
            return None
        label = map_label(text)
        if not label:
            return None
        return {"file": str(audio_path), "wav": wav_path, "text": text,
                "label": label, "language": transcript.get("language")}
    except Exception as e:
        print(f"❌ Failed {audio_path.name}: {e}")
        return None


# ----------------------------
# Main
# ----------------------------
def main() -> None:
    # Ensure stale pipeline results are cleared so fresh runs don't mix with old outputs
    try:
        results_path = OUT_DIR / "results.json"
        if results_path.exists():
            os.remove(results_path)
    except Exception:
        pass

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str, default=str(DEFAULT_INPUT_DIR), help="Input dataset folder")
    parser.add_argument("--out", type=str, default=str(OUT_DIR / "dataset.csv"), help="Output CSV path")
    parser.add_argument("--jsonl", type=str, default=str(OUT_DIR / "dataset.jsonl"), help="Also write JSONL path")
    args = parser.parse_args()

    input_dir = Path(args.input).resolve()
    audio_files = find_audio_files(input_dir)
    print(f"📁 Found {len(audio_files)} audio files")

    rows: List[Dict[str, Any]] = []
    for idx, ap in enumerate(audio_files, 1):
        print(f"  ({idx}/{len(audio_files)}) {ap.name}")
        result = process_file(ap)
        if result:
            rows.append(result)

    if not rows:
        print("❌ No rows produced")
        return

    # CSV
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "wav", "text", "label", "language"])
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    # JSONL
    with open(args.jsonl, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n✅ Wrote CSV: {args.out}")
    print(f"✅ Wrote JSONL: {args.jsonl}")


if __name__ == "__main__":
    main()
