from django import forms
from django.utils import timezone

from .models import Reservation


class ChampDate(forms.DateField):
    """Date saisie avec le calendrier du navigateur, qui impose le format ISO."""

    def __init__(self, **kwargs):
        widget = forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
        super().__init__(widget=widget, input_formats=["%Y-%m-%d"], **kwargs)


class ReservationForm(forms.ModelForm):
    debut = ChampDate(label="Début")
    fin = ChampDate(label="Fin")

    class Meta:
        model = Reservation
        fields = ["debut", "fin", "motif"]

    def clean_debut(self):
        debut = self.cleaned_data["debut"]
        if debut < timezone.localdate():
            raise forms.ValidationError("La date de début est déjà passée.")
        return debut


class PeriodeForm(forms.Form):
    """Bonus : contrôle les paramètres de l'API de disponibilité."""

    debut = ChampDate()
    fin = ChampDate()

    def clean(self):
        donnees = super().clean()
        debut, fin = donnees.get("debut"), donnees.get("fin")
        if debut and fin and fin < debut:
            self.add_error("fin", "La fin précède le début.")
        return donnees
