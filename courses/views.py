from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Section, Lesson
from .forms import CourseForm, SectionForm, LessonForm


# ── anyone can see all published courses ──
def course_list(request):
    courses = Course.objects.filter(status='published')
    return render(request, 'courses/course_list.html', {'courses': courses})


# ── anyone can see course detail ──
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    sections = course.sections.prefetch_related('lessons').all()
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'sections': sections,
    })


# ── instructor: see their own courses ──
@login_required
def instructor_courses(request):
    if request.user.role != 'instructor':
        messages.error(request, 'Only instructors can access this page.')
        return redirect('dashboard')
    courses = Course.objects.filter(instructor=request.user)
    return render(request, 'courses/instructor_courses.html', {'courses': courses})


# ── instructor: create course ──
@login_required
def create_course(request):
    if request.user.role != 'instructor':
        messages.error(request, 'Only instructors can create courses.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, 'Course created successfully!')
            return redirect('course_manage', pk=course.pk)
    else:
        form = CourseForm()

    return render(request, 'courses/course_form.html', {
        'form': form,
        'title': 'Create Course'
    })


# ── instructor: edit course ──
@login_required
def edit_course(request, pk):
    course = get_object_or_404(Course, pk=pk, instructor=request.user)

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully!')
            return redirect('course_manage', pk=course.pk)
    else:
        form = CourseForm(instance=course)

    return render(request, 'courses/course_form.html', {
        'form': form,
        'title': 'Edit Course',
        'course': course
    })


# ── instructor: manage course (add sections & lessons) ──
@login_required
def course_manage(request, pk):
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    sections = course.sections.prefetch_related('lessons').all()
    section_form = SectionForm()
    return render(request, 'courses/course_manage.html', {
        'course': course,
        'sections': sections,
        'section_form': section_form,
    })


# ── instructor: add section ──
@login_required
def add_section(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk, instructor=request.user)

    if request.method == 'POST':
        form = SectionForm(request.POST)
        if form.is_valid():
            section = form.save(commit=False)
            section.course = course
            section.save()
            messages.success(request, 'Section added!')
    return redirect('course_manage', pk=course_pk)


# ── instructor: add lesson ──
@login_required
def add_lesson(request, section_pk):
    section = get_object_or_404(Section, pk=section_pk)
    course = section.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.section = section
            lesson.save()
            messages.success(request, 'Lesson added!')
            return redirect('course_manage', pk=course.pk)
    else:
        form = LessonForm()

    return render(request, 'courses/lesson_form.html', {
        'form': form,
        'section': section,
        'course': course
    })


# ── delete course ──
@login_required
def delete_course(request, pk):
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    course.delete()
    messages.success(request, 'Course deleted.')
    return redirect('instructor_courses')

# ── instructor: edit section ──
@login_required
def edit_section(request, section_pk):
    section = get_object_or_404(Section, pk=section_pk)
    course = section.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = SectionForm(request.POST, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, 'Section updated!')
            return redirect('course_manage', pk=course.pk)
    else:
        form = SectionForm(instance=section)

    return render(request, 'courses/section_form.html', {
        'form': form,
        'course': course,
        'section': section,
        'title': 'Edit Section'
    })


# ── instructor: delete section ──
@login_required
def delete_section(request, section_pk):
    section = get_object_or_404(Section, pk=section_pk)
    course = section.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    section.delete()
    messages.success(request, 'Section deleted.')
    return redirect('course_manage', pk=course.pk)


# ── instructor: edit lesson ──
@login_required
def edit_lesson(request, lesson_pk):
    lesson = get_object_or_404(Lesson, pk=lesson_pk)
    course = lesson.section.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lesson updated!')
            return redirect('course_manage', pk=course.pk)
    else:
        form = LessonForm(instance=lesson)

    return render(request, 'courses/lesson_form.html', {
        'form': form,
        'section': lesson.section,
        'course': course,
        'lesson': lesson,
        'title': 'Edit Lesson'
    })


# ── instructor: delete lesson ──
@login_required
def delete_lesson(request, lesson_pk):
    lesson = get_object_or_404(Lesson, pk=lesson_pk)
    course = lesson.section.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    lesson.delete()
    messages.success(request, 'Lesson deleted.')
    return redirect('course_manage', pk=course.pk)