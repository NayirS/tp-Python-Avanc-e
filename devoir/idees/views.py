from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import CreateView, DetailView, ListView

from .forms import IdeeForm
from .models import Idee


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
