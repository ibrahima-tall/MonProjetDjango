\# Documentation technique — API de paiement Django



\*\*Projet :\*\* MonProjetDjango

\*\*Développeur :\*\* Ibrahima Tall

\*\*Technologies :\*\* Python 3.13, Django 6.0, SQLite, JSON, HMAC SHA-256

\*\*Version :\*\* 1.0

\*\*Statut :\*\* Projet pédagogique — API de paiement simulée



\---



\## 1. Présentation du projet



Cette API développée avec Django permet de mettre en pratique les principales opérations d'une intégration de paiement :



\- Consulter une liste d'étudiants.

\- Consommer une API externe.

\- Créer une demande de paiement.

\- Recevoir et authentifier des notifications webhook.

\- Mettre à jour le statut d'une transaction.

\- Générer un QR code associé à une transaction.



\*\*Important :\*\* le système de paiement est une simulation pédagogique. Il ne réalise pas de transactions financières réelles et n'est pas connecté aux API officielles de Wave ou Orange Money.



\## 2. Configuration et démarrage



\### Prérequis



\- Python 3.13 ou supérieur.

\- Django 6.0.

\- Un environnement virtuel Python.

\- Les dépendances du projet.



\### Lancement du serveur



Depuis le répertoire du projet :



```powershell

python manage.py runserver

```



URL de base :



```text

http://127.0.0.1:8000

```



\### Configuration du secret webhook



Le secret doit être défini dans le fichier `.env` :



```env

WEBHOOK\_SECRET=votre\_secret\_personnel

```



Ce secret doit rester confidentiel et ne doit jamais être publié sur GitHub.



\## 3. Liste des endpoints



| Endpoint | Méthode | Fonction |

|---|---|---|

| `/api/students/` | GET | Consulter les étudiants |

| `/api/external/` | GET | Consommer une API externe |

| `/api/payment/create/` | POST | Créer un paiement |

| `/api/webhook/payment/` | POST | Recevoir une notification de paiement |

| `/api/payment/qr/{transaction\_id}/` | GET | Générer un QR code |



\## 4. API des étudiants



\*\*Endpoint :\*\* `/api/students/`



\*\*Méthode :\*\* GET



Cette route récupère les étudiants enregistrés dans la base de données et retourne leurs identifiants, noms et adresses e-mail.



\### Exemple de réponse



```json

{

&#x20; "status": "success",

&#x20; "count": 2,

&#x20; "students": \[

&#x20;   {

&#x20;     "id": 1,

&#x20;     "name": "Amadou",

&#x20;     "email": "amadou@example.com"

&#x20;   },

&#x20;   {

&#x20;     "id": 2,

&#x20;     "name": "Fatou",

&#x20;     "email": "fatou@example.com"

&#x20;   }

&#x20; ]

}

```



\*\*Code HTTP :\*\* 200 OK.



Une méthode autre que GET retourne une erreur 405.



\## 5. Consommation d'une API externe



\*\*Endpoint :\*\* `/api/external/`



Cette route utilise la bibliothèque Python `requests` pour récupérer des données depuis JSONPlaceholder.



URL externe utilisée :



```text

https://jsonplaceholder.typicode.com/posts/1

```



\### Exemple de réponse



```json

{

&#x20; "status": "success",

&#x20; "source": "API externe",

&#x20; "data": {

&#x20;   "userId": 1,

&#x20;   "id": 1,

&#x20;   "title": "Titre du message",

&#x20;   "body": "Contenu du message"

&#x20; }

}

```



\*\*Codes HTTP :\*\*



\- 200 : récupération réussie.

\- 502 : impossible de contacter le serveur externe.



\## 6. Création d'un paiement



\*\*Endpoint :\*\* `/api/payment/create/`



\*\*Méthode :\*\* POST



\*\*Content-Type :\*\* application/json



Cette route permet de créer une demande de paiement fictive.



\### Paramètres



| Champ | Type | Obligatoire | Description |

|---|---|---|---|

| amount | Integer | Oui | Montant positif |

| currency | String | Non | Devise, XOF par défaut |



Seule la devise XOF est acceptée.



\### Exemple de requête



```json

{

&#x20; "amount": 7500,

&#x20; "currency": "XOF"

}

```



