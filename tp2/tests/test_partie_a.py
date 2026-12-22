"""Partie A : modèles Categorie et Materiel, migrations."""

from io import StringIO

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.db.models import ProtectedError

from .conftest import modele


def test_les_donnees_se_chargent(catalogue):
    assert modele("Categorie").objects.count() == 3
    assert modele("Materiel").objects.count() == 8


def test_les_migrations_sont_a_jour(db):
    modele("Materiel")
    sortie = StringIO()
    call_command("makemigrations", "--check", "--dry-run", stdout=sortie)
    assert "No changes detected" in sortie.getvalue()


def test_affichage_et_ordre(catalogue):
    assert [str(c) for c in modele("Categorie").objects.all()] == [
        "Audiovisuel",
        "Ordinateurs",
        "Salles",
    ]
    assert str(modele("Materiel").objects.first()) == "Caméra Sony ZV-E10 (CAM-0001)"


def test_l_etat_par_defaut_est_en_service(catalogue):
    materiel = modele("Materiel")(reference="ORD-0009", nom="PC")
    assert materiel.etat == "en_service"
    assert materiel.get_etat_display() == "En service"


def test_la_reference_est_unique(materiel):
    with pytest.raises(IntegrityError):
        modele("Materiel").objects.create(
            reference="ORD-0001", nom="Doublon", categorie=materiel.categorie
        )


@pytest.mark.parametrize("reference", ["ord-0001", "ORD-1", "ORD0001"])
def test_le_format_de_la_reference_est_controle(materiel, reference):
    materiel.reference = reference
    with pytest.raises(ValidationError) as erreur:
        materiel.full_clean()
    assert "reference" in erreur.value.message_dict


def test_on_ne_supprime_pas_une_categorie_utilisee(materiel):
    with pytest.raises(ProtectedError):
        materiel.categorie.delete()


def test_adresse_de_la_fiche(materiel):
    assert materiel.get_absolute_url() == "/materiels/ORD-0001/"
