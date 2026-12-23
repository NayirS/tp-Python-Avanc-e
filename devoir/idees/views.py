from django.views.generic import DetailView, ListView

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