\### Exemple de réponse réussie



Code HTTP : 201 Created.



```json

{

&#x20; "status": "success",

&#x20; "message": "Demande de paiement créée",

&#x20; "payment": {

&#x20;   "id": 1,

&#x20;   "transaction\_id": "PAY-ABC123456789",

&#x20;   "amount": 7500,

&#x20;   "currency": "XOF",

&#x20;   "payment\_status": "PENDING"

&#x20; }

}

```



L'identifiant de transaction est généré automatiquement.



Le statut initial est `PENDING`.



\### Validations et protections



\- Vérification de la méthode POST.

\- Vérification du type de contenu JSON.

\- Vérification de la structure des données.

\- Refus des montants nuls ou négatifs.

\- Refus des valeurs booléennes à la place d'un montant.

\- Refus des devises non prises en charge.

\- Limitation à cinq demandes par adresse IP sur 60 secondes.

\- Limitation de la taille des données reçues.



\### Codes HTTP



| Code | Signification |

|---|---|

| 201 | Paiement créé |

| 400 | Données invalides |

| 405 | Méthode non autorisée |

| 413 | Données trop volumineuses |

| 415 | Type de contenu incorrect |

| 429 | Trop de demandes |



\## 7. Webhook de paiement



\*\*Endpoint :\*\* `/api/webhook/payment/`



\*\*Méthode :\*\* POST



Le webhook permet de recevoir une notification concernant le résultat d'un paiement.



Il utilise une signature HMAC SHA-256 pour vérifier l'authenticité de la notification.



\### Paramètres JSON



| Champ | Type | Description |

|---|---|---|

| event\_id | String | Identifiant unique de l'événement |

| transaction\_id | String | Identifiant de la transaction |

| status | String | SUCCESS ou FAILED |



\### Exemple de requête



```json

{

&#x20; "event\_id": "evt-test-001",

&#x20; "transaction\_id": "PAY-ABC123456789",

&#x20; "status": "SUCCESS"

}

```



\### En-tête de sécurité



La requête doit contenir :



```text

X-Webhook-Signature: signature\_hmac\_sha256

```



\### Calcul de la signature



Le serveur calcule la signature à partir du corps brut de la requête et du secret webhook.



Algorithme utilisé :



```python

expected\_signature = hmac.new(

&#x20;   webhook\_secret.encode('utf-8'),

&#x20;   request.body,

&#x20;   hashlib.sha256

).hexdigest()

```



La comparaison est réalisée avec `hmac.compare\_digest()`.



Le système rejette les signatures invalides.



\*\*Attention :\*\* l'émetteur du webhook doit calculer la signature avec exactement les mêmes octets du corps JSON que ceux transmis au serveur.



\### Traitement du webhook



1\. Vérification de la méthode HTTP.

2\. Récupération de la signature.

3\. Vérification de la signature HMAC.

4\. Validation des données JSON.

5\. Recherche de la transaction.

6\. Vérification de l'identifiant de l'événement.

7\. Détection des événements déjà traités.

8\. Vérification du statut actuel de la transaction.

9\. Enregistrement de l'événement.

10\. Mise à jour du statut du paiement.



\### Exemple de réponse réussie



```json

{

&#x20; "status": "success",

&#x20; "message": "Paiement mis à jour",

&#x20; "duplicate": false,

&#x20; "transaction\_id": "PAY-ABC123456789",

&#x20; "payment\_status": "SUCCESS"

}

```



\### Gestion des doublons



Lorsqu'un même événement est envoyé plusieurs fois pour la même transaction, le serveur le reconnaît et évite de traiter à nouveau la notification.



Exemple :



```json

{

&#x20; "status": "success",

&#x20; "message": "Événement déjà traité",

&#x20; "duplicate": true,

&#x20; "transaction\_status": "SUCCESS"

}

```



\### Codes HTTP



| Code | Signification |

|---|---|

| 200 | Événement traité ou doublon reconnu |

| 400 | Données invalides |

| 403 | Signature invalide |

| 404 | Transaction introuvable |

| 405 | Méthode non autorisée |

| 409 | Conflit ou transaction déjà terminée |

| 500 | Secret webhook non configuré |



\## 8. Génération du QR code



