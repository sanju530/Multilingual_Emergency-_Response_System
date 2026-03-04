#!/usr/bin/env python3
"""
Train text classifier with exactly 4 classes:
police, fire, ambulance, natural_disaster
"""

import os
import argparse
import pandas as pd
from collections import Counter
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import XLMRobertaTokenizer, XLMRobertaForSequenceClassification, AdamW

# ----------------------------
# Dataset Loader
# ----------------------------
class TextDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_len=128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self): return len(self.texts)

    def __getitem__(self, idx):
        encoding = self.tokenizer(
            str(self.texts[idx]),
            padding="max_length", truncation=True,
            max_length=self.max_len, return_tensors="pt"
        )
        return {
            "input_ids": encoding["input_ids"].flatten(),
            "attention_mask": encoding["attention_mask"].flatten(),
            "labels": torch.tensor(self.labels[idx], dtype=torch.long)
        }

# ----------------------------
# Training Function
# ----------------------------
def train(model, data_loader, optimizer, device):
    model.train()
    total_loss = 0
    for batch in data_loader:
        optimizer.zero_grad()
        outputs = model(
            batch["input_ids"].to(device),
            attention_mask=batch["attention_mask"].to(device),
            labels=batch["labels"].to(device)
        )
        loss = outputs.loss
        total_loss += loss.item()
        loss.backward()
        optimizer.step()
    return total_loss / len(data_loader)

def evaluate(model, data_loader, device, inv_label_map):
    model.eval()
    preds, truths = [], []
    with torch.no_grad():
        for batch in data_loader:
            outputs = model(
                batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device)
            )
            logits = outputs.logits
            preds.extend(torch.argmax(logits, dim=1).cpu().numpy())
            truths.extend(batch["labels"].cpu().numpy())
    print("📊 Classification Report:")
    print(classification_report(truths, preds, target_names=list(inv_label_map.values())))
    print("📊 Confusion Matrix:")
    print(confusion_matrix(truths, preds))
# ----------------------------
# Save model and tokenizer
# ----------------------------
output_dir = Path(args.out)
output_dir.mkdir(parents=True, exist_ok=True)

print(f"\n💾 Saving fine-tuned model to {output_dir}")
model.save_pretrained(output_dir)
tokenizer.save_pretrained(output_dir)

# ----------------------------
# Main
# ----------------------------
def main():
    # Ensure stale pipeline results are cleared so fresh runs don't mix with old outputs
    try:
        results_path = Path(__file__).resolve().parent / "out" / "results.json"
        if results_path.exists():
            os.remove(results_path)
    except Exception:
        pass

    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to dataset CSV")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    # Load dataset
    df = pd.read_csv(args.data)
    texts = df["text"].tolist()
    labels = df["label"].tolist()

    # Fixed label map
    label_map = {"police": 0, "fire": 1, "ambulance": 2, "natural_disaster": 3}
    inv_label_map = {v: k for k, v in label_map.items()}

    # Remap
    labels = [label_map[l] for l in labels if l in label_map]

    # Check distribution
    counts = Counter(labels)
    print(f"📊 Label counts: {counts}")

    # Split
    stratify = labels if min(counts.values()) >= 2 else None
    X_train, X_val, y_train, y_val = train_test_split(
        texts, labels, test_size=0.15, random_state=42, stratify=stratify
    )

    # Data
    tokenizer = XLMRobertaTokenizer.from_pretrained("joeddav/xlm-roberta-large-xnli")
    model = XLMRobertaForSequenceClassification.from_pretrained(
        "joeddav/xlm-roberta-large-xnli",
        num_labels=4,
        ignore_mismatched_sizes=True
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    train_ds = TextDataset(X_train, y_train, tokenizer)
    val_ds = TextDataset(X_val, y_val, tokenizer)
    train_loader = DataLoader(train_ds, batch_size=8, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=8)

    optimizer = AdamW(model.parameters(), lr=2e-5)

    for epoch in range(3):
        print(f"\n🚀 Epoch {epoch+1}/3")
        loss = train(model, train_loader, optimizer, device)
        print(f"Avg loss: {loss:.4f}")
        evaluate(model, val_loader, device, inv_label_map)

    os.makedirs(args.out, exist_ok=True)
    model.save_pretrained(args.out)
    tokenizer.save_pretrained(args.out)
    print(f"\n✅ Model saved to {args.out}")

if __name__ == "__main__":
    main()
