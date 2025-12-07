# APK Dépense - Backend Django

Backend Django pour la gestion des dépenses et des utilisateurs avec des rôles par poste (Commercial, CA, Prod).

## Fonctionnalités

- **Modèle utilisateur personnalisé** : Prenom, Nom, Pseudo (unique), Email (unique), Agence, Poste, Photo
- **Gestion des agences** : Créer et gérer les agences avec statistiques
- **Types de prestations** : Gestion multi-select des types de prestation par utilisateur
- **Authentification** : Connexion/Inscription avec mot de passe par défaut "groupeparera*25"
- **Admin Django enrichi** : Gestion complète des utilisateurs, agences et prestations
- **API Django REST Framework** : Endpoints pour utilisateurs et agences
- **Templates responsifs** : Connexion, profil, modification de profil, tableau de bord par rôle

## Installation

### Prérequis
- Python 3.10+
- pip et virtualenv

### Setup

```bash
# Cloner le repo
git clone https://github.com/YOUR_USERNAME/APK_Depense.git
cd APK_Depense/backend

# Créer et activer l'environnement virtuel
python -m venv env
.\env\Scripts\Activate.ps1  # Windows PowerShell
source env/bin/activate     # Linux/Mac

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py makemigrations
python manage.py migrate

# Créer un superuser (admin)
python manage.py createsuperuser

# Lancer le serveur
python manage.py runserver
```

Le site est accessible sur `http://localhost:8000/api/connexion/`

## Structure

```
backend/
├── api/                     # App principale
│   ├── models.py            # Modèles (User, Agency, PrestationType)
│   ├── serializers.py       # Serializers DRF
│   ├── views.py             # Vues (authentification, profil, dashboard)
│   ├── urls.py              # Routes
│   ├── admin.py             # Admin Django personnalisé
│   ├── templates/           # Templates Django
│   │   ├── api/             # Pages d'auth et profil
│   │   └── poste/           # Templates par rôle (base, commercial, ca, prod)
│   └── migrations/          # Migrations base de données
├── backend/
│   ├── settings.py          # Configuration Django
│   ├── urls.py              # Routes principales
│   └── wsgi.py              # WSGI production
└── manage.py                # Utilitaire Django

```

## Configuration

### Utilisateurs par défaut
- Mot de passe par défaut : `groupeparera*25`
- Les nouveaux utilisateurs sont créés **inactifs** et doivent être validés par l'admin

### Variables d'environnement
Créez un fichier `.env` si nécessaire (actuellement utilise defaults SQLite)

```
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///db.sqlite3
```

## API Endpoints

- `GET/POST /api/users/` - Liste et création d'utilisateurs
- `GET/POST /api/agencies/` - Liste et création d'agences
- `POST /api/connexion/` - Authentification
- `GET /api/profil/` - Profil utilisateur
- `POST /api/modifier-profil/` - Modifier le profil
- `GET /api/dashboard/` - Tableau de bord (par rôle)
- `GET /api/switch/` - Voir et filtrer les utilisateurs
- `GET /api/agencies/` - Liste des agences avec statistiques

## Admin Django

Accédez à `/admin/` avec un compte superuser pour :
- Gérer les utilisateurs et leurs prestations
- Créer et modifier les agences
- Ajouter les types de prestations
- Valider les nouvelles inscriptions

## Rôles utilisateur (Poste)

- **Commercial** : Tableau de bord commercial
- **CA** : Tableau de bord CA
- **Prod** : Tableau de bord production

Chaque rôle a son propre template accessible après authentification.

## Développement

Le projet utilise :
- **Django 5.2** pour le backend
- **Django REST Framework** pour les APIs
- **Bootstrap 5** pour les templates
- **SQLite** comme base de données (développement)

## Déploiement

Pour la production :
1. Définir `DEBUG=False` dans `settings.py`
2. Configurer une vraie base de données (PostgreSQL recommandé)
3. Collecter les fichiers statiques : `python manage.py collectstatic`
4. Utiliser un serveur WSGI (Gunicorn, uWSGI)

## License

MIT

## Contact

Pour toute question ou contribution, veuillez ouvrir une issue sur le repo GitHub.
