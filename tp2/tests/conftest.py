from datetime import timedelta

import pytest
from django.apps import apps
from django.core.management import call_command
from django.utils import timezone


def modele(nom):
    """Le modèle demandé, ou une erreur claire s'il n'existe pas encore."""
    try:
        return apps.get_model("reservations", nom)
    except LookupError:
        pytest.fail(f"Modèle {nom} introuvable : créez-le dans reservations/models.py")


@pytest.fixture
def catalogue(db):
    """Les données de reservations/fixtures/catalogue.json, chargées en base."""
    modele("Categorie")
    modele("Materiel")
    call_command("loaddata", "catalogue", verbosity=0)


@pytest.fixture
def jour():
    """jour(3) : la date dans trois jours."""
    return lambda n=0: timezone.localdate() + timedelta(days=n)


@pytest.fixture
def alice(django_user_model, db):
    return django_user_model.objects.create_user("alice", password="x")


@pytest.fixture
def materiel(catalogue):
    return modele("Materiel").objects.get(reference="ORD-0001")


@pytest.fixture
def reservation(materiel, alice, jour):
    """Demande en attente sur ORD-0001, de J+5 à J+7."""
    return modele("Reservation").objects.create(
        materiel=materiel, emprunteur=alice, debut=jour(5), fin=jour(7), motif="Projet"
    )
