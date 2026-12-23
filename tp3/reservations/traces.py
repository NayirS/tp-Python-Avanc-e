"""Identifiant de la requête en cours, ajouté à chaque ligne du journal."""

import logging
from contextvars import ContextVar

identifiant_requete = ContextVar("identifiant_requete", default="-")


class FiltreIdentifiantRequete(logging.Filter):
    """Ajoute record.identifiant ; ne bloque aucune trace."""

    def filter(self, record):
        record.identifiant = identifiant_requete.get()
        return True
