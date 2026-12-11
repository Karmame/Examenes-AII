from django.contrib import admin
from django.urls import path
from main import views

urlpatterns = [
    path('', views.index),
    path('index.html/', views.index),
    path('populate/', views.populateDatabase),
    path('loadRS/', views.loadRS),
    path('peliculas_genero/', views.peliculas_por_genero),
    path('peliculas_mas_puntuadas/', views.peliculas_mas_puntuadas),
    path('recomendar_usuarios/', views.recomendar_usuarios),
    path('admin/', admin.site.urls),
]
