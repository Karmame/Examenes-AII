#encoding:utf-8
from django import forms
from main.models import Genero


class GeneroBusquedaForm(forms.Form):
    genero = forms.ModelChoiceField(label='Género', queryset=Genero.objects.all())

class PeliculaBusquedaForm(forms.Form):
    titulo = forms.CharField(label='Título de la película', widget=forms.TextInput, required=True)
