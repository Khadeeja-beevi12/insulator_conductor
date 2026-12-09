import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient

from knowly.data import load_clean
from server import app

c = TestClient(app)


def test_data_clean():
    df, rep = load_clean(save=False)
    assert df["Key"].is_unique and df["Category"].nunique() == 3
    assert rep["dropped_unresolved"] == []


def test_known_materials():
    for name, cat in [("Copper", "Conductor"), ("rubber", "Insulator"), ("Silicon", "Semiconductor"), ("Germanium", "Semiconductor")]:
        r = c.get("/api/classify", params={"material": name}).json()
        assert r["category"] == cat, name


def test_typo_and_unknown():
    assert c.get("/api/classify", params={"material": "Coper"}).json()["category"] == "Conductor"
    assert c.get("/api/classify", params={"material": "qzxwv"}).json()["status"] == "uncertain"


def test_post_and_validation():
    assert c.post("/api/classify", json={"material": "Glass"}).json()["category"] == "Insulator"
    assert c.get("/api/classify", params={"material": "   "}).status_code == 422
    assert c.get("/api/materials", params={"category": "Nope"}).status_code == 422


def test_quiz():
    qs = c.get("/api/quiz?n=10").json()["questions"]
    assert len(qs) == 10
    for q in qs:
        assert q["answer"] in q["options"] and len(set(q["options"])) == len(q["options"])
