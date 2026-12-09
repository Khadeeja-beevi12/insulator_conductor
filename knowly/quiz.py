"""Quiz generator. Uses the best-known materials (top of each Excel column) so questions are fair."""
import random

import pandas as pd

from .config import COLUMNS, DATASET
from .data import normalize
from .knowledge import KNOWLEDGE

POOL_PER_CATEGORY = 60


def build_pool(lookup: dict, disputed: set):
    raw = pd.read_excel(DATASET)
    pool = {c: [] for c in COLUMNS.values()}
    for col, cat in COLUMNS.items():
        for m in raw[col].head(POOL_PER_CATEGORY * 2).dropna():
            m, k = str(m).strip(), normalize(m)
            if lookup.get(k) == cat and k not in disputed and m not in pool[cat]:
                pool[cat].append(m)
            if len(pool[cat]) >= POOL_PER_CATEGORY:
                break
    return pool


def make_questions(pool: dict, n: int = 10, rng=None):
    rng = rng or random.Random()
    cats = list(pool)
    qs = []
    for i in range(n):
        cat = cats[i % 3] if i < 3 else rng.choice(cats)
        kind = "identify" if i % 2 == 0 else "pick"
        k = KNOWLEDGE[cat]
        if kind == "identify":
            mat = rng.choice(pool[cat])
            qs.append({"type": kind, "prompt": f"What type of electrical material is {mat}?",
                       "options": list(KNOWLEDGE), "answer": cat,
                       "explanation": f"{mat} is a {cat.lower()}. {k['tagline']}."})
        else:
            opts = [rng.choice(pool[c]) for c in cats]
            ans = opts[cats.index(cat)]
            rng.shuffle(opts)
            qs.append({"type": kind, "prompt": f"Which of these is a {cat.lower()}?",
                       "options": opts, "answer": ans,
                       "explanation": f"{ans} is a {cat.lower()}. {k['tagline']}."})
    rng.shuffle(qs)
    for i, q in enumerate(qs, 1):
        q["id"] = i
    return qs
