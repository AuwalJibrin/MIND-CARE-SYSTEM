from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import ChatMessage
from .services import analyze_sentiment, get_ai_response
import json

@login_required
def chat_home(request):
    messages = ChatMessage.objects.filter(user=request.user).order_by('timestamp')
    return render(request, 'chatbot/chat.html', {'history': messages})

@login_required
def send_message(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message')
        
        sentiment_score, sentiment_label = analyze_sentiment(user_message)
        ai_resp_text, is_high_risk = get_ai_response(user_message, sentiment_label)
        
        # Save to database
        chat = ChatMessage.objects.create(
            user=request.user,
            user_message=user_message,
            ai_response=ai_resp_text,
            sentiment_score=sentiment_score,
            sentiment_label=sentiment_label,
            is_high_risk=is_high_risk
        )
        
        return JsonResponse({
            'ai_response': ai_resp_text,
            'is_high_risk': is_high_risk
        })
    return JsonResponse({'error': 'Invalid request'}, status=400)
