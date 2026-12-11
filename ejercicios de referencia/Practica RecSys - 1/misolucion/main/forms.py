#encoding:utf-8
from django import forms
from main.models import Anime, Genero


class GeneroBusquedaForm(forms.Form):
    genero = forms.ChoiceField(label='Género', choices=[])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['genero'].choices = [
            (g.id, g.nombre) for g in Genero.objects.all().order_by('nombre')
        ]


class RecomendarAnimesForm(forms.Form):
    idUsuario = forms.IntegerField(label='Id de Usuario', widget=forms.TextInput, required=True)
    formato = forms.ChoiceField(label='Formato de emisión', choices=[])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        formatos = Anime.objects.values_list('formato', flat=True).distinct().order_by('formato')
        self.fields['formato'].choices = [(f, f) for f in formatos]
