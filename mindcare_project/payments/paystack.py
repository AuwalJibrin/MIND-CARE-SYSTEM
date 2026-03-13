import requests
from django.conf import settings

class Paystack:
    SECRET_KEY = settings.PAYSTACK_SECRET_KEY
    BASE_URL = 'https://api.paystack.co'

    def __init__(self):
        self.headers = {
            'Authorization': f'Bearer {self.SECRET_KEY}',
            'Content-Type': 'application/json',
        }

    def initialize_transaction(self, email, amount, reference, callback_url, metadata=None):
        """
        Initialize a transaction. amount should be in Kobo (amount * 100).
        """
        url = f"{self.BASE_URL}/transaction/initialize"
        payload = {
            'email': email,
            'amount': int(amount * 100),
            'reference': reference,
            'callback_url': callback_url,
            'metadata': metadata or {}
        }
        response = requests.post(url, json=payload, headers=self.headers)
        return response.json()

    def verify_transaction(self, reference):
        """
        Verify a transaction via reference.
        """
        url = f"{self.BASE_URL}/transaction/verify/{reference}"
        response = requests.get(url, headers=self.headers)
        return response.json()

    def create_subscription(self, customer_email, plan_code):
        """
        Create a subscription for a customer.
        """
        url = f"{self.BASE_URL}/subscription"
        payload = {
            'customer': customer_email,
            'plan': plan_code
        }
        response = requests.post(url, json=payload, headers=self.headers)
        return response.json()

    def disable_subscription(self, subscription_code, email_token):
        """
        Disable a subscription.
        """
        url = f"{self.BASE_URL}/subscription/disable"
        payload = {
            'code': subscription_code,
            'token': email_token
        }
        response = requests.post(url, json=payload, headers=self.headers)
        return response.json()

    def create_transfer_recipient(self, name, account_number, bank_code):
        """
        Create a transfer recipient.
        """
        url = f"{self.BASE_URL}/transferrecipient"
        payload = {
            'type': 'nuban',
            'name': name,
            'account_number': account_number,
            'bank_code': bank_code,
            'currency': 'NGN'
        }
        response = requests.post(url, json=payload, headers=self.headers)
        return response.json()

    def initiate_transfer(self, amount, recipient_code, reference):
        """
        Initiate a transfer. amount should be in Kobo.
        """
        url = f"{self.BASE_URL}/transfer"
        payload = {
            'source': 'balance',
            'amount': int(amount * 100),
            'recipient': recipient_code,
            'reference': reference
        }
        response = requests.post(url, json=payload, headers=self.headers)
        return response.json()

    def list_banks(self):
        """
        List all supported banks.
        """
        url = f"{self.BASE_URL}/bank"
        response = requests.get(url, headers=self.headers)
        return response.json()
