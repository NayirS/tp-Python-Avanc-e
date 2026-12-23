from django.urls import path

from . import views

app_name = "idees"

urlpatterns = [
    path("", views.ListeView.as_view(), name="liste"),
    path("idees/nouvelle/", views.ProposerView.as_view(), name="proposer"),
    path("idees/<int:pk>/", views.FicheView.as_view(), name="detail"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
]
