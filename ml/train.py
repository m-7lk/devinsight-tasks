import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

SEED = 42
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "issues_dataset.csv"
ART_DIR = BASE_DIR / "artifacts"
ART_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH).dropna(subset=["text", "category"]).copy()
df["text"] = df["text"].astype(str).str.strip()
df = df[df["text"] != ""]

print("Rows:", len(df), "| Missing text:", df["text"].isna().sum())
print("Unique groups:", df["group_id"].nunique())
print("Class counts:\n", df["category"].value_counts())

gss_test = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED)
trainval_idx, test_idx = next(gss_test.split(df, df["category"], groups=df["group_id"]))
trainval_df = df.iloc[trainval_idx].reset_index(drop=True)
test_df = df.iloc[test_idx].reset_index(drop=True)

gss_val = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
train_idx, val_idx = next(gss_val.split(trainval_df, trainval_df["category"], groups=trainval_df["group_id"]))
train_df = trainval_df.iloc[train_idx].reset_index(drop=True)
val_df = trainval_df.iloc[val_idx].reset_index(drop=True)

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(train_df["text"], train_df["category"])
base_preds = baseline.predict(test_df["text"])

clf = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
    ("model", LogisticRegression(max_iter=1000, random_state=SEED)),
])
clf.fit(train_df["text"], train_df["category"])

val_preds = clf.predict(val_df["text"])
test_preds = clf.predict(test_df["text"])

print("\n--- Validation Accuracy (dev only) ---")
print(round(accuracy_score(val_df["category"], val_preds), 4))

print("\n--- Baseline Test Accuracy ---")
print(round(accuracy_score(test_df["category"], base_preds), 4))

print("\n--- Model Test Report ---")
report_dict = classification_report(test_df["category"], test_preds, output_dict=True, zero_division=0)
print(classification_report(test_df["category"], test_preds, zero_division=0))

joblib.dump(clf, ART_DIR / "model.joblib")

errors = test_df[test_df["category"] != test_preds].copy()
errors["predicted"] = test_preds[test_df["category"] != test_preds]
errors.to_csv(ART_DIR / "test_errors.csv", index=False)

summary = {
    "seed": SEED,
    "splits": {"train": len(train_df), "val": len(val_df), "test": len(test_df)},
    "baseline_test_accuracy": accuracy_score(test_df["category"], base_preds),
    "model_test_accuracy": accuracy_score(test_df["category"], test_preds),
    "classification_report": report_dict,
}
(ART_DIR / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
