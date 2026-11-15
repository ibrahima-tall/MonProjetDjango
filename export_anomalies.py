
import csv
from pathlib import Path
from collections import Counter
from etudiant.models import PaymentTransaction

# Fichiers
fichier_csv = Path("releve_paiements.csv")
fichier_rapport = Path("rapport_anomalies.csv")

# Lecture du relevé
with fichier_csv.open(
    "r", encoding="utf-8-sig", newline=""
) as fichier:
    releve = list(csv.DictReader(fichier))

# Récupération des transactions Django
transactions_db = {
    paiement.transaction_id: paiement
    for paiement in PaymentTransaction.objects.all()
}

# Comptage des transactions dans le relevé
compteur = Counter(
    ligne["transaction_id"] for ligne in releve
)

anomalies = []

# Vérification du relevé CSV
for identifiant, nombre in compteur.items():

    lignes = [
        ligne for ligne in releve
        if ligne["transaction_id"] == identifiant
    ]

    if nombre > 1:
        anomalies.append({
            "type": "DOUBLON",
            "transaction_id": identifiant,
            "detail": f"{nombre} occurrences dans le relevé"
        })

    paiement = transactions_db.get(identifiant)

    if paiement is None:
        anomalies.append({
            "type": "ABSENTE_DJANGO",
            "transaction_id": identifiant,
            "detail": "Transaction absente de la base Django"
        })
        continue

    ligne = lignes[0]

    if paiement.amount != int(ligne["amount"]):
        anomalies.append({
            "type": "ECART_MONTANT",
            "transaction_id": identifiant,
            "detail": "Montant différent entre Django et le CSV"
        })

    if paiement.currency != ligne["currency"]:
        anomalies.append({
            "type": "ECART_DEVISE",
            "transaction_id": identifiant,
            "detail": "Devise différente entre Django et le CSV"
        })

    if paiement.status != ligne["status"]:
        anomalies.append({
            "type": "ECART_STATUT",
            "transaction_id": identifiant,
            "detail": (
                f"Django : {paiement.status} / "
                f"CSV : {ligne['status']}"
            )
        })

# Recherche des transactions absentes du relevé
for identifiant in transactions_db:
    if identifiant not in compteur:
        anomalies.append({
            "type": "ABSENTE_CSV",
            "transaction_id": identifiant,
            "detail": "Transaction Django absente du relevé"
        })

# Export du rapport
with fichier_rapport.open(
    "w", encoding="utf-8-sig", newline=""
) as fichier:
    champs = ["type", "transaction_id", "detail"]
    writer = csv.DictWriter(fichier, fieldnames=champs)

    writer.writeheader()
    writer.writerows(anomalies)

print("\n===== EXPORT DES ANOMALIES =====")
print("Nombre d'anomalies :", len(anomalies))
print("Fichier généré :", fichier_rapport.resolve())
print("===== EXPORT TERMINÉ =====")
