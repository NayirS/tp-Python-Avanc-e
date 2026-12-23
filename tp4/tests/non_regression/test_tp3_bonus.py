"""Bonus : l'API de disponibilité."""

import pytest

ADRESSE = "/api/materiels/ORD-0001/disponibilite/"


@pytest.mark.parametrize(("debut", "fin", "libre"), [(1, 4, True), (7, 9, False)])
def test_disponibilite(client, reservation, jour, debut, fin, libre):
    periode = {"debut": jour(debut).isoformat(), "fin": jour(fin).isoformat()}
    reponse = client.get(ADRESSE, periode)
    assert reponse.json() == {"reference": "ORD-0001", "libre": libre}


@pytest.mark.parametrize(
    "periode",
    [
        {},
        {"debut": "demain", "fin": "2027-01-01"},
        {"debut": "2027-01-02", "fin": "2027-01-01"},
    ],
)
def test_une_periode_invalide(client, materiel, periode):
    reponse = client.get(ADRESSE, periode)
    assert reponse.status_code == 400
    assert "erreurs" in reponse.json()


def test_un_materiel_inconnu(client, materiel):
    periode = {"debut": "2027-01-01", "fin": "2027-01-02"}
    adresse = "/api/materiels/ZZZ-9999/disponibilite/"
    assert client.get(adresse, periode).status_code == 404
