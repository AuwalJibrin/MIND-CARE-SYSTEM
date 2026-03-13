from django.urls import path
from . import views

app_name = 'self_help'

urlpatterns = [
    path('', views.index, name='index'),
    path('content/<int:pk>/', views.content_detail, name='detail'),
]
