from django.db import models
from django.conf import settings
from payments.models import Transaction

class TherapySession(models.Model):
    STATUS_CHOICES = (
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient_sessions')
    therapist = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='therapist_sessions')
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    meeting_link = models.URLField(blank=True, null=True)
    room_name = models.CharField(max_length=100, blank=True, null=True)
    is_paid = models.BooleanField(default=False)
    transaction = models.OneToOneField(Transaction, on_delete=models.SET_NULL, null=True, blank=True, related_name='session')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=5000.00) # Assuming NGN

    def __str__(self):
        return f"Session: {self.patient.username} with {self.therapist.username} on {self.date}"

class SessionNote(models.Model):
    session = models.OneToOneField(TherapySession, on_delete=models.CASCADE, related_name='notes')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notes for {self.session}"
