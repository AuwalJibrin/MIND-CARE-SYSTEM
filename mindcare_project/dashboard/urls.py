from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('patient-risk/', views.patient_risk, name='patient_risk'),
    path('system-report/', views.system_report, name='system_report'),
    path('complete-session/<int:session_id>/', views.complete_session, name='complete_session'),
    path('admin-panel/', views.admin_dashboard, name='admin_panel'),
]
