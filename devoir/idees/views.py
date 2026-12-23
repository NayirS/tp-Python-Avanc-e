import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView

from .forms import IdeeForm
from .models import Idee, Vote

logger = logging.getLogger(__name__)


class ListeView(ListView):
    template_name = "idees/liste.html"
    context_object_name = "idees"
    queryset = (
        Idee.objects.avec_votes()
        .exclude(statut=Idee.Statut.ECARTEE)
        .select_related("auteur")
        .order_by("-nombre_votes", "-creee_le")
    )


class FicheView(DetailView):
    template_name = "idees/detail.html"
    context_object_name = "idee"
    queryset = Idee.objects.avec_votes().select_related("auteur")


class ProposerView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = IdeeForm
    template_name = "idees/formulaire.html"
    success_message = "Votre idée est enregistrée."

    def form_valid(self, form):
        form.instance.auteur = self.request.user
        return super().form_valid(form)


@require_POST
@login_required
def voter(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    if idee.auteur == request.user:
        raise PermissionDenied
    _, nouveau = Vote.objects.get_or_create(idee=idee, votant=request.user)
    if nouveau:
        messages.success(request, "Votre vote est enregistré.")
    else:
        messages.warning(request, "Vous avez déjà voté pour cette idée.")
    return redirect(idee)


class ModerationView(PermissionRequiredMixin, ListView):
    permission_required = "idees.moderer_idee"
    raise_exception = True
    template_name = "idees/moderation.html"
    context_object_name = "idees"
    queryset = (
        Idee.objects.filter(statut=Idee.Statut.PROPOSEE)
        .select_related("auteur")
        .order_by("creee_le")
    )


@require_POST
@permission_required("idees.moderer_idee", raise_exception=True)
def changer_statut(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    statut = request.POST.get("statut")
    if statut not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE):
        return HttpResponseBadRequest("Statut inconnu.")
    idee.statut = statut
    idee.save()
    logger.info("Idée %s : statut %s, par %s", idee.pk, statut, request.user)
    return redirect("idees:moderation")
