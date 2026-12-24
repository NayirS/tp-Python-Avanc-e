"""Partie A : filtre, balise d'inclusion, partiel et context processor."""

import pytest
from django.template.loader import get_template

from reservations.models import Materiel, Reservation


def test_le_filtre_duree(reservation):
    from reservations.templatetags.reservations_extras import duree

    assert duree(reservation) == 3  # de J+5 à J+7, les deux inclus


def test_mes_reservations_affiche_la_duree(client, reservation, alice, jour):
    Reservation.objects.create(
        materiel=reservation.materiel, emprunteur=alice, debut=jour(1), fin=jour(1)
    )
    client.force_login(alice)
    page = client.get("/mes-reservations/").text
    assert "<td>3 jours</td>" in page
    assert "<td>1 jour</td>" in page


@pytest.mark.parametrize(
    ("statut", "attendu"),
    [
        (Reservation.Statut.EN_ATTENTE, '<span class="badge orange">En attente</span>'),
        (Reservation.Statut.VALIDEE, '<span class="badge vert">Validée</span>'),
        (Reservation.Statut.REFUSEE, '<span class="badge rouge">Refusée</span>'),
        (Reservation.Statut.ANNULEE, '<span class="badge gris">Annulée</span>'),
    ],
)
def test_le_badge_de_statut(client, reservation, alice, statut, attendu):
    reservation.statut = statut
    reservation.save()
    client.force_login(alice)
    reponse = client.get("/mes-reservations/")
    assert attendu in reponse.text
    assert "reservations/partiels/badge.html" in [t.name for t in reponse.templates]


@pytest.fixture
def grand_parc(materiel):
    """13 matériels de plus : le catalogue passe sur deux pages."""
    for n in range(13):
        Materiel.objects.create(
            reference=f"PCX-{n:04d}",
            nom=f"Portable {n}",
            categorie=materiel.categorie,
        )


def test_la_pagination_est_un_partiel(client, grand_parc):
    get_template("reservations/partiels/pagination.html")
    reponse = client.get("/")
    assert "reservations/partiels/pagination.html" in [
        t.name for t in reponse.templates
    ]
    assert "Suivant" in reponse.text


def test_le_gestionnaire_voit_le_nombre_de_demandes(client, reservation, gestionnaire):
    client.force_login(gestionnaire)
    assert "Demandes (1)" in client.get("/").text


def test_le_nombre_est_dans_toutes_les_pages(client, reservation, gestionnaire):
    client.force_login(gestionnaire)
    reponse = client.get("/materiels/ORD-0001/")
    assert reponse.context["demandes_en_attente"] == 1


def test_un_etudiant_n_a_pas_le_compteur(client, reservation, alice):
    client.force_login(alice)
    reponse = client.get("/")
    assert "demandes_en_attente" not in reponse.context
    assert "Demandes (" not in reponse.text


def test_un_visiteur_anonyme_n_a_pas_le_compteur(client, reservation):
    reponse = client.get("/")
    assert reponse.status_code == 200
    assert "demandes_en_attente" not in reponse.context
