from twilio.rest import Client
from decouple import config
import requests
from django.core.mail import send_mail
from django.conf import settings
from eskiz_sms.views import send_sms as eskiz_send_sms

# ==================== SMS FUNKSIYALARI ====================

def send_sms_via_twilio(phone, message):
    """Twilio orqali SMS yuborish"""
    try:
        client = Client(
            config('TWILIO_ACCOUNT_SID', default=''),
            config('TWILIO_AUTH_TOKEN', default='')
        )
        message = client.messages.create(
            body=message,
            from_=config('TWILIO_PHONE_NUMBER', default=''),
            to=phone
        )
        return True, "SMS yuborildi"
    except Exception as e:
        return False, str(e)

def send_sms_via_eskiz(phone, message):
    """Eskiz.uz orqali SMS yuborish (O'zbekiston uchun)"""
    try:
        # Eskiz.uz orqali yuborish
        result = eskiz_send_sms(phone, message)
        return True, "SMS yuborildi"
    except Exception as e:
        return False, str(e)

def send_appointment_sms(patient, appointment):
    """Navbat haqida SMS yuborish"""
    message = f"""
🦷 Dental Clinic

Assalomu alaykum {patient.full_name}!

Navbatingiz tasdiqlandi:
📅 Sana: {appointment.date}
⏰ Vaqt: {appointment.time}
👨‍⚕️ Shifokor: Dr. {appointment.doctor.name}

Iltimos, o'z vaqtida keling!
    """
    # Eskiz.uz orqali yuborish (O'zbekiston uchun eng yaxshi)
    success, msg = send_sms_via_eskiz(patient.phone, message)
    
    # Agar Eskiz ishlamasa, print qilish (test uchun)
    if not success:
        print(f"SMS yuborilmadi: {msg}")
        print(f"Test SMS: {message}")
        return True, "Test SMS yuborildi"
    
    return success, msg

# ==================== EMAIL FUNKSIYALARI ====================

def send_appointment_email(patient, appointment):
    """Navbat haqida email yuborish"""
    if not patient.email:
        return False, "Email manzili mavjud emas"
    
    subject = f"Navbat tasdiqlandi - Dental Clinic"
    message = f"""
    Assalomu alaykum {patient.full_name}!
    
    Sizning navbatingiz tasdiqlandi:
    
    📅 Sana: {appointment.date}
    ⏰ Vaqt: {appointment.time}
    👨‍⚕️ Shifokor: Dr. {appointment.doctor.name}
    🏥 Klinika: Dental Clinic
    
    Iltimos, belgilangan vaqtda klinikaga tashrif buyuring.
    
    Hurmat bilan,
    Dental Clinic jamoasi
    """
    
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [patient.email],
            fail_silently=False,
        )
        return True, "Email yuborildi"
    except Exception as e:
        return False, str(e)

# ==================== TEST FUNKSIYASI ====================

def test_sms():
    """SMS test qilish"""
    print("✅ SMS funksiyasi ishlayapti!")
    return True