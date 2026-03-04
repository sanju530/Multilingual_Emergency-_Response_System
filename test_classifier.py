#!/usr/bin/env python3
"""
Test the fine-tuned emergency text classifier.
Loads local model and tokenizer, runs predictions on sample texts.
"""

import argparse
from pathlib import Path
import torch
from transformers import XLMRobertaTokenizer, XLMRobertaForSequenceClassification

# ----------------------------
# Load model (LOCAL)
# ----------------------------
parser = argparse.ArgumentParser()
parser.add_argument(
    "--model",
    type=str,
    default=str(Path("out/finetuned_classifier").resolve()),
    help="Path to local fine-tuned model directory",
)
args = parser.parse_args()

model_path = Path(args.model).resolve()
if not model_path.exists() or not model_path.is_dir():
    raise FileNotFoundError(
        f"❌ Model path not found or not a directory: {model_path}\n"
        f"   Tip: Run train_text_classifier.py to create it, e.g.:\n"
        f"   python train_text_classifier.py --data out/practice_dataset.csv --out out/finetuned_classifier"
    )

# Check expected files exist to avoid Hub fallback
expected_files = ["config.json", "pytorch_model.bin", "tokenizer.json", "tokenizer_config.json"]
missing = [f for f in expected_files if not (model_path / f).exists()]
if missing:
    raise FileNotFoundError(
        f"❌ Missing model files in {model_path}: {missing}\n"
        f"   Ensure training completed and saved the model correctly."
    )

print(f"📂 Loading model from local path: {model_path}")

# Force local directory loading
tokenizer = XLMRobertaTokenizer.from_pretrained(str(model_path), local_files_only=True)
model = XLMRobertaForSequenceClassification.from_pretrained(str(model_path), local_files_only=True)
model.eval()

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# ----------------------------
# Helper: predict function
# ----------------------------
def classify_text(text: str):
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True).to(device)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)
        pred_id = torch.argmax(probs, dim=-1).item()
    return pred_id, probs.cpu().numpy()

# ----------------------------
# Label mapping (update if needed)
# ----------------------------
label_map = {
    0: "police",
    1: "fire",
    2: "ambulance",
    3: "natural_disaster",
}

# ----------------------------
# Test with sample emergency sentences
# ----------------------------
samples = [
    "Fire accident in the building, send help quickly!",
    "There’s a robbery happening, please call the police.",
    "Flood level is rising, people are trapped.",
    "Someone is injured badly, need ambulance immediately.",
]

for text in samples:
    pred_id, probs = classify_text(text)
    print(f"\n📝 Text: {text}")
    print(f"➡️ Predicted Class: {label_map[pred_id]}")
    print(f"📊 Probabilities: {probs}")
