from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "data" / "materials.xlsx"
MODEL_PATH = ROOT / "models" / "model.joblib"
METRICS_PATH = ROOT / "reports" / "metrics.json"
CLEAN_CSV = ROOT / "data" / "materials_clean.csv"
CLEAN_REPORT = ROOT / "reports" / "data_cleaning.json"
STATIC = ROOT / "static"

COLUMNS = {"Insulators": "Insulator", "Conductors": "Conductor", "Semiconductors": "Semiconductor"}
CATEGORIES = ["Insulator", "Conductor", "Semiconductor"]
HOST, PORT = "127.0.0.1", 8000
