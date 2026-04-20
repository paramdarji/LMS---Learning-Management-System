from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
import csv


def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'admin' and not request.user.is_superuser:
            messages.error(request, 'Admin access only.')
            return __import__('django.shortcuts', fromlist=['redirect']).redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    from accounts.models import User
    from courses.models import Course
    from enrollments.models import Enrollment
    from certificates.models import Certificate

    total_users = User.objects.count()
    total_students = User.objects.filter(role='student').count()
    total_instructors = User.objects.filter(role='instructor').count()
    total_courses = Course.objects.count()
    published_courses = Course.objects.filter(status='published').count()
    total_enrollments = Enrollment.objects.count()
    total_certificates = Certificate.objects.count()
    completed_enrollments = Enrollment.objects.filter(completed=True).count()

    # recent enrollments
    recent_enrollments = Enrollment.objects.select_related(
        'student', 'course'
    ).order_by('-enrolled_at')[:10]

    # top 5 courses by enrollment
    from django.db.models import Count
    top_courses = Course.objects.annotate(
        enroll_count=Count('enrollments')
    ).order_by('-enroll_count')[:5]

    # monthly enrollment data for chart (last 6 months)
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models.functions import TruncMonth

    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_data = Enrollment.objects.filter(
        enrolled_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('enrolled_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')

    chart_labels = [item['month'].strftime('%b %Y') for item in monthly_data]
    chart_data = [item['count'] for item in monthly_data]

    return render(request, 'dashboard/admin_dashboard.html', {
        'total_users': total_users,
        'total_students': total_students,
        'total_instructors': total_instructors,
        'total_courses': total_courses,
        'published_courses': published_courses,
        'total_enrollments': total_enrollments,
        'total_certificates': total_certificates,
        'completed_enrollments': completed_enrollments,
        'recent_enrollments': recent_enrollments,
        'top_courses': top_courses,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    })


@admin_required
def manage_users(request):
    from accounts.models import User
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'dashboard/manage_users.html', {'users': users})


@admin_required
def toggle_user_active(request, user_pk):
    from accounts.models import User
    user = User.objects.get(pk=user_pk)
    user.is_active = not user.is_active
    user.save()
    status = 'activated' if user.is_active else 'deactivated'
    messages.success(request, f'User {user.username} {status}.')
    return __import__('django.shortcuts', fromlist=['redirect']).redirect('manage_users')


@admin_required
def manage_courses(request):
    from courses.models import Course
    courses = Course.objects.select_related(
        'instructor', 'category'
    ).order_by('-created_at')
    return render(request, 'dashboard/manage_courses.html', {'courses': courses})


@admin_required
def export_users_csv(request):
    from accounts.models import User
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'
    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'Role', 'Date Joined', 'Active'])
    for user in User.objects.all():
        writer.writerow([
            user.username,
            user.email,
            user.role,
            user.date_joined.strftime('%d-%m-%Y'),
            user.is_active
        ])
    return response


@admin_required
def export_enrollments_csv(request):
    from enrollments.models import Enrollment
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="enrollments.csv"'
    writer = csv.writer(response)
    writer.writerow(['Student', 'Course', 'Enrolled At', 'Completed'])
    for e in Enrollment.objects.select_related('student', 'course').all():
        writer.writerow([
            e.student.username,
            e.course.title,
            e.enrolled_at.strftime('%d-%m-%Y'),
            e.completed
        ])
    return response