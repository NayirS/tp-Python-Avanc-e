from django import template

from ..models import Reservation

register = template.Library()

COULEURS = {
    Reservation.Statut.EN_ATTENTE: "orange",
    Reservation.Statut.VALIDEE: "vert",
    Reservation.Statut.REFUSEE: "rouge",
    Reservation.Statut.ANNULEE: "gris",
}


@register.filter
def duree(reservation):
    """Nombre de jours, premier et dernier jour inclus."""
    return (reservation.fin - reservation.debut).days + 1


@register.inclusion_tag("reservations/partiels/badge.html")
def badge_statut(reservation):
    return {
        "libelle": reservation.get_statut_display(),
        "couleur": COULEURS[reservation.statut],
    }
