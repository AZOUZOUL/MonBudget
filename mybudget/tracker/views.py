import random
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, DecimalField, Sum
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from tracker.forms import (
    CategorieForm,
    CategorieNoTypeForm,
    InscriptionForm,
    TransactionDepenseForm,
    TransactionForm,
    TransactionRevenuForm,
    ModificationUtilisateurForm,
    ModificationProfilForm,
)
from tracker.models import Categorie, Transaction, Profil

def inscription(request):
    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Connecter l'utilisateur automatiquement après l'inscription
            login(request, user)
            return redirect('/') # Redirige vers la page d'accueil/tableau de bord
    else:
            form = InscriptionForm()
    return render(request, 
                      'tracker/inscription.html',
                      {"form": form})

@login_required
def profil(request):

    # Récupérer ou créer le profil de l'utilisateur
    profil_utilisateur, created = Profil.objects.get_or_create(
        utilisateur=request.user
    )

    if request.method == 'POST':

        form_utilisateur = ModificationUtilisateurForm(
            request.POST,
            instance=request.user
        )

        form_profil = ModificationProfilForm(
            request.POST,
            request.FILES,
            instance=profil_utilisateur
        )

        if form_utilisateur.is_valid() and form_profil.is_valid():

            form_utilisateur.save()
            form_profil.save()

            return redirect('profil')

    else:

        form_utilisateur = ModificationUtilisateurForm(
            instance=request.user
        )

        form_profil = ModificationProfilForm(
            instance=profil_utilisateur
        )

    return render(
        request,
        'tracker/profil.html',
        {
            'form_utilisateur': form_utilisateur,
            'form_profil': form_profil,
            'profil_utilisateur': profil_utilisateur,
        }
    )

@login_required
def demander_deconnexion(request):
    return render(request,
           'tracker/demander_deconnexion.html',)


"""
    <<< Ceci est le code que je voulais utiliser pour
    créer une conexion personnaliser avant de savoir que ce n'est pas la peine
    >>>
    
    def log_in(request):
    if request.method == "POST":
        # 1. On remplit le formulaire avec les données saisies par l'utilisateur
        form = AuthenticationForm(request, data=request.POST)
        
        # 2. On vérifie si les identifiants respectent les règles de base
        if form.is_valid():
            # 3. On extrait le pseudo et le mot de passe nettoyés
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            # 4. Le module authenticate vérifie en BDD si le couple pseudo/mot de passe est correct
            user = authenticate(username, password)
            
            if user is not None:
                # 5. Si l'utilisateur existe, la fonction login crée sa session de connexion
                login(request, user)
                return redirect('/') # Redirection vers la page d'accueil
    else:
    # Si c'est un GET, on prépare un formulaire de connexion vide
        form = AuthenticationForm()

    return render(request, 
                      'tracker/login.html',
                      {'form': form})
"""
# --- Nouvelle vue du J4 ---
@login_required
def accueil(request):
    
    #======                             =======
    #          Calcul du Mois Courant
    #======                             ========
    # Détection automatique de la date du jour réelle
    maintenant = timezone.now()
    annee_actuelle = maintenant.year
    mois_actuel = maintenant.month
    # Filtrage cumulé (Cloisonnement Utilisateur J4 + Mois en cours)
    mes_transactions_actuelles = Transaction.objects.filter(
        utilisateur=request.user,
        date__year=annee_actuelle,  # Extrait uniquement l'année en cours
        date__month=mois_actuel,  # Extrait uniquement le mois en cours
    )
    
    mes_depenses_actuelles = []
    for transaction in mes_transactions_actuelles:
        if transaction.categorie.type == "DEP":
            mes_depenses_actuelles.append(transaction)
            
    mes_revenus_actuelles = []
    for transaction in mes_transactions_actuelles:
        if transaction.categorie.type == "REV":
            mes_revenus_actuelles.append(transaction)

    
    # Calculs automatiques basés uniquement sur les données du mois filtré
    entrees_actuelles = sum(transaction.montant for transaction in mes_transactions_actuelles if transaction.categorie.type == 'REV')
    depenses_actuelles = sum(transaction.montant for transaction in mes_transactions_actuelles if transaction.categorie.type == "DEP")
    solde_du_mois_actuel = entrees_actuelles - depenses_actuelles
    #======             ======
    #           Fin
    #======             ======

    return render(
        request,
        "tracker/accueil.html",
        {
            "transactions_actuelles": mes_transactions_actuelles,
            "entrees_actuelles": entrees_actuelles,
            "depenses_actuelles": depenses_actuelles,
            "solde_du_mois_actuel": solde_du_mois_actuel,
            "date_actuelle": maintenant,
            "mes_depenses_actuelles": mes_depenses_actuelles,
            "mes_revenus_actuelles": mes_revenus_actuelles,
        },
    )
    