\*\*Endpoint :\*\* `/api/payment/qr/{transaction\_id}/`



\*\*Méthode prévue :\*\* GET



Cette route génère une image QR code au format PNG contenant les informations de la transaction.



\### Exemple d'URL



```text

http://127.0.0.1:8000/api/payment/qr/PAY-ABC123456789/

```



\### Contenu du QR code



Le QR code contient :



\- Le libellé du paiement.

\- L'identifiant de transaction.

\- Le montant.

\- La devise.

\- Le statut actuel.



\### Réponse



En cas de succès :



```text

Content-Type: image/png

```



Le serveur retourne directement une image PNG.



En cas de transaction inexistante :



```json

{

&#x20; "status": "error",

&#x20; "message": "Transaction introuvable"

}

```



Code HTTP : 404.



\## 9. Modèles de données



\### PaymentTransaction



Ce modèle représente une transaction de paiement.



| Champ | Type | Description |

|---|---|---|

| id | Integer | Identifiant interne |

| transaction\_id | CharField | Identifiant unique |

| amount | PositiveIntegerField | Montant |

| currency | CharField | Devise |

| status | CharField | Statut du paiement |

| created\_at | DateTimeField | Date de création |



\### Statuts disponibles



\- `PENDING` : paiement en attente.

\- `SUCCESS` : paiement réussi.

\- `FAILED` : paiement échoué.



\### PaymentWebhookEvent



Ce modèle permet de conserver une trace des événements webhook déjà reçus.



| Champ | Type | Description |

|---|---|---|

| id | Integer | Identifiant interne |

| event\_id | CharField | Identifiant unique de l'événement |

| transaction | ForeignKey | Transaction associée |

| received\_at | DateTimeField | Date de réception |



\## 10. Tests de l'API



Les tests automatisés ont été développés avec le système `TestCase` de Django.



Commande d'exécution :



```powershell

python manage.py test etudiant

```



\### Tests réalisés



| Test | Résultat |

|---|---|

| Création d'un paiement valide | Réussi |

| Rejet d'un montant invalide | Réussi |

| Rejet d'une devise non prise en charge | Réussi |

| Limitation des demandes par IP | Réussi |

| Rejet d'une signature webhook invalide | Réussi |

| Webhook valide et détection du doublon | Réussi |



\*\*Résultat obtenu : 6 tests réussis sur 6.\*\*



\## 11. Outils et technologies utilisés



\- Python : langage de programmation.

\- Django : framework backend.

\- SQLite : base de données de développement.

\- Requests : consommation d'API externe.

\- JSON : format d'échange des données.

\- HMAC SHA-256 : authentification des webhooks.

\- Postman : tests manuels des endpoints.

\- PowerShell : commandes et exécution du projet.

\- Git et GitHub : gestion du code source.



\## 12. Limites et améliorations futures



Cette application constitue une base de formation à l'intégration d'API de paiement.



Pour une mise en production, plusieurs améliorations seraient nécessaires :



1\. Intégrer les API officielles d'un fournisseur de paiement comme Wave ou Orange Money.

2\. Utiliser HTTPS et une gestion sécurisée des secrets.

3\. Mettre en place une authentification et une autorisation adaptées aux utilisateurs.

4\. Protéger l'accès aux données personnelles des étudiants.

5\. Utiliser Redis ou un cache partagé pour le rate limiting en environnement multi-processus.

6\. Utiliser PostgreSQL pour une gestion robuste des transactions concurrentes.

7\. Ajouter des tests d'intégration avec un environnement de paiement sandbox.

8\. Ajouter une documentation interactive avec OpenAPI/Swagger.

9\. Mettre en place une journalisation et une surveillance des erreurs.



\## 13. Conclusion



Ce projet m'a permis de pratiquer le développement d'API REST avec Django, la consommation d'API externes, la création de demandes de paiement, la sécurisation des webhooks avec HMAC SHA-256, la gestion des doublons, la limitation des requêtes et les tests automatisés.



Il constitue une étape importante dans mon apprentissage du développement backend et dans ma préparation aux missions d'intégration d'API et de paiement.



\---



\*\*Auteur : Ibrahima Tall\*\*

\*\*Spécialité : Développement Web et Mobile\*\*

\*\*Projet : MonProjetDjango\*\*
