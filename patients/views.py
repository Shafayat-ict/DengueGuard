
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .forms import PatientForm
from .models import Patient


@login_required
def patient_create(request):

    if request.method == 'POST':
        form = PatientForm(request.POST)

        if form.is_valid():
            patient = form.save()

            messages.success(
                request,
                "Patient information saved successfully!"
            )

            return redirect('patient_detail', pk=patient.pk)

    else:
        form = PatientForm()

    return render(
        request,
        'patients/patient_form.html',
        {'form': form}
    )


@login_required
def patient_list(request):

    query = request.GET.get('q', '')

    patients = Patient.objects.all().order_by('-created_at')

    if query:
        patients = patients.filter(
            Q(name__icontains=query) |
            Q(area__icontains=query)
        )

    return render(
        request,
        'patients/patient_list.html',
        {
            'patients': patients,
            'query': query
        }
    )


@login_required
def patient_detail(request, pk):

    patient = get_object_or_404(Patient, pk=pk)

    return render(
        request,
        'patients/patient_detail.html',
        {'patient': patient}
    )


@login_required
def patient_update(request, pk):

    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Patient information updated successfully!"
            )

            return redirect('patient_detail', pk=patient.pk)

    else:
        form = PatientForm(instance=patient)

    return render(
        request,
        'patients/patient_edit.html',
        {
            'form': form,
            'patient': patient
        }
    )


@login_required
def patient_delete(request, pk):

    patient = get_object_or_404(Patient, pk=pk)

    if request.method == 'POST':
        patient.delete()

        messages.success(
            request,
            "Patient deleted successfully!"
        )

        return redirect('patient_list')

    return render(
        request,
        'patients/patient_confirm_delete.html',
        {'patient': patient}
    )
