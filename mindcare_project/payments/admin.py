from django.contrib import admin
from .models import Transaction, PaystackPlan, Subscription, TherapistBalance, Payout

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'amount', 'transaction_type', 'status', 'created_at')
    list_filter = ('status', 'transaction_type', 'created_at')
    search_fields = ('reference', 'user__username', 'paystack_reference')
    readonly_fields = ('reference', 'created_at', 'updated_at')

@admin.register(PaystackPlan)
class PaystackPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'plan_code', 'amount', 'interval', 'is_active')
    list_filter = ('interval', 'is_active')
    search_fields = ('name', 'plan_code')

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'next_payment_date')
    list_filter = ('status', 'plan')
    search_fields = ('user__username', 'paystack_subscription_code')

@admin.register(TherapistBalance)
class TherapistBalanceAdmin(admin.ModelAdmin):
    list_display = ('therapist', 'withdrawable_balance', 'total_earned', 'pending_payout')
    search_fields = ('therapist__username',)

@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ('reference', 'therapist', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('reference', 'therapist__username')
