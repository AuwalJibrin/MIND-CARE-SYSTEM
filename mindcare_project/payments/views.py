import hmac
import hashlib
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.utils import timezone
from .models import Transaction, Subscription, PaystackPlan, TherapistBalance, Payout
from therapy.models import TherapySession
from .paystack import Paystack
from .services import process_successful_payment, handle_subscription_disable, process_successful_payout
from django.contrib import messages
from django.db.models import Sum
from decimal import Decimal
from django.db import transaction as db_transaction
import csv

@login_required
def initialize_payment(request, transaction_type, object_id):
    """
    Initialize payment for either a 'session' or a 'subscription'.
    """
    user = request.user
    paystack = Paystack()
    
    if transaction_type == 'session':
        session = get_object_or_404(TherapySession, id=object_id, patient=user)
        if session.is_paid:
            messages.info(request, "This session is already paid for.")
            return redirect('therapy:session_list')
        
        amount = session.price
        metadata = {'session_id': session.id, 'type': 'SESSION'}
    
    elif transaction_type == 'subscription':
        plan = get_object_or_404(PaystackPlan, id=object_id, is_active=True)
        amount = plan.amount
        metadata = {'plan_code': plan.plan_code, 'type': 'SUBSCRIPTION'}
    
    else:
        messages.error(request, "Invalid transaction type.")
        return redirect('dashboard:index')

    # Create local transaction record
    trans = Transaction.objects.create(
        user=user,
        amount=amount,
        transaction_type=transaction_type.upper(),
        metadata=metadata
    )

    callback_url = request.build_absolute_uri(reverse('payments:verify_payment'))
    
    response = paystack.initialize_transaction(
        email=user.email,
        amount=amount,
        reference=trans.reference,
        callback_url=callback_url,
        metadata=metadata
    )

    if response.get('status'):
        return redirect(response['data']['authorization_url'])
    else:
        messages.error(request, f"Could not initialize payment: {response.get('message')}")
        return redirect('dashboard:index')

@login_required
def verify_payment(request):
    """
    Paystack redirect callback view.
    """
    reference = request.GET.get('reference')
    if not reference:
        messages.error(request, "No reference provided.")
        return redirect('dashboard:index')

    paystack = Paystack()
    response = paystack.verify_transaction(reference)

    if response.get('status') and response['data']['status'] == 'success':
        # Success logic
        paystack_data = response['data']
        trans_ref = paystack_data['reference']
        
        try:
            trans = Transaction.objects.get(reference=trans_ref)
            process_successful_payment(trans.id, paystack_data)
            messages.success(request, "Payment successful!")
            
            if trans.transaction_type == 'SESSION':
                return redirect('therapy:session_list')
            else:
                return redirect('accounts:profile')
                
        except Transaction.DoesNotExist:
            messages.error(request, "Transaction not found.")
            return redirect('dashboard:index')
    else:
        messages.error(request, f"Payment failed or was abandoned: {response.get('message')}")
        return redirect('dashboard:index')

@csrf_exempt
def paystack_webhook(request):
    """
    Handle Paystack Webhooks.
    """
    if request.method != 'POST':
        return HttpResponse(status=405)

    payload = request.body
    signature = request.headers.get('x-paystack-signature')

    if not signature:
        return HttpResponse(status=400)

    # Verify signature
    computed_signature = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode('utf-8'),
        payload,
        hashlib.sha512
    ).hexdigest()

    if computed_signature != signature:
        return HttpResponse(status=401)

    data = json.loads(payload)
    event = data.get('event')

    if event == 'charge.success':
        reference = data['data']['reference']
        try:
            trans = Transaction.objects.get(reference=reference)
            process_successful_payment(trans.id, data['data'])
        except Transaction.DoesNotExist:
            pass

    elif event == 'subscription.disable':
        handle_subscription_disable(data['data'])

    elif event == 'transfer.success':
        # Handled if we use Paystack for transfers
        reference = data['data']['reference']
        try:
            payout = Payout.objects.get(reference=reference)
            process_successful_payout(payout.id, data['data'])
        except Payout.DoesNotExist:
            pass

    return HttpResponse(status=200)

@login_required
def therapist_payout_dashboard(request):
    """
    Dashboard for therapists to view earnings and request payouts.
    """
    if not request.user.is_therapist():
        messages.error(request, "Access denied.")
        return redirect('dashboard:index')

    balance, created = TherapistBalance.objects.get_or_create(therapist=request.user)
    payouts = Payout.objects.filter(therapist=request.user).order_by('-created_at')
    
    return render(request, 'payments/payout_dashboard.html', {
        'balance': balance,
        'payouts': payouts
    })

@login_required
def request_payout(request):
    """
    Initiate a payout request.
    """
    if not request.user.is_therapist():
        return HttpResponse(status=403)

    balance = TherapistBalance.objects.get(therapist=request.user)
    
    if request.method == 'POST':
        amount = Decimal(request.POST.get('amount', 0))
        if 0 < amount <= balance.withdrawable_balance:
            with db_transaction.atomic():
                payout = Payout.objects.create(
                    therapist=request.user,
                    amount=amount,
                    status='PENDING'
                )
                balance.withdrawable_balance -= amount
                balance.pending_payout += amount
                balance.save()
                messages.success(request, f"Payout request for NGN {amount} submitted.")
        else:
            messages.error(request, "Invalid amount or insufficient balance.")

    return redirect('payments:payout_dashboard')

@login_required
def admin_revenue_dashboard(request):
    """
    Admin dashboard for total revenue.
    """
    if not request.user.is_admin():
        messages.error(request, "Access denied.")
        return redirect('dashboard:index')

    total_revenue = Transaction.objects.filter(status='SUCCESS').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Simple commission estimation (assuming 20%)
    total_commission = (Decimal(settings.PLATFORM_PERCENTAGE_COMMISSION) / 100) * total_revenue
    
    recent_transactions = Transaction.objects.filter(status='SUCCESS').order_by('-created_at')[:20]

    return render(request, 'payments/admin_dashboard.html', {
        'total_revenue': total_revenue,
        'total_commission': total_commission,
        'recent_transactions': recent_transactions
    })

@login_required
def export_revenue_csv(request):
    """
    Export all successful transactions to CSV.
    """
    if not request.user.is_admin():
        return HttpResponse(status=403)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="revenue_report_{timezone.now().date()}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'User', 'Type', 'Amount', 'Reference', 'Paystack Reference'])

    transactions = Transaction.objects.filter(status='SUCCESS').order_by('-created_at')
    for trans in transactions:
        writer.writerow([
            trans.created_at,
            trans.user.username,
            trans.transaction_type,
            trans.amount,
            trans.reference,
            trans.paystack_reference
        ])

    return response

def list_plans(request):
    """
    List available subscription plans.
    """
    plans = PaystackPlan.objects.filter(is_active=True)
    return render(request, 'payments/plans_list.html', {'plans': plans})
