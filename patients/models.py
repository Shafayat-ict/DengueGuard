
from django.db import models


# ==========================================
# 1. Patient Information Model
# ==========================================

class Patient(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    AREA_TYPE_CHOICES = [
        ('Developed', 'Developed'),
        ('Underdeveloped', 'Underdeveloped'),
    ]

    HOUSE_TYPE_CHOICES = [
        ('Building', 'Building'),
        ('Tin Shed', 'Tin Shed'),
        ('Semi-Pucca', 'Semi-Pucca'),
        ('Others', 'Others'),
    ]

    TEST_RESULT_CHOICES = [
        ('Positive', 'Positive'),
        ('Negative', 'Negative'),
        ('Not Done', 'Not Done'),
    ]
    # Unique Patient ID
    patient_id = models.CharField(
        max_length=50,
        unique=True,
        null=False,
        blank=False
    )
    name = models.CharField(max_length=150)

    age = models.PositiveIntegerField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    area = models.CharField(max_length=100)

    area_type = models.CharField(
        max_length=20,
        choices=AREA_TYPE_CHOICES
    )

    house_type = models.CharField(
        max_length=30,
        choices=HOUSE_TYPE_CHOICES
    )

    # Clinical Symptoms
    fever = models.BooleanField(default=False)
    headache = models.BooleanField(default=False)
    vomiting = models.BooleanField(default=False)
    joint_pain = models.BooleanField(default=False)
    rash = models.BooleanField(default=False)

    # Laboratory Test Results
    ns1 = models.CharField(
        max_length=15,
        choices=TEST_RESULT_CHOICES,
        default='Not Done'
    )

    igg = models.CharField(
        max_length=15,
        choices=TEST_RESULT_CHOICES,
        default='Not Done'
    )

    igm = models.CharField(
        max_length=15,
        choices=TEST_RESULT_CHOICES,
        default='Not Done'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.age}"


# ==========================================
# 2. Prediction History Model
# ==========================================

class PredictionRecord(models.Model):

    # Patient Information
    patient_id = models.CharField(
        max_length=50,
        db_index=True
    )

    gender = models.CharField(max_length=10)

    age = models.PositiveIntegerField()

    area = models.CharField(max_length=100)

    area_type = models.CharField(max_length=30)

    house_type = models.CharField(max_length=30)

    # Diagnostic Test Information
    ns1 = models.PositiveSmallIntegerField()

    igm = models.PositiveSmallIntegerField()

    igg = models.PositiveSmallIntegerField()

    # Early Risk Model Result
    early_prediction = models.PositiveSmallIntegerField()

    early_probability = models.FloatField()

    # Diagnostic Model Result
    diagnostic_prediction = models.PositiveSmallIntegerField()

    diagnostic_probability = models.FloatField()

    # Prediction Date and Time
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient_id} - {self.created_at}"
