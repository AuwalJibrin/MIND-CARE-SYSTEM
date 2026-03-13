from django.db.models.signals import post_save
from .models import User, Profile
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    # Use get_or_create to ensure profile exists even for users created before this signal
    profile, created = Profile.objects.get_or_create(user=instance)
    profile.save()
