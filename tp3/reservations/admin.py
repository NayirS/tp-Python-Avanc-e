from django.contrib import admin

from .models import Categorie, Materiel, Reservation


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ["nom", "slug"]
    prepopulated_fields = {"slug": ["nom"]}


@admin.register(Materiel)
class MaterielAdmin(admin.ModelAdmin):
    list_display = ["reference", "nom", "categorie", "etat"]
    list_filter = ["etat", "categorie"]
    list_select_related = ["categorie"]
    search_fields = ["reference", "nom"]


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["materiel", "emprunteur", "debut", "fin", "statut"]
    list_filter = ["statut"]
    list_select_related = ["materiel", "emprunteur"]
    date_hierarchy = "debut"
