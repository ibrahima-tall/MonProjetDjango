
import json
import hashlib
import hmac

from django.test import TestCase, override_settings
from django.core.cache import cache

from .models import PaymentTransaction, PaymentWebhookEvent


@override_settings(WEBHOOK_SECRET='test-webhook-secret')
class PaymentAPITests(TestCase):

    def setUp(self):
        cache.clear()

    # TEST 1 : création d'un paiement valide
    def test_create_payment_success(self):
        response = self.client.post(
            '/api/payment/create/',
            data=json.dumps({
                'amount': 7500,
                'currency': 'XOF'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(PaymentTransaction.objects.count(), 1)

        payment = PaymentTransaction.objects.first()

        self.assertEqual(payment.amount, 7500)
        self.assertEqual(payment.currency, 'XOF')
        self.assertEqual(payment.status, 'PENDING')

    # TEST 2 : rejet d'un montant invalide
    def test_create_payment_invalid_amount(self):
        response = self.client.post(
            '/api/payment/create/',
            data=json.dumps({
                'amount': -500,
                'currency': 'XOF'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(PaymentTransaction.objects.count(), 0)

    # TEST 3 : rejet d'une devise non prise en charge
    def test_create_payment_invalid_currency(self):
        response = self.client.post(
            '/api/payment/create/',
            data=json.dumps({
                'amount': 7500,
                'currency': 'EUR'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(PaymentTransaction.objects.count(), 0)

    # TEST 4 : limitation à 5 demandes par IP
    def test_payment_rate_limit(self):
        for i in range(5):
            response = self.client.post(
                '/api/payment/create/',
                data=json.dumps({
                    'amount': 7500,
                    'currency': 'XOF'
                }),
                content_type='application/json'
            )

            self.assertEqual(response.status_code, 201)

        # La sixième demande doit être refusée
        response = self.client.post(
            '/api/payment/create/',
            data=json.dumps({
                'amount': 7500,
                'currency': 'XOF'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(PaymentTransaction.objects.count(), 5)

    # TEST 5 : rejet d'une signature webhook invalide
    def test_webhook_invalid_signature(self):
        payment = PaymentTransaction.objects.create(
            transaction_id='PAY-TEST-WEBHOOK-001',
            amount=5000,
            currency='XOF',
            status='PENDING'
        )

        payload = {
            'event_id': 'evt-test-invalid',
            'transaction_id': payment.transaction_id,
            'status': 'SUCCESS'
        }

        response = self.client.post(
            '/api/webhook/payment/',
            data=json.dumps(payload),
            content_type='application/json',
            HTTP_X_WEBHOOK_SIGNATURE='signature-fausse'
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(payment.status, 'PENDING')
        self.assertEqual(PaymentWebhookEvent.objects.count(), 0)

    # TEST 6 : webhook valide et détection du doublon
    def test_webhook_success_and_duplicate(self):
        payment = PaymentTransaction.objects.create(
            transaction_id='PAY-TEST-WEBHOOK-002',
            amount=7500,
            currency='XOF',
            status='PENDING'
        )

        payload = {
            'event_id': 'evt-test-valid',
            'transaction_id': payment.transaction_id,
            'status': 'SUCCESS'
        }

        body = json.dumps(payload)
        signature = hmac.new(
            b'test-webhook-secret',
            body.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # Premier envoi du webhook
        response = self.client.post(
            '/api/webhook/payment/',
            data=body,
            content_type='application/json',
            HTTP_X_WEBHOOK_SIGNATURE=signature
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['duplicate'])

        payment.refresh_from_db()
        self.assertEqual(payment.status, 'SUCCESS')

        # Deuxième envoi du même événement
        response = self.client.post(
            '/api/webhook/payment/',
            data=body,
            content_type='application/json',
            HTTP_X_WEBHOOK_SIGNATURE=signature
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['duplicate'])

        self.assertEqual(PaymentWebhookEvent.objects.count(), 1)
