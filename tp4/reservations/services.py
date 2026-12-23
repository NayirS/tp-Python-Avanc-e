"""Règles métier qui modifient la base."""

import logging

from django.db import transaction

from .catalogue import MaterielIntrouvable
from .models import Materiel, Reservation

logger = logging.getLogger(__name__)


class MaterielIndisponible(Exception):
    """Le matériel n'est pas réservable sur la période demandée."""


class TransitionInterdite(Exception):
    """Le statut actuel de la réservation ne permet pas cette action."""


@transaction.atomic
def reserver(*, reference, emprunteur, debut, fin, motif):
    # Verrou sur le matériel : deux demandes simultanées passent l'une après
    # l'autre. SQLite ignore select_for_update, PostgreSQL l'applique.
    try:
        materiel = Materiel.objects.select_for_update().get(reference=reference)
    except Materiel.DoesNotExist as erreur:
        raise MaterielIntrouvable(reference) from erreur

    occupe = materiel.reservations.actives().chevauchant(debut, fin).exists()
    if occupe or not materiel.est_reservable:
        logger.warning("Réservation refusée : %s du %s au %s", reference, debut, fin)
        raise MaterielIndisponible(reference)

    reservation = Reservation.objects.create(
        materiel=materiel, emprunteur=emprunteur, debut=debut, fin=fin, motif=motif
    )
    logger.info("Réservation %s créée : %s", reservation.pk, reservation)
    return reservation


def traiter(reservation, *, accepter):
    """Valide ou refuse une demande en attente."""
    statut = Reservation.Statut.VALIDEE if accepter else Reservation.Statut.REFUSEE
    return _changer_statut(reservation, statut, depuis=[Reservation.Statut.EN_ATTENTE])


def annuler(reservation):
    return _changer_statut(
        reservation, Reservation.Statut.ANNULEE, depuis=Reservation.STATUTS_ACTIFS
    )


def _changer_statut(reservation, statut, *, depuis):
    # UPDATE conditionnel : si un collègue a déjà traité la demande, aucune
    # ligne ne correspond et on n'écrase pas sa décision.
    modifiees = Reservation.objects.filter(pk=reservation.pk, statut__in=depuis).update(
        statut=statut
    )
    if not modifiees:
        logger.warning("Réservation %s : %s impossible", reservation.pk, statut.value)
        raise TransitionInterdite(reservation.pk)
    reservation.statut = statut
    logger.info("Réservation %s : statut %s", reservation.pk, statut.value)
    return reservation
