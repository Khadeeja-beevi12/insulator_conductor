"""Knowly Materials Explorer - FastAPI server.

Run:  python server.py
App:  http://127.0.0.1:8000        API docs: http://127.0.0.1:8000/docs
"""
import json

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from knowly.config import CATEGORIES, HOST, METRICS_PATH, PORT, STATIC
from knowly.knowledge import DISPUTED_NOTE, KNOWLEDGE, explain, unsure_text
from knowly.model import Classifier
from knowly.quiz import build_pool, make_questions

app = FastAPI(title="Knowly Materials Explorer API",
              description="Classify materials as insulator, conductor or semiconductor, learn about them, and take a quiz.",
              version="1.0.0")
clf = Classifier()
POOL = build_pool(clf.b["lookup"], clf.b["disputed"])


class ClassifyIn(BaseModel):
    material: str = Field(..., min_length=1, max_length=80, examples=["Copper"])


def _classify(name: str) -> dict:
    r = clf.classify(name)
    if r["status"] == "empty":
        raise HTTPException(422, "Please enter a material name.")
    if r["status"] == "uncertain":
        r["explanation"] = unsure_text(r["material"])
    else:
        r["explanation"] = explain(r["material"], r["category"])
        r["info"] = KNOWLEDGE[r["category"]]
        if r["source"] == "ai":
            r["warning"] = "Experimental AI guess from the name only. Please verify with a scientific source."
        elif r.get("disputed"):
            r["warning"] = DISPUTED_NOTE
    return r


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok", "materials_known": len(clf.b["lookup"])}


@app.get("/api/about", tags=["learn"])
def about():
    return KNOWLEDGE


@app.get("/api/classify", tags=["classify"])
def classify_get(material: str = Query(..., min_length=1, max_length=80)):
    return _classify(material)


@app.post("/api/classify", tags=["classify"])
def classify_post(body: ClassifyIn):
    return _classify(body.material)


@app.get("/api/materials", tags=["learn"])
def materials(category: str | None = None, q: str = "", limit: int = Query(25, ge=1, le=200)):
    if category and category not in CATEGORIES:
        raise HTTPException(422, f"category must be one of {CATEGORIES}")
    q = q.lower().strip()
    items = [{"material": clf.b["names"][k], "category": c} for k, c in clf.b["lookup"].items()
             if (not category or c == category) and q in k]
    return {"count": len(items), "results": items[:limit]}


@app.get("/api/quiz", tags=["quiz"])
def quiz(n: int = Query(10, ge=1, le=30)):
    return {"questions": make_questions(POOL, n)}


@app.get("/api/stats", tags=["system"])
def stats():
    return json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else {}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


if __name__ == "__main__":
    print(f"\n  Knowly app  ->  http://{HOST}:{PORT}")
    print(f"  API docs    ->  http://{HOST}:{PORT}/docs")
    print(f"  Example API ->  http://{HOST}:{PORT}/api/classify?material=Copper\n")
    uvicorn.run("server:app", host=HOST, port=PORT, reload=False)
