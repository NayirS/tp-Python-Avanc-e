"""Catalogue du matériel, lu dans la base de données."""

from django.db.models import Count, Q, QuerySet

from .models import Categorie, Materiel


class MaterielIntrouvable(Exception):
    """Aucun matériel ne porte cette référence."""


def chercher(reference: str) -> Materiel:
    """Le matériel qui porte cette référence, ou MaterielIntrouvable."""
    try:
        return Materiel.objects.select_related("categorie").get(reference=reference)
    except Materiel.DoesNotExist as erreur:
        raise MaterielIntrouvable(reference) from erreur


def filtrer(*, texte: str = "", categorie: str = "") -> QuerySet[Materiel]:
    """Les matériels qui satisfont tous les critères donnés.

    Le texte est cherché dans le nom et dans la référence. Un critère vide est ignoré.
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


def compter_par_categorie() -> dict[str, int]:
    """Nombre de matériels de chaque catégorie, par ordre alphabétique."""
    categories = Categorie.objects.annotate(nombre=Count("materiels"))
    return {categorie.slug: categorie.nombre for categorie in categories}
