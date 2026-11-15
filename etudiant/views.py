from django.core.cache import cache
from django.core.exceptions import RequestDataTooBig
from django.db import transaction as db_transaction
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt

from io import BytesIO
import hashlib
import hmac
import json
import logging
import qrcode
import requests
import uuid

from .forms import StudentRegistration
from .models import User, PaymentTransaction, PaymentWebhookEvent


payment_logger = logging.getLogger("payments")


def add_show(request):
    if request.method == 'POST':
        fm = StudentRegistration(request.POST)
        if fm.is_valid():
            nm = fm.cleaned_data['name']
            em = fm.cleaned_data['email']
            pw = fm.cleaned_data['password']

            reg = User(name=nm, email=em, password=pw)
            reg.save()

            fm = StudentRegistration()
    else:
        fm = StudentRegistration()

    stu = User.objects.all()

    return render(request, 'etudiant/addandshow.html', {
        'form': fm,
        'stu': stu
    })


# Cette fonction permet de modifier les informations
def update_data(request, id):
    if request.method == 'POST':
        pi = User.objects.get(pk=id)
        fm = StudentRegistration(request.POST, instance=pi)
        if fm.is_valid():
            fm.save()
    else:
        pi = User.objects.get(pk=id)
        fm = StudentRegistration(instance=pi)

    return render(request, 'etudiant/updatestudent.html', {'form': fm})


# Cette fonction permet de supprimer les données
def delete_data(request, id):
    if request.method == "POST":
        pi = User.objects.get(pk=id)
        pi.delete()
        return HttpResponseRedirect('/')


# Première API REST : afficher les étudiants en JSON
def api_students(request):
    if request.method != 'GET':
        return JsonResponse(
            {'error': 'Méthode non autorisée'},
            status=405
        )

    students = User.objects.all()
    data = []

    for student in students:
        data.append({
            'id': student.id,
            'name': student.name,
            'email': student.email
        })

    return JsonResponse({
        'status': 'success',
        'count': len(data),
        'students': data
    })


# Consommer une API externe avec Django
def external_api(request):
    url = "https://jsonplaceholder.typicode.com/posts/1"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        post = response.json()

        return JsonResponse({
            "status": "success",
            "source": "API externe",
            "data": post
        })

    except requests.RequestException:
        return JsonResponse({
            "status": "error",
            "message": "Impossible de contacter le serveur externe"
        }, status=502)


# API de création d'une demande de paiement fictive
@csrf_exempt
def create_payment(request):

    # Vérifier la méthode HTTP
    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': 'Méthode non autorisée'
        }, status=405)
    # Limiter les demandes de paiement à 5 par IP sur 60 secondes
    ip_address = request.META.get('REMOTE_ADDR') or 'unknown'
    cache_key = f'payment_create_rate_limit_{ip_address}'

    if not cache.add(cache_key, 1, timeout=60):
        try:
            request_count = cache.incr(cache_key)
        except ValueError:
            cache.add(cache_key, 1, timeout=60)
            request_count = 1
    else:
        request_count = 1

    if request_count > 5:
        return JsonResponse({
            'status': 'error',
            'message': 'Trop de demandes de paiement. Réessaie dans 60 secondes.'
        }, status=429)

    # Vérifier le type de contenu
    if request.content_type != 'application/json':
        return JsonResponse({
            'status': 'error',
            'message': 'Le contenu doit être au format JSON'
        }, status=415)

    try:
        # Lire et analyser les données JSON
        data = json.loads(request.body)

        # Vérifier que les données reçues sont un objet JSON
        if not isinstance(data, dict):
            return JsonResponse({
                'status': 'error',
                'message': 'Les données JSON doivent être un objet'
            }, status=400)

        # Récupérer les informations du paiement
        amount = data.get('amount')
        currency = data.get('currency', 'XOF')

        # Vérifier le montant
        if (
            not isinstance(amount, int)
            or isinstance(amount, bool)
            or amount <= 0
        ):
            return JsonResponse({
                'status': 'error',
                'message': 'Le montant doit être un entier positif'
            }, status=400)

        # Vérifier la devise
        if currency != 'XOF':
            return JsonResponse({
                'status': 'error',
                'message': 'Devise non prise en charge'
            }, status=400)

        # Générer un identifiant unique
        transaction_id = f"PAY-{uuid.uuid4().hex[:12].upper()}"

        # Enregistrer la transaction
        payment = PaymentTransaction.objects.create(
            transaction_id=transaction_id,
            amount=amount,
            currency=currency,
            status='PENDING'
        )

        # Enregistrer une trace dans les logs
        payment_logger.info(
            "Demande de paiement créée : transaction_id=%s amount=%s currency=%s",
            payment.transaction_id,
            payment.amount,
            payment.currency
        )

        # Retourner la réponse JSON
        return JsonResponse({
            'status': 'success',
            'message': 'Demande de paiement créée',
            'payment': {
                'id': payment.id,
                'transaction_id': payment.transaction_id,
                'amount': payment.amount,
                'currency': payment.currency,
                'payment_status': payment.status
            }
        }, status=201)

    except RequestDataTooBig:
        return JsonResponse({
            'status': 'error',
            'message': 'La taille des données dépasse la limite autorisée'
        }, status=413)

    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'JSON invalide'
        }, status=400)


