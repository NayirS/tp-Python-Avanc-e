from dataclasses import asdict

from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render

from .catalogue import (
    MATERIELS,
    MaterielIntrouvable,
    chercher,
    compter_par_categorie,
    filtrer,
)
from .decorateurs import chronometrer


def etat(request):
    return HttpResponse("OK", content_type="text/plain")


@chronometrer
def catalogue(request):
    q = request.GET.get("q", "")
    contexte = {
        "titre": "Catalogue",
        "materiels": filtrer(texte=q),
        "categories": compter_par_categorie(),
        "q": q,
    }
    return render(request, "reservations/catalogue.html", contexte)


def par_categorie(request, categorie):
    categories = compter_par_categorie()
    if categorie not in categories:
        raise Http404("Catégorie inconnue")
    contexte = {
        "titre": categorie.capitalize(),
        "materiels": filtrer(categorie=categorie),
        "categories": categories,
    }
    return render(request, "reservations/catalogue.html", contexte)


def fiche(request, reference):
    try:
        materiel = chercher(reference)
    except MaterielIntrouvable as erreur:
        raise Http404("Matériel inconnu") from erreur
    return render(request, "reservations/materiel.html", {"materiel": materiel})


def api_liste(request):
    return JsonResponse({"materiels": [asdict(materiel) for materiel in MATERIELS]})


def api_detail(request, reference):
    try:
        materiel = chercher(reference)
    except MaterielIntrouvable:
        return JsonResponse({"erreur": "Matériel inconnu"}, status=404)
    return JsonResponse(asdict(materiel))


def page_introuvable(request, exception):
    return render(request, "reservations/404.html", status=404)
