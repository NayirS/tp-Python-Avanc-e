"""Partie A : identifiant de requête, temps de réponse, journal."""

import io
import logging
import re

import pytest


def test_chaque_reponse_porte_un_identifiant(client):
    premier, second = client.get("/etat/"), client.get("/etat/")
    assert re.fullmatch(r"[0-9a-f]{8}", premier["X-Request-ID"])
    assert premier["X-Request-ID"] != second["X-Request-ID"]


def test_la_vue_connait_l_identifiant(client):
    reponse = client.get("/etat/")
    assert reponse.wsgi_request.identifiant == reponse["X-Request-ID"]


def test_une_page_introuvable_porte_aussi_un_identifiant(client, db):
    assert "X-Request-ID" in client.get("/nulle-part/")


def test_la_duree_est_dans_la_reponse(client):
    assert re.fullmatch(r"app;dur=\d+\.\d", client.get("/etat/")["Server-Timing"])


def test_le_decorateur_a_disparu(client, catalogue):
    assert "X-Duree-ms" not in client.get("/")


def test_une_requete_lente_est_signalee(client, settings, caplog):
    settings.SEUIL_REQUETE_LENTE_MS = 0
    client.get("/etat/")
    trace = caplog.records[-1]
    assert trace.levelname == "WARNING"
    assert trace.name == "reservations.middleware"
    assert "GET" in trace.getMessage() and "/etat/" in trace.getMessage()


def test_une_requete_rapide_ne_l_est_pas(client, settings, caplog):
    settings.SEUIL_REQUETE_LENTE_MS = 60_000
    client.get("/etat/")
    assert not caplog.records


@pytest.fixture
def console(monkeypatch):
    """Ce que le journal « reservations » écrit dans la console."""
    sortie = io.StringIO()
    for handler in logging.getLogger("reservations").handlers:
        if type(handler) is logging.StreamHandler:
            monkeypatch.setattr(handler, "stream", sortie)
    return sortie


def test_l_identifiant_est_dans_le_journal(client, settings, console):
    settings.SEUIL_REQUETE_LENTE_MS = 0
    reponse = client.get("/etat/")
    assert reponse["X-Request-ID"] in console.getvalue()


def test_hors_requete_le_journal_affiche_un_tiret(console):
    logging.getLogger("reservations.essai").warning("Sans requête")
    assert "Sans requête" in console.getvalue()
    assert "[-]" in console.getvalue()
