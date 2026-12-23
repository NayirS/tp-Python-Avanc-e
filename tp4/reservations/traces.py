"""Identifiant de requête, ajouté à chaque ligne de log."""

import logging
from contextvars import ContextVar

identifiant_requete = ContextVar("identifiant_requete", default="-")


class FiltreIdentifiantRequete(logging.Filter):
    def filter(self, record):
        record.identifiant = identifiant_requete.get()
        return True
