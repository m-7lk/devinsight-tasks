import json
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "issues_dataset.csv"
ART_DIR = BASE_DIR / "artifacts"
ART_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH).dropna(subset=["text", "category"]).copy()
df["text"] = df["text"].astype(str).str.strip()
df = df[df["text"] != ""].reset_index(drop=True)

# Group-based split (no leakage across duplicates/near-duplicates)
groups = df["group_id"].unique()
rng.shuffle(groups)
n_test_g = max(1, int(round(len(groups) * 0.25)))
n_val_g = max(1, int(round((len(groups) - n_test_g) * 0.2)))

test_groups = set(groups[:n_test_g])
val_groups = set(groups[n_test_g:n_test_g + n_val_g])

test_df = df[df["group_id"].isin(test_groups)].reset_index(drop=True)
val_df = df[df["group_id"].isin(val_groups)].reset_index(drop=True)
train_df = df[~df["group_id"].isin(test_groups | val_groups)].reset_index(drop=True)

def tokenize(text: str):
    tokens = [t.strip(".,!?:;()[]{}\"'").lower() for t in text.split()]
    tokens = [t for t in tokens if t]
    bigrams = [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
    return tokens + bigrams

# Fit TF-IDF vocabulary & IDF on TRAIN only
train_docs = [tokenize(t) for t in train_df["text"]]
vocab = sorted({tok for doc in train_docs for tok in doc})
vocab_idx = {tok: i for i, tok in enumerate(vocab)}

n_train = len(train_docs)
df_counts = np.zeros(len(vocab), dtype=np.float64)
for doc in train_docs:
    for tok in set(doc):
        df_counts[vocab_idx[tok]] += 1.0
idf = np.log((1.0 + n_train) / (1.0 + df_counts)) + 1.0

def transform_tfidf(texts):
    X = np.zeros((len(texts), len(vocab)), dtype=np.float64)
    for r, text in enumerate(texts):
        doc = tokenize(text)
        if not doc:
            continue
        counts = {}
        for tok in doc:
            if tok in vocab_idx:
                idx = vocab_idx[tok]
                counts[idx] = counts.get(idx, 0.0) + 1.0
        for idx, c in counts.items():
            X[r, idx] = (c / len(doc)) * idf[idx]
        norm = np.linalg.norm(X[r])
        if norm > 0:
            X[r] /= norm
    return X

classes = sorted(train_df["category"].unique())
class_to_idx = {c: i for i, c in enumerate(classes)}
y_train = train_df["category"].map(class_to_idx).to_numpy()
y_val = val_df["category"].map(class_to_idx).to_numpy()

X_train = transform_tfidf(train_df["text"])
X_val = transform_tfidf(val_df["text"])
X_test = transform_tfidf(test_df["text"])

# Majority-class baseline
majority_class = train_df["category"].mode().iloc[0]
base_test_preds = np.array([majority_class] * len(test_df))

# Multi-class Logistic Regression (softmax + L2) fitted on TRAIN only
n_features = X_train.shape[1]
n_classes = len(classes)
W = np.zeros((n_features, n_classes), dtype=np.float64)
b = np.zeros(n_classes, dtype=np.float64)

lr = 1.5
reg = 1e-2
epochs = 600
Y_oh = np.eye(n_classes)[y_train]

for _ in range(epochs):
    logits = X_train @ W + b
    logits -= logits.max(axis=1, keepdims=True)
    probs = np.exp(logits)
    probs /= probs.sum(axis=1, keepdims=True)
    grad_W = (X_train.T @ (probs - Y_oh)) / n_train + reg * W
    grad_b = (probs - Y_oh).mean(axis=0)
    W -= lr * grad_W
    b -= lr * grad_b

def predict_texts(X):
    logits = X @ W + b
    idx = logits.argmax(axis=1)
    return np.array([classes[i] for i in idx])

val_preds = predict_texts(X_val)
test_preds = predict_texts(X_test)

def metrics_report(y_true, y_pred):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    acc = float((y_true == y_pred).mean()) if len(y_true) else 0.0
    per_class = {}
    for c in classes:
        tp = int(((y_true == c) & (y_pred == c)).sum())
        fp = int(((y_true != c) & (y_pred == c)).sum())
        fn = int(((y_true == c) & (y_pred != c)).sum())
        sup = int((y_true == c).sum())
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        per_class[c] = {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4), "support": sup}
    return acc, per_class

val_acc, _ = metrics_report(val_df["category"], val_preds)
base_acc, _ = metrics_report(test_df["category"], base_test_preds)
test_acc, per_class = metrics_report(test_df["category"], test_preds)

print(f"Rows: {len(df)} | Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
print(f"Val Accuracy: {val_acc:.4f}")
print(f"Baseline Test Accuracy ({majority_class}): {base_acc:.4f}")
print(f"Model Test Accuracy: {test_acc:.4f}")
print("Per-class Test Metrics:", json.dumps(per_class, indent=2))

np.savez(ART_DIR / "model_weights.npz", W=W, b=b, idf=idf, vocab=np.array(vocab), classes=np.array(classes))

errors = test_df[test_df["category"].to_numpy() != test_preds].copy()
errors["predicted"] = test_preds[test_df["category"].to_numpy() != test_preds]
errors.to_csv(ART_DIR / "test_errors.csv", index=False)

summary = {
    "seed": SEED,
    "model_type": "numpy-tfidf-logreg-fallback",
    "blocked_dependency_note": "scikit-learn sparsefuncs_fast blocked by Windows Application Control policy",
    "splits": {"train": len(train_df), "val": len(val_df), "test": len(test_df)},
    "majority_class": majority_class,
    "val_accuracy": val_acc,
    "baseline_test_accuracy": base_acc,
    "test_accuracy": test_acc,
    "per_class_test": per_class,
}
(ART_DIR / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
