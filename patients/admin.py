
from django.contrib import admin
from .models import Patient, PredictionRecord


# ==========================================
# 1. PATIENT ADMIN
# ==========================================

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = (
        'patient_id',
        'name',
        'age',
        'gender',
        'area',
        'created_at',
    )

    search_fields = (
        'patient_id',
        'name',
        'area',
    )

    list_filter = (
        'gender',
        'area_type',
        'created_at',
    )

    ordering = ('-created_at',)


# ==========================================
# 2. PREDICTION HISTORY ADMIN
# ==========================================

@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):

    list_display = (
        'patient_id',
        'early_prediction',
        'early_probability',
        'diagnostic_prediction',
        'diagnostic_probability',
        'created_at',
    )

    search_fields = (
        'patient_id',
        'area',
    )

    list_filter = (
        'early_prediction',
        'diagnostic_prediction',
        'created_at',
    )

    date_hierarchy = 'created_at'

    ordering = ('-created_at',)

    readonly_fields = (
        'patient_id',
        'gender',
        'age',
        'area',
        'area_type',
        'house_type',
        'ns1',
        'igm',
        'igg',
        'early_prediction',
        'early_probability',
        'diagnostic_prediction',
        'diagnostic_probability',
        'created_at',
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
