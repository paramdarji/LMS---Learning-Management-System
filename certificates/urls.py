from django.urls import path
from . import views

urlpatterns = [
    path('certificates/', views.my_certificates, name='my_certificates'),
    path('certificates/generate/<int:course_pk>/', views.generate_certificate, name='generate_certificate'),
    path('certificates/verify/<uuid:verify_code>/', views.verify_certificate, name='verify_certificate'),
]