from django import forms
from .models import TherapySession, SessionNote
from accounts.models import User

class TherapySessionForm(forms.ModelForm):
    class Meta:
        model = TherapySession
        fields = ['therapist', 'date', 'time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['therapist'].queryset = User.objects.filter(role='THERAPIST')

class SessionNoteForm(forms.ModelForm):
    class Meta:
        model = SessionNote
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Enter session notes here...'}),
        }
