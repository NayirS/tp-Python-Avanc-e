"""Partie B : les fonctions du catalogue interrogent la base."""

import pytest
from django.db.models import QuerySet

from .conftest import modele


@pytest.fixture
def ajout(catalogue):
    """Un matériel qui n'existe qu'en base : absent de l'ancienne liste Python."""
    Materiel = modele("Materiel")
    salles = modele("Categorie").objects.get(slug="salles")
    return Materiel.objects.create(
        reference="SAL-0305", nom="Salle projet 305", categorie=salles
    )


def test_chercher_lit_la_base(ajout):
    from reservations.catalogue import chercher

    assert chercher("SAL-0305") == ajout


def test_chercher_garde_son_exception(catalogue):
    from reservations.catalogue import MaterielIntrouvable, chercher

    modele("Materiel").objects.filter(reference="ORD-0001").delete()
    with pytest.raises(MaterielIntrouvable, match="ORD-0001"):
        chercher("ORD-0001")


@pytest.mark.parametrize(
    ("criteres", "attendu"),
    [
        ({"texte": "projet"}, ["SAL-0305"]),
        ({"texte": " sal- "}, ["SAL-0101", "SAL-0204", "SAL-0305"]),
        ({"categorie": "salles"}, ["SAL-0101", "SAL-0204", "SAL-0305"]),
        ({"texte": "305", "categorie": "ordinateurs"}, []),
    ],
)
def test_filtrer(ajout, criteres, attendu):
    from reservations.catalogue import filtrer

    assert sorted(m.reference for m in filtrer(**criteres)) == attendu


def test_filtrer_renvoie_un_queryset(catalogue):
    from reservations.catalogue import filtrer

    assert isinstance(filtrer(), QuerySet)


def test_compter_par_categorie(ajout, django_assert_num_queries):
    from reservations.catalogue import compter_par_categorie

    with django_assert_num_queries(1):
        resultat = compter_par_categorie()
    assert list(resultat.items()) == [
        ("audiovisuel", 3),
        ("ordinateurs", 3),
        ("salles", 3),
    ]


def test_l_api_ne_fait_pas_une_requete_par_materiel(
    ajout, client, django_assert_num_queries
):
    with django_assert_num_queries(1):
        assert len(client.get("/api/materiels/").json()["materiels"]) == 9
