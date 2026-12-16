
from django.db import models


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
