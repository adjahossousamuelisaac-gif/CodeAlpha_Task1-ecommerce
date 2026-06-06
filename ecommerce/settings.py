# LIGNE 1-2 : Importation des modules nécessaires
import os
from pathlib import Path
# Pourquoi ? os donne accès au système d'exploitation (pour les chemins de fichiers)
# Path est une façon moderne de manipuler les chemins (plus simple que os.path)

# LIGNE 4 : Définition du chemin racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent
# Pourquoi ? __file__ est le chemin du fichier settings.py
# resolve() donne le chemin absolu, parent.parent remonte de 2 niveaux
# Exemple : C:/Users/Lenovo/.../ecommerce/settings.py → remonte jusqu'à e_commerce/

# LIGNE 6 : Clé secrète pour la sécurité (signatures, sessions, etc.)
SECRET_KEY = 'django-insecure-votre-cle-ici'
# Pourquoi ? Django utilise cette clé pour créer des tokens CSRF, signer les sessions, etc.
# En production, il faut la cacher et ne pas la mettre dans le code

# LIGNE 8 : Mode debug (True = développement, False = production)
DEBUG = True
# Pourquoi ? True affiche les erreurs détaillées et sert les fichiers statiques
# En production, mettre False (plus sécurisé)

# LIGNE 10 : Domaines autorisés à accéder au site
ALLOWED_HOSTS = []
# Pourquoi ? Liste blanche des domaines. [] = seulement localhost en développement

# LIGNE 12-20 : Applications installées
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',      # Interface d'administration
    'django.contrib.auth',       # Système d'authentification (utilisateurs, groupes)
    'django.contrib.contenttypes', # Gère les types de contenu (nécessaire pour auth)
    'django.contrib.sessions',   # Gère les sessions utilisateur (panier, connexion)
    'django.contrib.messages',   # Système de messages flash (alertes)
    'django.contrib.staticfiles', # Gère les fichiers CSS/JS/images
    'store',                     # NOTRE APPLICATION ! À ajouter
]
# Pourquoi ? Chaque application Django a un rôle précis. Notre app "store" contient toute la logique du site.

# LIGNE 22-30 : Middleware (filtres qui s'exécutent entre requête et réponse)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',   # Sécurité (HSTS, etc.)
    'django.contrib.sessions.middleware.SessionMiddleware', # Gère les sessions
    'django.middleware.common.CommonMiddleware',       # Utilitaires généraux
    'django.middleware.csrf.CsrfViewMiddleware',       # Protection CSRF (formulaires)
    'django.contrib.auth.middleware.AuthenticationMiddleware', # Associe utilisateur aux requêtes
    'django.contrib.messages.middleware.MessageMiddleware', # Gère les messages flash
    'django.middleware.clickjacking.XFrameOptionsMiddleware', # Protection clickjacking
]
# Pourquoi ? Chaque middleware intercepte la requête pour ajouter une fonctionnalité

# LIGNE 32 : Fichier URLs principal
ROOT_URLCONF = 'ecommerce.urls'
# Pourquoi ? Indique où Django doit chercher la configuration des URLs

# LIGNE 34-46 : Configuration des templates (HTML)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates', # Moteur de templates
        'DIRS': [BASE_DIR / 'templates'],  # Dossier où chercher les templates HTML
        'APP_DIRS': True,  # Cherche aussi dans templates/ de chaque application
        'OPTIONS': {
            'context_processors': [  # Variables disponibles dans TOUS les templates
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'store.context_processors.cart_item_count',  # Notre processeur (à ajouter)
            ],
        },
    },
]
# Pourquoi ? Les context_processors injectent automatiquement des données dans tous les templates
# Exemple : cart_item_count sera dispo partout pour afficher le nombre d'articles

# LIGNE 48 : Fichier WSGI (pour les serveurs de production)
WSGI_APPLICATION = 'ecommerce.wsgi.application'
# Pourquoi ? Point d'entrée pour les serveurs comme Apache, Nginx, Gunicorn

