from django.urls import path
from . import views

app_name = 'therapy'

urlpatterns = [
    path('schedule/', views.schedule_session, name='schedule'),
    path('sessions/', views.session_list, name='session_list'),
    path('session-note/<int:session_id>/', views.add_note, name='add_note'),
    path('video-session/<int:session_id>/', views.video_session, name='video_session'),
]
