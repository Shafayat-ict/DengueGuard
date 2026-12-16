
import pandas as pd
import numpy as np

from pathlib import Path

# ==========================================
# 1. File Paths
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "dengue_dataset.csv"

OUTPUT_FILE = BASE_DIR / "dengue_dataset_with_synthetic_weather.csv"


# ==========================================
# 2. Load Existing Dataset
# ==========================================

df = pd.read_csv(INPUT_FILE)

print("Original Dataset Shape:", df.shape)
print("Original Columns:", list(df.columns))


# ==========================================
# 3. Check Existing Weather Columns
# ==========================================

new_columns = [
    "Temperature",
    "Humidity",
    "Rainfall",
    "Date"
]

existing = [col for col in new_columns if col in df.columns]

if existing:
    raise ValueError(
        f"These columns already exist: {existing}. "
        "Please use the original dataset or remove them first."
    )


# ==========================================
# 4. Generate Synthetic Dates
# ==========================================

rng = np.random.default_rng(42)

start_date = pd.Timestamp("2023-01-01")
end_date = pd.Timestamp("2025-12-31")

all_dates = pd.date_range(start_date, end_date, freq="D")

selected_dates = rng.choice(
    all_dates.to_numpy(),
    size=len(df)
)

df["Date"] = pd.to_datetime(selected_dates)


# ==========================================
# 5. Monthly Weather Patterns for Dhaka
# Synthetic reference values only
# ==========================================

monthly_temperature = {
    1: 19.5, 2: 23.0, 3: 28.0,
    4: 29.5, 5: 29.5, 6: 29.0,
    7: 28.5, 8: 28.5, 9: 28.5,
    10: 27.5, 11: 24.0, 12: 20.5
}

monthly_humidity = {
    1: 65, 2: 60, 3: 60,
    4: 70, 5: 78, 6: 82,
    7: 84, 8: 84, 9: 83,
    10: 78, 11: 70, 12: 66
}

monthly_rainfall = {
    1: 7, 2: 25, 3: 55,
    4: 120, 5: 260, 6: 340,
    7: 370, 8: 320, 9: 300,
    10: 170, 11: 30, 12: 8
}


# ==========================================
# 6. Generate Weather for Each Unique Date
# Same date = same weather values
# ==========================================

unique_dates = pd.DataFrame({
    "Date": df["Date"].drop_duplicates()
})

months = unique_dates["Date"].dt.month

unique_dates["Temperature"] = [
    np.clip(
        rng.normal(monthly_temperature[m], 2.0),
        15, 38
    )
    for m in months
]

unique_dates["Humidity"] = [
    np.clip(
        rng.normal(monthly_humidity[m], 5.0),
        35, 100
    )
    for m in months
]

unique_dates["Rainfall"] = [
    rng.gamma(
        shape=2.0,
        scale=monthly_rainfall[m] / 2.0
    )
    for m in months
]

# Round values
unique_dates["Temperature"] = unique_dates["Temperature"].round(1)
unique_dates["Humidity"] = unique_dates["Humidity"].round(1)
unique_dates["Rainfall"] = unique_dates["Rainfall"].round(1)


# ==========================================
# 7. Merge Weather Data
# ==========================================

df = df.merge(
    unique_dates,
    on="Date",
    how="left"
)

# Arrange new columns at the end
df = df[
    [
        col for col in df.columns
        if col not in new_columns
    ] + new_columns
]


# ==========================================
# 8. Save New Dataset
# ==========================================

df.to_csv(OUTPUT_FILE, index=False)

print("\nSynthetic Weather Dataset Created Successfully!")

print("New Dataset Shape:", df.shape)

print("\nNew Columns:")
print(df[new_columns].head(10))

print("\nMissing Values:")
print(df[new_columns].isnull().sum())

print("\nSaved File:")
print(OUTPUT_FILE)
