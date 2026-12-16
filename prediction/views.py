
from django.shortcuts import render


def prediction_home(request):

    return render(
        request,
        'prediction/prediction_home.html'
    )
