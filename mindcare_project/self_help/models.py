from django.db import models

class SelfHelpContent(models.Model):
    TYPE_CHOICES = (
        ('CBT', 'CBT Exercises'),
        ('BREATHING', 'Breathing & Relaxation'),
        ('JOURNAL', 'Journaling Prompts'),
        ('ARTICLE', 'Mental Health Articles'),
    )
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to='self_help/', blank=True, null=True)

    def __str__(self):
        return self.title
