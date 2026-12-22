"""Partie E : service de réservation et journalisation."""

import logging
from logging.handlers import RotatingFileHandler

import pytest
from django.conf import settings

from .conftest import modele


@pytest.fixture
def demander(catalogue, alice, jour):
    """demander(1, 2) : Alice réserve ORD-0001 de J+1 à J+2."""

    def _demander(debut, fin, reference="ORD-0001"):
        from reservations import services

        return services.reserver(
            reference=reference,
            emprunteur=alice,
            debut=jour(debut),
            fin=jour(fin),
            motif="Projet",
        )

    return _demander


def test_le_journal_est_configure():
    journal = settings.LOGGING["loggers"]["reservations"]
    assert journal["level"] == "INFO"
    assert len(journal["handlers"]) == 2


def test_le_journal_ecrit_dans_un_fichier_tournant():
    fichiers = [
        h
        for h in logging.getLogger("reservations").handlers
        if isinstance(h, RotatingFileHandler)
    ]
    assert len(fichiers) == 1
    assert fichiers[0].baseFilename.endswith("campus.log")
    assert fichiers[0].maxBytes > 0 and fichiers[0].backupCount > 0


def test_reserver_cree_une_demande_et_la_journalise(demander, caplog):
    with caplog.at_level(logging.INFO, logger="reservations"):
        reservation = demander(1, 2)
    assert modele("Reservation").objects.get() == reservation
    trace = caplog.records[-1]
    assert trace.levelname == "INFO"
    assert trace.name == "reservations.services"
    assert "ORD-0001" in trace.getMessage()


def test_reserver_refuse_un_chevauchement(demander, caplog):
    from reservations.services import MaterielIndisponible

    demander(1, 3)
    with pytest.raises(MaterielIndisponible):
        demander(3, 4)
    assert modele("Reservation").objects.count() == 1
    assert caplog.records[-1].levelname == "WARNING"


def test_reserver_refuse_un_materiel_en_maintenance(demander):
    from reservations.services import MaterielIndisponible

    with pytest.raises(MaterielIndisponible):
        demander(1, 2, reference="VID-0001")


def test_reserver_un_materiel_inconnu(demander):
    from reservations.catalogue import MaterielIntrouvable

    with pytest.raises(MaterielIntrouvable):
        demander(1, 2, reference="ZZZ-9999")
