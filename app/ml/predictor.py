from pathlib import Path
import numpy as np

class IssuePredictor:
    def __init__(self, weights_path: Path | None = None) -> None:
        base_dir = Path(__file__).resolve().parents[2]
        self.weights_path = weights_path or (base_dir / "ml" / "artifacts" / "model_weights.npz")
        self.ready = False
        self.classes: list[str] = []
        self.vocab_idx: dict[str, int] = {}
        self.idf: np.ndarray | None = None
        self.W: np.ndarray | None = None
        self.b: np.ndarray | None = None
        if self.weights_path.exists():
            data = np.load(self.weights_path, allow_pickle=False)
            self.W = data["W"]
            self.b = data["b"]
            self.idf = data["idf"]
            self.classes = [str(c) for c in data["classes"]]
            vocab = [str(v) for v in data["vocab"]]
            self.vocab_idx = {tok: i for i, tok in enumerate(vocab)}
            self.ready = True

    def predict(self, text: str) -> str:
        if not self.ready or self.W is None or self.b is None or self.idf is None:
            return "bug"
        tokens = [t.strip(".,!?:;()[]{}\"'").lower() for t in text.split()]
        tokens = [t for t in tokens if t]
        bigrams = [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        doc = tokens + bigrams
        x = np.zeros(len(self.vocab_idx), dtype=np.float64)
        if doc:
            counts: dict[int, float] = {}
            for tok in doc:
                idx = self.vocab_idx.get(tok)
                if idx is not None:
                    counts[idx] = counts.get(idx, 0.0) + 1.0
            for idx, c in counts.items():
                x[idx] = (c / len(doc)) * self.idf[idx]
            norm = np.linalg.norm(x)
            if norm > 0:
                x /= norm
        logits = x @ self.W + self.b
        return self.classes[int(np.argmax(logits))]
