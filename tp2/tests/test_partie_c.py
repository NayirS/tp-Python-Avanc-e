"""Partie C : modèle Reservation, contrainte et requêtes métier."""

import pytest
from django.db import IntegrityError

from .conftest import modele


def test_une_reservation_commence_en_attente(reservation):
    assert reservation.statut == "en_attente"
    assert reservation.creee_le is not None


def test_la_base_refuse_une_periode_inversee(materiel, alice, jour):
    with pytest.raises(IntegrityError):
        modele("Reservation").objects.create(
            materiel=materiel, emprunteur=alice, debut=jour(3), fin=jour(1), motif="x"
        )


def test_un_seul_jour_est_permis(materiel, alice, jour):
    modele("Reservation").objects.create(
        materiel=materiel, emprunteur=alice, debut=jour(1), fin=jour(1), motif="x"
    )


@pytest.mark.parametrize(
    ("statut", "active"),
    [("en_attente", 1), ("validee", 1), ("refusee", 0), ("annulee", 0)],
)
def test_actives(reservation, statut, active):
    Reservation = modele("Reservation")
    Reservation.objects.update(statut=statut)
    assert Reservation.objects.actives().count() == active


@pytest.mark.parametrize(
    ("debut", "fin", "chevauche"),
    [
        (1, 4, 0),  # juste avant
        (8, 9, 0),  # juste après
        (1, 5, 1),  # touche le premier jour
        (7, 9, 1),  # touche le dernier jour
        (6, 6, 1),  # à l'intérieur
        (1, 9, 1),  # englobe
    ],
)
def test_chevauchant(reservation, jour, debut, fin, chevauche):
    resultat = modele("Reservation").objects.chevauchant(jour(debut), jour(fin))
    assert resultat.count() == chevauche


def test_materiels_libres(reservation, jour):
    references = {
        m.reference for m in modele("Materiel").objects.libres(jour(5), jour(5))
    }
    assert "ORD-0002" in references
    assert "ORD-0001" not in references, "ORD-0001 est réservé ce jour-là"
    assert "VID-0001" not in references, "VID-0001 est en maintenance"


def test_un_materiel_se_libere_apres_une_annulation(reservation, jour):
    modele("Reservation").objects.update(statut="annulee")
    libres = modele("Materiel").objects.libres(jour(5), jour(5))
    assert libres.filter(reference="ORD-0001").exists()
