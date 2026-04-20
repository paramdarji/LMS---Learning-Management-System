from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from courses.models import Course, Lesson
from .models import Enrollment, LessonProgress


# ── student enrolls in a course ──
@login_required
def enroll_course(request, course_pk):
    if request.user.role != 'student':
        messages.error(request, 'Only students can enroll in courses.')
        return redirect('course_detail', pk=course_pk)

    course = get_object_or_404(Course, pk=course_pk, status='published')

    # check already enrolled
    if Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.info(request, 'You are already enrolled in this course.')
        return redirect('my_courses')

    Enrollment.objects.create(student=request.user, course=course)
    messages.success(request, f'Successfully enrolled in "{course.title}"!')
    return redirect('my_courses')


# ── student: list of enrolled courses ──
@login_required
def my_courses(request):
    if request.user.role != 'student':
        return redirect('dashboard')

    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course').order_by('-enrolled_at')

    return render(request, 'enrollments/my_courses.html', {
        'enrollments': enrollments
    })


# ── student: learn a course (view lessons) ──
@login_required
def learn_course(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    sections = course.sections.prefetch_related('lessons').all()

    # get all completed lesson ids for this enrollment
    completed_lesson_ids = enrollment.lesson_progress.filter(
        completed=True
    ).values_list('lesson_id', flat=True)

    progress = enrollment.progress_percentage()

    return render(request, 'enrollments/learn_course.html', {
        'course': course,
        'enrollment': enrollment,
        'sections': sections,
        'completed_lesson_ids': completed_lesson_ids,
        'progress': progress,
    })


# ── student: mark a lesson as complete ──
@login_required
def mark_lesson_complete(request, lesson_pk):
    lesson = get_object_or_404(Lesson, pk=lesson_pk)
    course = lesson.section.course
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)

    lesson_progress, created = LessonProgress.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )

    if not lesson_progress.completed:
        lesson_progress.completed = True
        lesson_progress.completed_at = timezone.now()
        lesson_progress.save()
        messages.success(request, f'"{lesson.title}" marked as complete!')

        # check if all lessons done → mark course complete
        total_lessons = Lesson.objects.filter(section__course=course).count()
        completed_lessons = enrollment.lesson_progress.filter(completed=True).count()

        if total_lessons > 0 and completed_lessons == total_lessons:
            enrollment.completed = True
            enrollment.save()
            messages.success(request, f'Congratulations! You completed "{course.title}"!')
    else:
        messages.info(request, 'Lesson already marked as complete.')

    return redirect('learn_course', course_pk=course.pk)


# ── student: unenroll from a course ──
@login_required
def unenroll_course(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    enrollment.delete()
    messages.success(request, f'You have unenrolled from "{course.title}".')
    return redirect('my_courses')