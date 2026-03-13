from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from main.models import Patient, Appointment

def patient_login(request):
    """Bemorlar uchun login sahifasi"""
    if request.method == 'POST':
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        user = authenticate(username=phone, password=password)
        if user:
            login(request, user)
            return redirect('patient_dashboard')
        else:
            return render(request, 'patient/login.html', {'error': 'Telefon yoki parol xato'})
    return render(request, 'patient/login.html')

@login_required
def patient_dashboard(request):
    """Bemor kabineti"""
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        return redirect('patient_login')
    
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    return render(request, 'patient/dashboard.html', {
        'patient': patient,
        'appointments': appointments
    })

def patient_logout(request):
    """Chiqish"""
    logout(request)
    return redirect('home')