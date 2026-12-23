from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView

from . import services
from .catalogue import (
    MaterielIntrouvable,
    chercher,
    compter_par_categorie,
    filtrer,
)
from .forms import PeriodeForm, ReservationForm
from .models import Categorie, Materiel, Reservation

PERMISSION_TRAITER = "reservations.traiter_reservation"


def etat(request):
    return HttpResponse("OK", content_type="text/plain")


# Catalogue


class CatalogueView(ListView):
    template_name = "reservations/catalogue.html"
    context_object_name = "materiels"
    paginate_by = 12

    def get_queryset(self):
        return filtrer(texte=self.request.GET.get("q", ""))

    def get_titre(self):
        return "Catalogue"

    def get_context_data(self, **kwargs):
        contexte = super().get_context_data(**kwargs)
        contexte["titre"] = self.get_titre()
        contexte["categories"] = compter_par_categorie()
        contexte["q"] = self.request.GET.get("q", "")
        return contexte


class CategorieView(CatalogueView):
    def get_queryset(self):
        self.categorie = get_object_or_404(Categorie, slug=self.kwargs["categorie"])
        return super().get_queryset().filter(categorie=self.categorie)

    def get_titre(self):
        return self.categorie.nom


class MaterielView(DetailView):
    queryset = Materiel.objects.select_related("categorie")
    template_name = "reservations/materiel.html"
    context_object_name = "materiel"
    slug_field = "reference"
    slug_url_kwarg = "reference"


# Réservations de l'utilisateur connecté


class MesReservationsView(LoginRequiredMixin, ListView):
    template_name = "reservations/mes_reservations.html"
    context_object_name = "reservations"

    def get_queryset(self):
        return self.request.user.reservations.select_related("materiel")


@login_required
def reserver(request, reference):
    materiel = get_object_or_404(Materiel, reference=reference)
    if request.method == "POST":
        form = ReservationForm(request.POST)
        if form.is_valid():
            try:
                services.reserver(
                    reference=reference, emprunteur=request.user, **form.cleaned_data
                )
            except services.MaterielIndisponible:
                form.add_error(None, "Ce matériel n'est pas libre sur cette période.")
            else:
                messages.success(request, "Votre demande est enregistrée.")
                return redirect("reservations:mes-reservations")
    else:
        form = ReservationForm()
    contexte = {"materiel": materiel, "form": form}
    return render(request, "reservations/reserver.html", contexte)


@require_POST
@login_required
def annuler(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, emprunteur=request.user)
    try:
        services.annuler(reservation)
    except services.TransitionInterdite:
        messages.error(request, "Cette réservation ne peut plus être annulée.")
    else:
        messages.success(request, "Réservation annulée.")
    return redirect("reservations:mes-reservations")


# Demandes à traiter par les gestionnaires


class DemandesView(PermissionRequiredMixin, ListView):
    permission_required = PERMISSION_TRAITER
    queryset = Reservation.objects.filter(
        statut=Reservation.Statut.EN_ATTENTE
    ).select_related("materiel", "emprunteur")
    template_name = "reservations/demandes.html"
    context_object_name = "demandes"


@require_POST
@login_required
@permission_required(PERMISSION_TRAITER, raise_exception=True)
def traiter(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    decision = request.POST.get("decision")
    if decision not in ("valider", "refuser"):
        messages.error(request, "Décision inconnue.")
        return redirect("reservations:demandes")
    try:
        services.traiter(reservation, accepter=decision == "valider")
    except services.TransitionInterdite:
        messages.error(request, "Cette demande a déjà été traitée.")
    else:
        messages.success(request, "Votre décision est enregistrée.")
    return redirect("reservations:demandes")


# API JSON


def api_liste(request):
    return JsonResponse({"materiels": [materiel.en_dict() for materiel in filtrer()]})


def api_detail(request, reference):
    try:
        return JsonResponse(chercher(reference).en_dict())
    except MaterielIntrouvable:
        return JsonResponse({"erreur": "Matériel inconnu"}, status=404)


def api_disponibilite(request, reference):
    try:
        materiel = chercher(reference)
    except MaterielIntrouvable:
        return JsonResponse({"erreur": "Matériel inconnu"}, status=404)
    form = PeriodeForm(request.GET)
    if not form.is_valid():
        return JsonResponse({"erreurs": form.errors.get_json_data()}, status=400)
    libres = Materiel.objects.libres(**form.cleaned_data)
    libre = libres.filter(pk=materiel.pk).exists()
    return JsonResponse({"reference": reference, "libre": libre})


def page_introuvable(request, exception):
    return render(request, "reservations/404.html", status=404)
