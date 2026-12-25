# DevInsight AI Lite

## Student Info
- **Name:** Malak Ahmad Taleb Ahmad
- **GitHub:** `m-7lk`

## Week 1: Issue Processing Utility
- Validating, searching, sorting, and summarizing issue records (`app.py`).
- Run:
  `python app.py`

## Week 2: System Design
- Architecture and design documentation (`WEEK2_DESIGN.md`).

## Week 3: FastAPI & SQLite Backend
- Implemented backend modules (`backend/config.py`, `backend/database.py`, `backend/models.py`, `backend/schemas.py`, `backend/crud.py`, `backend/main.py`).
- Verified CRUD operations (`POST` 201, `GET` 200, `PATCH` 200, `DELETE` 204) and error handling (`404`, `422`).
- Verified data persistence in `devinsight.db` across server restarts.
- Run server:
  `python -m uvicorn backend.main:app --reload`
  ## Week 4: Jinja2 & Bootstrap Web UI

- Implemented server-rendered UI routes (`/ui` and `/ui/issues/{issue_id}`) in `backend/main.py`.
- Added Jinja2 templates (`templates/base.html`, `templates/index.html`, `templates/detail.html`).
- Verified full CRUD operations (create, read, search/filter, update status/priority, delete) with SQLite persistence in `devinsight.db`.
- Run server: `python -m uvicorn backend.main:app --reload`
- ### Week 4 Screenshots
- **Create, Filter & List (`/ui`):**
  ![Create, Filter & List](WhatsApp%20Image%202026-12-25%20at%204.19.01%20PM%20%281%29.jpeg)
- **Issue Detail & Edit (`/ui/issues/1`):**
  ![Issue Detail & Edit](WhatsApp%20Image%202026-12-25%20at%204.27.20%20PM%20%281%29.jpeg)
- **Status Update & Persistence:**
- ## Week 6 Notes
- **Student:** Malak Ahmad Taleb Ahmad (ملاك أحمد طالب أحمد) — ID: `202320504` — Irbid National University
- **Security:** Argon2 password hashing, 64-character `SECRET_KEY`, and `.env` excluded via `.gitignore`.
- **ML / AI Fallback (`numpy`):** Windows Application Control blocks `scikit-learn` in this environment, so `IssuePredictor` and token similarity (`cosine_similarity_tokens`) use a `numpy`-based fallback.
- **Merged PRs:** `feat/secure-foundation` (#4) and `feat/ai-insights` (#5) into `master`, tagged as `week-6`.
- 
  ![Status Update](WhatsApp%20Image%202026-12-25%20at%204.29.09%20PM%20%281%29.jpeg)

## Week 5 — Issue-Category Classifier
- Student: Malak Ahmad Taleb Ahmad (`m-7lk`)
- Folder: [ml/](ml/) | Report: [ml/REPORT.md](ml/REPORT.md)
- Run: `python ml\train_tfidf_np.py` (fallback used because Windows Application Control blocks `scikit-learn` DLLs)
## Week 6 Notes
- **Student:** Malak Ahmad Taleb Ahmad (ملاك أحمد طالب أحمد) — ID: `202320504` — Irbid National University
- **Security:** Argon2 password hashing, 64-character `SECRET_KEY`, and `.env` excluded via `.gitignore`.
- **ML / AI Fallback (`numpy`):** Windows Application Control blocks `scikit-learn` in this environment, so `IssuePredictor` and token similarity (`cosine_similarity_tokens`) use a `numpy`-based fallback.
- **Merged PRs:** `feat/secure-foundation` (#4) and `feat/ai-insights` (#5) into `master`, tagged as `week-6`.
- 
