from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta
from mood.models import MoodEntry
from chatbot.models import ChatMessage
from therapy.models import TherapySession
from payments.models import Transaction
from django.contrib.auth import get_user_model
from django.contrib import messages

User = get_user_model()

@login_required
def index(request):
    user = request.user
    if user.is_admin():
        return admin_dashboard(request)
    elif user.is_therapist():
        return therapist_dashboard(request)
    elif user.is_patient():
        return patient_dashboard(request)
    else:
        return render(request, 'dashboard/index.html')

def patient_dashboard(request):
    latest_mood = MoodEntry.objects.filter(user=request.user).order_by('-date').first()
    mood_history = MoodEntry.objects.filter(user=request.user).order_by('-date')[:7]
    sessions = TherapySession.objects.filter(patient=request.user, status='SCHEDULED').order_by('date', 'time')
    
    context = {
        'latest_mood': latest_mood,
        'mood_history': mood_history,
        'sessions': sessions,
    }
    return render(request, 'dashboard/patient_dashboard.html', context)

@login_required
def therapist_dashboard(request):
    if not request.user.is_therapist():
        return redirect('dashboard:index')
    sessions = TherapySession.objects.filter(therapist=request.user, status='SCHEDULED').order_by('date', 'time')
    patients = request.user.therapist_sessions.values_list('patient', flat=True).distinct()
    
    context = {
        'sessions': sessions,
        'patient_count': len(patients),
    }
    return render(request, 'dashboard/therapist_dashboard.html', context)

@login_required
def patient_risk(request):
    if not request.user.is_therapist():
        return redirect('dashboard:index')
    
    # Get patients associated with this therapist
    patient_ids = request.user.therapist_sessions.values_list('patient', flat=True).distinct()
    
    seven_days_ago = timezone.now().date() - timedelta(days=7)
    
    # Identify high risk based on low mood scores
    low_moods = MoodEntry.objects.filter(
        user_id__in=patient_ids,
        date__gte=seven_days_ago,
        score__lte=2
    ).select_related('user').order_by('-date')
    
    # Identify high risk based on chatbot flags
    risk_chats = ChatMessage.objects.filter(
        user_id__in=patient_ids,
        timestamp__gte=seven_days_ago,
        is_high_risk=True
    ).select_related('user').order_by('-timestamp')
    
    context = {
        'low_moods': low_moods,
        'risk_chats': risk_chats,
    }
    return render(request, 'dashboard/patient_risk.html', context)

@login_required
def system_report(request):
    if not request.user.is_therapist():
        return redirect('dashboard:index')
        
    # Stats for the logged-in therapist
    total_sessions = TherapySession.objects.filter(therapist=request.user).count()
    completed_sessions = TherapySession.objects.filter(therapist=request.user, status='COMPLETED').count()
    paid_sessions = TherapySession.objects.filter(therapist=request.user, is_paid=True).count()
    
    # Average mood of assigned patients
    patient_ids = request.user.therapist_sessions.values_list('patient', flat=True).distinct()
    avg_mood = MoodEntry.objects.filter(user_id__in=patient_ids).aggregate(Avg('score'))['score__avg'] or 0
    
    completion_rate = 0
    if total_sessions > 0:
        completion_rate = round((completed_sessions / total_sessions) * 100, 1)
    
    context = {
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'paid_sessions': paid_sessions,
        'avg_mood': round(avg_mood, 2),
        'completion_rate': completion_rate,
    }
    return render(request, 'dashboard/system_report.html', context)

@login_required
def complete_session(request, session_id):
    if not request.user.is_therapist():
        messages.error(request, "Only therapists can complete sessions.")
        return redirect('dashboard:index')
        
    session = get_object_or_404(TherapySession, pk=session_id, therapist=request.user)
    session.status = 'COMPLETED'
    session.save()
    messages.success(request, f"Session with {session.patient.username} marked as completed.")
    return redirect('dashboard:index')

@login_required
def admin_dashboard(request):
    if not request.user.is_admin():
        return redirect('dashboard:index')
        
    # Total revenue from all successful transactions (sessions + subscriptions)
    total_revenue = Transaction.objects.filter(status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'total_users': User.objects.count(),
        'total_patients': User.objects.filter(role='PATIENT').count(),
        'total_therapists': User.objects.filter(role='THERAPIST').count(),
        'total_sessions': TherapySession.objects.count(),
        'total_revenue': total_revenue,
        'high_risk_count': ChatMessage.objects.filter(is_high_risk=True).count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)
