from django.urls import path
from . import views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/users/', views.manage_users, name='manage_users'),
    path('admin-dashboard/users/<int:user_pk>/toggle/', views.toggle_user_active, name='toggle_user_active'),
    path('admin-dashboard/courses/', views.manage_courses, name='manage_courses'),
    path('admin-dashboard/export/users/', views.export_users_csv, name='export_users_csv'),
    path('admin-dashboard/export/enrollments/', views.export_enrollments_csv, name='export_enrollments_csv'),
]