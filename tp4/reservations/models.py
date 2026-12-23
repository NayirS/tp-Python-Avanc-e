from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import F, Q
from django.urls import reverse


class Categorie(models.Model):
    nom = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = "catégorie"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class MaterielQuerySet(models.QuerySet):
    def reservables(self):
        return self.filter(etat=Materiel.Etat.EN_SERVICE)

    def libres(self, debut, fin):
        """Matériels réservables sans réservation active sur la période."""
        occupes = Reservation.objects.actives().chevauchant(debut, fin)
        return self.reservables().exclude(pk__in=occupes.values("materiel_id"))


class Materiel(models.Model):
    class Etat(models.TextChoices):
        EN_SERVICE = "en_service", "En service"
        MAINTENANCE = "maintenance", "En maintenance"
        RETIRE = "retire", "Retiré"

    reference = models.CharField(
        "référence",
        max_length=8,
        unique=True,
        validators=[RegexValidator(r"^[A-Z]{3}-[0-9]{4}$", "Format : ABC-1234.")],
    )
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="materiels",
        verbose_name="catégorie",
    )
    etat = models.CharField(
        "état", max_length=20, choices=Etat, default=Etat.EN_SERVICE
    )

    objects = MaterielQuerySet.as_manager()

    class Meta:
        verbose_name = "matériel"
        ordering = ["nom", "reference"]

    def __str__(self):
        return f"{self.nom} ({self.reference})"

    def get_absolute_url(self):
        return reverse("reservations:materiel", args=[self.reference])

    @property
    def est_reservable(self):
        return self.etat == self.Etat.EN_SERVICE

    def en_dict(self):
        """Représentation publique du matériel, pour l'API JSON."""
        return {
            "reference": self.reference,
            "nom": self.nom,
            "categorie": self.categorie.slug,
            "en_service": self.est_reservable,
        }


class ReservationQuerySet(models.QuerySet):
    def actives(self):
        """Réservations qui occupent le matériel : en attente ou validées."""
        return self.filter(statut__in=Reservation.STATUTS_ACTIFS)

    def chevauchant(self, debut, fin):
        return self.filter(debut__lte=fin, fin__gte=debut)


class Reservation(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = "en_attente", "En attente"
        VALIDEE = "validee", "Validée"
        REFUSEE = "refusee", "Refusée"
        ANNULEE = "annulee", "Annulée"

    STATUTS_ACTIFS = (Statut.EN_ATTENTE, Statut.VALIDEE)

    materiel = models.ForeignKey(
        Materiel,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="matériel",
    )
    emprunteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    debut = models.DateField("début")
    fin = models.DateField()
    motif = models.CharField(max_length=200)
    statut = models.CharField(max_length=20, choices=Statut, default=Statut.EN_ATTENTE)
    creee_le = models.DateTimeField("créée le", auto_now_add=True)

    objects = ReservationQuerySet.as_manager()

    class Meta:
        verbose_name = "réservation"
        ordering = ["-debut", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(fin__gte=F("debut")),
                name="reservation_fin_apres_debut",
                violation_error_message="La fin précède le début.",
            ),
        ]
        permissions = [("traiter_reservation", "Peut valider ou refuser")]

    def __str__(self):
        return f"{self.materiel.reference} : {self.debut} → {self.fin}"

    @property
    def est_annulable(self):
        return self.statut in self.STATUTS_ACTIFS
