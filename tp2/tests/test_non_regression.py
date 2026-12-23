"""Le site du TP 1 doit fonctionner du début à la fin du TP 2."""

import pytest
from django.apps import apps
from django.core.management import call_command


@pytest.fixture(autouse=True)
def donnees(db):
    """Charge le catalogue, sauf si les modèles n'existent pas encore."""
    if "materiel" in apps.all_models["reservations"]:
        call_command("loaddata", "catalogue", verbosity=0)


def test_non_regression_catalogue(client):
    page = client.get("/").text
    assert page.count('href="/materiels/') == 8
    assert "Salles (2)" in page


def test_non_regression_recherche(client):
    page = client.get("/", {"q": " THINKPAD "}).text
    assert page.count('href="/materiels/') == 1


def test_non_regression_categorie(client):
    assert "Studio podcast 204" in client.get("/categories/salles/").text
    assert client.get("/categories/voitures/").status_code == 404


def test_non_regression_fiche(client):
    page = client.get("/materiels/ORD-0001/").text
    assert "MacBook Air M3" in page
    assert "/categories/ordinateurs/" in page
    assert client.get("/materiels/ZZZ-9999/").status_code == 404


def test_non_regression_api(client):
    assert client.get("/api/materiels/VID-0001/").json() == {
        "reference": "VID-0001",
        "nom": "Vidéoprojecteur Epson",
        "categorie": "audiovisuel",
        "en_service": False,
    }
    assert len(client.get("/api/materiels/").json()["materiels"]) == 8
