#encoding:utf-8
from django.contrib import admin
from main.models import Genero, Pelicula, Puntuacion

admin.site.register(Genero)
admin.site.register(Pelicula)
admin.site.register(Puntuacion)
