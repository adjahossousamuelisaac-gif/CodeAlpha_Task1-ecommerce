# LIGNE 1-3 : Importations
from django.db import models  # Les modèles Django (champs, relations)
from django.contrib.auth.models import User  # Le modèle utilisateur de Django
from django.utils import timezone  # Pour les dates/heures

# ═══════════════════════════════════════════════════════════════
# MODÈLE CATEGORIE (table des catégories de produits)
# ═══════════════════════════════════════════════════════════════

class Category(models.Model):
    # LIGNE : Un champ texte (max 100 caractères)
    name = models.CharField(max_length=100)
    # Pourquoi ? Pour stocker le nom lisible par l'humain, ex: "T-shirts", "Robes"
    
    # LIGNE : Slug (version URL-friendly du nom)
    slug = models.SlugField(unique=True)
    # Pourquoi ? Transformer "T-shirts" en "t-shirts" pour les URLs
    # Exemple : /category/t-shirts/ au lieu de /category/T-shirts/
    # unique=True empêche les doublons
    
    # LIGNE : Description (texte long, optionnel)
    description = models.TextField(blank=True)
    # Pourquoi ? Pour décrire la catégorie (affiché sur la page catégorie)
    # blank=True = peut être vide
    
    # LIGNE : Date de création (auto-remplie)
    created_at = models.DateTimeField(auto_now_add=True)
    # Pourquoi ? auto_now_add = set la date UNE SEULE FOIS à la création
    
    # LIGNE : Méthode d'affichage (utilisée dans admin et shell)
    def __str__(self):
        return self.name
    # Pourquoi ? Sans ça, l'admin afficherait "Category object (1)"


# ═══════════════════════════════════════════════════════════════
# MODÈLE PRODUIT (table des produits)
# ═══════════════════════════════════════════════════════════════

class Product(models.Model):
    # LIGNE : Nom du produit
    name = models.CharField(max_length=200)
    # Pourquoi ? "T-shirt blanc basique", "Robe fleurie", etc.
    
    # LIGNE : Slug pour URL (ex: "t-shirt-blanc-basique")
    slug = models.SlugField(unique=True)
    # Pourquoi : URL propre et lisible, aussi pour le SEO
    
    # LIGNE : Description détaillée
    description = models.TextField()
    # Pourquoi : blank=False par défaut = obligatoire
    
    # LIGNE : Prix (Decimal pour éviter erreurs d'arrondi)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Pourquoi : Decimal gère mieux les centimes que Float
    # max_digits=10 = max 10 chiffres au total, decimal_places=2 = 2 décimales
    
    # LIGNE : Relation avec catégorie (clé étrangère)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    # Pourquoi : Chaque produit appartient à une catégorie
    # on_delete=CASCADE : si catégorie supprimée, supprime aussi les produits
    # related_name='products' : permet category.products.all() pour lister les produits
    
    # LIGNE : Marque du vêtement
    brand = models.CharField(max_length=100, blank=True, null=True)
    # Pourquoi : Pour afficher "Nike", "Zara", "H&M" sur la fiche produit
    # blank=True = formulaire peut laisser vide, null=True = base peut être NULL
    
    # LIGNE : Matière (coton, polyester, etc.)
    material = models.CharField(max_length=100, blank=True, null=True)
    # Pourquoi : Les clients veulent savoir la composition
    
    # LIGNE : Sexe (Homme/Femme/Enfant)
    gender = models.CharField(max_length=20, choices=[
        ('M', 'Homme'),
        ('F', 'Femme'),
        ('E', 'Enfant'),
    ], default='M')
    # Pourquoi : Permet de filtrer par genre
    # choices = liste de tuples (valeur_bdd, valeur_affichée)
    
    # LIGNE : Image principale du produit
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    # Champs MY SHOP geres depuis l'admin : badges, selection accueil et variantes.
    old_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    badge = models.CharField(max_length=20, choices=[
        ('', 'Aucun'),
        ('NOUVEAU', 'Nouveau'),
        ('EXCLUSIF', 'Exclusif'),
        ('SOLDE', 'Solde'),
    ], blank=True, default='')
    color = models.CharField(max_length=40, blank=True, default='navy')
    available_sizes = models.CharField(max_length=120, blank=True, default='XS,S,M,L,XL')
    featured = models.BooleanField(default=False)
    home_selection = models.BooleanField(default=False)
    # Pourquoi : upload_to indique le dossier dans media/ où sauvegarder
    # blank=True = peut être vide dans formulaire
    # null=True = peut être NULL en base
    
    # LIGNE : Stock disponible
    stock = models.IntegerField(default=0)
    # Pourquoi : default=0 = par défaut en rupture
    
    # LIGNE : Disponibilité (peut être désactivé temporairement)
    is_available = models.BooleanField(default=True)
    # Pourquoi : Pour cacher un produit sans le supprimer
    
    # LIGNE : Date de création
    created_at = models.DateTimeField(auto_now_add=True)
    
    # LIGNE : Date de dernière modification
    updated_at = models.DateTimeField(auto_now=True)
    # Pourquoi : auto_now = met à jour à chaque sauvegarde
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('product_detail', args=[self.slug])
    # Pourquoi : Génère l'URL de la page détail du produit
    # Utile pour les liens dans l'admin


