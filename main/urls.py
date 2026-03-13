from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('doctor/<int:doctor_id>/', views.doctor_detail, name='doctor_detail'),
    path('api/doctors/', views.api_doctors, name='api_doctors'),
    path('api/appointments/', views.api_appointments, name='api_appointments'),
    path('api/book/', views.api_book_appointment, name='api_book_appointment'),
    path('statistics/', views.statistics, name='statistics'),
    path('api/statistics/', views.api_statistics, name='api_statistics'),
]