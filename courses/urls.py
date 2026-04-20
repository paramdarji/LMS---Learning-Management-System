from django.urls import path
from . import views

urlpatterns = [
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('instructor/courses/', views.instructor_courses, name='instructor_courses'),
    path('instructor/courses/create/', views.create_course, name='create_course'),
    path('instructor/courses/<int:pk>/edit/', views.edit_course, name='edit_course'),
    path('instructor/courses/<int:pk>/manage/', views.course_manage, name='course_manage'),
    path('instructor/courses/<int:pk>/delete/', views.delete_course, name='delete_course'),
    path('instructor/courses/<int:course_pk>/add-section/', views.add_section, name='add_section'),
    path('instructor/sections/<int:section_pk>/add-lesson/', views.add_lesson, name='add_lesson'),
]