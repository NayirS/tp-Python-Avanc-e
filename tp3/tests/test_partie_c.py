"""Partie C : les vues génériques du catalogue."""

import pytest
from django.urls import resolve
from django.views.generic import DetailView, ListView

from reservations.models import Materiel


def classe_de_la_vue(adresse):
    vue = resolve(adresse).func
    if not hasattr(vue, "view_class"):
        pytest.fail(f"{adresse} appelle encore une fonction, pas une classe")
    return vue.view_class


@pytest.fixture
def grand_parc(materiel):
    """15 PC de plus, tous nommés « Lenovo »."""
    Materiel.objects.bulk_create(
        Materiel(reference=f"PCX-{n:04}", nom="Lenovo", categorie=materiel.categorie)
        for n in range(15)
    )


def test_le_catalogue_est_une_liste():
    assert issubclass(classe_de_la_vue("/"), ListView)


def test_la_categorie_herite_du_catalogue():
    categorie = classe_de_la_vue("/categories/salles/")
    assert issubclass(categorie, classe_de_la_vue("/"))


def test_la_fiche_est_un_detail():
    assert issubclass(classe_de_la_vue("/materiels/ORD-0001/"), DetailView)


def test_pagination(client, grand_parc):
    assert client.get("/").text.count('href="/materiels/') == 12
    assert client.get("/?page=2").text.count('href="/materiels/') == 11
    assert client.get("/?page=3").status_code == 404


def test_la_pagination_garde_la_recherche(client, grand_parc):
    reponse = client.get("/?q=lenovo")
    assert "?q=lenovo&amp;page=2" in reponse.text
    assert client.get("/?q=lenovo&page=2").text.count('href="/materiels/') == 3


def test_la_recherche_reste_dans_le_champ(client, catalogue):
    assert 'value="think"' in client.get("/?q=think").text


def test_la_categorie_filtre_et_donne_son_nom(client, catalogue):
    page = client.get("/categories/salles/").text
    assert "<h1>Salles</h1>" in page
    assert page.count('href="/materiels/') == 2


def test_pas_une_requete_par_materiel(
    client, grand_parc, django_assert_max_num_queries
):
    with django_assert_max_num_queries(3):
        client.get("/")
