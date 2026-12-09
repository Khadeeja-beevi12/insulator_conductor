"""Training, evaluation and prediction."""
import difflib
import json

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline

from .config import CATEGORIES, METRICS_PATH, MODEL_PATH
from .data import load_clean, normalize

CONF_MIN, MARGIN_MIN, FUZZY_MIN, SIM_MIN = 0.60, 0.15, 0.88, 0.40


def _pipeline():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(max_iter=3000, class_weight="balanced", random_state=42),
    )


def train():
    df, report = load_clean()
    X, y = df["Material"], df["Category"]
    # Group by first word so "Copper C12200" and "Copper C52100" never sit on both sides
    # of the split; this gives an honest score for NEW materials.
    groups = df["Key"].str.split().str[0]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(X, y, groups))
    pipe = _pipeline().fit(X.iloc[tr], y.iloc[tr])
    pred = pipe.predict(X.iloc[te])
    metrics = {
        "accuracy": round(float(accuracy_score(y.iloc[te], pred)), 4),
        "train_size": int(len(tr)), "test_size": int(len(te)),
        "labels": CATEGORIES,
        "confusion_matrix": confusion_matrix(y.iloc[te], pred, labels=CATEGORIES).tolist(),
        "per_class": classification_report(y.iloc[te], pred, output_dict=True, zero_division=0),
        "note": "Grouped split by first word: score reflects unseen material families.",
        "data_cleaning": report,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    final = _pipeline().fit(X, y)  # final model uses all data
    bundle = {"pipe": final, "lookup": dict(zip(df["Key"], df["Category"])),
              "names": dict(zip(df["Key"], df["Material"])), "disputed": set(df.loc[df["Disputed"], "Key"])}
    joblib.dump(bundle, MODEL_PATH)
    return metrics


class Classifier:
    def __init__(self):
        if not MODEL_PATH.exists():
            train()
        self.b = joblib.load(MODEL_PATH)
        self.vec = self.b["pipe"].steps[0][1]
        self.known = self.vec.transform(list(self.b["names"].values()))

    def classify(self, text: str) -> dict:
        key = normalize(text)
        if not key:
            return {"status": "empty", "material": text, "category": None}
        b = self.b
        if key in b["lookup"]:
            return self._hit(b["names"][key], key, "dataset", 1.0)
        close = difflib.get_close_matches(key, b["lookup"], n=1, cutoff=FUZZY_MIN)
        if close:
            return self._hit(b["names"][close[0]], close[0], "dataset_fuzzy", 1.0, typed=text)
        # Reject names that look nothing like anything in the dataset (gibberish, random words)
        sim = float((self.vec.transform([text]) @ self.known.T).max())
        if sim < SIM_MIN:
            return {"status": "uncertain", "material": text, "category": None, "source": "ai", "probabilities": {}}
        proba = b["pipe"].predict_proba([text])[0]
        order = np.argsort(proba)[::-1]
        classes = b["pipe"].classes_
        top, second = proba[order[0]], proba[order[1]]
        probs = {classes[i]: round(float(proba[i]), 3) for i in order}
        if top < CONF_MIN or top - second < MARGIN_MIN:
            return {"status": "uncertain", "material": text, "category": None, "source": "ai", "probabilities": probs}
        return {"status": "ok", "material": text, "category": classes[order[0]], "source": "ai",
                "confidence": round(float(top), 3), "probabilities": probs, "disputed": False}

    def _hit(self, name, key, source, conf, typed=None):
        cat = self.b["lookup"][key]
        out = {"status": "ok", "material": name, "category": cat, "source": source, "confidence": conf,
               "probabilities": {c: float(c == cat) for c in CATEGORIES}, "disputed": key in self.b["disputed"]}
        if typed:
            out["typed"] = typed
        return out


if __name__ == "__main__":
    m = train()
    print(f"Accuracy on unseen material families: {m['accuracy']*100:.1f}%")
