from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from courses.models import Course
from .models import Quiz, Question, QuizAttempt, QuestionAnswer
from .forms import QuizForm, QuestionForm


# ── instructor: create quiz for a course ──
@login_required
def create_quiz(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk, instructor=request.user)

    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.course = course
            quiz.save()
            messages.success(request, 'Quiz created! Now add questions.')
            return redirect('manage_quiz', quiz_pk=quiz.pk)
    else:
        form = QuizForm()

    return render(request, 'quizzes/quiz_form.html', {
        'form': form,
        'course': course,
        'title': 'Create Quiz'
    })


# ── instructor: manage quiz (add questions) ──
@login_required
def manage_quiz(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk)
    course = quiz.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    questions = quiz.questions.all()
    question_form = QuestionForm()

    return render(request, 'quizzes/manage_quiz.html', {
        'quiz': quiz,
        'course': course,
        'questions': questions,
        'question_form': question_form,
    })


# ── instructor: add question to quiz ──
@login_required
def add_question(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk)

    if quiz.course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            question.save()
            messages.success(request, 'Question added!')

    return redirect('manage_quiz', quiz_pk=quiz.pk)


# ── instructor: delete question ──
@login_required
def delete_question(request, question_pk):
    question = get_object_or_404(Question, pk=question_pk)
    quiz = question.quiz

    if quiz.course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    question.delete()
    messages.success(request, 'Question deleted.')
    return redirect('manage_quiz', quiz_pk=quiz.pk)


# ── student: list quizzes for a course ──
@login_required
def course_quizzes(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)

    # make sure student is enrolled
    from enrollments.models import Enrollment
    if not Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.error(request, 'You must enroll in this course to take quizzes.')
        return redirect('course_detail', pk=course_pk)

    quizzes = course.quizzes.all()

    # get student's attempts for each quiz
    attempt_map = {}
    for quiz in quizzes:
        attempt = QuizAttempt.objects.filter(
            student=request.user, quiz=quiz
        ).first()
        attempt_map[quiz.pk] = attempt

    return render(request, 'quizzes/course_quizzes.html', {
        'course': course,
        'quizzes': quizzes,
        'attempt_map': attempt_map,
    })


# ── student: attempt a quiz ──
@login_required
def attempt_quiz(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk)
    course = quiz.course

    # check enrollment
    from enrollments.models import Enrollment
    if not Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.error(request, 'You must enroll first.')
        return redirect('course_detail', pk=course.pk)

    questions = quiz.questions.all()

    if not questions:
        messages.error(request, 'This quiz has no questions yet.')
        return redirect('course_quizzes', course_pk=course.pk)

    if request.method == 'POST':
        # create attempt
        attempt = QuizAttempt.objects.create(
            student=request.user,
            quiz=quiz,
            total_questions=questions.count()
        )

        correct_count = 0
        for question in questions:
            selected = request.POST.get(f'question_{question.pk}', '')
            is_correct = selected.upper() == question.correct_option.upper()
            if is_correct:
                correct_count += 1

            QuestionAnswer.objects.create(
                attempt=attempt,
                question=question,
                selected_option=selected.upper() if selected else '',
                is_correct=is_correct
            )

        # calculate score
        score = (correct_count / questions.count()) * 100
        attempt.score = round(score, 2)
        attempt.passed = score >= quiz.pass_percentage
        attempt.save()

        return redirect('quiz_result', attempt_pk=attempt.pk)

    return render(request, 'quizzes/attempt_quiz.html', {
        'quiz': quiz,
        'questions': questions,
        'course': course,
    })


# ── student: view quiz result ──
@login_required
def quiz_result(request, attempt_pk):
    attempt = get_object_or_404(QuizAttempt, pk=attempt_pk, student=request.user)
    answers = attempt.answers.select_related('question').all()
    correct_count = answers.filter(is_correct=True).count()

    return render(request, 'quizzes/quiz_result.html', {
        'attempt': attempt,
        'answers': answers,
        'correct_count': correct_count,
    })

# ── instructor: list all quizzes for a course ──
@login_required
def instructor_quiz_list(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk, instructor=request.user)
    quizzes = course.quizzes.all()
    return render(request, 'quizzes/instructor_quiz_list.html', {
        'course': course,
        'quizzes': quizzes,
    })


# ── instructor: edit quiz ──
@login_required
def edit_quiz(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk)
    course = quiz.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, 'Quiz updated successfully!')
            return redirect('manage_quiz', quiz_pk=quiz.pk)
    else:
        form = QuizForm(instance=quiz)

    return render(request, 'quizzes/quiz_form.html', {
        'form': form,
        'course': course,
        'title': 'Edit Quiz',
        'quiz': quiz,
    })


# ── instructor: delete quiz ──
@login_required
def delete_quiz(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk)
    course = quiz.course

    if course.instructor != request.user:
        messages.error(request, 'Not allowed.')
        return redirect('dashboard')

    course_pk = course.pk
    quiz.delete()
    messages.success(request, 'Quiz deleted successfully.')
    return redirect('instructor_quiz_list', course_pk=course_pk)