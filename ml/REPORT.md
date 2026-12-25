# Week 5 — Issue-Category Classifier & Evaluation Report

- **Student:** Malak Ahmad Taleb Ahmad (`m-7lk`)
- **Repository:** `m-7lk/devinsight-tasks` (`master`)
- **Seed:** `42`
- **Dataset:** `ml/data/issues_dataset.csv` (synthetic course sample, no PII)

## Categories & Labeling Rules
- `ui`: layout, CSS, Bootstrap, responsiveness, visual alignment.
- `backend`: API, database/SQLite, validation errors (`422`/`404`/`500`), sessions.
- `bug`: broken behavior, crashes, state resets, case-sensitivity defects.
- `docs`: README, setup instructions, screenshots, reports, collaborator notes.

## Leakage Prevention & Split
- Grouped split by `group_id` so duplicate/near-identical reports stay in the same partition (`train`, `val`, `test`).
- TF-IDF vocabulary, IDF weights, and classifier parameters are fit strictly on `train`.

## Environment Note
- `scikit-learn` import failed on this machine due to Windows Application Control blocking `sklearn/utils/_sparsefuncs_fast*.pyd`.
- Executed the documented reproducible fallback `ml/train_tfidf_np.py` using `numpy` and `pandas`.

## Results & Error Analysis
- Check `ml/artifacts/metrics.json` for exact accuracy, precision, recall, F1, and baseline comparison.
- Inspect `ml/artifacts/test_errors.csv` for misclassified test items and document dataset size limitations.
