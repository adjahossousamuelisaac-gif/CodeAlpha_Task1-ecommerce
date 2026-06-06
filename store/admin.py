from django.contrib import admin
from .models import Category, Product, Cart, CartItem, Order, OrderItem

# ═══════════════════════════════════════════════════════════════
# Configuration de l'affichage des catégories dans l'admin
# ═══════════════════════════════════════════════════════════════

class CategoryAdmin(admin.ModelAdmin):
    # LIGNE : Champs affichés dans la liste
    list_display = ('name', 'slug', 'created_at')
    # Pourquoi : Affiche nom, slug et date de création dans la liste
    
    # LIGNE : Champs cliquables pour éditer
    list_display_links = ('name',)
    # Pourquoi : Cliquer sur le nom pour éditer
    
    # LIGNE : Champ utilisé pour la recherche
    search_fields = ('name',)
    # Pourquoi : Ajoute une barre de recherche sur le nom
    
    # LIGNE : Génération automatique du slug
    prepopulated_fields = {'slug': ('name',)}
    # Pourquoi : Remplit automatiquement le slug à partir du nom

# ═══════════════════════════════════════════════════════════════
# Configuration de l'affichage des produits dans l'admin
# ═══════════════════════════════════════════════════════════════

class ProductAdmin(admin.ModelAdmin):
    # LIGNE : Champs affichés
    list_display = ('name', 'price', 'category', 'brand', 'stock', 'is_available', 'created_at')
    
    # LIGNE : Liens cliquables
    list_display_links = ('name',)
    
    # LIGNE : Filtres latéraux (filtre par ces valeurs)
    list_filter = ('category', 'is_available', 'brand', 'gender')
    # Pourquoi : Ajoute des filtres sur le côté droit
    
    # LIGNE : Champs de recherche
    search_fields = ('name', 'description', 'brand')
    
    # LIGNE : Champs éditables directement dans la liste
    list_editable = ('price', 'stock', 'is_available')
    # Pourquoi : Permet de modifier le prix/stock sans ouvrir la page d'édition
    
    # LIGNE : Génération auto du slug
    prepopulated_fields = {'slug': ('name',)}

# ═══════════════════════════════════════════════════════════════
# Éléments Inline pour les Commandes et les Paniers
# ═══════════════════════════════════════════════════════════════

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product', 'quantity', 'price', 'get_total_price')
    readonly_fields = ('get_total_price',)
    # Pourquoi : Affiche les articles d'une commande directement en tableau
    
    def get_total_price(self, obj):
        if obj.price and obj.quantity:
            return f"{obj.price * obj.quantity:.2f} €"
        return "0.00 €"
    get_total_price.short_description = "Total"


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ('product', 'quantity', 'get_total_price')
    readonly_fields = ('get_total_price',)
    # Pourquoi : Affiche les articles d'un panier en cours directement en tableau
    
    def get_total_price(self, obj):
        if obj.product and obj.quantity:
            return f"{obj.product.price * obj.quantity:.2f} €"
        return "0.00 €"
    get_total_price.short_description = "Total"


# ═══════════════════════════════════════════════════════════════
# Configuration de l'affichage des commandes dans l'admin
# ═══════════════════════════════════════════════════════════════

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('full_name', 'email', 'user__username')
    list_editable = ('status',)
    inlines = [OrderItemInline]
    # Pourquoi : Associe les lignes de commande directement à la commande principale


# ═══════════════════════════════════════════════════════════════
# Configuration de l'affichage des paniers dans l'admin
# ═══════════════════════════════════════════════════════════════

class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_total_items', 'get_total_price_display', 'updated_at')
    inlines = [CartItemInline]
    search_fields = ('user__username',)
    
    def get_total_items(self, obj):
        return obj.get_total_items()
    get_total_items.short_description = "Nombre d'articles"

    def get_total_price_display(self, obj):
        return f"{obj.get_total_price():.2f} €"
    get_total_price_display.short_description = "Prix Total"


# ═══════════════════════════════════════════════════════════════
# Enregistrement des modèles dans l'admin
# ═══════════════════════════════════════════════════════════════

admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Cart, CartAdmin)