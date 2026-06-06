# ═══════════════════════════════════════════════════════════════
# LIGNES 1-10 : IMPORTS NÉCESSAIRES
# ═══════════════════════════════════════════════════════════════

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
# render = Affiche un template HTML (envoie la page au navigateur)
# redirect = Redirige l'utilisateur vers une autre URL
# get_object_or_404 = Cherche un objet en base, retourne 404 si non trouvé

from django.contrib.auth import login, authenticate, logout
# login = Connecte un utilisateur (crée la session)
# authenticate = Vérifie nom d'utilisateur et mot de passe
# logout = Déconnecte l'utilisateur (détruit la session)

from django.contrib.auth.decorators import login_required
# login_required = Décorateur qui force l'utilisateur à être connecté
# Si non connecté → redirige vers LOGIN_URL

from django.contrib import messages
# messages = Système de messages flash (alertes vertes/rouges)
# Exemple : "Produit ajouté au panier !" qui apparaît en haut

from django.db import transaction
# transaction = Groupe plusieurs opérations BDD en une seule
# Si une opération échoue, tout est annulé (rollback)

from .models import Product, Category, Cart, CartItem, Order, OrderItem
# Importe nos modèles pour interagir avec la base de données

from .forms import RegisterForm, LoginForm, CheckoutForm
# Importe nos formulaires (définis dans forms.py)


# ═══════════════════════════════════════════════════════════════
# VUE 1 : PAGE D'ACCUEIL
# ═══════════════════════════════════════════════════════════════

def home(request):
    """
    Cette fonction est appelée quand l'utilisateur va sur la page d'accueil (URL: "/")
    request = objet contenant toutes les infos sur la requête (utilisateur, données POST, etc.)
    """
    
    # LIGNE : Récupère les 8 premiers produits disponibles
    products = Product.objects.filter(is_available=True)[:8]
    # Product.objects = manager qui permet d'interagir avec la table Product
    # filter(is_available=True) = ne garde que les produits disponibles
    # [:8] = slice Python → prend les 8 premiers (les plus récents par défaut)
    
    # LIGNE : Récupère TOUTES les catégories
    categories = Category.objects.all()
    # all() = récupère tous les enregistrements de la table
    
    # LIGNE : Envoie les données au template home.html
    return render(request, 'home.html', {
        'products': products,      # Les produits seront accessibles dans le template via {{ products }}
        'categories': categories   # Les catégories via {{ categories }}
    })
    # render = prend le template, l'enrichit avec les données, et renvoie le HTML final


# ═══════════════════════════════════════════════════════════════
# VUE 2 : PAGE DÉTAIL D'UN PRODUIT
# ═══════════════════════════════════════════════════════════════

def product_detail(request, slug):
    """
    Affiche la page d'un produit spécifique
    slug = paramètre récupéré de l'URL (ex: /product/t-shirt-blanc/)
    """
    
    # LIGNE : Cherche le produit dont le slug correspond
    product = get_object_or_404(Product, slug=slug, is_available=True)
    # get_object_or_404 = soit trouve le produit, soit renvoie une page 404
    # Les conditions : slug égal à celui de l'URL ET produit disponible
    
    # LIGNE : Affiche la page détail avec le produit
    return render(request, 'product_detail.html', {'product': product})


# ═══════════════════════════════════════════════════════════════
# VUE 3 : AJOUTER AU PANIER
# ═══════════════════════════════════════════════════════════════

@login_required  # ⚠️ L'utilisateur DOIT être connecté pour utiliser cette fonction
def add_to_cart(request, product_id):
    """
    Ajoute un produit au panier de l'utilisateur connecté
    product_id = ID du produit à ajouter
    """
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, product=product)
    
    # Lecture de la quantité passée en paramètre GET (correction du bug)
    quantity = int(request.GET.get('quantity', 1))
    if item_created:
        cart_item.quantity = quantity
    else:
        # Si déjà présent, on incrémente de la quantité demandée
        cart_item.quantity += quantity
    
    # Limiter la quantité au stock disponible
    if cart_item.quantity > product.stock:
        cart_item.quantity = product.stock
        
    cart_item.save()
    
    # Support AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1':
        return JsonResponse({
            'success': True,
            'message': f'{product.name} ajouté au panier !',
            'cart_item_count': cart.get_total_items(),
            'cart_total': float(cart.get_total_price()),
        })
        
    messages.success(request, f'{product.name} ajouté au panier !')
    return redirect('cart')


# ═══════════════════════════════════════════════════════════════
# VUE 4 : AFFICHER LE PANIER
# ═══════════════════════════════════════════════════════════════

@login_required
def cart_view(request):
    """
    Affiche le contenu du panier de l'utilisateur
    """
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart.html', {'cart': cart})


