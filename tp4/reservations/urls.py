from django.urls import path

from . import views

app_name = "reservations"

urlpatterns = [
    path("", views.CatalogueView.as_view(), name="catalogue"),
    path(
        "categories/<slug:categorie>/", views.CategorieView.as_view(), name="categorie"
    ),
    path(
        "materiels/<reference:reference>/",
        views.MaterielView.as_view(),
        name="materiel",
    ),
    path(
        "materiels/<reference:reference>/reserver/",
        views.ReserverView.as_view(),
        name="reserver",
    ),
    path(
        "mes-reservations/",
        views.MesReservationsView.as_view(),
        name="mes-reservations",
    ),
    path("reservations/<int:pk>/annuler/", views.annuler, name="annuler"),
    path("demandes/", views.DemandesView.as_view(), name="demandes"),
    path("demandes/<int:pk>/traiter/", views.traiter, name="traiter"),
]
