from django.urls import path
from . import views

app_name = 'mood'

urlpatterns = [
    path('log/', views.log_mood, name='log'),
    path('history/', views.mood_history, name='history'),
    path('api/stats/', views.mood_stats_api, name='stats_api'),
]
