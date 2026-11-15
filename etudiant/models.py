
from django.db import models


# Modèle des utilisateurs
class User(models.Model):
    name = models.CharField(max_length=70)
    email = models.CharField(max_length=100)
    password = models.CharField(max_length=100)


# Modèle des transactions de paiement
class PaymentTransaction(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('SUCCESS', 'Réussi'),
        ('FAILED', 'Échoué'),
    ]

    transaction_id = models.CharField(
        max_length=100,
        unique=True
    )

    amount = models.PositiveIntegerField()

    currency = models.CharField(
        max_length=3,
        default='XOF'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.transaction_id


# Enregistrement des notifications de paiement reçues
class PaymentWebhookEvent(models.Model):

    event_id = models.CharField(
        max_length=100,
        unique=True
    )

    transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name='webhook_events'
    )

    received_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.event_id
