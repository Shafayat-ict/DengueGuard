
from pathlib import Path
import pandas as pd

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "ml_models"

# Model 1: Early Risk Prediction
early_risk_results = [
    {
        "Model": "Logistic Regression",
        "Accuracy": 0.5250,
        "Precision": 0.5500,
        "Recall": 0.6168,
        "F1 Score": 0.5815,
        "ROC-AUC": 0.5295
    },
    {
        "Model": "Naive Bayes",
        "Accuracy": 0.5450,
        "Precision": 0.5769,
        "Recall": 0.5607,
        "F1 Score": 0.5687,
        "ROC-AUC": 0.5486
    },
    {
        "Model": "Decision Tree",
        "Accuracy": 0.4900,
        "Precision": 0.5131,
        "Recall": 0.9159,
        "F1 Score": 0.6577,
        "ROC-AUC": 0.4790
    },
    {
        "Model": "KNN",
        "Accuracy": 0.4700,
        "Precision": 0.5044,
        "Recall": 0.5327,
        "F1 Score": 0.5182,
        "ROC-AUC": 0.4794
    }
]

# Model 2: Test-Based Classification
diagnostic_results = [
    {
        "Model": "Logistic Regression",
        "Accuracy": 0.9950,
        "Precision": 1.0000,
        "Recall": 0.9907,
        "F1 Score": 0.9953,
        "ROC-AUC": 0.9978
    },
    {
        "Model": "Naive Bayes",
        "Accuracy": 0.9950,
        "Precision": 1.0000,
        "Recall": 0.9907,
        "F1 Score": 0.9953,
        "ROC-AUC": 0.9928
    },
    {
        "Model": "Decision Tree",
        "Accuracy": 0.9950,
        "Precision": 1.0000,
        "Recall": 0.9907,
        "F1 Score": 0.9953,
        "ROC-AUC": 0.9978
    },
    {
        "Model": "KNN",
        "Accuracy": 0.9950,
        "Precision": 1.0000,
        "Recall": 0.9907,
        "F1 Score": 0.9953,
        "ROC-AUC": 0.9953
    }
]

# Add model type
early_df = pd.DataFrame(early_risk_results)
early_df.insert(0, "Model Type", "Early Risk Prediction")

diagnostic_df = pd.DataFrame(diagnostic_results)
diagnostic_df.insert(0, "Model Type", "Test-Based Classification")

# Save separate reports
early_df.to_csv(
    REPORT_DIR / "early_risk_evaluation.csv",
    index=False
)

diagnostic_df.to_csv(
    REPORT_DIR / "diagnostic_evaluation.csv",
    index=False
)

# Combined report
combined_df = pd.concat(
    [early_df, diagnostic_df],
    ignore_index=True
)

combined_df.to_csv(
    REPORT_DIR / "combined_model_evaluation.csv",
    index=False
)

# Confusion matrices
confusion_data = [
    ["Early Risk", "Logistic Regression", 39, 54, 41, 66],
    ["Early Risk", "Naive Bayes", 49, 44, 47, 60],
    ["Early Risk", "Decision Tree", 0, 93, 9, 98],
    ["Early Risk", "KNN", 37, 56, 50, 57],
    ["Test-Based", "Logistic Regression", 93, 0, 1, 106],
    ["Test-Based", "Naive Bayes", 93, 0, 1, 106],
    ["Test-Based", "Decision Tree", 93, 0, 1, 106],
    ["Test-Based", "KNN", 93, 0, 1, 106]
]

confusion_df = pd.DataFrame(
    confusion_data,
    columns=[
        "Model Type", "Model",
        "TN", "FP", "FN", "TP"
    ]
)

confusion_df.to_csv(
    REPORT_DIR / "confusion_matrix_report.csv",
    index=False
)

print("\nEvaluation Reports Created Successfully!")

print("\nGenerated Files:")
print("1. early_risk_evaluation.csv")
print("2. diagnostic_evaluation.csv")
print("3. combined_model_evaluation.csv")
print("4. confusion_matrix_report.csv")

print("\nCombined Model Evaluation:")
print(combined_df.round(4).to_string(index=False))
