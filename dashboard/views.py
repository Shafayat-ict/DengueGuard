
import pandas as pd

from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User


# ==========================================
# 1. DASHBOARD ROLE PERMISSION
# ==========================================

def allowed_dashboard_user(user):

    if user.is_superuser:
        return True

    return user.groups.filter(
        name__in=['Doctor', 'Medical Officer']
    ).exists()


# ==========================================
# 2. MAIN DASHBOARD
# ==========================================

@login_required
@user_passes_test(allowed_dashboard_user)
def dashboard_home(request):

    # ==========================================
    # 1. LOAD ORIGINAL DATASET
    # ==========================================

    dataset_path = settings.BASE_DIR / 'dengue_dataset.csv'
    df = pd.read_csv(dataset_path)

    # ==========================================
    # 2. SYNTHETIC WEATHER DATA
    # ==========================================

    weather_path = (
        settings.BASE_DIR /
        'dengue_dataset_with_synthetic_weather.csv'
    )

    weather_df = pd.read_csv(weather_path)

    weather_df['Date'] = pd.to_datetime(
        weather_df['Date'],
        errors='coerce'
    )

    weather_df = weather_df.dropna(
        subset=['Date', 'Temperature', 'Humidity', 'Rainfall']
    )

    monthly_weather = (
        weather_df
        .groupby(weather_df['Date'].dt.month)
        .agg(
            avg_temperature=('Temperature', 'mean'),
            avg_humidity=('Humidity', 'mean'),
            avg_rainfall=('Rainfall', 'mean')
        )
        .reindex(range(1, 13))
    )

    weather_month_labels = [
        'Jan', 'Feb', 'Mar', 'Apr',
        'May', 'Jun', 'Jul', 'Aug',
        'Sep', 'Oct', 'Nov', 'Dec'
    ]

    weather_temperature_values = (
        monthly_weather['avg_temperature']
        .round(2).fillna(0).tolist()
    )

    weather_humidity_values = (
        monthly_weather['avg_humidity']
        .round(2).fillna(0).tolist()
    )

    weather_rainfall_values = (
        monthly_weather['avg_rainfall']
        .round(2).fillna(0).tolist()
    )

    weather_monthly_records = (
        weather_df
        .groupby(weather_df['Date'].dt.month)
        .size()
        .reindex(range(1, 13), fill_value=0)
        .tolist()
    )

    # ==========================================
    # 3. LOAD MACHINE LEARNING EVALUATION REPORTS
    # ==========================================

    report_path = settings.BASE_DIR / 'ml_models'

    # Early Risk Evaluation
    early_report = pd.read_csv(
        report_path / 'early_risk_evaluation.csv'
    )

    early_model_labels = early_report['Model'].tolist()

    early_accuracy_values = (
        early_report['Accuracy'] * 100
    ).round(2).tolist()

    early_f1_values = (
        early_report['F1 Score'] * 100
    ).round(2).tolist()

    early_roc_values = (
        early_report['ROC-AUC'] * 100
    ).round(2).tolist()

    # Diagnostic Evaluation
    diagnostic_report = pd.read_csv(
        report_path / 'diagnostic_evaluation.csv'
    )

    diagnostic_model_labels = (
        diagnostic_report['Model'].tolist()
    )

    diagnostic_accuracy_values = (
        diagnostic_report['Accuracy'] * 100
    ).round(2).tolist()

    diagnostic_f1_values = (
        diagnostic_report['F1 Score'] * 100
    ).round(2).tolist()

    diagnostic_roc_values = (
        diagnostic_report['ROC-AUC'] * 100
    ).round(2).tolist()

    # ==========================================
    # 4. MODEL PERFORMANCE ANALYSIS
    # ==========================================

    # Select Early Risk Model using highest F1 Score
    early_selected_model = early_report.loc[
        early_report['F1 Score'].idxmax()
    ]

    # Select Diagnostic Model using highest F1 Score
    diagnostic_selected_model = diagnostic_report.loc[
        diagnostic_report['F1 Score'].idxmax()
    ]

    # Prepare Final Model Analysis
    model_analysis = {
        'early': {
            'selected_model': early_selected_model['Model'],
            'best_f1_model': early_selected_model['Model'],
            'best_accuracy_model': early_selected_model['Model'],
            'best_roc_model': early_selected_model['Model'],

            'best_accuracy': round(
                early_selected_model['Accuracy'] * 100, 2
            ),

            'best_f1': round(
                early_selected_model['F1 Score'] * 100, 2
            ),

            'best_roc': round(
                early_selected_model['ROC-AUC'] * 100, 2
            ),
        },

        'diagnostic': {
            'selected_model': diagnostic_selected_model['Model'],
            'best_f1_model': diagnostic_selected_model['Model'],
            'best_accuracy_model': diagnostic_selected_model['Model'],
            'best_roc_model': diagnostic_selected_model['Model'],

            'best_accuracy': round(
                diagnostic_selected_model['Accuracy'] * 100, 2
            ),

            'best_f1': round(
                diagnostic_selected_model['F1 Score'] * 100, 2
            ),

            'best_roc': round(
                diagnostic_selected_model['ROC-AUC'] * 100, 2
            ),
        }
    }

    # ==========================================
    # 5. PATIENT STATISTICS
    # ==========================================

    total_patients = len(df)

    dengue_positive = int(
        (df['Outcome'] == 1).sum()
    )

    dengue_negative = int(
        (df['Outcome'] == 0).sum()
    )

    total_areas = int(
        df['Area'].nunique()
    )

    # ==========================================
    # 6. GENDER DISTRIBUTION
    # ==========================================

    gender_counts = df['Gender'].value_counts()

    gender_labels = gender_counts.index.tolist()
    gender_values = gender_counts.values.tolist()

    # ==========================================
    # 7. AGE DISTRIBUTION
    # ==========================================

    age_bins = [
        0, 10, 20, 30, 40, 50,
        60, 70, 80, 90, 100, 120
    ]

    age_groups = pd.cut(
        df['Age'],
        bins=age_bins,
        right=False
    )

    age_counts = age_groups.value_counts().sort_index()

    age_labels = [
        f"{int(interval.left)}-{int(interval.right - 1)}"
        for interval in age_counts.index
    ]

    age_values = age_counts.values.tolist()

    # ==========================================
    # 8. AREA DISTRIBUTION
    # ==========================================

    area_counts = df['Area'].value_counts()

    area_labels = area_counts.index.tolist()
    area_values = area_counts.values.tolist()

    # ==========================================
    # 9. AREA TYPE DISTRIBUTION
    # ==========================================

    area_type_counts = df['AreaType'].value_counts()

    area_type_labels = area_type_counts.index.tolist()
    area_type_values = area_type_counts.values.tolist()

    # ==========================================
    # 10. HOUSE TYPE DISTRIBUTION
    # ==========================================

    house_type_counts = df['HouseType'].value_counts()

    house_type_labels = house_type_counts.index.tolist()
    house_type_values = house_type_counts.values.tolist()

    # ==========================================
    # 11. AREA-WISE DENGUE RISK ANALYSIS
    # ==========================================

    risk_df = df[['Area', 'Outcome']].copy()

    risk_df['Area'] = risk_df['Area'].fillna('Unknown')

    risk_df['Outcome'] = pd.to_numeric(
        risk_df['Outcome'],
        errors='coerce'
    )

    # Group Patients by Area
    area_risk = risk_df.groupby('Area').agg(
        total_patients=('Outcome', 'size'),
        positive_patients=(
            'Outcome',
            lambda x: (x == 1).sum()
        ),
        negative_patients=(
            'Outcome',
            lambda x: (x == 0).sum()
        )
    ).reset_index()

    # Calculate Positive Rate
    area_risk['positive_rate'] = (
        area_risk['positive_patients']
        / area_risk['total_patients']
    ) * 100

    # Classify Risk Level
    def classify_risk(rate):

        if rate < 20:
            return 'Low Risk'

        elif rate < 50:
            return 'Medium Risk'

        else:
            return 'High Risk'

    area_risk['risk_level'] = (
        area_risk['positive_rate'].apply(classify_risk)
    )

    # Sort by Positive Rate
    area_risk = area_risk.sort_values(
        by='positive_rate',
        ascending=False
    )

    # Prepare Data for Dashboard Table
    area_risk_data = []

    for _, row in area_risk.iterrows():

        area_risk_data.append({
            'area': row['Area'],
            'total_patients': int(row['total_patients']),
            'positive_patients': int(row['positive_patients']),
            'negative_patients': int(row['negative_patients']),
            'positive_rate': round(row['positive_rate'], 2),
            'risk_level': row['risk_level']
        })

    # Prepare Data for Risk Chart
    area_risk_labels = area_risk['Area'].tolist()

    area_risk_values = [
        round(value, 2)
        for value in area_risk['positive_rate'].tolist()
    ]

    # Risk Chart Colors
    risk_colors = [
        '#16a34a' if risk == 'Low Risk'
        else '#f59e0b' if risk == 'Medium Risk'
        else '#ef4444'
        for risk in area_risk['risk_level']
    ]

    # Risk Summary
    high_risk_areas = int(
        (area_risk['risk_level'] == 'High Risk').sum()
    )

    medium_risk_areas = int(
        (area_risk['risk_level'] == 'Medium Risk').sum()
    )

    low_risk_areas = int(
        (area_risk['risk_level'] == 'Low Risk').sum()
    )

    # ==========================================
    # 12. ADVANCED OUTCOME-BASED EDA
    # ==========================================

    # AreaType-wise Dengue Positive Rate
    area_type_risk = (
        df.groupby('AreaType')['Outcome'].mean() * 100
    )

    area_type_risk_labels = area_type_risk.index.tolist()
    area_type_risk_values = area_type_risk.round(2).tolist()

    # HouseType-wise Dengue Positive Rate
    house_type_risk = (
        df.groupby('HouseType')['Outcome'].mean() * 100
    )

    house_type_risk_labels = house_type_risk.index.tolist()
    house_type_risk_values = house_type_risk.round(2).tolist()

    # Gender-wise Dengue Positive Rate
    gender_risk = (
        df.groupby('Gender')['Outcome'].mean() * 100
    )

    gender_risk_labels = gender_risk.index.tolist()
    gender_risk_values = gender_risk.round(2).tolist()

    # Age Group-wise Dengue Positive Rate
    age_group_risk = df.copy()

    age_group_risk['Age Group'] = pd.cut(
        age_group_risk['Age'],
        bins=[0, 10, 20, 30, 40, 50, 60, 120],
        labels=[
            '0-9', '10-19', '20-29', '30-39',
            '40-49', '50-59', '60+'
        ],
        right=False
    )

    age_risk = (
        age_group_risk
        .groupby('Age Group', observed=False)['Outcome']
        .mean() * 100
    )

    age_risk_labels = age_risk.index.astype(str).tolist()
    age_risk_values = age_risk.round(2).fillna(0).tolist()

    # Diagnostic Test vs Dengue Outcome
    diagnostic_risk = {}

    for test in ['NS1', 'IgG', 'IgM']:

        rates = df.groupby(test)['Outcome'].mean() * 100

        diagnostic_risk[test] = [
            round(float(rates.get(0, 0)), 2),
            round(float(rates.get(1, 0)), 2)
        ]

    # ==========================================
    # 13. DIAGNOSTIC TEST RESULTS
    # ==========================================

    test_labels = [
        'Negative (0)',
        'Positive (1)'
    ]

    ns1_values = [
        int((df['NS1'] == 0).sum()),
        int((df['NS1'] == 1).sum())
    ]

    igg_values = [
        int((df['IgG'] == 0).sum()),
        int((df['IgG'] == 1).sum())
    ]

    igm_values = [
        int((df['IgM'] == 0).sum()),
        int((df['IgM'] == 1).sum())
    ]

    # ==========================================
    # 14. SEND DATA TO HTML
    # ==========================================

    context = {

        # Patient Statistics
        'total_patients': total_patients,
        'dengue_positive': dengue_positive,
        'dengue_negative': dengue_negative,
        'total_areas': total_areas,

        # Gender Distribution
        'gender_labels': gender_labels,
        'gender_values': gender_values,

        # Age Distribution
        'age_labels': age_labels,
        'age_values': age_values,

        # Area Distribution
        'area_labels': area_labels,
        'area_values': area_values,

        # Area Type Distribution
        'area_type_labels': area_type_labels,
        'area_type_values': area_type_values,

        # House Type Distribution
        'house_type_labels': house_type_labels,
        'house_type_values': house_type_values,

        # Diagnostic Test Results
        'test_labels': test_labels,
        'ns1_values': ns1_values,
        'igg_values': igg_values,
        'igm_values': igm_values,

        # Area-wise Risk Analysis
        'area_risk_data': area_risk_data,
        'area_risk_labels': area_risk_labels,
        'area_risk_values': area_risk_values,
        'risk_colors': risk_colors,

        'high_risk_areas': high_risk_areas,
        'medium_risk_areas': medium_risk_areas,
        'low_risk_areas': low_risk_areas,

        # Advanced Outcome-Based EDA
        'area_type_risk_labels': area_type_risk_labels,
        'area_type_risk_values': area_type_risk_values,

        'house_type_risk_labels': house_type_risk_labels,
        'house_type_risk_values': house_type_risk_values,

        'gender_risk_labels': gender_risk_labels,
        'gender_risk_values': gender_risk_values,

        'age_risk_labels': age_risk_labels,
        'age_risk_values': age_risk_values,

        'diagnostic_risk': diagnostic_risk,

        # Machine Learning Model Evaluation
        'early_model_labels': early_model_labels,
        'early_accuracy_values': early_accuracy_values,
        'early_f1_values': early_f1_values,
        'early_roc_values': early_roc_values,

        'diagnostic_model_labels': diagnostic_model_labels,
        'diagnostic_accuracy_values': diagnostic_accuracy_values,
        'diagnostic_f1_values': diagnostic_f1_values,
        'diagnostic_roc_values': diagnostic_roc_values,

        # ==========================================
        # SYNTHETIC WEATHER ANALYSIS
        # ==========================================

        'weather_month_labels': weather_month_labels,

        'weather_temperature_values':
            weather_temperature_values,

        'weather_humidity_values':
            weather_humidity_values,

        'weather_rainfall_values':
            weather_rainfall_values,

        'weather_monthly_records':
            weather_monthly_records,

        # Final Model Analysis
        'model_analysis': model_analysis,
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


# ==========================================
# 3. SUPERADMIN USER MANAGEMENT
# ==========================================

@login_required
@user_passes_test(lambda user: user.is_superuser)
def user_management(request):

    users = User.objects.all().order_by('id')

    context = {
        'users': users,
    }

    return render(
        request,
        'dashboard/user_management.html',
        context
    )