@login_required
def transactions(request):
    ma_categorie = Categorie.objects.filter(utilisateur=request.user)
    
 # 1. Sécurité : On part de la liste de base cloisonnée de l'utilisateur connecté
    transactions_filtrees = Transaction.objects.filter(utilisateur=request.user)
    
    # Mois disponibles pour cet utilisateur
    # .dates('date', 'month', order='DESC') extrait les combinaisons uniques Annee-Mois
    mois_disponibles = transactions_filtrees.dates('date', 'month', order='DESC')
    
    # 2. Récupération des paramètres envoyés dans l'URL (?type=...&categorie=...&mois=...)
  
    filtre_mois = request.GET.get('mois') # Format attendu : "YYYY-MM"

    if filtre_mois:
        # Le format "YYYY-MM" (ex: 2026-10) se découpe facilement en deux éléments
        try:
            annee, mois = filtre_mois.split('-')
            transactions_filtrees = transactions_filtrees.filter(date__year=annee, date__month=mois)
        except ValueError:
            pass # Si le format de date dans l'URL est corrompu, on ignore le filtre

    
    return render(request,
                  "tracker/transactions.html",
                  {'categories': ma_categorie,
                   'mois_disponibles': mois_disponibles,
                    'filtre_mois': filtre_mois,
                    })
    
@login_required
def transaction_create(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.utilisateur = request.user
            transaction.save()
            return redirect('accueil')
    else:
        form = TransactionForm(user=request.user)
        
    return render(request,
                  'tracker/transaction_create.html',
                  {'form': form})
    
@login_required
def transaction_revenu_create(request):
    if request.method == 'POST':
        form = TransactionRevenuForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.utilisateur = request.user
            transaction.save()
            return redirect('accueil')
    else:
        form = TransactionRevenuForm(user=request.user)
    # COURS : On passe une variable 'titre' et une variable 'couleur' au HTML pour personnaliser le bouton
    return render(request, 'tracker/transaction_specifique_create.html', {
        'form': form, 
        'titre': 'Enregistrer un Revenu',
        'type_action': 'revenu',
    })

@login_required
def transaction_depense_create(request):
    if request.method == 'POST':
        form = TransactionDepenseForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.utilisateur = request.user
            transaction.save()
            return redirect('accueil')
    else:
        form = TransactionDepenseForm(user=request.user)
    return render(request, 'tracker/transaction_specifique_create.html', {
        'form': form, 
        'titre': 'Enregistrer une Dépense',
        'type_action': 'depense'
    })
    
@login_required
def transaction_update(request, pk):
    # Sécurité : On cherche la transaction par son ID (pk) ET on valide qu'elle appartient au connecté
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    
    if request.method == 'POST':
        # On passe l'instance existante au formulaire pour que Django pré-remplisse les cases
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            # Notification flash de succès
            messages.success(request, "La transaction a été modifiée avec succès.")
            return redirect('transactions')
        else:
            # Si le formulaire a échoué
            messages.error(request, "Échec de la modification. Veuillez vérifier vos données.")
    else:
        form = TransactionForm(instance=transaction, user=request.user)
        
    return render(request, 'tracker/transaction_update.html', {'form': form, 'transaction': transaction})

@login_required
def transaction_delete(request, pk):
    # Sécurité : Idem, impossible de supprimer la ligne d'un autre utilisateur
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)

    if request.method == "POST":
        # Si l'utilisateur valide le formulaire de confirmation (POST), on supprime
        transaction.delete()
        messages.success(request, "La transaction a bien été supprimée.")
        return redirect("transactions")

    # Si c'est un GET, on affiche simplement la page de confirmation épurée
    return render(
        request, "tracker/transaction_delete.html", {"transaction": transaction}
    )
    
