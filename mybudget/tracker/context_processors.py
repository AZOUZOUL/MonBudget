from .models import Profil


def profil_utilisateur(request):
    if request.user.is_authenticated:
        profil, created = Profil.objects.get_or_create(
            utilisateur=request.user
        )

        return {'profil_utilisateur': profil}

    return {'profil_utilisateur': None}