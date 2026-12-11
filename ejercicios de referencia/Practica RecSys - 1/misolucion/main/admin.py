#encoding:utf-8
from django.contrib import admin
from main.models import Anime, Genero, Puntuacion

admin.site.register(Genero)
admin.site.register(Anime)
admin.site.register(Puntuacion)
