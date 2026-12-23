"""Bonus : commande expirer_demandes."""

from io import StringIO

import pytest
from django.core.management import call_command

from .conftest import modele


@pytest.mark.parametrize(
    ("debut", "statut", "attendu"),
    [
        (-1, "en_attente", "refusee"),
        (0, "en_attente", "en_attente"),
        (-1, "validee", "validee"),
    ],
)
def test_expirer_demandes(materiel, alice, jour, debut, statut, attendu):
    reservation = modele("Reservation").objects.create(
        materiel=materiel,
        emprunteur=alice,
        debut=jour(debut),
        fin=jour(2),
        motif="x",
        statut=statut,
    )
    sortie = StringIO()
    call_command("expirer_demandes", stdout=sortie)
    reservation.refresh_from_db()
    assert reservation.statut == attendu
    nombre = 1 if attendu != statut else 0
    assert f"{nombre} demande(s)" in sortie.getvalue()
