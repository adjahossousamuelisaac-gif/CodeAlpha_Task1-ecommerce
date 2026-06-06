# ═══════════════════════════════════════════════════════════════
# LIGNE 1-2 : IMPORTS
# ═══════════════════════════════════════════════════════════════

from django.urls import path
from . import views

# path('URL/', fonction_à_appeler, name='nom_pour_référence')


# ═══════════════════════════════════════════════════════════════
# LISTE DES ROUTES
# ═══════════════════════════════════════════════════════════════

urlpatterns = [
    # ROUTES PUBLIQUES
    path('', views.home, name='home'),
    # '' = URL racine (ex: http://127.0.0.1:8000/)
    # name='home' = permet d'utiliser {% url 'home' %} dans les templates
    
    path('products/', views.products_list, name='products_list'),
    # Affiche le catalogue : /products/
    
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    # <slug:slug> = paramètre variable nommé "slug" de type slug
    # Exemple : /product/t-shirt-blanc/ → slug = "t-shirt-blanc"
    
    # ROUTES PANIER
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    # <int:product_id> = paramètre entier
    # Exemple : /add-to-cart/5/ → product_id = 5
    
    path('cart/', views.cart_view, name='cart'),
    
    path('cart-offcanvas/', views.cart_offcanvas, name='cart_offcanvas'),
    
    path('update-cart/<int:item_id>/', views.update_cart, name='update_cart'),
    # Pour modifier quantité : formulaire POST vers cette URL
    
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # ROUTES COMMANDE
    path('checkout/', views.checkout, name='checkout'),
    
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    
    # ROUTES UTILISATEUR
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('register/', views.register_view, name='register'),
    
    path('login/', views.login_view, name='login'),
    
    path('logout/', views.logout_view, name='logout'),
]