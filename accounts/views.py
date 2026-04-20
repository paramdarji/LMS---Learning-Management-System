from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    if request.user.role == 'instructor':
        from courses.models import Course
        courses = Course.objects.filter(instructor=request.user)
        total_courses = courses.count()
        published_courses = courses.filter(status='published').count()
        # total unique students enrolled across all instructor courses
        from enrollments.models import Enrollment
        total_students = Enrollment.objects.filter(
            course__instructor=request.user
        ).values('student').distinct().count()

        return render(request, 'accounts/instructor_dashboard.html', {
            'total_courses': total_courses,
            'published_courses': published_courses,
            'total_students': total_students,
        })

    elif request.user.role == 'admin' or request.user.is_superuser:
        return redirect('admin_dashboard')

    else:
        from enrollments.models import Enrollment
        from certificates.models import Certificate
        enrollments = Enrollment.objects.filter(student=request.user)
        total_enrolled = enrollments.count()
        completed = enrollments.filter(completed=True).count()
        total_certificates = Certificate.objects.filter(student=request.user).count()

        return render(request, 'accounts/student_dashboard.html', {
            'total_enrolled': total_enrolled,
            'completed': completed,
            'total_certificates': total_certificates,
        })