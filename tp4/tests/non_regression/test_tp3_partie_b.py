"""Partie B : le mode maintenance."""

import pytest


@pytest.fixture
def maintenance(settings):
    settings.MODE_MAINTENANCE = True


def test_le_site_est_ouvert_par_defaut(client, catalogue, settings):
    assert settings.MODE_MAINTENANCE is False
    assert client.get("/").status_code == 200


def test_les_visiteurs_recoivent_une_503(client, catalogue, maintenance):
    reponse = client.get("/materiels/ORD-0001/")
    assert reponse.status_code == 503
    assert reponse["Retry-After"] == "600"
    assert "Maintenance en cours" in reponse.text


def test_une_503_porte_aussi_un_identifiant(client, db, maintenance):
    assert "X-Request-ID" in client.get("/")


def test_un_etudiant_connecte_est_bloque(client, catalogue, maintenance, alice):
    client.force_login(alice)
    assert client.get("/").status_code == 503


def test_l_equipe_garde_l_acces(client, catalogue, maintenance, gestionnaire):
    client.force_login(gestionnaire)
    assert client.get("/").status_code == 200


def test_l_administration_reste_ouverte(client, db, maintenance):
    assert client.get("/admin/login/").status_code == 200
