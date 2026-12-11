#encoding:utf-8
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Genero(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Género')

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ('nombre',)


class Anime(models.Model):
    animeid = models.IntegerField(primary_key=True, verbose_name='AnimeId')
    titulo = models.TextField(verbose_name='Título')
    generos = models.ManyToManyField(Genero, verbose_name='Géneros')
    formato = models.CharField(max_length=50, verbose_name='Formato de emisión')
    episodios = models.CharField(max_length=20, verbose_name='Número de episodios')

    def __str__(self):
        return self.titulo

    class Meta:
        ordering = ('titulo',)


class Puntuacion(models.Model):
    idUsuario = models.IntegerField(verbose_name='IdUsuario')
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, verbose_name='Anime')
    puntuacion = models.IntegerField(
        verbose_name='Puntuación',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )

    def __str__(self):
        return f'{self.idUsuario} - {self.anime.titulo}: {self.puntuacion}'

    class Meta:
        ordering = ('anime', 'idUsuario')
