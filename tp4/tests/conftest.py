from datetime import timedelta

import pytest
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.utils import timezone

from reservations.models import Materiel, Reservation


@pytest.fixture
def catalogue(db):
    """Les données de reservations/fixtures/catalogue.json, chargées en base."""
    call_command("loaddata", "catalogue", verbosity=0)


@pytest.fixture
def materiel(catalogue):
    return Materiel.objects.get(reference="ORD-0001")


@pytest.fixture
def jour():
    """jour(3) : la date dans trois jours."""
    return lambda n=0: timezone.localdate() + timedelta(days=n)


@pytest.fixture
def alice(django_user_model, db):
    return django_user_model.objects.create_user("alice", password="x")


@pytest.fixture
def bob(django_user_model, db):
    return django_user_model.objects.create_user("bob", password="x")


@pytest.fixture
def gestionnaire(django_user_model, db):
    utilisateur = django_user_model.objects.create_user(
        "gestion", password="x", is_staff=True
    )
    utilisateur.user_permissions.add(
        Permission.objects.get(codename="traiter_reservation")
    )
    return utilisateur


@pytest.fixture
def reservation(materiel, alice, jour):
    """Demande en attente d'Alice sur ORD-0001, de J+5 à J+7."""
    return Reservation.objects.create(
        materiel=materiel, emprunteur=alice, debut=jour(5), fin=jour(7), motif="Projet"
    )
