from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('PATIENT', 'Patient'),
        ('THERAPIST', 'Therapist'),
        ('ADMIN', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='PATIENT')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def is_patient(self):
        return self.role == 'PATIENT'

    def is_therapist(self):
        return self.role == 'THERAPIST'

    def is_admin(self):
        return self.role == 'ADMIN' or self.is_superuser

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True)
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    # Patient specific fields
    emergency_contact = models.CharField(max_length=100, blank=True, null=True)
    
    # Therapist specific fields
    specialization = models.CharField(max_length=100, blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def is_premium(self):
        try:
            return self.user.subscription.status == 'ACTIVE'
        except:
            return False
