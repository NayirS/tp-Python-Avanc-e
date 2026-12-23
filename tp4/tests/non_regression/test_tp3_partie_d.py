"""Partie D : se connecter et réserver."""

import pytest

from reservations.models import Reservation

RESERVER = "/materiels/ORD-0001/reserver/"


@pytest.fixture
def saisie(jour):
    """saisie(1, 2) : les données du formulaire, de J+1 à J+2."""

    def _saisie(debut, fin, motif="Projet"):
        dates = {"debut": jour(debut).isoformat(), "fin": jour(fin).isoformat()}
        return dates | {"motif": motif}

    return _saisie


def test_se_connecter(client, materiel, alice):
    reponse = client.post("/comptes/login/", {"username": "alice", "password": "x"})
    assert reponse.status_code == 302
    assert reponse.url == "/mes-reservations/"


def test_reserver_exige_une_connexion(client, materiel):
    reponse = client.get(RESERVER)
    assert reponse.status_code == 302
    assert reponse.url == f"/comptes/login/?next={RESERVER}"


def test_le_formulaire_s_affiche_vide(client, materiel, alice):
    client.force_login(alice)
    page = client.get(RESERVER).text
    assert "Réserver : MacBook Air M3" in page
    assert page.count('type="date"') == 2
    assert "csrfmiddlewaretoken" in page
    assert "errorlist" not in page


def test_un_materiel_inconnu(client, materiel, alice, saisie):
    client.force_login(alice)
    assert client.get("/materiels/ZZZ-9999/reserver/").status_code == 404
    reponse = client.post("/materiels/ZZZ-9999/reserver/", saisie(1, 2))
    assert reponse.status_code == 404


def test_reserver(client, materiel, alice, saisie, jour):
    client.force_login(alice)
    reponse = client.post(RESERVER, saisie(1, 2))
    assert reponse.status_code == 302
    assert reponse.url == "/mes-reservations/"
    reservation = Reservation.objects.get()
    assert reservation.emprunteur == alice
    assert reservation.materiel == materiel
    assert (reservation.debut, reservation.fin) == (jour(1), jour(2))


def test_on_ne_choisit_ni_l_emprunteur_ni_le_statut(
    client, materiel, alice, bob, saisie
):
    client.force_login(alice)
    piege = {"emprunteur": bob.pk, "statut": "validee"}
    client.post(RESERVER, saisie(1, 2) | piege)
    reservation = Reservation.objects.get()
    assert reservation.emprunteur == alice
    assert reservation.statut == "en_attente"


@pytest.mark.parametrize(
    ("debut", "fin", "motif", "erreur"),
    [
        (-1, 2, "Projet", "La date de début est déjà passée."),
        (3, 2, "Projet", "La fin précède le début."),
        (6, 8, "Projet", "pas libre sur cette période"),
        (1, 2, "", "obligatoire"),
    ],
)
def test_une_saisie_refusee_reaffiche_le_formulaire(
    client, reservation, bob, saisie, debut, fin, motif, erreur
):
    client.force_login(bob)
    reponse = client.post(RESERVER, saisie(debut, fin, motif))
    assert reponse.status_code == 200
    assert erreur in reponse.text
    assert Reservation.objects.count() == 1


def test_reserver_pour_aujourd_hui_est_permis(client, materiel, alice, saisie):
    client.force_login(alice)
    assert client.post(RESERVER, saisie(0, 0)).status_code == 302
