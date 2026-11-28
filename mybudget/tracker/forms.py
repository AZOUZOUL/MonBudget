from django import forms
from tracker.models import Categorie, Transaction
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from .models import Profil

User = get_user_model()

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        # On liste uniquement les champs à remplir
        fields = ('libelle', 'montant', 'categorie', 'date')
        
        # C'est cette bloc qui vas securisé les données en les cachants à tous sauf au proprio
    def __init__(self, *args, **kwargs):
        # Interception de l'utilisateur connecté
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
            
        # Ajout de widgets HTML5 pour un joli rendu natif
        self.fields["date"].widget = forms.DateInput(attrs={"type": "date"})

        # Si l'utilisateur existe:
        if user:
            # Filtrer et lui donner que ce qui l'appartient
            self.fields['categorie'].queryset = Categorie.objects.filter(utilisateur=user)

class TransactionRevenuForm(TransactionForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            # Filtrage strict : Uniquement les REVENUS de l'utilisateur
            self.fields["categorie"].queryset = Categorie.objects.filter(
                utilisateur=user, type=Categorie.Type.REVENU
            )
            self.fields["categorie"].widget.attrs.update(
                {"id": "select-categorie-transaction",
                 "data-type": "REV",
                }
            )


class TransactionDepenseForm(TransactionForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            # Filtrage strict : Uniquement les DÉPENSES de l'utilisateur
            self.fields["categorie"].queryset = Categorie.objects.filter(
                utilisateur=user, type=Categorie.Type.DEPENSE
            )
            self.fields["categorie"].widget.attrs.update(
                {"id": "select-categorie-transaction",
                 "data-type": "DEP",
                }
            )



class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ('nom', 'type')

class CategorieNoTypeForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ["nom"]  # noqa: RUF012  # On ne demande que le nom à l'écran
        widgets = {  # noqa: RUF012
            "nom": forms.TextInput(
                attrs={
                    "placeholder": "Ex: Salaire, Transport, Nourriture...",
                    "class": "champ-texte",
                }
            ),
        }
class InscriptionForm(UserCreationForm):

    first_name = forms.CharField(
        label="Prénom",
        max_length=150,
        required=True
    )

    last_name = forms.CharField(
        label="Nom",
        max_length=150,
        required=True
    )

    username = forms.CharField(
        label="Nom d'utilisateur",
        max_length=150,
        required=False,
        help_text="Vous pourrez utiliser ce nom pour vous connecter."
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username")

    def clean_username(self):

        username = self.cleaned_data.get("username", "").strip()

        # Si aucun nom d'utilisateur n'est renseigné,
        # on le génère à partir du prénom et du nom.
        if not username:
            prenom = self.cleaned_data.get("first_name", "")
            nom = self.cleaned_data.get("last_name", "")

            username = slugify(
                f"{prenom} {nom}"
            ).replace("-", "_")

        else:
            username = slugify(username).replace("-", "_")

        if not username:
            username = "utilisateur"

        # Vérifier que le nom d'utilisateur est disponible.
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Ce nom d'utilisateur est déjà utilisé. Choisissez-en un autre."
            )

        return username
    
class ModificationUtilisateurForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Adresse e-mail',
        }


class ModificationProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['photo']
        labels = {
            'photo': 'Photo de profil',
        }