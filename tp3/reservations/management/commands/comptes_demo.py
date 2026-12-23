from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand

MOT_DE_PASSE = "campus-demo"


class Command(BaseCommand):
    help = "Crée les comptes alice, bob (étudiants) et gestion (gestionnaire)."

    def handle(self, *args, **options):
        Utilisateur = get_user_model()
        for nom in ["alice", "bob", "gestion"]:
            utilisateur, _ = Utilisateur.objects.get_or_create(username=nom)
            utilisateur.is_staff = nom == "gestion"
            utilisateur.set_password(MOT_DE_PASSE)
            utilisateur.save()
        utilisateur.user_permissions.set(
            Permission.objects.filter(content_type__app_label="reservations")
        )
        self.stdout.write(f"Comptes alice, bob et gestion (« {MOT_DE_PASSE} »).")
