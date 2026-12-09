# 🔬 Knowly Materials Explorer
AI activity: **Insulator vs Conductor vs Semiconductor** (XTRA G CLUB).

| Page | What it does |
|------|--------------|
| 1 · About Materials | Properties, uses, examples and fun facts for each type |
| 2 · Check a Material | Type any material → AI identifies it + spoken explanation |
| 3 · Quiz | 10 random questions with score and feedback |

## Run in VS Code (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train.py      # cleans data + trains model (also runs automatically on first start)
python server.py
```
- **App (localhost):** http://127.0.0.1:8000
- **API link (interactive docs):** http://127.0.0.1:8000/docs
- **Example API call:** http://127.0.0.1:8000/api/classify?material=Copper

## API
| Endpoint | Purpose |
|----------|---------|
| `GET /api/health` | server check |
| `GET /api/about` | info on the 3 categories |
| `GET /api/classify?material=Copper` or `POST /api/classify` `{"material":"Copper"}` | identify a material |
| `GET /api/materials?category=Conductor&q=cop&limit=25` | browse dataset |
| `GET /api/quiz?n=10` | quiz questions |
| `GET /api/stats` | model accuracy + data-cleaning report |

## How it identifies a material
1. **Exact match** in your cleaned dataset (verified).
2. **Spelling correction** ("Coper" → Copper).
3. **AI guess** (TF-IDF character n-grams + logistic regression) only if the name looks like something in the dataset and confidence is high; otherwise it says "not sure". AI guesses are labelled *experimental* because the model only sees the **name**, not measured properties (e.g. it can mislabel "Carbon Fibre").

## Data cleaning (`data/materials.xlsx`)
5,595 entries → **2,747 unique** materials after removing repeats. 26 materials were listed in two categories
(e.g. Silicon, Germanium, Zinc Oxide); they are resolved by textbook rules in `knowly/data.py` (`CONFLICT_RESOLUTION`).
Details: `reports/data_cleaning.json`. Accuracy on unseen material families: `reports/metrics.json`.

## Tests, Docker
```powershell
pip install -r requirements-dev.txt
pytest
docker build -t knowly . ; docker run -p 8000:8000 knowly
```

## Folder
```
server.py  train.py  Dockerfile  requirements*.txt
knowly/    config.py data.py knowledge.py model.py quiz.py
static/    index.html        data/  materials.xlsx, materials_clean.csv
models/    model.joblib      reports/ metrics.json, data_cleaning.json
tests/     test_app.py
```
