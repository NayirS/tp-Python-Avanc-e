"""Partie D : l'administration."""

import pytest
from django.contrib import admin
from django.urls import reverse

from .conftest import modele


@pytest.mark.parametrize("nom", ["Categorie", "Materiel", "Reservation"])
def test_les_modeles_sont_dans_l_administration(nom):
    assert admin.site.is_registered(modele(nom))


def test_la_liste_du_materiel_est_exploitable(catalogue, admin_client):
    url = reverse("admin:reservations_materiel_changelist")
    page = admin_client.get(url).text
    for attendu in ("ORD-0001", "MacBook Air M3", "En maintenance", "Ordinateurs"):
        assert attendu in page


def test_on_cherche_et_on_filtre_le_materiel(catalogue, admin_client):
    url = reverse("admin:reservations_materiel_changelist")
    par_texte = admin_client.get(url, {"q": "ORD-0002"})
    par_etat = admin_client.get(url, {"etat__exact": "maintenance"})
    assert par_texte.context["cl"].result_count == 1
    assert par_etat.context["cl"].result_count == 1
