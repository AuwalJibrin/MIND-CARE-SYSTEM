from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('initialize/<str:transaction_type>/<int:object_id>/', views.initialize_payment, name='initialize_payment'),
    path('verify/', views.verify_payment, name='verify_payment'),
    path('webhook/', views.paystack_webhook, name='webhook'),
    path('payout/', views.therapist_payout_dashboard, name='payout_dashboard'),
    path('payout/request/', views.request_payout, name='request_payout'),
    path('admin-revenue/', views.admin_revenue_dashboard, name='admin_revenue'),
    path('admin-revenue/export/', views.export_revenue_csv, name='export_csv'),
    path('plans/', views.list_plans, name='plans_list'),
]
