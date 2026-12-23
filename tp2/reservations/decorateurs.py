import time
from functools import wraps


def chronometrer(vue):
    """Ajoute à la réponse un en-tête X-Duree-ms : la durée d'exécution de la vue."""

    @wraps(vue)
    def enveloppe(request, *args, **kwargs):
        debut = time.perf_counter()
        response = vue(request, *args, **kwargs)
        response["X-Duree-ms"] = f"{(time.perf_counter() - debut) * 1000:.1f}"
        return response

    return enveloppe
