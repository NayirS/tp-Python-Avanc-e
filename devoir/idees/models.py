from django.conf import settings
from django.db import models
from django.urls import reverse


class IdeeQuerySet(models.QuerySet):
    def avec_votes(self):
        """Ajoute à chaque idée son nombre de votes."""
        return self.annotate(nombre_votes=models.Count("votes"))


class Idee(models.Model):
    class Statut(models.TextChoices):
        PROPOSEE = "proposee", "Proposée"
        RETENUE = "retenue", "Retenue"
        ECARTEE = "ecartee", "Écartée"

    titre = models.CharField(max_length=120)
    description = models.TextField()
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="idees"
    )
    creee_le = models.DateTimeField("créée le", auto_now_add=True)
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.PROPOSEE
    )

    objects = IdeeQuerySet.as_manager()

    class Meta:
        verbose_name = "idée"
        permissions = [("moderer_idee", "Peut retenir ou écarter une idée")]

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse("idees:detail", args=[self.pk])


class Vote(models.Model):
    idee = models.ForeignKey(
        Idee, on_delete=models.CASCADE, related_name="votes", verbose_name="idée"
    )
    votant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["idee", "votant"], name="vote_unique")
        ]

    def __str__(self):
        return f"{self.votant} pour {self.idee}"
