from django.utils import timezone
from django.db import transaction as db_transaction
from django.conf import settings
from .models import Transaction, Subscription, TherapistBalance, Payout, PaystackPlan
from therapy.models import TherapySession
from decimal import Decimal

def process_successful_payment(transaction_id, paystack_data):
    """
    Handle logic after a confirmed successful payment.
    """
    with db_transaction.atomic():
        try:
            trans = Transaction.objects.get(id=transaction_id)
        except Transaction.DoesNotExist:
            return False

        if trans.status == 'SUCCESS':
            return True # Already processed

        trans.status = 'SUCCESS'
        trans.paystack_reference = paystack_data.get('reference')
        trans.channel = paystack_data.get('channel')
        trans.save()

        if trans.transaction_type == 'SESSION':
            # Link to TherapySession if exists in metadata
            session_id = trans.metadata.get('session_id')
            if session_id:
                try:
                    session = TherapySession.objects.get(id=session_id)
                    session.is_paid = True
                    session.transaction = trans
                    session.save()

                    # Update Therapist Balance
                    commission_percent = Decimal(settings.PLATFORM_PERCENTAGE_COMMISSION)
                    amount = Decimal(trans.amount)
                    commission = (commission_percent / 100) * amount
                    therapist_share = amount - commission

                    balance, created = TherapistBalance.objects.get_or_create(therapist=session.therapist)
                    balance.total_earned += therapist_share
                    balance.withdrawable_balance += therapist_share
                    balance.save()
                except TherapySession.DoesNotExist:
                    pass

        elif trans.transaction_type == 'SUBSCRIPTION':
            plan_code = trans.metadata.get('plan_code')
            if plan_code:
                try:
                    plan = PaystackPlan.objects.get(plan_code=plan_code)
                    sub, created = Subscription.objects.get_or_create(
                        user=trans.user,
                        defaults={'plan': plan}
                    )
                    sub.plan = plan
                    sub.status = 'ACTIVE'
                    # Paystack plans handle the recurring nature, but we update our local expiry for safety
                    # In a real scenario, we'd calculate next_payment_date based on plan interval
                    if plan.interval == 'monthly':
                        sub.next_payment_date = timezone.now() + timezone.timedelta(days=30)
                    else:
                        sub.next_payment_date = timezone.now() + timezone.timedelta(days=365)
                    
                    sub.paystack_subscription_code = paystack_data.get('subscription_code')
                    sub.paystack_email_token = paystack_data.get('email_token')
                    sub.save()
                except PaystackPlan.DoesNotExist:
                    pass

        return True

def handle_subscription_disable(paystack_data):
    """
    Handle webhook when a subscription is disabled.
    """
    subscription_code = paystack_data.get('subscription_code')
    try:
        sub = Subscription.objects.get(paystack_subscription_code=subscription_code)
        sub.status = 'CANCELLED'
        sub.cancelled_at = timezone.now()
        sub.save()
        return True
    except Subscription.DoesNotExist:
        return False

def process_successful_payout(payout_id, paystack_data):
    """
    Update payout status and therapist balance.
    """
    with db_transaction.atomic():
        try:
            payout = Payout.objects.get(id=payout_id)
            if payout.status == 'SUCCESS':
                return True

            payout.status = 'SUCCESS'
            payout.save()

            balance = TherapistBalance.objects.get(therapist=payout.therapist)
            balance.pending_payout -= payout.amount
            balance.last_payout_date = timezone.now()
            balance.save()
            return True
        except (Payout.DoesNotExist, TherapistBalance.DoesNotExist):
            return False
