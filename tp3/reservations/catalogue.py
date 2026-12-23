"""Catalogue du matériel, lu dans la base de données."""

from django.db.models import Count, Q

from .models import Categorie, Materiel


class MaterielIntrouvable(Exception):
    """Aucun matériel ne porte cette référence."""


def chercher(reference):
    """Le matériel qui porte cette référence, ou MaterielIntrouvable."""
    try:
        return Materiel.objects.select_related("categorie").get(reference=reference)
    except Materiel.DoesNotExist as erreur:
        raise MaterielIntrouvable(reference) from erreur


def filtrer(*, texte="", categorie=""):
    """Les matériels qui satisfont tous les critères donnés.

    La catégorie est désignée par son slug. Un critère vide est ignoré.
    """
    materiels = Materiel.objects.select_related("categorie")
    texte = texte.strip()
    if texte:
        materiels = materiels.filter(
            Q(nom__icontains=texte) | Q(reference__icontains=texte)
        )
    if categorie:
        materiels = materiels.filter(categorie__slug=categorie)
    return materiels


def compter_par_categorie():
    """Nombre de matériels de chaque catégorie : {slug: nombre}, triées par nom."""
    categories = Categorie.objects.annotate(nombre=Count("materiels"))
    return dict(categories.values_list("slug", "nombre"))
