from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Certificate
from enrollments.models import Enrollment
import uuid


# ── auto generate certificate if course is completed ──
@login_required
def generate_certificate(request, course_pk):
    from courses.models import Course
    from .utils import generate_certificate_pdf

    course = get_object_or_404(Course, pk=course_pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)

    if not enrollment.completed:
        messages.error(request, 'You must complete the course to get a certificate.')
        return redirect('learn_course', course_pk=course_pk)

    # check if certificate already exists
    certificate, created = Certificate.objects.get_or_create(
        student=request.user,
        course=course
    )

    # generate PDF only if new or pdf missing
    if created or not certificate.pdf_file:
        generate_certificate_pdf(certificate)
        messages.success(request, 'Certificate generated successfully!')
    else:
        messages.info(request, 'Certificate already exists.')

    return redirect('my_certificates')


# ── student: view all their certificates ──
@login_required
def my_certificates(request):
    certificates = Certificate.objects.filter(
        student=request.user
    ).select_related('course').order_by('-issued_at')

    return render(request, 'certificates/my_certificates.html', {
        'certificates': certificates
    })


# ── public: verify a certificate by code ──
def verify_certificate(request, verify_code):
    try:
        certificate = Certificate.objects.select_related(
            'student', 'course'
        ).get(verify_code=verify_code)
        return render(request, 'certificates/verify_certificate.html', {
            'certificate': certificate,
            'valid': True
        })
    except Certificate.DoesNotExist:
        return render(request, 'certificates/verify_certificate.html', {
            'valid': False
        })