# ═══════════════════════════════════════════════════════════════
# VUE 5 : MODIFIER LA QUANTITÉ D'UN ARTICLE
# ═══════════════════════════════════════════════════════════════

@login_required
def update_cart(request, item_id):
    """
    Met à jour la quantité d'un article dans le panier
    item_id = ID de l'article du panier (CartItem) à modifier
    """
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    if request.method == 'POST':
        import json
        # Si JSON, parser le corps, sinon lire POST
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body)
                quantity = int(data.get('quantity', 1))
            except json.JSONDecodeError:
                quantity = 1
        else:
            quantity = int(request.POST.get('quantity', 1))
        
        # Limiter au stock disponible
        if quantity > cart_item.product.stock:
            quantity = cart_item.product.stock
            
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            item_total = float(cart_item.get_total_price())
            item_deleted = False
        else:
            cart_item.delete()
            item_total = 0
            item_deleted = True
            
        cart = cart_item.cart
        
        # Support AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1' or request.content_type == 'application/json':
            return JsonResponse({
                'success': True,
                'cart_item_count': cart.get_total_items(),
                'cart_total': float(cart.get_total_price()),
                'item_total': item_total,
                'item_deleted': item_deleted,
                'stock_limit_reached': quantity == cart_item.product.stock if not item_deleted else False
            })
            
    return redirect('cart')


# ═══════════════════════════════════════════════════════════════
# VUE 6 : SUPPRIMER UN ARTICLE DU PANIER
# ═══════════════════════════════════════════════════════════════

@login_required
def remove_from_cart(request, item_id):
    """
    Supprime complètement un article du panier
    """
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart = cart_item.cart
    cart_item.delete()
    
    # Support AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1':
        return JsonResponse({
            'success': True,
            'message': 'Article supprimé du panier !',
            'cart_item_count': cart.get_total_items(),
            'cart_total': float(cart.get_total_price()),
        })
        
    messages.success(request, 'Article supprimé du panier !')
    return redirect('cart')


# ═══════════════════════════════════════════════════════════════
# VUE 6.5 : CONTENU DU PANIER LATÉRAL (AJAX ONLY)
# ═══════════════════════════════════════════════════════════════

@login_required
def cart_offcanvas(request):
    """
    Rend le template partiel contenant les articles du panier
    pour l'afficher dans le volet latéral (offcanvas)
    """
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'partials/cart_offcanvas_content.html', {'cart': cart})


# ═══════════════════════════════════════════════════════════════
# VUE 7 : VALIDER LA COMMANDE (CHECKOUT)
# ═══════════════════════════════════════════════════════════════

@login_required
@transaction.atomic  # ⚠️ Décorateur transactionnel = tout ou rien
def checkout(request):
    """
    Processus de validation de commande
    Si une erreur arrive, aucune modification n'est sauvegardée
    """
    
    # ÉTAPE 1 : Récupérer le panier
    cart = get_object_or_404(Cart, user=request.user)
    
    # ÉTAPE 2 : Vérifier que le panier n'est pas vide
    if cart.items.count() == 0:
        # Si panier vide, message d'avertissement
        messages.warning(request, 'Votre panier est vide !')
        return redirect('cart')
    
    # ÉTAPE 3 : Traitement du formulaire
    if request.method == 'POST':
        # Formulaire soumis → on crée la commande
        form = CheckoutForm(request.POST)
        
        if form.is_valid():
            # formulaire valide → on crée la commande
            # is_valid() vérifie que tous les champs obligatoires sont remplis
            
            # ÉTAPE 3a : Créer la commande (Order)
            order = Order.objects.create(
                user=request.user,
                full_name=form.cleaned_data['full_name'],  # cleaned_data = données validées
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                postal_code=form.cleaned_data['postal_code'],
                total_amount=cart.get_total_price()  # méthode calculant le total
            )
            
            # ÉTAPE 3b : Pour chaque article dans le panier, créer un OrderItem
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price  # Sauvegarde le prix actuel
                )
                
                # ÉTAPE 3c : Réduire le stock
                item.product.stock -= item.quantity
                item.product.save()  # Sauvegarde le nouveau stock
            
            # ÉTAPE 3d : Vider le panier
            cart.items.all().delete()  # Supprime tous les CartItem du panier
            
            # ÉTAPE 3e : Message de succès
            messages.success(request, 'Votre commande a été passée avec succès !')
            
            # ÉTAPE 3f : Rediriger vers la page de confirmation
            return redirect('order_confirmation', order_id=order.id)
    
    else:
        # GET (premier affichage) → formulaire vide avec pré-remplissage
        form = CheckoutForm(initial={
            'email': request.user.email,
            'full_name': request.user.get_full_name()  # Si l'utilisateur a un nom
        })
        # initial = valeurs par défaut dans le formulaire
    
    # ÉTAPE 4 : Afficher le formulaire (GET ou POST invalide)
    return render(request, 'checkout.html', {
        'form': form,
        'cart': cart
    })


