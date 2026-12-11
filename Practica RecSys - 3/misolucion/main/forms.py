#encoding:utf-8
from django import forms
from main.models import Genero


class GeneroBusquedaForm(forms.Form):
    genero = forms.ChoiceField(label='Género', choices=[])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['genero'].choices = [
            (g.id, g.nombre) for g in Genero.objects.all().order_by('nombre')
        ]


class PeliculaBusquedaForm(forms.Form):
    titulo = forms.CharField(label='Título de la película', widget=forms.TextInput, required=True)
