"""Partie E : mes réservations, annulation, traitement des demandes."""

import pytest

from reservations.models import Reservation


@pytest.fixture
def statut(reservation):
    """statut() : le statut enregistré en base à cet instant."""
    return lambda: Reservation.objects.get(pk=reservation.pk).statut


def test_mes_reservations_exige_une_connexion(client, db):
    assert client.get("/mes-reservations/").url.startswith("/comptes/login/")


def test_chacun_ne_voit_que_ses_reservations(client, reservation, alice, bob):
    client.force_login(alice)
    assert "MacBook Air M3" in client.get("/mes-reservations/").text
    client.force_login(bob)
    assert "aucune réservation" in client.get("/mes-reservations/").text


def test_annuler(client, reservation, alice, statut):
    client.force_login(alice)
    adresse = f"/reservations/{reservation.pk}/annuler/"
    reponse = client.post(adresse, follow=True)
    assert reponse.redirect_chain == [("/mes-reservations/", 302)]
    assert "Réservation annulée." in reponse.text
    assert statut() == "annulee"


def test_annuler_refuse_get(client, reservation, alice, statut):
    client.force_login(alice)
    assert client.get(f"/reservations/{reservation.pk}/annuler/").status_code == 405
    assert statut() == "en_attente"


def test_on_n_annule_pas_la_reservation_d_un_autre(client, reservation, bob, statut):
    client.force_login(bob)
    assert client.post(f"/reservations/{reservation.pk}/annuler/").status_code == 404
    assert statut() == "en_attente"


def test_annuler_deux_fois_affiche_une_erreur(client, reservation, alice):
    client.force_login(alice)
    adresse = f"/reservations/{reservation.pk}/annuler/"
    client.post(adresse, follow=True)
    assert "ne peut plus être annulée" in client.post(adresse, follow=True).text


def test_un_etudiant_ne_traite_pas_les_demandes(client, reservation, alice, statut):
    client.force_login(alice)
    assert client.get("/demandes/").status_code == 403
    adresse = f"/demandes/{reservation.pk}/traiter/"
    assert client.post(adresse, {"decision": "valider"}).status_code == 403
    assert statut() == "en_attente"


def test_le_gestionnaire_voit_les_demandes_en_attente(
    client, reservation, gestionnaire
):
    client.force_login(gestionnaire)
    assert "MacBook Air M3" in client.get("/demandes/").text
    Reservation.objects.update(statut="validee")
    assert "Aucune demande en attente" in client.get("/demandes/").text


@pytest.mark.parametrize(
    ("decision", "attendu"),
    [("valider", "validee"), ("refuser", "refusee"), ("autre", "en_attente")],
)
def test_traiter(client, reservation, gestionnaire, statut, decision, attendu):
    client.force_login(gestionnaire)
    adresse = f"/demandes/{reservation.pk}/traiter/"
    reponse = client.post(adresse, {"decision": decision})
    assert reponse.url == "/demandes/"
    assert statut() == attendu


def test_une_demande_ne_se_traite_qu_une_fois(
    client, reservation, gestionnaire, statut
):
    client.force_login(gestionnaire)
    adresse = f"/demandes/{reservation.pk}/traiter/"
    client.post(adresse, {"decision": "refuser"})
    reponse = client.post(adresse, {"decision": "valider"}, follow=True)
    assert "déjà été traitée" in reponse.text
    assert statut() == "refusee"
