from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import MoodEntry
from .forms import MoodEntryForm
from django.utils import timezone

@login_required
def log_mood(request):
    # Check if mood already logged today
    today = timezone.now().date()
    existing = MoodEntry.objects.filter(user=request.user, date=today).first()
    
    if request.method == 'POST':
        form = MoodEntryForm(request.POST, instance=existing)
        if form.is_valid():
            mood = form.save(commit=False)
            mood.user = request.user
            mood.save()
            return redirect('dashboard:index')
    else:
        form = MoodEntryForm(instance=existing)
    
    return render(request, 'mood/log_mood.html', {'form': form, 'existing': existing})

@login_required
def mood_history(request):
    history = MoodEntry.objects.filter(user=request.user).order_by('-date')
    return render(request, 'mood/mood_history.html', {'history': history})

@login_required
def mood_stats_api(request):
    history = MoodEntry.objects.filter(user=request.user).order_by('date')[:30]
    data = {
        'labels': [entry.date.strftime('%Y-%m-%d') for entry in history],
        'scores': [entry.score for entry in history],
    }
    return JsonResponse(data)
