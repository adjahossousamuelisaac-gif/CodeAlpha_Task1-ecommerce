# ═══════════════════════════════════════════════════════════════
# IMPORTS
# ═══════════════════════════════════════════════════════════════

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User


# ═══════════════════════════════════════════════════════════════
# FORMULAIRE D'INSCRIPTION
# ═══════════════════════════════════════════════════════════════

class RegisterForm(UserCreationForm):
    """
    Formulaire pour créer un nouveau compte utilisateur
    Hérite de UserCreationForm (formulaire Django par défaut)
    """
    
    # LIGNE : Champ email (obligatoire)
    email = forms.EmailField(required=True)
    # EmailField = vérifie que le format est un email valide
    
    # LIGNE : Prénom (obligatoire)
    first_name = forms.CharField(max_length=100, required=True)
    
    # LIGNE : Nom (obligatoire)
    last_name = forms.CharField(max_length=100, required=True)
    # CharField = champ texte simple
    
    class Meta:
        # Meta = configuration du formulaire
        model = User  # Ce formulaire est lié au modèle User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        # Champs à inclure dans l'ordre d'affichage


# ═══════════════════════════════════════════════════════════════
# FORMULAIRE DE CONNEXION
# ═══════════════════════════════════════════════════════════════

class LoginForm(AuthenticationForm):
    """
    Formulaire pour connecter un utilisateur existant
    Hérite de AuthenticationForm (formulaire Django par défaut)
    """
    
    # LIGNE : Personnalisation des champs avec des classes CSS (Bootstrap)
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    # widget = comment afficher le champ
    # TextInput = champ texte standard
    # PasswordInput = masque les caractères (••••••)
    # attrs = attributs HTML ajoutés (class pour le style Bootstrap)


# ═══════════════════════════════════════════════════════════════
# FORMULAIRE DE COMMANDE (CHECKOUT)
# ═══════════════════════════════════════════════════════════════

class CheckoutForm(forms.Form):
    """
    Formulaire pour récolter les informations de livraison
    Ce formulaire n'est lié à AUCUN modèle (forms.Form, pas ModelForm)
    """
    
    # LIGNE : Nom complet du destinataire
    full_name = forms.CharField(max_length=200, required=True)
    
    # LIGNE : Email (pour confirmation)
    email = forms.EmailField(required=True)
    
    # LIGNE : Téléphone (livraison)
    phone = forms.CharField(max_length=20, required=True)
    
    # LIGNE : Adresse
    address = forms.CharField(widget=forms.Textarea, required=True)
    # Textarea = champ de texte multiligne (plus grand)
    
    # LIGNE : Ville
    city = forms.CharField(max_length=100, required=True)
    
    # LIGNE : Code postal
    postal_code = forms.CharField(max_length=20, required=True)