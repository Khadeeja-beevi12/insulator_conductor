"""Load the Excel dataset and clean it (duplicates + contradictory labels)."""
import json
import re

import pandas as pd

from .config import CLEAN_CSV, CLEAN_REPORT, COLUMNS, DATASET

# Materials the raw file lists under TWO categories. Each is settled here using
# standard textbook physics, so the model never trains on contradictions.
CONFLICT_RESOLUTION = {
    # elements / layered compounds that are semiconductors, not metals
    "silicon": "Semiconductor", "germanium": "Semiconductor", "selenium": "Semiconductor",
    "tellurium": "Semiconductor", "boron": "Semiconductor",
    "molybdenum disulphide": "Semiconductor", "tungsten disulphide": "Semiconductor",
    # wide-gap dielectrics / ferroelectrics used as insulators
    "barium titanate": "Insulator", "strontium titanate": "Insulator",
    "lead zirconate titanate": "Insulator", "hafnium oxide": "Insulator",
    # oxide semiconductors
    "zinc oxide": "Semiconductor", "tin oxide": "Semiconductor", "indium oxide": "Semiconductor",
    "gallium oxide": "Semiconductor", "bismuth oxide": "Semiconductor", "antimony oxide": "Semiconductor",
    "chromium oxide": "Semiconductor", "nickel oxide": "Semiconductor", "cobalt oxide": "Semiconductor",
    "iron oxide": "Semiconductor", "manganese oxide": "Semiconductor", "copper oxide": "Semiconductor",
    "lead oxide": "Semiconductor", "molybdenum oxide": "Semiconductor", "tungsten oxide": "Semiconductor",
}


def normalize(name) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(name).lower()).split())


def load_clean(save: bool = True):
    raw = pd.read_excel(DATASET)
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing columns in Excel file: {missing}")

    rows = [(str(m).strip(), cat) for col, cat in COLUMNS.items() for m in raw[col].dropna() if str(m).strip()]
    df = pd.DataFrame(rows, columns=["Material", "Category"])
    df["Key"] = df["Material"].map(normalize)
    n_raw = len(df)

    df = df.drop_duplicates(["Key", "Category"]).copy()
    n_after_dupes = len(df)

    spans = df.groupby("Key")["Category"].nunique()
    conflicts = sorted(spans[spans > 1].index)
    unresolved = [k for k in conflicts if k not in CONFLICT_RESOLUTION]

    resolved = df["Key"].map(CONFLICT_RESOLUTION)
    is_conflict = df["Key"].isin(conflicts)
    df.loc[is_conflict & resolved.notna(), "Category"] = resolved[is_conflict & resolved.notna()]
    df = df[~df["Key"].isin(unresolved)]  # anything unresolved is dropped, never guessed
    df["Disputed"] = df["Key"].isin(conflicts)
    df = df.drop_duplicates("Key").sort_values(["Category", "Material"]).reset_index(drop=True)

    report = {
        "rows_in_file": int(len(raw)),
        "material_entries_raw": n_raw,
        "after_removing_duplicates": n_after_dupes,
        "materials_listed_in_two_categories": len(conflicts),
        "resolved_by_rule": len(conflicts) - len(unresolved),
        "dropped_unresolved": unresolved,
        "final_unique_materials": int(len(df)),
        "per_category": df["Category"].value_counts().to_dict(),
    }
    if save:
        df.to_csv(CLEAN_CSV, index=False)
        CLEAN_REPORT.write_text(json.dumps(report, indent=2))
    return df, report
