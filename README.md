 MonProjetDjango - Gestion des Étudiants

Description

MonProjetDjango est une application web développée avec **Python** et **Django** permettant de gérer les informations des étudiants. Cette application implémente les opérations **CRUD** (Create, Read, Update, Delete).

 Fonctionnalités

- Ajouter un étudiant
- Afficher la liste des étudiants
- Modifier les informations d'un étudiant
- Supprimer un étudiant
- Stockage des données avec SQLite
- Interface réalisée avec Bootstrap

 Technologies utilisées

- Python 3
- Django
- SQLite
- HTML5
- CSS3
- Bootstrap
- Git & GitHub

 Structure du projet

```
MonProjetDjango/
│
├── Documentation/
│   ├── Documentation_Projet_Django_Gestion_Etudiants.docx
│   ├── Documentation_Installation_Python_Django_CLI.docx
│   └── Captures/
│
├── etudiant/
├── MonProjetDjango/
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

 Installation

 1. Cloner le dépôt

```bash
git clone https://github.com/ibrahima-tall/MonProjetDjango.git
```

 2. Accéder au projet

```bash
cd MonProjetDjango
```

 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

 4. Appliquer les migrations

```bash
python manage.py migrate
```

 5. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrir ensuite :

```
http://127.0.0.1:8000/
```

 Captures d'écran

Les captures d'écran se trouvent dans :

```
Documentation/Captures/
```

- Accueil
- Ajout d'un étudiant
- Modification
- Suppression

 Documentation

La documentation complète est disponible dans le dossier **Documentation**.

 Auteur

**Ibrahima Tall**

Étudiant en Développement Web & Mobile

ISEP Thiès

 Licence

Projet académique réalisé dans le cadre d'un apprentissage de Django.