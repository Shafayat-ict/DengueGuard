
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)


# ==========================================
# 1. Project Paths
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "dengue_dataset.csv"
MODEL_DIR = BASE_DIR / "ml_models"

MODEL_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. Load Dataset
# ==========================================

df = pd.read_csv(DATA_PATH)

print("\nDataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# ==========================================
# 3. Select Features and Target
# ==========================================

features = [
    "Gender",
    "Age",
    "Area",
    "AreaType",
    "HouseType"
]

X = df[features]
y = df["Outcome"]

print("\nSelected Features:", features)
print("\nTarget Distribution:")
print(y.value_counts())


# ==========================================
# 4. Train-Test Split
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))


# ==========================================
# 5. Preprocessing
# ==========================================

categorical_features = [
    "Gender",
    "Area",
    "AreaType",
    "HouseType"
]

numeric_features = ["Age"]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numeric",
            StandardScaler(),
            numeric_features
        )
    ]
)


# ==========================================
# 6. Define Four ML Models
# ==========================================

models = {

    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        random_state=42
    ),

    "Naive Bayes": GaussianNB(),

    "Decision Tree": DecisionTreeClassifier(
        max_depth=5,
        random_state=42
    ),

    "KNN": KNeighborsClassifier(
        n_neighbors=5
    )

}


# ==========================================
# 7. Train and Evaluate Models
# ==========================================

results = []
trained_models = {}

for model_name, algorithm in models.items():

    print("\n" + "=" * 55)
    print("Training:", model_name)

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", algorithm)
    ])

    # Naive Bayes requires dense input
    if model_name == "Naive Bayes":
        pipeline.set_params(
            preprocessor__categorical__sparse_output=False
        )

    # Train model
    pipeline.fit(X_train, y_train)

    # Prediction
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    # Evaluation
    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test, y_pred, zero_division=0
    )

    recall = recall_score(
        y_test, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    roc_auc = roc_auc_score(y_test, y_prob)

    print("\nAccuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))
    print("ROC-AUC:", round(roc_auc, 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "ROC-AUC": roc_auc
    })

    trained_models[model_name] = pipeline


# ==========================================
# 8. Model Comparison
# ==========================================

results_df = pd.DataFrame(results)

print("\n" + "=" * 55)
print("FINAL MODEL COMPARISON")
print("=" * 55)

print(results_df.to_string(index=False))


# ==========================================
# 9. Select Best Model
# ==========================================

best_model_name = max(
    results,
    key=lambda item: item["F1 Score"]
)["Model"]

best_model = trained_models[best_model_name]

print("\nBest Model:", best_model_name)


# ==========================================
# 10. Save All Four Models
# ==========================================

joblib.dump(
    trained_models["Logistic Regression"],
    MODEL_DIR / "logistic_model.pkl"
)

joblib.dump(
    trained_models["Naive Bayes"],
    MODEL_DIR / "naive_bayes_model.pkl"
)

joblib.dump(
    trained_models["Decision Tree"],
    MODEL_DIR / "decision_tree_model.pkl"
)

joblib.dump(
    trained_models["KNN"],
    MODEL_DIR / "knn_model.pkl"
)

joblib.dump(
    best_model,
    MODEL_DIR / "best_model.pkl"
)

print("\nAll Models Saved Successfully!")

print("\nSaved Model Files:")
print("1. logistic_model.pkl")
print("2. naive_bayes_model.pkl")
print("3. decision_tree_model.pkl")
print("4. knn_model.pkl")
print("5. best_model.pkl")
