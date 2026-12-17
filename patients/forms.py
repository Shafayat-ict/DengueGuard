
from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
            'patient_id',
            'name',
            'age',
            'gender',
            'area',
            'area_type',
            'house_type',
            'fever',
            'headache',
            'vomiting',
            'joint_pain',
            'rash',
            'ns1',
            'igg',
            'igm',
        ]

        widgets = {
            'patient_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: DG0006 or PAT-2026-001'
            }),

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter patient name'
            }),

            'age': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Enter age'
            }),

            'gender': forms.Select(attrs={
                'class': 'form-select'
            }),

            'area': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter area'
            }),

            'area_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'house_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'ns1': forms.Select(attrs={
                'class': 'form-select'
            }),

            'igg': forms.Select(attrs={
                'class': 'form-select'
            }),

            'igm': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    # Patient ID Validation
    def clean_patient_id(self):
        patient_id = self.cleaned_data['patient_id']

        patient_id = patient_id.strip().upper()

        if not patient_id:
            raise forms.ValidationError(
                "Patient ID is required."
            )

        existing_patient = Patient.objects.filter(
            patient_id__iexact=patient_id
        )

        if self.instance and self.instance.pk:
            existing_patient = existing_patient.exclude(
                pk=self.instance.pk
            )

        if existing_patient.exists():
            raise forms.ValidationError(
                "This Patient ID already exists. Please use a unique ID."
            )

        return patient_id

    # Age Validation
    def clean_age(self):
        age = self.cleaned_data['age']

        if age < 1 or age > 120:
            raise forms.ValidationError(
                "Please enter a valid age between 1 and 120."
            )

        return age
