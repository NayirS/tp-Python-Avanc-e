import logging
import time
import uuid

from django.conf import settings
from django.shortcuts import render

from .traces import identifiant_requete

logger = logging.getLogger(__name__)


class IdentifiantRequeteMiddleware:
    """Donne un identifiant à chaque requête, visible dans les logs et la réponse."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.identifiant = uuid.uuid4().hex[:8]
        jeton = identifiant_requete.set(request.identifiant)
        try:
            response = self.get_response(request)
        finally:
            identifiant_requete.reset(jeton)
        response["X-Request-ID"] = request.identifiant
        return response


class TempsReponseMiddleware:
    """Mesure la durée de traitement et signale les requêtes lentes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        debut = time.perf_counter()
        response = self.get_response(request)
        duree = (time.perf_counter() - debut) * 1000
        response["Server-Timing"] = f"app;dur={duree:.1f}"
        if duree > settings.SEUIL_REQUETE_LENTE_MS:
            logger.warning(
                "Requête lente : %s %s en %.0f ms", request.method, request.path, duree
            )
        return response


class MaintenanceMiddleware:
    """Répond 503 sans appeler la vue, sauf à l'équipe et aux pages d'accès."""

    CHEMINS_OUVERTS = ("/admin/", "/comptes/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ouvert = request.path.startswith(self.CHEMINS_OUVERTS)
        if settings.MODE_MAINTENANCE and not ouvert and not request.user.is_staff:
            response = render(request, "reservations/maintenance.html", status=503)
            response["Retry-After"] = "600"
            return response
        return self.get_response(request)