# ═══════════════════════════════════════════════════════════════
# VUE 8 : PAGE DE CONFIRMATION DE COMMANDE
# ═══════════════════════════════════════════════════════════════

@login_required
def order_confirmation(request, order_id):
    """
    Affiche les détails d'une commande après validation
    order_id = ID de la commande à afficher
    """
    
    # LIGNE : Récupère la commande ET vérifie qu'elle appartient à l'utilisateur
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # LIGNE : Affiche la confirmation
    return render(request, 'order_confirmation.html', {'order': order})


# ═══════════════════════════════════════════════════════════════
# VUE 9 : TABLEAU DE BORD UTILISATEUR
# ═══════════════════════════════════════════════════════════════

@login_required
def dashboard(request):
    """
    Affiche l'historique des commandes de l'utilisateur
    """
    
    # LIGNE : Toutes les commandes de l'utilisateur, triées de la plus récente à la plus ancienne
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    # filter(user=request.user) = uniquement les commandes de cet utilisateur
    # order_by('-created_at') = tri par date, - = ordre décroissant (plus récente d'abord)
    
    # LIGNE : Affiche le dashboard
    return render(request, 'dashboard.html', {'orders': orders})


# ═══════════════════════════════════════════════════════════════
# VUE 10 : INSCRIPTION
# ═══════════════════════════════════════════════════════════════

def register_view(request):
    """
    Permet à un nouvel utilisateur de créer un compte
    """
    
    if request.method == 'POST':
        # Formulaire soumis
        form = RegisterForm(request.POST)
        
        if form.is_valid():
            # Formulaire valide → créer l'utilisateur
            user = form.save()  # save() enregistre en base et retourne l'utilisateur
            
            # Connexion automatique après inscription
            login(request, user)
            
            # Message de bienvenue
            messages.success(request, 'Inscription réussie ! Bienvenue !')
            
            # Redirection vers l'accueil
            return redirect('home')
    else:
        # Premier affichage → formulaire vide
        form = RegisterForm()
    
    return render(request, 'register.html', {'form': form})


# ═══════════════════════════════════════════════════════════════
# VUE 11 : CONNEXION
# ═══════════════════════════════════════════════════════════════

def login_view(request):
    """
    Connecte un utilisateur existant
    """
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        # LoginForm est un AuthenticationForm qui prend request en premier paramètre
        
        if form.is_valid():
            # Vérification réussie → récupérer les infos
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            # Authentifier l'utilisateur
            user = authenticate(username=username, password=password)
            
            if user is not None:
                # Connexion
                login(request, user)
                messages.success(request, f'Bonjour {username} !')
                return redirect('home')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


# ═══════════════════════════════════════════════════════════════
# VUE 12 : DÉCONNEXION
# ═══════════════════════════════════════════════════════════════

def logout_view(request):
    """
    Déconnecte l'utilisateur
    """
    
    # LIGNE : Déconnexion
    logout(request)
    
    # LIGNE : Message d'information
    messages.info(request, 'Vous êtes déconnecté.')
    
    # LIGNE : Retour à l'accueil
    return redirect('home')


# ═══════════════════════════════════════════════════════════════
# VUE 13 : LISTE DES PRODUITS (CATALOGUE)
# ═══════════════════════════════════════════════════════════════

def products_list(request):
    """
    Affiche tous les produits avec possibilité de filtrer par catégorie et genre
    """
    
    # ÉTAPE 1 : Tous les produits disponibles
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    
    # ÉTAPE 2 : Vérifier si un filtre catégorie est présent dans l'URL
    category_slug = request.GET.get('category')
    # request.GET = dictionnaire avec les paramètres de l'URL
    # Exemple : /products/?category=t-shirts → request.GET['category'] = 't-shirts'
    
    if category_slug:
        # Si un filtre est présent, ne garder que les produits de cette catégorie
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    
    # ÉTAPE 3 : Filtrer par genre si présent dans l'URL
    gender_filter = request.GET.get('gender', '')
    valid_genders = ['M', 'F', 'E']
    if gender_filter and gender_filter in valid_genders:
        products = products.filter(gender=gender_filter)
    
    # ÉTAPE 4 : Recherche textuelle (nom ou marque)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        from django.db.models import Q
        products = products.filter(
            Q(name__icontains=search_query) | Q(brand__icontains=search_query)
        )
    
    # ÉTAPE 5 : Afficher le catalogue
    return render(request, 'products_list.html', {
        'products': products,
        'categories': categories,
        'current_gender': gender_filter,
        'search_query': search_query,
    })