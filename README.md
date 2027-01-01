# FoodShare Mali — Backend Django

## Présentation

FoodShare Mali est une solution numérique destinée à réduire
le gaspillage alimentaire au Mali en permettant aux commerçants
de proposer leurs surplus alimentaires sous forme de dons
ou de ventes à prix réduit.

Ce dépôt contient le serveur Django et l'API REST utilisés
par l'application mobile Flutter.

## Technologies utilisées

- Python
- Django
- Django REST Framework
- SQLite
- JWT (authentification)
- HTML et CSS
- Git et GitHub

## Fonctionnalités principales

### Espace client

- Inscription et connexion
- Consultation des aliments
- Réservation des aliments
- Suivi et annulation des réservations
- Consultation du profil des commerçants
- Signalement des aliments

### Espace commerçant

- Publication des aliments avec photo
- Modification et suppression des publications
- Gestion des disponibilités et des stocks
- Gestion des demandes de réservation
- Gestion du profil de la boutique

### Espace administrateur

- Gestion des utilisateurs
- Gestion des commerçants
- Modération des publications
- Gestion des signalements

## Installation du backend

### 1. Cloner le dépôt

```bash
git clone https://github.com/oumoudembele928-star/foodshare-mali-backend.git
cd foodshare-mali-backend
```

### 2. Créer un environnement virtuel

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet :

```dotenv
DJANGO_SECRET_KEY='votre-cle-secrete'
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,10.0.2.2
```

Générer une clé secrète personnelle avec :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Remplacer `votre-cle-secrete` par la clé générée.

### 5. Appliquer les migrations

```bash
python manage.py migrate
```

### 6. Créer un administrateur

```bash
python manage.py createsuperuser
```

### 7. Lancer le serveur

```bash
python manage.py runserver 127.0.0.1:8080
```

## Adresses locales

- Interface web : http://127.0.0.1:8080/
- API REST : http://127.0.0.1:8080/api/
- Administration Django : http://127.0.0.1:8080/admin/

## Connexion avec l'application mobile

Pour utiliser l'application Android avec le serveur local,
connecter le téléphone à l'ordinateur par USB,
activer le débogage USB et exécuter :

```bash
adb reverse tcp:8080 tcp:8080
```

Le serveur Django doit rester actif pendant l'utilisation
de l'application.

## Sécurité

La clé secrète, la base de données locale, les fichiers
utilisateurs et l'environnement virtuel sont exclus
du dépôt GitHub.

Le mode DEBUG et la connexion HTTP sont réservés
au développement local.

## Application mobile Flutter

https://github.com/oumoudembele928-star/foodshare-Mali

## Auteure

Oumou Dembélé

ISC Business School — Informatique, Réseau et Télécommunication

Année académique 2026-2027

## Utilisation de l'intelligence artificielle

ChatGPT a été utilisé comme outil d'assistance au développement,
à la correction des erreurs et à la documentation du projet.
