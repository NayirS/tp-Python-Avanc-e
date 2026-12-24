import logging

from django.core.management.base import BaseCommand
from django.utils import timezone

from reservations.models import Reservation

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Refuse les demandes en attente dont la date de début est passée."

    def handle(self, *args, **options):
        nombre = Reservation.objects.filter(
            statut=Reservation.Statut.EN_ATTENTE, debut__lt=timezone.localdate()
        ).update(statut=Reservation.Statut.REFUSEE)
        logger.info("%s demande(s) expirée(s)", nombre)
        self.stdout.write(f"{nombre} demande(s) expirée(s)")
