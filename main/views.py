from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q
from .models import Doctor, Patient, Appointment
from .utils import send_appointment_sms, send_appointment_email
import json
from datetime import datetime, timedelta

def home(request):
    """Bosh sahifa"""
    return render(request, 'home.html')

def doctor_detail(request, doctor_id):
    """Shifokor haqida ma'lumot"""
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    # Bugungi sana va keyingi kunlar uchun band vaqtlar
    from datetime import date, timedelta
    today = date.today()
    next_week = today + timedelta(days=7)
    
    booked_slots = Appointment.objects.filter(
        doctor=doctor,
        date__gte=today,
        date__lte=next_week,
        status__in=['pending', 'confirmed']
    ).values_list('date', 'time')
    
    # Band vaqtlarni lug'at ko'rinishida tayyorlash
    booked_dict = {}
    for booked_date, booked_time in booked_slots:
        date_str = booked_date.strftime('%Y-%m-%d')
        if date_str not in booked_dict:
            booked_dict[date_str] = []
        booked_dict[date_str].append(booked_time.strftime('%H:%M'))
    
    return render(request, 'doctor_detail.html', {
        'doctor': doctor,
        'today': today,
        'booked_slots': booked_dict
    })

def api_doctors(request):
    """API - shifokorlar ro'yxati"""
    doctors = Doctor.objects.all().values('id', 'name', 'specialization', 'experience')
    return JsonResponse(list(doctors), safe=False)

def api_appointments(request):
    """API - navbatlar ro'yxati"""
    appointments = Appointment.objects.all().values(
        'id', 'patient__full_name', 'doctor__name', 'date', 'time', 'status'
    )
    return JsonResponse(list(appointments), safe=False)

@csrf_exempt
def api_book_appointment(request):
    """API - navbatga yozilish"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # 1. DOKTORNI TEKSHIRISH
            doctor = Doctor.objects.get(id=data['doctor_id'])
            
            # 2. BU VAQT BANDLIGINI TEKSHIRISH
            existing = Appointment.objects.filter(
                doctor=doctor,
                date=data['date'],
                time=data['time']
            ).exists()
            
            if existing:
                return JsonResponse({
                    'success': False,
                    'message': 'Bu vaqt band! Iltimos boshqa vaqt tanlang'
                })
            
            # 3. BEMORNI TOPISH YOKI YARATISH
            patient, created = Patient.objects.get_or_create(
                phone=data['phone'],
                defaults={
                    'full_name': data['full_name'],
                    'email': data.get('email', '')
                }
            )
            
            # 4. AGAR BEMOR NOMI O'ZGARGAN BO'LSA, YANGILASH
            if not created:
                if patient.full_name != data['full_name']:
                    patient.full_name = data['full_name']
                if data.get('email') and patient.email != data['email']:
                    patient.email = data['email']
                patient.save()
            
            # 5. NAVBATNI YARATISH
            appointment = Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                date=data['date'],
                time=data['time'],
                notes=data.get('notes', '')
            )
            
            # 6. SMS YUBORISH
            try:
                send_appointment_sms(patient, appointment)
            except Exception as e:
                print(f"SMS xatolik: {e}")
            
            # 7. EMAIL YUBORISH
            try:
                if patient.email:
                    send_appointment_email(patient, appointment)
            except Exception as e:
                print(f"Email xatolik: {e}")
            
            return JsonResponse({
                'success': True,
                'message': 'Navbat muvaffaqiyatli yozildi!',
                'appointment_id': appointment.id
            })
            
        except Doctor.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Bunday shifokor mavjud emas'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Xatolik: {str(e)}'
            })
    
    return JsonResponse({
        'success': False,
        'message': 'Faqat POST so\'rovi qabul qilinadi'
    })

def statistics(request):
    """Statistika sahifasi"""
    now = datetime.now()
    today = now.date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    stats = {
        'total_doctors': Doctor.objects.count(),
        'total_patients': Patient.objects.count(),
        'total_appointments': Appointment.objects.count(),
        
        'today_appointments': Appointment.objects.filter(date=today).count(),
        'week_appointments': Appointment.objects.filter(date__gte=week_ago).count(),
        'month_appointments': Appointment.objects.filter(date__gte=month_ago).count(),
        
        'appointments_by_status': {
            'pending': Appointment.objects.filter(status='pending').count(),
            'confirmed': Appointment.objects.filter(status='confirmed').count(),
            'completed': Appointment.objects.filter(status='completed').count(),
            'cancelled': Appointment.objects.filter(status='cancelled').count(),
        },
        
        'appointments_by_doctor': [
            {
                'doctor': doctor.name,
                'count': Appointment.objects.filter(doctor=doctor).count()
            }
            for doctor in Doctor.objects.all()
        ],
    }
    
    return render(request, 'statistics.html', {'stats': stats})

def api_statistics(request):
    """API statistika"""
    today = datetime.now().date()
    
    stats = {
        'labels': ['Dush', 'Sesh', 'Chor', 'Pay', 'Jum', 'Shan', 'Yak'],
        'data': [
            Appointment.objects.filter(date=today - timedelta(days=i)).count()
            for i in range(6, -1, -1)
        ],
    }
    return JsonResponse(stats)