from django.urls import path
from . import views

urlpatterns = [
    path('enroll/<int:course_pk>/', views.enroll_course, name='enroll_course'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('learn/<int:course_pk>/', views.learn_course, name='learn_course'),
    path('lesson/<int:lesson_pk>/complete/', views.mark_lesson_complete, name='mark_lesson_complete'),
    path('unenroll/<int:course_pk>/', views.unenroll_course, name='unenroll_course'),
]