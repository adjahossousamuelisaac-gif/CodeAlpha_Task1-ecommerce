# ═══════════════════════════════════════════════════════════════
# CONTEXT PROCESSOR : COMPTEUR DU PANIER
# ═══════════════════════════════════════════════════════════════

from .models import Cart

def cart_item_count(request):
    """
    Cette fonction est appelée automatiquement pour chaque page
    Elle ajoute 'cart_item_count' à tous les templates
    """
    
    # LIGNE : Vérifier si l'utilisateur est connecté
    if request.user.is_authenticated:
        # Si connecté, récupérer ou créer son panier
        cart, created = Cart.objects.get_or_create(user=request.user)
        # Retourner le nombre d'articles (total quantités)
        return {'cart_item_count': cart.get_total_items()}
    
    # LIGNE : Si non connecté, panier vide
    return {'cart_item_count': 0}
    # Ceci rend la variable disponible PARTOUT
    # Dans un template : {{ cart_item_count }} affiche le nombre
    # Utilisé dans base.html pour le badge du panier