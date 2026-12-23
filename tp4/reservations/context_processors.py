from .models import Reservation


def demandes_en_attente(request):
    """Le nombre de demandes à traiter, pour le menu des gestionnaires."""
    if not request.user.has_perm("reservations.traiter_reservation"):
        return {}
    demandes = Reservation.objects.filter(statut=Reservation.Statut.EN_ATTENTE)
    return {"demandes_en_attente": demandes.count()}
