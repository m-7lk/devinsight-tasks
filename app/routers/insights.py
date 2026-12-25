from fastapi import APIRouter
from pydantic import BaseModel
from app.ml.predictor import IssuePredictor
from app.services.insights import DEFAULT_THRESHOLD, find_similar_issues

router = APIRouter(prefix="/api/insights", tags=["insights"])
_predictor = IssuePredictor()

class AnalyzeRequest(BaseModel):
    title: str
    description: str = ""
    candidates: list[dict] = []
    threshold: float = DEFAULT_THRESHOLD

@router.post("/analyze")
def analyze_issue(payload: AnalyzeRequest):
    text = f"{payload.title}. {payload.title}. {payload.description}".strip()
    category = _predictor.predict(text)
    duplicates = find_similar_issues(text, payload.candidates, threshold=payload.threshold)
    return {
        "predicted_category": category,
        "threshold": payload.threshold,
        "duplicates": duplicates,
    }
