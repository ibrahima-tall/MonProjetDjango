
import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from etudiant.models import PaymentTransaction


class Command(BaseCommand):
    help = "Compare les transactions Django avec un relevé CSV."

    def handle(self, *args, **options):
        csv_path = Path(settings.BASE_DIR) / "releve_paiements.csv"

        if not csv_path.exists():
            raise CommandError(
                f"Fichier introuvable : {csv_path}"
            )

        # Charger les transactions enregistrées dans Django
        transactions_db = {
            transaction.transaction_id: transaction
            for transaction in PaymentTransaction.objects.all()
        }

        transactions_csv = {}
        doublons = []
        erreurs = []

        # Lire le relevé CSV
        try:
            with csv_path.open(
                mode="r",
                encoding="utf-8-sig",
                newline=""
            ) as fichier:

                lecteur = csv.DictReader(fichier)

                colonnes = {
                    "transaction_id",
                    "amount",
                    "currency",
                    "status"
                }

                if not lecteur.fieldnames or not colonnes.issubset(
                    set(lecteur.fieldnames)
                ):
                    raise CommandError(
                        "Le CSV doit contenir : "
                        "transaction_id, amount, currency, status"
                    )

                for numero, ligne in enumerate(lecteur, start=2):
                    transaction_id = (
                        ligne.get("transaction_id") or ""
                    ).strip()

                    if not transaction_id:
                        erreurs.append(
                            f"Ligne {numero} : identifiant manquant"
                        )
                        continue

                    if transaction_id in transactions_csv:
                        doublons.append(transaction_id)
                        continue

                    try:
                        montant = int(ligne["amount"])
                        devise = ligne["currency"].strip().upper()
                        statut = ligne["status"].strip().upper()

                        if montant <= 0:
                            raise ValueError("Montant invalide")

                        if statut not in ["PENDING", "SUCCESS", "FAILED"]:
                            raise ValueError("Statut invalide")

                    except (ValueError, TypeError, AttributeError, KeyError):
                        erreurs.append(
                            f"Ligne {numero} : données invalides "
                            f"pour {transaction_id}"
                        )
                        continue

                    transactions_csv[transaction_id] = {
                        "amount": montant,
                        "currency": devise,
                        "status": statut,
                    }

        except (OSError, csv.Error) as erreur:
            raise CommandError(
                f"Impossible de lire le CSV : {erreur}"
            )

        correspondances = 0
        absentes_db = []
        ecarts = []

        # Comparer les données du CSV avec Django
        for transaction_id, releve in transactions_csv.items():

            transaction = transactions_db.get(transaction_id)

            if transaction is None:
                absentes_db.append(transaction_id)
                continue

            differences = []

            if transaction.amount != releve["amount"]:
                differences.append(
                    f"Montant Django={transaction.amount}, "
                    f"relevé={releve['amount']}"
                )

            if transaction.currency != releve["currency"]:
                differences.append(
                    f"Devise Django={transaction.currency}, "
                    f"relevé={releve['currency']}"
                )

            if transaction.status != releve["status"]:
                differences.append(
                    f"Statut Django={transaction.status}, "
                    f"relevé={releve['status']}"
                )

            if differences:
                ecarts.append((transaction_id, differences))
            else:
                correspondances += 1

        # Transactions présentes dans Django mais absentes du relevé
        absentes_csv = [
            transaction_id
            for transaction_id in transactions_db
            if transaction_id not in transactions_csv
        ]

        # Afficher le rapport
        self.stdout.write("\n========== RAPPORT DE RECONCILIATION ==========\n")

        self.stdout.write(
            self.style.SUCCESS(
                f"Correspondances exactes : {correspondances}"
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f"Transactions absentes de Django : {len(absentes_db)}"
            )
        )

        for transaction_id in absentes_db:
            self.stdout.write(f"  - {transaction_id}")

        self.stdout.write(
            self.style.WARNING(
                f"Doublons dans le CSV : {len(doublons)}"
            )
        )

        for transaction_id in doublons:
            self.stdout.write(f"  - {transaction_id}")

        self.stdout.write(
            self.style.WARNING(
                f"Écarts détectés : {len(ecarts)}"
            )
        )

        for transaction_id, differences in ecarts:
            self.stdout.write(f"  - {transaction_id}")

            for difference in differences:
                self.stdout.write(f"      {difference}")

        self.stdout.write(
            self.style.WARNING(
                f"Transactions absentes du relevé : {len(absentes_csv)}"
            )
        )

        for transaction_id in absentes_csv:
            self.stdout.write(f"  - {transaction_id}")

        self.stdout.write(
            self.style.ERROR(
                f"Erreurs de lecture : {len(erreurs)}"
            )
        )

        for erreur in erreurs:
            self.stdout.write(f"  - {erreur}")

        self.stdout.write("\n========== FIN DU RAPPORT ==========\n")
