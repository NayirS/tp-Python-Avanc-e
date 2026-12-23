from django.contrib import admin
from django.urls import include, path, register_converter

from reservations import views
from reservations.convertisseurs import ReferenceConverter

# Une seule fois, et avant les include() : les deux fichiers de routes s'en servent.
register_converter(ReferenceConverter, "reference")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("etat/", views.etat, name="etat"),
    path("comptes/", include("django.contrib.auth.urls")),
    path("api/", include("reservations.urls_api")),
    path("", include("reservations.urls")),
]

handler404 = "reservations.views.page_introuvable"