# Recevoir et authentifier une notification webhook
@csrf_exempt
def payment_webhook(request):

    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': 'Méthode non autorisée'
        }, status=405)

    # Vérification de la signature HMAC
    received_signature = request.headers.get(
        'X-Webhook-Signature', ''
    )

    webhook_secret = settings.WEBHOOK_SECRET
    if not webhook_secret:
        payment_logger.error("WEBHOOK_SECRET n'est pas configuré")
        return JsonResponse({
            'status': 'error',
            'message': 'Configuration du webhook indisponible'
        }, status=500)

    expected_signature = hmac.new(
        webhook_secret.encode('utf-8'),
        request.body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(received_signature, expected_signature):
        payment_logger.warning(
            "Webhook rejeté : signature invalide"
        )
        return JsonResponse({
            'status': 'error',
            'message': 'Signature invalide'
        }, status=403)

    # Lecture du JSON
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'JSON invalide'
        }, status=400)

    # Vérifier que le JSON reçu est un objet
    if not isinstance(data, dict):
        return JsonResponse({
            'status': 'error',
            'message': 'Les données JSON doivent être un objet'
        }, status=400)

    event_id = data.get('event_id')
    transaction_id = data.get('transaction_id')
    new_status = data.get('status')

    if not isinstance(event_id, str) or not event_id.strip():
        return JsonResponse({
            'status': 'error',
            'message': 'Identifiant événement invalide'
        }, status=400)

    if not isinstance(transaction_id, str) or not transaction_id.strip():
        return JsonResponse({
            'status': 'error',
            'message': 'Identifiant transaction invalide'
        }, status=400)

    if new_status not in ['SUCCESS', 'FAILED']:
        return JsonResponse({
            'status': 'error',
            'message': 'Statut invalide'
        }, status=400)

    payment_logger.info(
        "Webhook authentifié : event_id=%s transaction_id=%s statut=%s",
        event_id,
        transaction_id,
        new_status
    )

    with db_transaction.atomic():

        try:
            payment = PaymentTransaction.objects.select_for_update().get(
                transaction_id=transaction_id
            )
        except PaymentTransaction.DoesNotExist:
            return JsonResponse({
                'status': 'error',
                'message': 'Transaction introuvable'
            }, status=404)

        existing_event = PaymentWebhookEvent.objects.filter(
            event_id=event_id
        ).first()

        if existing_event:
            if existing_event.transaction_id != payment.id:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Identifiant événement déjà utilisé'
                }, status=409)

            return JsonResponse({
                'status': 'success',
                'message': 'Événement déjà traité',
                'duplicate': True,
                'transaction_status': payment.status
            })

        if payment.status != 'PENDING':
            return JsonResponse({
                'status': 'error',
                'message': 'Transaction déjà terminée'
            }, status=409)

        event, created = PaymentWebhookEvent.objects.get_or_create(
            event_id=event_id,
            defaults={'transaction': payment}
        )

        if not created:
            return JsonResponse({
                'status': 'success',
                'message': 'Événement déjà traité',
                'duplicate': True
            })

        payment.status = new_status
        payment.save(update_fields=['status'])

        return JsonResponse({
            'status': 'success',
            'message': 'Paiement mis à jour',
            'duplicate': False,
            'transaction_id': payment.transaction_id,
            'payment_status': payment.status
        })


# Générer un QR code pour une transaction
def payment_qr(request, transaction_id):

    try:
        payment = PaymentTransaction.objects.get(
            transaction_id=transaction_id
        )

        qr_data = (
            f"PAIEMENT FORMATION\n"
            f"Transaction: {payment.transaction_id}\n"
            f"Montant: {payment.amount} {payment.currency}\n"
            f"Statut: {payment.status}"
        )

        qr = qrcode.make(qr_data)

        buffer = BytesIO()
        qr.save(buffer, format='PNG')

        return HttpResponse(
            buffer.getvalue(),
            content_type='image/png'
        )

    except PaymentTransaction.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Transaction introuvable'
        }, status=404)
