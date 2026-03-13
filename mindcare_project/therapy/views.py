from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import uuid
from django.utils import timezone
from .models import TherapySession, SessionNote
from .forms import TherapySessionForm, SessionNoteForm

@login_required
def schedule_session(request):
    if request.method == 'POST':
        form = TherapySessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            if request.user.role == 'PATIENT':
                session.patient = request.user
            elif request.user.role == 'THERAPIST':
                session.therapist = request.user
            
            session.save()
            messages.success(request, "Session scheduled successfully! Please complete the payment.")
            return redirect('payments:initialize_payment', transaction_type='session', object_id=session.id)
    else:
        form = TherapySessionForm()
    return render(request, 'therapy/schedule.html', {'form': form})

@login_required
def session_list(request):
    if request.user.role == 'THERAPIST':
        sessions = TherapySession.objects.filter(therapist=request.user).order_by('-date', '-time')
    else:
        sessions = TherapySession.objects.filter(patient=request.user).order_by('-date', '-time')
    return render(request, 'therapy/session_list.html', {'sessions': sessions})

@login_required
def video_session(request, session_id):
    session = get_object_or_404(TherapySession, pk=session_id)
    
    # Security checks
    if request.user != session.patient and request.user != session.therapist:
        messages.error(request, "You are not authorized to join this session.")
        return redirect('dashboard:index')
        
    if not session.is_paid:
        messages.error(request, "Please complete the payment to join the video session.")
        return redirect('payments:initialize_payment', transaction_type='session', object_id=session.id)
        
    # Generate room name if it doesn't exist
    if not session.room_name:
        session.room_name = f"mindcare-session-{uuid.uuid4().hex}"
        session.save()
        
    context = {
        'session': session,
        'room_name': session.room_name,
        'user_name': request.user.get_full_name() or request.user.username,
    }
    return render(request, 'therapy/video_session.html', context)

@login_required
def add_note(request, session_id):
    if not request.user.is_therapist():
        messages.error(request, "Only therapists can add notes.")
        return redirect('dashboard:index')
        
    session = get_object_or_404(TherapySession, pk=session_id, therapist=request.user)
    note, created = SessionNote.objects.get_or_create(session=session)
    
    if request.method == 'POST':
        form = SessionNoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, "Session notes updated successfully.")
            return redirect('dashboard:index')
    else:
        form = SessionNoteForm(instance=note)
        
    return render(request, 'therapy/session_note.html', {'form': form, 'session': session})
