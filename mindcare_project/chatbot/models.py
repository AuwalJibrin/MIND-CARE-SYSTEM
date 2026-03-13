from django.db import models
from django.conf import settings

class ChatMessage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    user_message = models.TextField()
    ai_response = models.TextField()
    sentiment_score = models.FloatField(default=0.0) # -1 to 1
    sentiment_label = models.CharField(max_length=20, default='Neutral')
    timestamp = models.DateTimeField(auto_now_add=True)
    is_high_risk = models.BooleanField(default=False)

    def __str__(self):
        return f"Chat with {self.user.username} at {self.timestamp}"
