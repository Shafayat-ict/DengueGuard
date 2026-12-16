
from pathlib import Path
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

BASE_DIR = Path(__file__).resolve().parent.parent

# Load dataset
df = pd.read_csv(BASE_DIR / "dengue_dataset.csv")

# Remove exact duplicates
df = df.drop_duplicates().reset_index(drop=True)

# Target
y = df["Outcome"]

# Same train-test split
X_train_index, X_test_index = train_test_split(
    df.index,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Feature combinations
feature_sets = {
    "NS1 Only": ["NS1"],
    "IgM Only": ["IgM"],
    "NS1 + IgM": ["NS1", "IgM"]
}

results = []

for name, features in feature_sets.items():

    X = df[features]

    X_train = X.loc[X_train_index]
    X_test = X.loc[X_test_index]

    y_train = y.loc[X_train_index]
    y_test = y.loc[X_test_index]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=2000))
    ])

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    results.append({
        "Feature Set": name,
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(
            y_test, y_pred, zero_division=0
        ),
        "Recall": recall_score(
            y_test, y_pred, zero_division=0
        ),
        "F1 Score": f1_score(
            y_test, y_pred, zero_division=0
        ),
        "ROC-AUC": roc_auc_score(y_test, y_prob)
    })

results_df = pd.DataFrame(results)

print("\nFEATURE ABLATION ANALYSIS")
print(results_df.round(4).to_string(index=False))

results_df.to_csv(
    BASE_DIR / "ml_models" / "diagnostic_feature_analysis.csv",
    index=False
)

print("\nFeature Analysis Completed!")