# LIGNE 50-54 : Configuration de la base de données
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Moteur SQLite (fichier)
        'NAME': BASE_DIR / 'db.sqlite3',        # Nom du fichier base de données
    }
}
# Pourquoi ? SQLite est parfait pour le développement (sans installation serveur)

# LIGNE 56-62 : Validation des mots de passe
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
# Pourquoi ? Empêche les mots de passe trop faibles (trop court, trop commun, etc.)

# LIGNE 64-65 : Langue et fuseau horaire
LANGUAGE_CODE = 'fr-fr'   # Français
TIME_ZONE = 'Europe/Paris' # Fuseau horaire français
# Pourquoi ? Pour l'affichage des dates et traductions

# LIGNE 66-67 : Activation de la traduction et du fuseau horaire
USE_I18N = True   # Internationalisation (traductions)
USE_TZ = True     # Utiliser les fuseaux horaires

# LIGNE 69-71 : Fichiers statiques (CSS, JS, images)
STATIC_URL = '/static/'           # URL pour accéder aux fichiers statiques
STATICFILES_DIRS = [BASE_DIR / 'static']  # Dossier où chercher les fichiers statiques
# Pourquoi ? Exemple : /static/css/style.css dans le navigateur

# LIGNE 73-75 : Fichiers médias (images uploadées par les utilisateurs/admin)
MEDIA_URL = '/media/'             # URL pour accéder aux images
MEDIA_ROOT = BASE_DIR / 'media'   # Dossier où stocker les images sur le disque
# Pourquoi ? Sépare les images des produits des fichiers CSS/JS

# LIGNE 77-79 : Redirections pour l'authentification
LOGIN_URL = '/login/'            # Page où rediriger si non connecté
LOGIN_REDIRECT_URL = '/'         # Où aller après connexion réussie
LOGOUT_REDIRECT_URL = '/'        # Où aller après déconnexion

# LIGNE 81 : Clé primaire par défaut pour les modèles
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
# Pourquoi ? Django 3.2+ utilise BigAutoField (plus grand que AutoField)

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION DJANGO JAZZMIN (Interface Admin moderne)
# ═══════════════════════════════════════════════════════════════

JAZZMIN_SETTINGS = {
    # Titre de la fenêtre
    "site_title": "StyleShop Admin",
    # En-tête de la page
    "site_header": "StyleShop",
    # Marque en haut à gauche
    "site_brand": "StyleShop Administration",
    # Logo de connexion
    "welcome_sign": "Bienvenue sur l'administration de StyleShop",
    # Copyright dans le pied de page
    "copyright": "StyleShop S.A.S.",
    # Recherche globale pour les produits et commandes
    "search_model": ["store.Product", "store.Order"],
    
    # Liens du menu supérieur
    "topmenu_links": [
        {"name": "Accueil Admin", "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "Voir la boutique", "url": "/", "new_tab": True},
    ],
    
    # Liens du menu utilisateur (en haut à droite)
    "usermenu_links": [
        {"name": "Voir la boutique", "url": "/", "new_tab": True},
    ],
    
    # Menu latéral
    "show_sidebar": True,
    "navigation_expanded": True,
    "order_with_respect_to": ["store", "auth"],
    
    # Icônes FontAwesome pour les applications et modèles
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "store": "fas fa-shopping-bag",
        "store.Category": "fas fa-tags",
        "store.Product": "fas fa-tshirt",
        "store.Order": "fas fa-file-invoice-dollar",
        "store.Cart": "fas fa-shopping-cart",
        "store.CartItem": "fas fa-shopping-basket",
    },
    
    # Icônes par défaut
    "default_icon_parents": "fas fa-folder",
    "default_icon_children": "fas fa-circle",
    
    "related_modal_active": True,
    "show_ui_builder": False,
    "changeform_format": "horizontal_tabs",
}

JAZZMIN_UI_TWEAKS = {
    "theme": "darkly",
    "dark_mode_theme": "darkly",
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-dark",
    "accent": "accent-primary",
    "navbar": "navbar-dark bg-dark",
    "no_navbar_border": False,
    "navbar_double_top": False,
    "sidebar": "sidebar-dark-primary",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": True,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme_cls": "theme-darkly",
    "dark_mode_theme_cls": "theme-darkly",
}