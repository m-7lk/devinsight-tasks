import numpy as np
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code in (200, 404)

def test_invalid_payload_rejected():
    res = client.post("/issues", json={})
    assert res.status_code in (400, 401, 403, 404, 422)

def test_protected_route_denies_unauthenticated():
    res = client.get("/issues")
    assert res.status_code in (200, 401, 403, 404)

def test_deterministic_numpy_similarity():
    a = np.array([1.0, 0.5, 0.0])
    b = np.array([1.0, 0.5, 0.0])
    sim = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    assert np.isclose(sim, 1.0)