# ═══════════════════════════════════════════════════════════════
# MODÈLE PANIER (table des paniers)
# ═══════════════════════════════════════════════════════════════

class Cart(models.Model):
    # LIGNE : Relation One-to-One avec l'utilisateur
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    # Pourquoi : Un utilisateur = UN panier (pas plusieurs paniers)
    # OneToOneField = relation 1-1
    # related_name='cart' permet user.cart (et non user.cart_set)
    
    # LIGNE : Date de création
    created_at = models.DateTimeField(auto_now_add=True)
    
    # LIGNE : Date de mise à jour
    updated_at = models.DateTimeField(auto_now=True)
    
    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())
    # Pourquoi : Calcule le prix total du panier en additionnant chaque article
    
    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())
    # Pourquoi : Calcule le nombre total d'articles (quantités additionnées)


# ═══════════════════════════════════════════════════════════════
# MODÈLE ARTICLE DU PANIER (table des lignes de panier)
# ═══════════════════════════════════════════════════════════════

class CartItem(models.Model):
    # LIGNE : Quel panier contient cet article
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    # Pourquoi : ForeignKey = un panier peut avoir plusieurs articles
    # related_name='items' permet cart.items.all()
    
    # LIGNE : Quel produit a été ajouté
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    # Pourquoi : Référence vers le produit dans la table Product
    
    # LIGNE : Quantité choisie
    quantity = models.PositiveIntegerField(default=1)
    # Pourquoi : PositiveIntegerField = ne peut pas être négatif
    
    def get_total_price(self):
        return self.product.price * self.quantity
    # Pourquoi : Prix total pour CET article = prix unitaire × quantité


# ═══════════════════════════════════════════════════════════════
# MODÈLE COMMANDE (table des commandes)
# ═══════════════════════════════════════════════════════════════

class Order(models.Model):
    # LIGNE : Statuts possibles d'une commande
    STATUS_CHOICES = [
        ('pending', 'En attente'),      # Commande créée, non traitée
        ('processing', 'En traitement'), # En cours de préparation
        ('completed', 'Terminée'),      # Expédiée/livrée
        ('cancelled', 'Annulée'),       # Annulée
    ]
    
    # LIGNE : Utilisateur qui a passé la commande
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    # Pourquoi : ForeignKey = un utilisateur peut avoir plusieurs commandes
    
    # LIGNE : Nom complet du destinataire (sauvegarde au moment de la commande)
    full_name = models.CharField(max_length=200)
    # Pourquoi : On sauvegarde même si l'utilisateur change de nom plus tard
    
    # LIGNE : Email pour confirmation
    email = models.EmailField()
    
    # LIGNE : Téléphone pour livraison
    phone = models.CharField(max_length=20)
    
    # LIGNE : Adresse complète
    address = models.TextField()
    
    # LIGNE : Ville
    city = models.CharField(max_length=100)
    
    # LIGNE : Code postal
    postal_code = models.CharField(max_length=20)
    
    # LIGNE : Montant total de la commande
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    # Pourquoi : Sauvegarde le total au moment de l'achat (même si prix changent plus tard)
    
    # LIGNE : Statut actuel
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # LIGNE : Date de création
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Commande {self.id} - {self.user.username}"


# ═══════════════════════════════════════════════════════════════
# MODÈLE ARTICLE DE COMMANDE (table des lignes de commande)
# ═══════════════════════════════════════════════════════════════

class OrderItem(models.Model):
    # LIGNE : À quelle commande appartient cet article
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    
    # LIGNE : Quel produit a été commandé
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    
    # LIGNE : Quantité commandée
    quantity = models.PositiveIntegerField()
    
    # LIGNE : Prix au moment de la commande
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Pourquoi : Sauvegarde le prix (si le produit augmente plus tard, la commande conserve son prix)
    
    def get_total_price(self):
        return self.price * self.quantity
