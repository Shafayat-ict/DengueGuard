
from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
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

    def clean_age(self):
        age = self.cleaned_data['age']

        if age < 1 or age > 120:
            raise forms.ValidationError(
                "Please enter a valid age between 1 and 120."
            )

        return age
