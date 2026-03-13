from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    """Shifokorlar"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    photo = models.ImageField(upload_to='doctors/', null=True, blank=True)
    experience = models.IntegerField(default=0)
    
    def __str__(self):
        return f"Dr. {self.name}"

class Patient(models.Model):
    """Bemorlar"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(null=True, blank=True)  # <-- YANGI QO'SHILDI
    registered_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.full_name

class Appointment(models.Model):
    """Navbat"""
    STATUS = [
        ('pending', 'Kutilmoqda'),
        ('confirmed', 'Tasdiqlangan'),
        ('completed', 'Bajarilgan'),
        ('cancelled', 'Bekor qilingan'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.date} {self.time}"
    
    class Meta:
        ordering = ['date', 'time']
        unique_together = ['doctor', 'date', 'time']