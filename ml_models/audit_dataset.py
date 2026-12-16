
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "dengue_dataset.csv"
REPORT_DIR = BASE_DIR / "ml_models"

df = pd.read_csv(DATA_PATH)

print("=" * 55)
print("DENGUE DATASET AUDIT REPORT")
print("=" * 55)

print("\n1. Dataset Information")
print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))
print("Columns:", df.columns.tolist())

print("\n2. Outcome Distribution")
print(df["Outcome"].value_counts().sort_index())

print("\n3. Test Result vs Outcome")

for feature in ["NS1", "IgG", "IgM"]:
    print(f"\n{feature} vs Outcome:")
    print(pd.crosstab(df[feature], df["Outcome"]))

    match = (df[feature] == df["Outcome"]).mean() * 100
    print(f"Exact Match with Outcome: {match:.2f}%")

print("\n4. Combined Test Result Analysis")

combined = pd.crosstab(
    [df["NS1"], df["IgG"], df["IgM"]],
    df["Outcome"]
)

print(combined.to_string())

print("\n5. Target Leakage Warning")

if (df["IgG"] == df["Outcome"]).all():
    print("WARNING: IgG and Outcome are identical.")
    print("Potential target leakage detected.")
else:
    print("IgG and Outcome are not completely identical.")

# Save audit report
combined.to_csv(
    REPORT_DIR / "dataset_audit_report.csv"
)

print("\nAudit report saved successfully.")
