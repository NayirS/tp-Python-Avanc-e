from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import DetailView, FormView, ListView

from . import services
from .catalogue import (
    MaterielIntrouvable,
    chercher,
    compter_par_categorie,
    filtrer,
)
from .forms import PeriodeForm, ReservationForm
from .models import Categorie, Materiel, Reservation

# --- Catalogue


class CatalogueView(ListView):
    template_name = "reservations/catalogue.html"
    context_object_name = "materiels"
    paginate_by = 12
    titre = "Catalogue"

    def get_queryset(self):
        return filtrer(texte=self.request.GET.get("q", ""))

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            titre=self.titre,
            categories=compter_par_categorie(),
            q=self.request.GET.get("q", ""),
            **kwargs,
        )


class CategorieView(CatalogueView):
    def get_queryset(self):
        categorie = get_object_or_404(Categorie, slug=self.kwargs["categorie"])
        self.titre = categorie.nom
        return filtrer(categorie=categorie.slug)


class MaterielView(DetailView):
    queryset = Materiel.objects.select_related("categorie")
    template_name = "reservations/materiel.html"
    slug_field = slug_url_kwarg = "reference"


# --- Réservations d'un étudiant


class ReserverView(LoginRequiredMixin, FormView):
    form_class = ReservationForm
    template_name = "reservations/reserver.html"
    success_url = reverse_lazy("reservations:mes-reservations")

    def get_context_data(self, **kwargs):
        materiel = get_object_or_404(Materiel, reference=self.kwargs["reference"])
        return super().get_context_data(materiel=materiel, **kwargs)

    def form_valid(self, form):
        try:
            services.reserver(
                reference=self.kwargs["reference"],
                emprunteur=self.request.user,
                **form.cleaned_data,
            )
        except MaterielIntrouvable as erreur:
            raise Http404 from erreur
        except services.MaterielIndisponible:
            form.add_error(None, "Ce matériel n'est pas libre sur cette période.")
            return self.form_invalid(form)
        messages.success(self.request, "Votre demande est enregistrée.")
        return super().form_valid(form)


class MesReservationsView(LoginRequiredMixin, ListView):
    template_name = "reservations/mes_reservations.html"
    context_object_name = "reservations"

    def get_queryset(self):
        return self.request.user.reservations.select_related("materiel")


@require_POST
@login_required
def annuler(request, pk):
    # Filtrer sur l'emprunteur : la réservation d'un autre donne une 404.
    reservation = get_object_or_404(Reservation, pk=pk, emprunteur=request.user)
    try:
        services.annuler(reservation)
    except services.TransitionInterdite:
        messages.error(request, "Cette réservation ne peut plus être annulée.")
    else:
        messages.success(request, "Réservation annulée.")
    return redirect("reservations:mes-reservations")


# --- Traitement des demandes, par les gestionnaires


class DemandesView(PermissionRequiredMixin, ListView):
    permission_required = "reservations.traiter_reservation"
    template_name = "reservations/demandes.html"
    context_object_name = "demandes"
    queryset = (
        Reservation.objects.filter(statut=Reservation.Statut.EN_ATTENTE)
        .select_related("materiel", "emprunteur")
        .order_by("debut")
    )


@require_POST
@permission_required("reservations.traiter_reservation", raise_exception=True)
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
        messages.success(request, "Demande traitée.")
    return redirect("reservations:demandes")


# --- API et pages techniques


def etat(request):
    return HttpResponse("OK", content_type="text/plain")


def api_liste(request):
    return JsonResponse({"materiels": [materiel.en_dict() for materiel in filtrer()]})


def api_detail(request, reference):
    try:
        return JsonResponse(chercher(reference).en_dict())
    except MaterielIntrouvable:
        return JsonResponse({"erreur": "Matériel inconnu"}, status=404)


@require_GET
def api_disponibilite(request, reference):
    """Bonus : le matériel est-il libre du `debut` au `fin` demandés ?"""
    form = PeriodeForm(request.GET)
    if not form.is_valid():
        return JsonResponse({"erreurs": form.errors}, status=400)
    try:
        materiel = chercher(reference)
    except MaterielIntrouvable:
        return JsonResponse({"erreur": "Matériel inconnu"}, status=404)
    libres = Materiel.objects.libres(**form.cleaned_data)
    libre = libres.filter(pk=materiel.pk).exists()
    return JsonResponse({"reference": reference, "libre": libre})


def page_introuvable(request, exception):
    return render(request, "reservations/404.html", status=404)
