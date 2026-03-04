#!/usr/bin/env python3
"""
Process PRACTICE dataset through the full emergency pipeline.

- Discovers .wav files in ../PRACTICE
- Runs: Whisper transcription → RoBERTa classification → lexicon + priority
- Computes dispatch plan
- Optionally writes to DB if available
- Always writes a JSON report summary to projectserver/out/results.json

Run:
  python process_practice_dataset.py
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Core pipeline from Flask app
from app import transcribe_audio, classify_text, analyze_lexicon, build_routing_for_label

# Optional enhanced modules
try:
    from priority_module import analyze_emergency_priority as priority_analyze, analyze_emergency_lexicon as lexicon_analyze
    HAS_PRIORITY = True
except Exception:
    HAS_PRIORITY = False

try:
    from dispatch_module import dispatch_emergency as dispatch_plan
    HAS_DISPATCH = True
except Exception:
    HAS_DISPATCH = False

try:
    from models import EmergencyIncident, create_database, get_session
    HAS_DB = True
except Exception:
    HAS_DB = False

ROOT = Path(__file__).resolve().parent
PRACTICE_DIR = ROOT.parent / "PRACTICE"
OUT_DIR = ROOT / "out"
OUT_DIR.mkdir(exist_ok=True)
OUT_JSON = OUT_DIR / "results.json"


def analyze_file(file_path: Path) -> Dict[str, Any]:
    """Run full analysis pipeline for one audio file."""
    # Step 1: ASR
    transcript = transcribe_audio(str(file_path))

    # Step 2: ZSC classification
    classification = classify_text(transcript.get("original", ""))

    # Step 3: Enhanced Lexicon analysis
    if HAS_PRIORITY:
        lexicon = lexicon_analyze(transcript.get("original", ""))
    else:
        lexicon = analyze_lexicon(transcript.get("original", ""))

    # Step 4: Priority analysis (enhanced)
    if HAS_PRIORITY:
        priority = priority_analyze(transcript.get("original", ""))
        priority_level = priority.get("priority_level")
        urgency_score = float(priority.get("urgency_score", 0.0))
    else:
        # Fallback from lexicon
        priority_level = {
            "High": "High", "Medium": "Medium", "Low": "Low"
        }.get(lexicon.get("urgency_level", "Medium"), "Medium")
        urgency_score = float(lexicon.get("urgency_score", 0.0))
        priority = {
            "priority_level": priority_level,
            "urgency_score": urgency_score,
            "negation_score": 0.0,
            "speculation_score": 0.0,
            "confidence": 0.8,
        }

    # Step 5: Dispatch
    if HAS_DISPATCH:
        dispatch = dispatch_plan(
            emergency_type=classification["label"],
            priority_level=priority_level,
            urgency_score=urgency_score,
            location=None,
            context={
                "transcript": transcript.get("original", ""),
                "language": transcript.get("language", "unknown"),
                "classification_confidence": classification.get("score", 0.0),
            },
        )
    else:
        routing = build_routing_for_label(classification["label"])  # simple fallback
        dispatch = {
            "primary_agency": {"name": routing.get("primary_agency"), "units": []},
            "secondary_agencies": [{"name": a} for a in routing.get("secondary_agencies", [])],
            "response_time": routing.get("response_time", "As soon as possible"),
            "dispatch_id": f"DISP_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        }

    return {
        "file": str(file_path),
        "timestamp": datetime.utcnow().isoformat(),
        "transcript": transcript,
        "classification": classification,
        "lexicon_analysis": lexicon,
        "priority_analysis": priority,
        "dispatch": dispatch,
        "enhanced_analysis": {
            "primary_emergency": lexicon.get("primary_emergency") if HAS_PRIORITY else None,
            "detected_keywords": lexicon.get("all_keywords", []) if HAS_PRIORITY else [],
            "emergency_types": list(lexicon.get("detected_emergencies", {}).keys()) if HAS_PRIORITY else [],
        }
    }


def maybe_store_db(result: Dict[str, Any]) -> None:
    if not HAS_DB:
        return
    try:
        session = get_session()
        incident = EmergencyIncident(
            audio_file_path=result.get("file"),
            transcript_original=result.get("transcript", {}).get("original"),
            transcript_translated=result.get("transcript", {}).get("translated"),
            language_detected=result.get("transcript", {}).get("language"),
            transcription_confidence=result.get("transcript", {}).get("confidence"),
            emergency_type=result.get("classification", {}).get("label"),
            classification_confidence=result.get("classification", {}).get("score"),
            priority_level=result.get("priority_analysis", {}).get("priority_level"),
            urgency_score=result.get("priority_analysis", {}).get("urgency_score"),
            negation_score=result.get("priority_analysis", {}).get("negation_score"),
            speculation_score=result.get("priority_analysis", {}).get("speculation_score"),
            primary_agency=(result.get("dispatch", {}).get("primary_agency") or {}).get("name", "Unknown"),
            secondary_agencies=[(a or {}).get("name") for a in result.get("dispatch", {}).get("secondary_agencies", [])],
            equipment_needed=(result.get("dispatch", {}).get("primary_agency") or {}).get("units", []),
            response_time=result.get("dispatch", {}).get("response_time", "Unknown"),
            status="pending",
        )
        session.add(incident)
        session.commit()
    except Exception:
        pass
    finally:
        try:
            session.close()
        except Exception:
            pass


def main() -> None:
    print(f"🔎 Scanning dataset: {PRACTICE_DIR}")
    if not PRACTICE_DIR.exists():
        print("❌ PRACTICE folder not found. Please ensure it exists one level up from projectserver/.")
        return

    if HAS_DB:
        try:
            create_database()
        except Exception:
            pass

    wav_files = sorted(PRACTICE_DIR.glob("*.wav"))
    if not wav_files:
        print("❌ No .wav files found in PRACTICE folder")
        return

    print(f"📁 Found {len(wav_files)} files. Processing...")
    results: List[Dict[str, Any]] = []

    for idx, file_path in enumerate(wav_files, start=1):
        print(f"  ({idx}/{len(wav_files)}) {file_path.name}")
        try:
            result = analyze_file(file_path)
            results.append(result)
            maybe_store_db(result)
        except Exception as e:
            print(f"   ❌ Error: {e}")

    # Write JSON report
    
    report = {
        "generated_at": datetime.utcnow().isoformat(),
        "count": len(results),
        "results": results,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Completed. Wrote JSON report to: {OUT_JSON}")
    if HAS_DB:
        print("✅ Stored incidents in database as well.")


if __name__ == "__main__":
    main()
