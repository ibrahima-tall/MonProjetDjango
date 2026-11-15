# MonProjetDjango — API REST et intégration de paiements

**Projet Backend Python / Django — Ibrahima Tall**

## Présentation

MonProjetDjango est une application développée avec **Python** et **Django** qui combine la gestion des étudiants et la mise en pratique de l'intégration d'API REST et de systèmes de paiement.

Le projet met en œuvre plusieurs mécanismes utilisés dans les applications backend : création de transactions, validation des données, sécurisation des webhooks, génération de QR codes, rapprochement de paiements et tests automatisés.

## Fonctionnalités principales

### 1. Gestion des étudiants
- Ajouter un étudiant.
- Afficher la liste des étudiants.
- Modifier les informations d'un étudiant.
- Supprimer un étudiant.
- Stocker les données avec SQLite.

### 2. API REST
- Consulter la liste des étudiants au format JSON.
- Consommer une API externe avec la bibliothèque Requests.
- Retourner des réponses JSON structurées.
- Gérer les erreurs et les méthodes HTTP non autorisées sur les endpoints concernés.

### 3. Gestion des paiements
- Créer une transaction de paiement.
- Générer un identifiant unique de transaction.
- Gérer les statuts PENDING, SUCCESS et FAILED.
- Utiliser le franc CFA (XOF).
- Générer un QR code associé à une transaction.

### 4. Sécurisation des webhooks
- Vérifier les signatures avec HMAC SHA256.
- Utiliser une clé secrète stockée dans un fichier d'environnement.
- Comparer les signatures de manière sécurisée.
- Éviter le traitement répété d'un même événement grâce à l'idempotence.
- Gérer les événements de paiement et les conflits de transactions.

### 5. Rapprochement des paiements
- Lire un relevé de paiements au format CSV.
- Comparer les transactions du relevé avec celles de la base Django.
- Détecter les transactions absentes et les doublons.
- Générer un rapport d'anomalies CSV.

### 6. Tests automatisés
Le projet comprend six tests automatisés couvrant notamment :
- La création d'une transaction valide.
- Le rejet d'un montant invalide.
- Le rejet d'une devise non prise en charge.
- La limitation du nombre de requêtes.
- Le rejet d'une signature webhook invalide.
- La validation d'un webhook et la détection des événements dupliqués.

## Technologies utilisées

- Python 3.13
- Django 6.0.7
- SQLite
- Requests
- python-dotenv
- qrcode
- Pillow
- HTML5 / CSS3 / Bootstrap
- Git et GitHub

## Principaux endpoints API

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/api/students/` | Liste des étudiants en JSON |
| GET | `/api/external/` | Consommation d'une API externe |
| POST | `/api/payment/create/` | Création d'une transaction |
| POST | `/api/webhook/payment/` | Réception d'un événement de paiement |
| GET | `/api/payment/qr/<transaction_id>/` | Génération du QR code d'une transaction |

Les méthodes indiquées correspondent à l'utilisation prévue des endpoints dans le projet.

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/ibrahima-tall/MonProjetDjango.git
```

### 2. Accéder au projet

```bash
cd MonProjetDjango
```

### 3. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 4. Activer l'environnement virtuel

Sous Windows PowerShell :

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### 6. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet et y définir une clé secrète :

```env
WEBHOOK_SECRET=remplacer_par_une_cle_secrete_personnelle
```

Ne jamais publier le fichier `.env` sur GitHub.

### 7. Appliquer les migrations

```bash
python manage.py migrate
```

### 8. Vérifier le projet

```bash
python manage.py check
```

### 9. Lancer le serveur

```bash
python manage.py runserver
```

L'application sera accessible à l'adresse :

http://127.0.0.1:8000/

## Exécuter les tests

Pour lancer les tests automatisés :

```bash
python manage.py test etudiant
```

Le projet dispose de six tests automatisés validés pendant le développement.

## Structure du projet

```text
MonProjetDjango/
│
├── Documentation/
│
├── etudiant/
│   ├── management/
│   ├── migrations/
│   ├── models.py
│   ├── tests.py
│   └── views.py
│
├── MonProjetDjango/
│   ├── settings.py
│   ├── urls.py
│   └── releve_paiements.csv
│
├── logs/
│
├── export_anomalies.py
├── reconciliation.py
├── releve_paiements.csv
├── rapport_anomalies.csv
├── API_DOCUMENTATION.md
├── requirements.txt
├── manage.py
├── README.md
└── .gitignore
```

## Sécurité et limites

Ce projet constitue un environnement pratique de développement et de démonstration.

- Les paiements sont simulés : aucune transaction réelle Wave ou Orange Money n'est exécutée.
- Les secrets sont configurés dans un fichier `.env` non publié.
- La limitation des requêtes protège les endpoints concernés contre les appels excessifs.
- Le projet utilise SQLite pour le développement. Une base PostgreSQL et un cache partagé comme Redis sont à envisager pour un déploiement en production.
- Les données CSV fournies servent aux exercices de rapprochement.

## Documentation technique

La documentation détaillée des endpoints, des paramètres, des réponses JSON et du mécanisme de sécurisation des webhooks est disponible dans :

`API_DOCUMENTATION.md`

## Auteur

**Ibrahima Tall**

Étudiant en Développement Web et Mobile
ISEP de Thiès — Sénégal

GitHub : [ibrahima-tall](https://github.com/ibrahima-tall)

## Licence

Projet académique et personnel réalisé dans le cadre de l'apprentissage du développement backend avec Python et Django.
