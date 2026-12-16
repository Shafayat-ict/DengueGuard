
from django.urls import path
from . import views

urlpatterns = [

    # Patient Management URLs
    path('', views.patient_list, name='patient_list'),
    path('add/', views.patient_create, name='patient_create'),
    path('<int:pk>/', views.patient_detail, name='patient_detail'),
    path('<int:pk>/edit/', views.patient_update, name='patient_update'),
    path('<int:pk>/delete/', views.patient_delete, name='patient_delete'),

    # Prediction History URLs
    path(
        'prediction-history/',
        views.prediction_history,
        name='prediction_history'
    ),

    path(
        'prediction-history/<int:pk>/',
        views.prediction_history_detail,
        name='prediction_history_detail'
    ),

    # Export Prediction Reports
    path(
        'prediction-history/export/pdf/',
        views.export_prediction_pdf,
        name='export_prediction_pdf'
    ),

    path(
        'prediction-history/export/csv/',
        views.export_prediction_csv,
        name='export_prediction_csv'
    ),

    path(
        'prediction-history/export/excel/',
        views.export_prediction_excel,
        name='export_prediction_excel'
    ),

    # Prediction Analytics URL
    path(
        'prediction-analytics/',
        views.prediction_analytics,
        name='prediction_analytics'
    ),
]