@login_required
def categories(request):
    ma_categorie = Categorie.objects.filter(utilisateur=request.user)
    return render(
        request,
        "tracker/categories.html",
        {
            "categories": ma_categorie,
        },
    )
    
@login_required
def categorie_create(request):
    if request.method == "POST":
        form = CategorieForm(request.POST)
        if form.is_valid():
            # commit=False bloque l'enregistrement immédiat en BDD
            categorie = form.save(commit=False)
            # Sécurité : On injecte de force l'identité de l'utilisateur connecté
            categorie.utilisateur = request.user
            # Sauvegarde définitive en base de données
            categorie.save()

            # Notification de succès (J6)
            messages.success(
                request, f"La catégorie '{categorie.nom}' a été créée avec succès."
            )

            # Redirection automatique vers la liste des catégories après l'ajout
            return redirect("categories")
    else:
        # Si c'est un GET, on prépare un formulaire de création vierge
        form = CategorieForm()

    return render(request,
                  "tracker/categorie_create.html",
                  {"form": form})


#     A
#       P
#         I
@login_required
def api_create_categorie(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        type_categorie = request.POST.get("type")  # Reçoit soit 'REV' soit 'DEP'

        # Validation de sécurité élémentaire
        if type_categorie not in [Categorie.Type.REVENU, Categorie.Type.DEPENSE]:
            return JsonResponse(
                {"success": False, "error": "Type de catégorie invalide."}, status=400
            )

        if nom and type_categorie:
            nouvelle_categorie = Categorie.objects.create(
                nom=nom, type=type_categorie, utilisateur=request.user
            )
            return JsonResponse(
                {"success": True, "id": nouvelle_categorie.id, "nom": nouvelle_categorie.nom}
            )

    return JsonResponse({"success": False, "error": "Requête invalide."}, status=400)
#   The
#       End

@login_required
def api_transaction_delete_instant(request, pk):
    if request.method == "POST":
        # Sécurité : On s'assure que la transaction appartient bien à l'utilisateur connecté
        transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
        transaction.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False, "error": "Requête invalide."}, status=400)

@login_required
def categorie_update(request, pk):
    # Impossible de modifier la catégorie d'un autre utilisateur
    categorie = get_object_or_404(Categorie, pk=pk, utilisateur=request.user)

    if request.method == "POST":
        form = CategorieForm(request.POST, instance=categorie)
        if form.is_valid():
            form.save()
            messages.success(request, "La catégorie a bien été mise à jour.")
            return redirect("categories")
    else:
        form = CategorieForm(instance=categorie)

    return render(
        request,
        "tracker/categorie_update.html",
        {"form": form, "categorie": categorie},
    )

@login_required
def categorie_delete(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk, utilisateur=request.user)

    # L'élément clé du J7 : On compte le nombre de transactions liées
    nombre_transactions = categorie.transaction_set.count()
    
    transactions = categorie.transaction_set.all()
    
    if request.method == "POST":
        categorie.delete()
        messages.success(request, "La catégorie a bien été supprimée.")
        return redirect("categories")

    return render(
        request,
        "tracker/categorie_delete.html",
        {"categorie": categorie,
         "nombre_transactions": nombre_transactions,
         "transactions": transactions},
    )
    

