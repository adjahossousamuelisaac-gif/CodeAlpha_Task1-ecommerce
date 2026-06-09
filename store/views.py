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

from decimal import Decimal
from django.db.models import Count, Min, Max


# Donnees editoriales ajoutees pour reproduire les maquettes MY SHOP lorsque
# la base locale ne contient pas encore les produits premium attendus.
DEMO_CATEGORIES = [
    {'name': 'Vetements', 'slug': 'vetements', 'count': 842, 'icon': 'fa-person-dress'},
    {'name': 'Chaussures', 'slug': 'chaussures', 'count': 364, 'icon': 'fa-shoe-prints'},
    {'name': 'Accessoires', 'slug': 'accessoires', 'count': 519, 'icon': 'fa-bag-shopping'},
]

DEMO_PRODUCTS = [
    {'id': 101, 'slug': 'manteau-cachemire-ceinture', 'brand': 'Maison Elite', 'name': 'Manteau Cachemire Ceinture', 'price': 289, 'old_price': '', 'category': 'Vetements', 'badge': 'NOUVEAU', 'discount': '', 'rating': 47, 'color': 'cream', 'icon': 'fa-shirt'},
    {'id': 102, 'slug': 'escarpins-suede-dore', 'brand': 'Vogue Parisian', 'name': 'Escarpins Suede Dore', 'price': 119, 'old_price': 169, 'category': 'Chaussures', 'badge': '', 'discount': '-30%', 'rating': 32, 'color': 'sand', 'icon': 'fa-shoe-prints'},
    {'id': 103, 'slug': 'sac-cuir-grain-matelasse', 'brand': 'Atelier Luxe', 'name': 'Sac Cuir Grain Matelasse', 'price': 349, 'old_price': '', 'category': 'Accessoires', 'badge': '', 'discount': '', 'rating': 88, 'color': 'sky', 'icon': 'fa-bag-shopping'},
    {'id': 104, 'slug': 'echarpe-laine-merinos-xl', 'brand': 'Nord Cashmere', 'name': 'Echarpe Laine Merinos XL', 'price': 89, 'old_price': '', 'category': 'Accessoires', 'badge': 'EXCLUSIF', 'discount': '', 'rating': 21, 'color': 'lilac', 'icon': 'fa-mitten'},
    {'id': 105, 'slug': 'chapeau-panama-naturel', 'brand': 'Studio Blanc', 'name': 'Chapeau Panama Naturel', 'price': 67, 'old_price': '', 'category': 'Accessoires', 'badge': '', 'discount': '', 'rating': 15, 'color': 'mint', 'icon': 'fa-hat-cowboy'},
    {'id': 106, 'slug': 'bracelet-or-18k-jonc', 'brand': 'Maison Elite', 'name': 'Bracelet Or 18K Jonc', 'price': 159, 'old_price': 199, 'category': 'Bijoux', 'badge': '', 'discount': '-20%', 'rating': 63, 'color': 'gold', 'icon': 'fa-gem'},
]


def _format_eur(value):
    """Formate un montant comme dans les maquettes, avec virgule si besoin."""
    value = Decimal(value)
    if value == value.to_integral():
        return f"{int(value)}€"
    return f"{value:,.2f}€".replace(",", " ").replace(".", ",")


def _demo_cart_summary():
    """Panier de reference affiche sur la fiche produit quand aucun panier reel n'existe."""
    subtotal = Decimal('816.00')
    discount = Decimal('81.60')
    return {
        'items': [
            {'brand': 'Maison Elite', 'name': 'Manteau Cachemire Ceinture', 'meta': 'Taille M - Bleu marine', 'qty': 1, 'price': 289, 'icon': 'fa-shirt', 'color': 'cream'},
            {'brand': 'Atelier Luxe', 'name': 'Sac Cuir Grain Matelasse', 'meta': 'Coloris Ivoire - Taille unique', 'qty': 1, 'price': 349, 'icon': 'fa-bag-shopping', 'color': 'sky'},
            {'brand': 'Nord Cashmere', 'name': 'Echarpe Laine Merinos XL', 'meta': 'Coloris Ecru - 200 x 70 cm', 'qty': 2, 'price': 178, 'icon': 'fa-mitten', 'color': 'mint'},
        ],
        'item_count': 4,
        'subtotal': subtotal,
        'subtotal_display': _format_eur(subtotal),
        'discount': discount,
        'discount_display': '-' + _format_eur(discount),
        'total': subtotal - discount,
        'total_display': _format_eur(subtotal - discount),
        'promo_code': 'BIENVENUE10',
    }


