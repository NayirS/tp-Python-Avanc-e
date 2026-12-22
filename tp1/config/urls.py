from django.contrib import admin
from django.urls import include, path, register_converter

from reservations.convertisseurs import ReferenceConverter
from reservations.views import etat

register_converter(ReferenceConverter, "reference")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("etat/", etat, name="etat"),
    path("api/", include("reservations.urls_api")),
    path("", include("reservations.urls")),
]

handler404 = "reservations.views.page_introuvable"
