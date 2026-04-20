from django.urls import path
from . import views

urlpatterns = [
    path('instructor/course/<int:course_pk>/quiz/create/', views.create_quiz, name='create_quiz'),
    path('instructor/course/<int:course_pk>/quizzes/', views.instructor_quiz_list, name='instructor_quiz_list'), 
    path('instructor/quiz/<int:quiz_pk>/manage/', views.manage_quiz, name='manage_quiz'),
    path('instructor/quiz/<int:quiz_pk>/edit/', views.edit_quiz, name='edit_quiz'),
    path('instructor/quiz/<int:quiz_pk>/delete/', views.delete_quiz, name='delete_quiz'),
    path('instructor/quiz/<int:quiz_pk>/add-question/', views.add_question, name='add_question'),
    path('instructor/question/<int:question_pk>/delete/', views.delete_question, name='delete_question'),
    path('course/<int:course_pk>/quizzes/', views.course_quizzes, name='course_quizzes'),
    path('quiz/<int:quiz_pk>/attempt/', views.attempt_quiz, name='attempt_quiz'),
    path('quiz/result/<int:attempt_pk>/', views.quiz_result, name='quiz_result'),
]