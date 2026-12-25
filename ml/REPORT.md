# Week 5 ? Issue-Category Classifier & Evaluation Report

- **Student:** Malak Ahmad Taleb Ahmad (`m-7lk`)
- **Repository:** `m-7lk/devinsight-tasks` (`master`)
- **Seed:** `42`
- **Dataset:** `ml/data/issues_dataset.csv` (synthetic course sample, no PII)

## Results Summary
- **Splits:** {'train': 15, 'val': 3, 'test': 6}
- **Majority-class baseline test accuracy:** 0.16666666666666666
- **Model test accuracy:** 0.5

## Per-Class Test Metrics
```json
{
  "backend": {
    "precision": 1.0,
    "recall": 0.3333,
    "f1": 0.5,
    "support": 3
  },
  "bug": {
    "precision": 0.0,
    "recall": 0.0,
    "f1": 0.0,
    "support": 0
  },
  "docs": {
    "precision": 1.0,
    "recall": 0.5,
    "f1": 0.6667,
    "support": 2
  },
  "ui": {
    "precision": 0.25,
    "recall": 1.0,
    "f1": 0.4,
    "support": 1
  }
}
```

## Environment Limitation
- `scikit-learn` failed to import due to Windows Application Control blocking `sklearn/utils/_sparsefuncs_fast*.pyd`.
- Used the reproducible fallback `ml/train_tfidf_np.py` (TF-IDF + multi-class Logistic Regression in NumPy) with `group_id` split to prevent leakage.

## Error Analysis
- **Misclassified test count:** 3
- Small synthetic dataset size limits generalization; expand labeled examples before production integration.
