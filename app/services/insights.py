from app.ml.similarity import cosine_similarity_tokens

DEFAULT_THRESHOLD = 0.20

def find_similar_issues(query_text: str, candidates: list[dict], threshold: float = DEFAULT_THRESHOLD, limit: int = 5) -> list[dict]:
    matches = []
    for item in candidates:
        score = cosine_similarity_tokens(query_text, item.get("text", ""))
        if score >= threshold:
            matches.append({**item, "similarity": round(score, 4)})
    matches.sort(key=lambda x: x["similarity"], reverse=True)
    return matches[:limit]
