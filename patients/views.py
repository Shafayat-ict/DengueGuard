import csv
from io import BytesIO

from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator
from django.utils import timezone

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from .forms import PatientForm
from .models import Patient, PredictionRecord

# ==========================================
# Patient Management
# ==========================================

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
    query = request.GET.get('q', '').strip()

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


# ==========================================
# Prediction History
# ==========================================



@login_required
def prediction_history(request):

    records = PredictionRecord.objects.all()

    # Search by Patient ID
    search_query = request.GET.get('search', '').strip()

    if search_query:
        records = records.filter(
            patient_id__icontains=search_query
        )

    # Filter by Early Risk Result
    result_filter = request.GET.get('result', '')

    if result_filter == 'positive':
        records = records.filter(
            early_prediction=1
        )

    elif result_filter == 'negative':
        records = records.filter(
            early_prediction=0
        )

    # Filter by Date
    date_filter = request.GET.get('date', '')

    if date_filter:
        records = records.filter(
            created_at__date=date_filter
        )

    # Pagination: 10 records per page
    paginator = Paginator(records, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'records': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'result_filter': result_filter,
        'date_filter': date_filter,
        'total_records': PredictionRecord.objects.count(),
        'matching_records': paginator.count,
    }

    return render(
        request,
        'patients/prediction_history.html',
        context
    )


# ==========================================
# Prediction History Detail
# ==========================================

@login_required
def prediction_history_detail(request, pk):

    record = get_object_or_404(
        PredictionRecord,
        pk=pk
    )

    context = {
        'record': record,
    }

    return render(
        request,
        'patients/prediction_history_detail.html',
        context
    )

@login_required
def export_prediction_csv(request):

    records = PredictionRecord.objects.all()

    # Search Filter
    search_query = request.GET.get('search', '').strip()

    if search_query:
        records = records.filter(
            patient_id__icontains=search_query
        )

    # Early Risk Filter
    result_filter = request.GET.get('result', '')

    if result_filter == 'positive':
        records = records.filter(early_prediction=1)

    elif result_filter == 'negative':
        records = records.filter(early_prediction=0)

    # Date Filter
    date_filter = request.GET.get('date', '')

    if date_filter:
        records = records.filter(
            created_at__date=date_filter
        )

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="dengue_prediction_report.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'Patient ID',
        'Age',
        'Gender',
        'Area',
        'Area Type',
        'House Type',
        'NS1',
        'IgM',
        'IgG',
        'Early Risk Prediction',
        'Early Risk Probability (%)',
        'Diagnostic Prediction',
        'Diagnostic Probability (%)',
        'Date & Time',
    ])

    for record in records:

        writer.writerow([
            record.patient_id,
            record.age,
            record.gender,
            record.area,
            record.area_type,
            record.house_type,
            record.ns1,
            record.igm,
            record.igg,
            'Positive' if record.early_prediction == 1 else 'Negative',
            round(record.early_probability, 2),
            'Positive' if record.diagnostic_prediction == 1 else 'Negative',
            round(record.diagnostic_probability, 2),
            record.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])

    return response


@login_required
def export_prediction_excel(request):

    records = PredictionRecord.objects.all()

    # Search Filter
    search_query = request.GET.get('search', '').strip()

    if search_query:
        records = records.filter(
            patient_id__icontains=search_query
        )

    # Early Risk Filter
    result_filter = request.GET.get('result', '')

    if result_filter == 'positive':
        records = records.filter(early_prediction=1)

    elif result_filter == 'negative':
        records = records.filter(early_prediction=0)

    # Date Filter
    date_filter = request.GET.get('date', '')

    if date_filter:
        records = records.filter(
            created_at__date=date_filter
        )

    workbook = Workbook()

    worksheet = workbook.active
    worksheet.title = 'Prediction Reports'

    headers = [
        'Patient ID',
        'Age',
        'Gender',
        'Area',
        'Area Type',
        'House Type',
        'NS1',
        'IgM',
        'IgG',
        'Early Risk Prediction',
        'Early Risk Probability (%)',
        'Diagnostic Prediction',
        'Diagnostic Probability (%)',
        'Date & Time',
    ]

    worksheet.append(headers)

    for record in records:

        worksheet.append([
            record.patient_id,
            record.age,
            record.gender,
            record.area,
            record.area_type,
            record.house_type,
            record.ns1,
            record.igm,
            record.igg,
            'Positive' if record.early_prediction == 1 else 'Negative',
            round(record.early_probability, 2),
            'Positive' if record.diagnostic_prediction == 1 else 'Negative',
            round(record.diagnostic_probability, 2),
            record.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])

    # Header Styling
    for cell in worksheet[1]:

        cell.font = Font(
            bold=True,
            color='FFFFFF'
        )

        cell.fill = PatternFill(
            start_color='1F4E78',
            end_color='1F4E78',
            fill_type='solid'
        )

        cell.alignment = Alignment(
            horizontal='center'
        )

    # Column Width
    for column_cells in worksheet.columns:

        max_length = max(
            len(str(cell.value or ''))
            for cell in column_cells
        )

        worksheet.column_dimensions[
            column_cells[0].column_letter
        ].width = max_length + 4

    worksheet.freeze_panes = 'A2'
    worksheet.auto_filter.ref = worksheet.dimensions

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="dengue_prediction_report.xlsx"'
    )

    workbook.save(response)

    return response

