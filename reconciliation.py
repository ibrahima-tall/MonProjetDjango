
import csv
from collections import Counter
from pathlib import Path

from etudiant.models import PaymentTransaction

# Charger le relevé CSV
fichier_csv = Path("releve_paiements.csv")

with fichier_csv.open(
    "r", encoding="utf-8-sig", newline=""
) as fichier:
    releve = list(csv.DictReader(fichier))

# Charger les transactions Django
transactions_db = {
    paiement.transaction_id: paiement
    for paiement in PaymentTransaction.objects.all()
}

# Compter les doublons du relevé
compteur = Counter(
    ligne["transaction_id"] for ligne in releve
)

print("\n===== RAPPORT DE RÉCONCILIATION =====")

# Analyser les transactions du relevé
for identifiant, nombre in compteur.items():

    print(f"\nTransaction : {identifiant}")

    if nombre > 1:
        print(f"ANOMALIE : doublon ({nombre} occurrences)")

    paiement = transactions_db.get(identifiant)

    if paiement is None:
        print("ANOMALIE : transaction absente de Django")
        continue

    ligne = next(
        item for item in releve
        if item["transaction_id"] == identifiant
    )

    if paiement.amount != int(ligne["amount"]):
        print("ANOMALIE : écart de montant")

    if paiement.currency != ligne["currency"]:
        print("ANOMALIE : écart de devise")

    if paiement.status != ligne["status"]:
        print(
            f"ANOMALIE : écart de statut "
            f"(Django : {paiement.status}, CSV : {ligne['status']})"
        )

print("\n===== TRANSACTIONS DJANGO ABSENTES DU CSV =====")

for identifiant in transactions_db:
    if identifiant not in compteur:
        print("ABSENTE DU RELEVÉ :", identifiant)

print("\n===== FIN DU RAPPORT =====")
