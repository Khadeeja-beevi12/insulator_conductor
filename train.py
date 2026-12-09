"""Run:  python train.py   -> cleans data, trains model, writes reports/metrics.json"""
import json

from knowly.model import train

if __name__ == "__main__":
    m = train()
    c = m["data_cleaning"]
    print("Rows in Excel file        :", c["rows_in_file"])
    print("Raw material entries      :", c["material_entries_raw"])
    print("After removing duplicates :", c["after_removing_duplicates"])
    print("Listed in 2 categories    :", c["materials_listed_in_two_categories"], "(resolved:", c["resolved_by_rule"], ")")
    print("Final unique materials    :", c["final_unique_materials"], c["per_category"])
    print(f"Test accuracy (unseen families): {m['accuracy']*100:.1f}%")
    print("Metrics saved to reports/metrics.json")
