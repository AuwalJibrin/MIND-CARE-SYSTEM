from django import forms
from .models import MoodEntry

class MoodEntryForm(forms.ModelForm):
    class Meta:
        model = MoodEntry
        fields = ['mood_type', 'intensity', 'reflection']
        widgets = {
            'reflection': forms.Textarea(attrs={'rows': 3, 'placeholder': 'How are you feeling today?'}),
        }