@login_required
def export_prediction_pdf(request):

    records = PredictionRecord.objects.all().order_by('-created_at')

    # Apply Search Filter
    search_query = request.GET.get('search', '').strip()

    if search_query:
        records = records.filter(
            patient_id__icontains=search_query
        )

    # Apply Result Filter
    result_filter = request.GET.get('result', '')

    if result_filter == 'positive':
        records = records.filter(early_prediction=1)

    elif result_filter == 'negative':
        records = records.filter(early_prediction=0)

    # Apply Date Filter
    date_filter = request.GET.get('date', '')

    if date_filter:
        records = records.filter(
            created_at__date=date_filter
        )

    # Create PDF in memory
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    elements = []

    # Project Title
    elements.append(
        Paragraph(
            "<b>DengueGuard</b>",
            styles['Title']
        )
    )

    elements.append(
        Paragraph(
            "Machine Learning-Based Prediction of Dengue Fever in Dhaka",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 12))

    # Report Information
    report_date = timezone.localtime(
        timezone.now()
    ).strftime('%d-%m-%Y %I:%M %p')

    elements.append(
        Paragraph(
            f"<b>Report Generated:</b> {report_date}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"<b>Total Prediction Records:</b> {records.count()}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    # Table Headers
    data = [
        [
            'Patient ID',
            'Age',
            'Gender',
            'Area',
            'Early Risk',
            'Early Probability',
            'Diagnostic',
            'Diagnostic Probability',
            'Date'
        ]
    ]

    # Add Prediction Records
    for record in records:

        data.append([
            record.patient_id,
            str(record.age),
            record.gender,
            record.area,
            'Positive' if record.early_prediction == 1 else 'Negative',
            f"{record.early_probability:.2f}%",
            'Positive' if record.diagnostic_prediction == 1 else 'Negative',
            f"{record.diagnostic_probability:.2f}%",
            timezone.localtime(
                record.created_at
            ).strftime('%d-%m-%Y')
        ])

    # Create Table
    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            0.85 * inch,
            0.4 * inch,
            0.55 * inch,
            1.0 * inch,
            0.75 * inch,
            0.9 * inch,
            0.75 * inch,
            1.0 * inch,
            0.8 * inch
        ]
    )

    table.setStyle(
        TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor('#EAF2F8')
            ]),
            ('TOPPADDING', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ])
    )

    elements.append(table)

    elements.append(Spacer(1, 15))

    # Summary
    positive_count = records.filter(
        early_prediction=1
    ).count()

    negative_count = records.filter(
        early_prediction=0
    ).count()

    elements.append(
        Paragraph(
            f"<b>Early Risk Summary:</b> "
            f"Positive: {positive_count} | "
            f"Negative: {negative_count}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "<b>Disclaimer:</b> This report contains experimental "
            "machine learning predictions. Results are not a clinical "
            "diagnosis and must not replace professional medical advice.",
            styles['Normal']
        )
    )

    # Build PDF
    document.build(elements)

    pdf = buffer.getvalue()

    buffer.close()

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="dengue_prediction_report.pdf"'
    )

    return response

@login_required
def prediction_analytics(request):

    records = PredictionRecord.objects.all()

    # Total Predictions
    total_predictions = records.count()

    # Early Risk Model
    early_positive = records.filter(early_prediction=1).count()
    early_negative = records.filter(early_prediction=0).count()

    # Diagnostic Model
    diagnostic_positive = records.filter(diagnostic_prediction=1).count()
    diagnostic_negative = records.filter(diagnostic_prediction=0).count()

    # Average Probabilities
    early_average = records.aggregate(
        average=Avg('early_probability')
    )['average'] or 0

    diagnostic_average = records.aggregate(
        average=Avg('diagnostic_probability')
    )['average'] or 0

    # Recent Prediction Records
    recent_records = records.order_by('-created_at')[:10]

    context = {
        'total_predictions': total_predictions,

        'early_positive': early_positive,
        'early_negative': early_negative,

        'diagnostic_positive': diagnostic_positive,
        'diagnostic_negative': diagnostic_negative,

        'early_average': round(early_average, 2),
        'diagnostic_average': round(diagnostic_average, 2),

        'recent_records': recent_records,
    }

    return render(
        request,
        'patients/prediction_analytics.html',
        context
    )


@login_required
def prediction_analytics(request):

    records = PredictionRecord.objects.all()

    total_predictions = records.count()

    early_positive = records.filter(early_prediction=1).count()
    early_negative = records.filter(early_prediction=0).count()

    diagnostic_positive = records.filter(diagnostic_prediction=1).count()
    diagnostic_negative = records.filter(diagnostic_prediction=0).count()

    early_average = records.aggregate(
        average=Avg('early_probability')
    )['average'] or 0

    diagnostic_average = records.aggregate(
        average=Avg('diagnostic_probability')
    )['average'] or 0

    recent_records = records.order_by('-created_at')[:10]

    context = {
        'total_predictions': total_predictions,
        'early_positive': early_positive,
        'early_negative': early_negative,
        'diagnostic_positive': diagnostic_positive,
        'diagnostic_negative': diagnostic_negative,
        'early_average': round(early_average, 2),
        'diagnostic_average': round(diagnostic_average, 2),
        'recent_records': recent_records,
    }

    return render(
        request,
        'patients/prediction_analytics.html',
        context
    )
