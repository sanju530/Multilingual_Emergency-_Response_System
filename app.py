#!/usr/bin/env python3
"""
Helper functions for the Emergency Response System.
Provides:
- transcribe_audio()
- classify_text()
- analyze_lexicon()
- build_routing_for_label()
"""

import os
from typing import Dict, List
import tempfile

from dotenv import load_dotenv
load_dotenv()

# -------------------------
# Candidate labels
# -------------------------
def get_default_candidate_labels() -> List[str]:
    return ["fire", "medical", "police", "natural disaster"]


def parse_candidate_labels_from_env() -> List[str]:
    raw = os.getenv("CANDIDATE_LABELS", "").strip()
    if not raw:
        return get_default_candidate_labels()
    return [label.strip() for label in raw.split(",") if label.strip()]


def build_routing_for_label(label: str) -> Dict[str, object]:
    label_lower = label.lower()
    if "fire" in label_lower:
        return {
            "primary_agency": "Fire Department",
            "priority": "High",
            "response_time": "Immediate",
            "secondary_agencies": ["Police", "Ambulance"],
        }
    if "ambulance" in label_lower or "medical" in label_lower:
        return {
            "primary_agency": "Ambulance / EMS",
            "priority": "High",
            "response_time": "Immediate",
            "secondary_agencies": ["Police"],
        }
    if "police" in label_lower or any(k in label_lower for k in ["crime", "robbery", "assault", "kidnapping"]):
        return {
            "primary_agency": "Police",
            "priority": "High",
            "response_time": "Immediate",
            "secondary_agencies": ["Ambulance"],
        }
    if "disaster" in label_lower or any(k in label_lower for k in ["flood", "earthquake", "landslide", "collapse"]):
        return {
            "primary_agency": "Disaster Response",
            "priority": "High",
            "response_time": "Immediate",
            "secondary_agencies": ["Police", "Fire Department", "Ambulance"],
        }
    return {
        "primary_agency": "General Emergency",
        "priority": "Medium",
        "response_time": "As soon as possible",
        "secondary_agencies": ["Police"],
    }


# -------------------------
# Models (lazy load)
# -------------------------
_whisper_model = None
_zsc_pipeline = None
_finetuned_classifier = None
_candidate_labels = parse_candidate_labels_from_env()


def ensure_models_loaded():
    global _whisper_model, _zsc_pipeline, _finetuned_classifier

    if _whisper_model is None:
        import whisper
        whisper_model_name = os.getenv("WHISPER_MODEL", "small")
        _whisper_model = whisper.load_model(whisper_model_name)

    if _zsc_pipeline is None:
        from transformers import pipeline
        roberta_model_name = os.getenv("ROBERTA_MODEL_NAME", "joeddav/xlm-roberta-large-xnli")
        _zsc_pipeline = pipeline("zero-shot-classification", model=roberta_model_name)

    if _finetuned_classifier is None:
        finetuned_dir = os.getenv("FINETUNED_CLASSIFIER_DIR", "")
        if finetuned_dir:
            try:
                from transformers import AutoTokenizer, AutoModelForSequenceClassification
                tokenizer = AutoTokenizer.from_pretrained(finetuned_dir)
                model = AutoModelForSequenceClassification.from_pretrained(finetuned_dir)
                _finetuned_classifier = {"tokenizer": tokenizer, "model": model, "id2label": model.config.id2label}
            except Exception as e:
                print(f"⚠️ Could not load fine-tuned classifier: {e}")
                _finetuned_classifier = None


# -------------------------
# Core functions
# -------------------------
def transcribe_audio(file_path: str) -> Dict[str, object]:
    ensure_models_loaded()
    result = _whisper_model.transcribe(file_path, fp16=False)
    text = result.get("text", "").strip()
    language = result.get("language")
    segments = result.get("segments") or []

    if segments and all("avg_logprob" in s for s in segments):
        avg_logprob = sum(s.get("avg_logprob", -1.0) for s in segments) / max(len(segments), 1)
        confidence = max(0.0, min(1.0, 1.0 + avg_logprob))
    else:
        confidence = 0.0

    return {"original": text, "translated": None, "language": language, "confidence": confidence}


def classify_text(text: str) -> Dict[str, object]:
    ensure_models_loaded()
    if not text:
        return {"label": "unknown", "score": 0.0}

    # Prefer fine-tuned classifier
    if _finetuned_classifier is not None:
        try:
            import torch
            tok = _finetuned_classifier["tokenizer"]
            mdl = _finetuned_classifier["model"]
            id2label = _finetuned_classifier["id2label"]

            with torch.no_grad():
                enc = tok(text, return_tensors="pt", truncation=True, padding=True, max_length=256)
                logits = mdl(**enc).logits
                probs = torch.softmax(logits, dim=-1)[0]
                pred_id = int(probs.argmax().item())
                label = id2label.get(pred_id, str(pred_id))
                score = float(probs[pred_id].item())
            return {"label": label, "score": score, "model": "finetuned"}
        except Exception as e:
            print(f"⚠️ Fine-tuned classifier failed: {e}")

    # Fallback: zero-shot
    z = _zsc_pipeline(text, _candidate_labels, multi_label=False)
    label = z.get("labels", ["unknown"])[0]
    score = float(z.get("scores", [0.0])[0])
    return {"label": label, "score": score, "model": "zero-shot"}


def analyze_lexicon(text: str) -> Dict[str, object]:
    lower = text.lower()
    urgency_keywords = ["help", "immediate", "urgent", "emergency", "rescue", "stuck", "trapped"]
    urgency_hits = sum(1 for k in urgency_keywords if k in lower)
    urgency_score = max(0.0, min(1.0, urgency_hits / 3.0))

    if urgency_score >= 0.66:
        level = "High"
    elif urgency_score >= 0.33:
        level = "Medium"
    else:
        level = "Low"

    return {
        "urgency_level": level,
        "urgency_score": urgency_score,
        "negation_score": 0.0,
        "speculation_score": 0.0,
    }
