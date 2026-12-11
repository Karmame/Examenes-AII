#encoding:utf-8
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Genero(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Género')

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ('nombre',)


class Pelicula(models.Model):
    idPelicula = models.IntegerField(primary_key=True, verbose_name='idPelicula')
    titulo = models.TextField(verbose_name='Título')
    director = models.CharField(max_length=150, blank=True, verbose_name='Director')
    idIMDB = models.CharField(max_length=20, verbose_name='idIMDB')
    generos = models.ManyToManyField(Genero, verbose_name='Géneros')

    def __str__(self):
        return self.titulo

    class Meta:
        ordering = ('titulo',)


class Puntuacion(models.Model):
    idUsuario = models.IntegerField(verbose_name='IdUsuario')
    idPelicula = models.ForeignKey(Pelicula, on_delete=models.CASCADE, verbose_name='Película')
    puntuacion = models.IntegerField(
        verbose_name='Puntuación',
        validators=[MinValueValidator(5), MaxValueValidator(50)],
    )

    def __str__(self):
        return f'{self.idUsuario} - {self.idPelicula.titulo}: {self.puntuacion}'

    class Meta:
        ordering = ('idPelicula', 'idUsuario')
