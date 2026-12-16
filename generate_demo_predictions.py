
import os
import random
import django

# Django configuration
os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)
django.setup()

from patients.models import PredictionRecord

import joblib
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. Project Paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / 'ml_models'
DATA_PATH = BASE_DIR / 'dengue_dataset.csv'


# --------------------------------------------------
# 2. Load ML Models
# --------------------------------------------------

early_model = joblib.load(
    MODEL_DIR / 'best_model.pkl'
)

diagnostic_model = joblib.load(
    MODEL_DIR / 'diagnostic_logistic_regression_model.pkl'
)


# --------------------------------------------------
# 3. Load Dataset Categories
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

areas = sorted(df['Area'].dropna().unique().tolist())

genders = ['Male', 'Female']
area_types = ['Developed', 'Undeveloped']
house_types = ['Building', 'Other', 'Tinshed']

random.seed(42)


# --------------------------------------------------
# 4. Generate 100 Demo Patients
# --------------------------------------------------

created_count = 0
skipped_count = 0

for i in range(1, 101):

    patient_id = f'DEMO{i:03d}'

    # Avoid duplicate records
    if PredictionRecord.objects.filter(
        patient_id=patient_id
    ).exists():

        skipped_count += 1
        continue

    gender = random.choice(genders)
    age = random.randint(1, 80)
    area = random.choice(areas)
    area_type = random.choice(area_types)
    house_type = random.choice(house_types)

    ns1 = random.randint(0, 1)
    igm = random.randint(0, 1)
    igg = random.randint(0, 1)


    # --------------------------------------------------
    # 5. Early Risk Prediction
    # --------------------------------------------------

    early_input = pd.DataFrame([{
        'Gender': gender,
        'Age': age,
        'Area': area,
        'AreaType': area_type,
        'HouseType': house_type
    }])

    early_prediction = int(
        early_model.predict(early_input)[0]
    )

    early_probability = float(
        early_model.predict_proba(early_input)[0][1] * 100
    )


    # --------------------------------------------------
    # 6. Diagnostic Prediction
    # --------------------------------------------------

    diagnostic_input = pd.DataFrame([{
        'NS1': ns1,
        'IgM': igm
    }])

    diagnostic_prediction = int(
        diagnostic_model.predict(diagnostic_input)[0]
    )

    diagnostic_probability = float(
        diagnostic_model.predict_proba(diagnostic_input)[0][1] * 100
    )


    # --------------------------------------------------
    # 7. Save to SQLite Database
    # --------------------------------------------------

    PredictionRecord.objects.create(
        patient_id=patient_id,
        gender=gender,
        age=age,
        area=area,
        area_type=area_type,
        house_type=house_type,
        ns1=ns1,
        igm=igm,
        igg=igg,
        early_prediction=early_prediction,
        early_probability=early_probability,
        diagnostic_prediction=diagnostic_prediction,
        diagnostic_probability=diagnostic_probability
    )

    created_count += 1

    print(
        f'{patient_id} saved successfully'
    )


# --------------------------------------------------
# 8. Final Summary
# --------------------------------------------------

print('\n--------------------------------')
print('DEMO DATA GENERATION COMPLETED')
print('--------------------------------')

print('New records created:', created_count)
print('Existing records skipped:', skipped_count)

print(
    'Total DEMO records:',
    PredictionRecord.objects.filter(
        patient_id__startswith='DEMO'
    ).count()
)
