

import pandas as pd
from django.conf import settings
from django.shortcuts import render


def home(request):

    # Load Dengue Dataset
    dataset_path = settings.BASE_DIR / 'dengue_dataset.csv'
    df = pd.read_csv(dataset_path)

    # Calculate Dashboard Statistics
    total_patients = len(df)

    dengue_positive = (df['Outcome'] == 1).sum()

    dengue_negative = (df['Outcome'] == 0).sum()

    areas_analyzed = df['Area'].nunique()

    # Send Data to HTML Template
    context = {
        'total_patients': total_patients,
        'dengue_positive': dengue_positive,
        'dengue_negative': dengue_negative,
        'areas_analyzed': areas_analyzed,
    }

    return render(request, 'home/index.html', context)