def _cart_summary_from_cart(cart):
    """Calcule sous-total, remise BIENVENUE10 et total TTC pour les paniers Django."""
    subtotal = Decimal(cart.get_total_price())
    discount = (subtotal * Decimal('0.10')).quantize(Decimal('0.01')) if subtotal else Decimal('0.00')
    return {
        'items': cart.items.select_related('product'),
        'item_count': cart.get_total_items(),
        'subtotal': subtotal,
        'subtotal_display': _format_eur(subtotal),
        'discount': discount,
        'discount_display': '-' + _format_eur(discount),
        'total': subtotal - discount,
        'total_display': _format_eur(subtotal - discount),
        'promo_code': 'BIENVENUE10',
    }


# ═══════════════════════════════════════════════════════════════
# VUE 1 : PAGE D'ACCUEIL
# ═══════════════════════════════════════════════════════════════

def home(request):
    """
    Cette fonction est appelée quand l'utilisateur va sur la page d'accueil (URL: "/")
    request = objet contenant toutes les infos sur la requête (utilisateur, données POST, etc.)
    """
    products = Product.objects.filter(is_available=True)[:8]
    categories = Category.objects.all()
    use_demo = not products.exists()

    # Contexte MY SHOP : reprend les volumes et la selection visibles sur la maquette.
    return render(request, 'home.html', {
        'products': DEMO_PRODUCTS[:4] if use_demo else products,
        'categories': DEMO_CATEGORIES if use_demo else categories,
        'use_demo': use_demo,
    })


# ═══════════════════════════════════════════════════════════════
# VUE 2 : PAGE DÉTAIL D'UN PRODUIT
# ═══════════════════════════════════════════════════════════════

def product_detail(request, slug):
    """
    Affiche la page d'un produit spécifique
    slug = paramètre récupéré de l'URL (ex: /product/t-shirt-blanc/)
    """
    product = Product.objects.filter(slug=slug, is_available=True).first()
    use_demo = product is None

    if use_demo:
        product = next((item for item in DEMO_PRODUCTS if item['slug'] == slug), DEMO_PRODUCTS[0])

    cart_summary = _demo_cart_summary()
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        if cart.items.exists():
            cart_summary = _cart_summary_from_cart(cart)

    # Le panier lateral et les selections couleur/taille sont passes au template.
    return render(request, 'product_detail.html', {
        'product': product,
        'use_demo': use_demo,
        'cart_summary': cart_summary,
        'colors': ['navy', 'beige', 'green', 'red', 'gray'],
        'sizes': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
    })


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
    return render(request, 'cart.html', {
        'cart': cart,
        # Totaux MY SHOP : sous-total, code BIENVENUE10 et total TTC.
        'cart_summary': _cart_summary_from_cart(cart),
    })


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
                total_amount=_cart_summary_from_cart(cart)['total']  # total TTC apres remise BIENVENUE10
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
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()

    if products.exists() and category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    gender_filter = request.GET.get('gender', '')
    valid_genders = ['M', 'F', 'E']
    if gender_filter and gender_filter in valid_genders:
        products = products.filter(gender=gender_filter)

    if search_query:
        from django.db.models import Q
        products = products.filter(
            Q(name__icontains=search_query) | Q(brand__icontains=search_query)
        )

    use_demo = not Product.objects.filter(is_available=True).exists()
    product_data = DEMO_PRODUCTS if use_demo else products
    category_data = [
        {'name': category.name, 'slug': category.slug, 'count': category.products.count()}
        for category in categories
    ] if not use_demo else [
        {'name': 'Vetements', 'slug': 'vetements', 'count': 842},
        {'name': 'Chaussures', 'slug': 'chaussures', 'count': 364},
        {'name': 'Accessoires', 'slug': 'accessoires', 'count': 519},
        {'name': 'Bijoux', 'slug': 'bijoux', 'count': 128},
        {'name': 'Sacs', 'slug': 'sacs', 'count': 214},
    ]

    # Filtres lateraux MY SHOP : valeurs fixes de la maquette et stats BDD si presentes.
    return render(request, 'products_list.html', {
        'products': product_data,
        'categories': category_data,
        'current_gender': gender_filter,
        'search_query': search_query,
        'use_demo': use_demo,
        'total_articles': '1 725',
        'sizes': ['XS', 'S', 'M', 'L', 'XL', 'XXL', '36', '38', '40', '42'],
        'brands': [
            {'name': 'Maison Elite', 'count': 94},
            {'name': 'Atelier Luxe', 'count': 67},
            {'name': 'Vogue Parisian', 'count': 51},
            {'name': 'Nord Cashmere', 'count': 38},
            {'name': 'Studio Blanc', 'count': 29},
        ],
    })
