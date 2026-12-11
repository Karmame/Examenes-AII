from django.contrib import admin
from django.urls import path
from main import views

urlpatterns = [
    path('', views.index),
    path('index.html/', views.index),
    path('populate/', views.populateDatabase),
    path('loadRS/', views.loadRS),
    path('animes_genero/', views.animes_por_genero),
    path('mejores_animes/', views.mejores_animes),
    path('recomendar_animes/', views.recomendar_animes),
    path('admin/', admin.site.urls),
]
