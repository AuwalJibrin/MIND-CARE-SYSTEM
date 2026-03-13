from django.db import models
from django.conf import settings

class MoodEntry(models.Model):
    MOOD_CHOICES = (
        ('VERY_HAPPY', 'Very Happy'),
        ('HAPPY', 'Happy'),
        ('NEUTRAL', 'Neutral'),
        ('SAD', 'Sad'),
        ('VERY_SAD', 'Very Sad'),
        ('ANXIOUS', 'Anxious'),
        ('ANGRY', 'Angry'),
    )
    INTENSITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mood_entries')
    date = models.DateField(auto_now_add=True)
    mood_type = models.CharField(max_length=20, choices=MOOD_CHOICES)
    intensity = models.CharField(max_length=10, choices=INTENSITY_CHOICES)
    reflection = models.TextField(blank=True, null=True)
    score = models.IntegerField(default=0) # Numeric representation for charts

    class Meta:
        unique_together = ('user', 'date')

    def save(self, *args, **kwargs):
        # Map mood to score
        score_map = {
            'VERY_HAPPY': 5,
            'HAPPY': 4,
            'NEUTRAL': 3,
            'SAD': 2,
            'VERY_SAD': 1,
            'ANXIOUS': 2,
            'ANGRY': 2,
        }
        self.score = score_map.get(self.mood_type, 3)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.mood_type} on {self.date}"
