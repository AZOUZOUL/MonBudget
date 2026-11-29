"""
URL configuration for mybudget project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from tracker import views
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    # La route racine '/' appelle maintenant votre vue sécurisée
    path("", views.accueil, name="accueil"),
    path("transactions/", views.transactions, name="transactions"),
    path("transactions/ajouter/", views.transaction_create, name="transaction-create"),
    path("transactions/ajouter/revenu", views.transaction_revenu_create, name="transaction-revenu-create",),
    path("transactions/ajouter/depense", views.transaction_depense_create, name="transaction-depense-create",),
    path("transactions/<int:pk>/modifier", views.transaction_update, name="transaction-update",),
    path("transactions/<int:pk>/supprimer", views.transaction_delete, name="transaction-delete",),
    path("transactions/list/", views.transaction_list, name="transactions-list"),
    
    path("api/categorie/creer/", views.api_create_categorie, name="api-categorie-create"),
    path('api/transaction/supprimer-instant/<int:pk>/', views.api_transaction_delete_instant, name='api-transaction-delete-instant'),

    path("categories/", views.categories, name="categories"),
    path("categories/ajouter/", views.categorie_create, name="categorie-create"),
    path("categories/<int:pk>/modifier", views.categorie_update, name="categorie-update"),
    path("categories/<int:pk>/supprimer/", views.categorie_delete, name="categorie-delete",),
    
    path("analytics/", views.statistiques, name="statistiques"),
    
    path("accounts/inscription/", views.inscription, name="inscription"),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="tracker/connexion.html"), name="login",),
    path("accounts/profil/", views.profil, name="profil"),
    path("accounts/demander_deconnexion/", views.demander_deconnexion, name="demander-deconnexion",),
    path("accounts/deconnexion/", auth_views.LogoutView.as_view(next_page="login"), name="deconnexion",),
    
    path("accounts/", include("django.contrib.auth.urls")),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns += [
    path(
        'media/<path:path>',
        serve,
        {'document_root': settings.MEDIA_ROOT}
    ),
]