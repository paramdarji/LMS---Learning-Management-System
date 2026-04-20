from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from courses.models import Lesson
from enrollments.models import Enrollment
from .models import Discussion, Reply
from .forms import DiscussionForm, ReplyForm


# ── list all discussions for a lesson ──
@login_required
def lesson_discussions(request, lesson_pk):
    lesson = get_object_or_404(Lesson, pk=lesson_pk)
    course = lesson.section.course

    # only enrolled students or instructor can access
    is_instructor = request.user == course.instructor
    is_enrolled = Enrollment.objects.filter(
        student=request.user, course=course
    ).exists()

    if not is_instructor and not is_enrolled:
        messages.error(request, 'You must enroll in this course to access discussions.')
        return redirect('course_detail', pk=course.pk)

    discussions = lesson.discussions.select_related('author').all()
    form = DiscussionForm()

    return render(request, 'discussions/lesson_discussions.html', {
        'lesson': lesson,
        'course': course,
        'discussions': discussions,
        'form': form,
        'is_instructor': is_instructor,
    })


# ── create a new discussion ──
@login_required
def create_discussion(request, lesson_pk):
    lesson = get_object_or_404(Lesson, pk=lesson_pk)
    course = lesson.section.course

    is_enrolled = Enrollment.objects.filter(
        student=request.user, course=course
    ).exists()
    is_instructor = request.user == course.instructor

    if not is_enrolled and not is_instructor:
        messages.error(request, 'You must enroll first.')
        return redirect('course_detail', pk=course.pk)

    if request.method == 'POST':
        form = DiscussionForm(request.POST)
        if form.is_valid():
            discussion = form.save(commit=False)
            discussion.lesson = lesson
            discussion.author = request.user
            discussion.save()
            messages.success(request, 'Question posted successfully!')
            return redirect('discussion_detail', discussion_pk=discussion.pk)

    return redirect('lesson_discussions', lesson_pk=lesson_pk)


# ── view a discussion and its replies ──
@login_required
def discussion_detail(request, discussion_pk):
    discussion = get_object_or_404(Discussion, pk=discussion_pk)
    lesson = discussion.lesson
    course = lesson.section.course

    is_instructor = request.user == course.instructor
    is_enrolled = Enrollment.objects.filter(
        student=request.user, course=course
    ).exists()

    if not is_instructor and not is_enrolled:
        messages.error(request, 'Access denied.')
        return redirect('course_detail', pk=course.pk)

    replies = discussion.replies.select_related('author').all()
    reply_form = ReplyForm()

    return render(request, 'discussions/discussion_detail.html', {
        'discussion': discussion,
        'lesson': lesson,
        'course': course,
        'replies': replies,
        'reply_form': reply_form,
        'is_instructor': is_instructor,
    })


# ── post a reply ──
@login_required
def post_reply(request, discussion_pk):
    discussion = get_object_or_404(Discussion, pk=discussion_pk)
    course = discussion.lesson.section.course

    is_enrolled = Enrollment.objects.filter(
        student=request.user, course=course
    ).exists()
    is_instructor = request.user == course.instructor

    if not is_enrolled and not is_instructor:
        messages.error(request, 'Access denied.')
        return redirect('course_detail', pk=course.pk)

    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.discussion = discussion
            reply.author = request.user
            reply.save()
            messages.success(request, 'Reply posted!')

    return redirect('discussion_detail', discussion_pk=discussion_pk)


# ── instructor marks a reply as best answer ──
@login_required
def mark_best_answer(request, reply_pk):
    reply = get_object_or_404(Reply, pk=reply_pk)
    course = reply.discussion.lesson.section.course

    if request.user != course.instructor:
        messages.error(request, 'Only instructor can mark best answer.')
        return redirect('discussion_detail', discussion_pk=reply.discussion.pk)

    # unmark previous best answer
    reply.discussion.replies.update(is_best_answer=False)

    # mark this reply
    reply.is_best_answer = True
    reply.save()

    # mark discussion as resolved
    reply.discussion.is_resolved = True
    reply.discussion.save()

    messages.success(request, 'Marked as best answer!')
    return redirect('discussion_detail', discussion_pk=reply.discussion.pk)


# ── delete a discussion (author or instructor) ──
@login_required
def delete_discussion(request, discussion_pk):
    discussion = get_object_or_404(Discussion, pk=discussion_pk)
    course = discussion.lesson.section.course
    lesson_pk = discussion.lesson.pk

    if request.user != discussion.author and request.user != course.instructor:
        messages.error(request, 'Not allowed.')
        return redirect('discussion_detail', discussion_pk=discussion_pk)

    discussion.delete()
    messages.success(request, 'Discussion deleted.')
    return redirect('lesson_discussions', lesson_pk=lesson_pk)


# ── delete a reply (author or instructor) ──
@login_required
def delete_reply(request, reply_pk):
    reply = get_object_or_404(Reply, pk=reply_pk)
    discussion_pk = reply.discussion.pk
    course = reply.discussion.lesson.section.course

    if request.user != reply.author and request.user != course.instructor:
        messages.error(request, 'Not allowed.')
        return redirect('discussion_detail', discussion_pk=discussion_pk)

    reply.delete()
    messages.success(request, 'Reply deleted.')
    return redirect('discussion_detail', discussion_pk=discussion_pk)