@login_required
def transaction_list(request):
    # 1. Sécurité : On part de la liste de base cloisonnée de l'utilisateur connecté
    transactions_filtrees = Transaction.objects.filter(utilisateur=request.user)
    
    # Mois disponibles pour cet utilisateur
    # .dates('date', 'month', order='DESC') extrait les combinaisons uniques Annee-Mois
    mois_disponibles = transactions_filtrees.dates('date', 'month', order='DESC')

    
    # 2. Récupération des paramètres envoyés dans l'URL (?type=...&categorie=...&mois=...)
    filtre_type = request.GET.get('type')
    filtre_categorie_id = request.GET.get('categorie')
    filtre_mois = request.GET.get('mois') # Format attendu : "YYYY-MM"

    # 3. Application cumulative des filtres si les paramètres existent
    if filtre_type:
        # On filtre via le type de la catégorie liée (REV ou DEP)
        transactions_filtrees = transactions_filtrees.filter(categorie__type=filtre_type)
        
    if filtre_categorie_id:
        transactions_filtrees = transactions_filtrees.filter(categorie_id=filtre_categorie_id)
        
    if filtre_mois:
        # Le format "YYYY-MM" (ex: 2026-10) se découpe facilement en deux éléments
        try:
            annee, mois = filtre_mois.split('-')
            transactions_filtrees = transactions_filtrees.filter(date__year=annee, date__month=mois)
        except ValueError:
            pass # Si le format de date dans l'URL est corrompu, on ignore le filtre

    # 4. Pour remplir nos listes déroulantes de filtrage dans le HTML
    ma_categorie = Categorie.objects.filter(utilisateur=request.user)

    return render(request, 'tracker/transactions_list.html', {
        'transactions': transactions_filtrees, # Liste finale filtrée et combinée
        'categories': ma_categorie,
        'mois_disponibles': mois_disponibles,
        # On renvoie les filtres actifs pour pré-sélectionner les cases du formulaire HTML
        'filtre_type': filtre_type,
        'filtre_categorie_id': filtre_categorie_id,
        'filtre_mois': filtre_mois,
    })

@login_required
def statistiques(request):
    
    # On demande à Django de calculer la somme des transactions,
    # pour CHAQUE catégorie de l'utilisateur connecté, en une seule requête SQL ultra-rapide.
    categories_analyse = Categorie.objects.filter(utilisateur=request.user).annotate(
        total_depense=Coalesce(Sum('transaction__montant'), Decimal('0.00'), output_field=DecimalField()),
        nombre_operations=Count('transaction'),
    )
    
    # Extraction et conversion des données pour Chart.js
    # On isole uniquement les catégories de type "Dépense" ayant du volume pour le camembert
    depenses = [categorie for categorie in categories_analyse if categorie.type == Categorie.Type.DEPENSE and categorie.total_depense > 0]

    # Palette de couleurs modernes et harmonieuses pour vos dépenses (style pastel/semi-sombre)
    palette_couleurs = [
        '#3498db', '#9b59b6', '#f1c40f', '#e67e22', '#1abc9c',
        '#e74c3c', '#2c3e50', '#34495e', '#7f8c8d', '#16a085',
        '#27ae60', '#2980b9', '#8e44ad', '#d35400', '#f39c12'
    ]
    # On mélange aléatoirement la palette pour ne pas avoir toujours le même ordre
    random.shuffle(palette_couleurs)
    
    etiquettes = [categorie.nom for categorie in depenses]
    # Le float() est ici obligatoire car le format JSON ne sait pas lire un objet DecimalField
    montants = [float(categorie.total_depense) for categorie in depenses]

    couleurs = []
    for index, categorie in enumerate(depenses):
        # Le modulo % évite les plantages si vous avez plus de dépenses que de couleurs dans la palette
        couleur_assignee = palette_couleurs[index % len(palette_couleurs)]
        couleurs.append(couleur_assignee)
        
        # On attache temporairement cette couleur à l'objet pour le gabarit HTML
        categorie.couleur_graphique = couleur_assignee
    
    return render(request, 
                  "tracker/statistiques.html",
                  {'categories_analyse': categories_analyse,
                   'etiquettes': etiquettes,
                   'montants': montants,
                   'couleurs': couleurs,
                  })
    

@login_required
def user_name(request):
    utilisateur=request.user
    return render(
        request,
        "tracker/base.html",
        {
            "user": utilisateur,
        },
    )