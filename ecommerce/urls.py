# LIGNE 1-4 : Importations
from django.contrib import admin      # Interface d'administration
from django.urls import path, include # path = créer une route, include = inclure d'autres URLs
from django.conf import settings      # Nos paramètres (pour les médias)
from django.conf.urls.static import static  # Pour servir les fichiers médias

# LIGNE 6-9 : Liste des routes principales
urlpatterns = [
    path('admin/', admin.site.urls),  # L'URL /admin/ → interface admin Django
    path('', include('store.urls')),  # Toutes les autres URLs → application store
]
# Pourquoi ? Laisser admin gérer /admin/, notre app gère tout le reste

# LIGNE 11-12 : Servir les fichiers médias en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# Pourquoi ? En mode debug, Django sert lui-même les images uploadées
# En production, c'est le serveur web (Nginx/Apache) qui le fait