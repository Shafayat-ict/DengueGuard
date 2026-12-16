
import pandas as pd
import joblib

from pathlib import Path
from django.shortcuts import render
from patients.models import PredictionRecord


# ==========================================
# 1. Project Paths
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "dengue_dataset.csv"
MODEL_DIR = BASE_DIR / "ml_models"


# ==========================================
# 2. Load Machine Learning Models
# ==========================================

EARLY_MODEL_PATH = MODEL_DIR / "best_model.pkl"

DIAGNOSTIC_MODEL_PATH = (
    MODEL_DIR / "diagnostic_logistic_regression_model.pkl"
)

early_model = joblib.load(EARLY_MODEL_PATH)
diagnostic_model = joblib.load(DIAGNOSTIC_MODEL_PATH)


# ==========================================
# 3. Prediction View
# ==========================================

def prediction_home(request):

    df = pd.read_csv(DATA_PATH)

    areas = sorted(
        df["Area"].dropna().unique().tolist()
    )

    context = {
        "areas": areas,
    }

    # Display Prediction Form
    if request.method == "GET":
        return render(
            request,
            "prediction/prediction_home.html",
            context
        )

    # ======================================
    # 4. Collect Patient Information
    # ======================================

    try:

        patient_id = request.POST.get("patient_id", "").strip()

        gender = request.POST.get("gender")
        age = int(request.POST.get("age"))

        area = request.POST.get("area")
        area_type = request.POST.get("area_type")
        house_type = request.POST.get("house_type")

        ns1 = int(request.POST.get("ns1"))
        igm = int(request.POST.get("igm"))
        igg = int(request.POST.get("igg"))

        # ==================================
        # 5. Input Validation
        # ==================================

        if not patient_id:
            raise ValueError("Patient ID is required.")

        if gender not in ["Male", "Female"]:
            raise ValueError("Invalid Gender.")

        if not 1 <= age <= 120:
            raise ValueError("Age must be between 1 and 120.")

        if area not in areas:
            raise ValueError("Invalid Area.")

        if area_type not in ["Developed", "Undeveloped"]:
            raise ValueError("Invalid Area Type.")

        if house_type not in ["Building", "Other", "Tinshed"]:
            raise ValueError("Invalid House Type.")

        if ns1 not in [0, 1] or igm not in [0, 1] or igg not in [0, 1]:
            raise ValueError("Invalid diagnostic test result.")

        # ==================================
        # 6. Early Risk Model Prediction
        # ==================================

        early_input = pd.DataFrame([{
            "Gender": gender,
            "Age": age,
            "Area": area,
            "AreaType": area_type,
            "HouseType": house_type
        }])

        early_prediction = int(
            early_model.predict(early_input)[0]
        )

        early_probability = float(
            early_model.predict_proba(early_input)[0][
                list(early_model.classes_).index(1)
            ]
        )

        # ==================================
        # 7. Diagnostic Model Prediction
        # ==================================

        diagnostic_input = pd.DataFrame([{
            "NS1": ns1,
            "IgM": igm
        }])

        diagnostic_prediction = int(
            diagnostic_model.predict(diagnostic_input)[0]
        )

        diagnostic_probability = float(
            diagnostic_model.predict_proba(diagnostic_input)[0][
                list(diagnostic_model.classes_).index(1)
            ]
        )

        # ==================================
        # 8. Prepare Result
        # ==================================

        result_context = {

            "patient_id": patient_id,

            # Patient Information
            "gender": gender,
            "age": age,
            "area": area,
            "area_type": area_type,
            "house_type": house_type,

            # Diagnostic Test Information
            "ns1": ns1,
            "igm": igm,
            "igg": igg,

            # Early Risk Model Result
            "early_prediction": early_prediction,
            "early_probability": round(
                early_probability * 100, 2
            ),

            # Diagnostic Model Result
            "diagnostic_prediction": diagnostic_prediction,
            "diagnostic_probability": round(
                diagnostic_probability * 100, 2
            ),
        }

        # ==================================
        # 9. Save Prediction to Database
        # ==================================

        PredictionRecord.objects.create(

            # Patient Information
            patient_id=patient_id,
            gender=gender,
            age=age,
            area=area,
            area_type=area_type,
            house_type=house_type,

            # Diagnostic Test Information
            ns1=ns1,
            igm=igm,
            igg=igg,

            # Early Risk Model Result
            early_prediction=early_prediction,
            early_probability=round(
                early_probability * 100, 2
            ),

            # Diagnostic Model Result
            diagnostic_prediction=diagnostic_prediction,
            diagnostic_probability=round(
                diagnostic_probability * 100, 2
            ),
        )

        
        # ==================================
        # 9. Save Prediction to Database
        # ==================================

        PredictionRecord.objects.create(

            # Patient Information
            patient_id=patient_id,
            gender=gender,
            age=age,
            area=area,
            area_type=area_type,
            house_type=house_type,

            # Diagnostic Test Information
            ns1=ns1,
            igm=igm,
            igg=igg,

            # Early Risk Model Result
            early_prediction=early_prediction,
            early_probability=round(
                early_probability * 100, 2
            ),

            # Diagnostic Model Result
            diagnostic_prediction=diagnostic_prediction,
            diagnostic_probability=round(
                diagnostic_probability * 100, 2
            ),
        )

        
        # ==================================
        # 10. Display Prediction Result
        # ==================================

        return render(
            request,
            "prediction/prediction_result.html",
            result_context
        )

    except (ValueError, TypeError, KeyError) as error:

        context["error"] = str(error)

        return render(
            request,
            "prediction/prediction_home.html",
            context
        )
