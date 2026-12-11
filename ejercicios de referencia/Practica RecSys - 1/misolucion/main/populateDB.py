#encoding:utf-8
import csv

from django.conf import settings
from django.db import transaction
from main.models import Anime, Genero, Puntuacion

DATA_DIR = settings.BASE_DIR / 'data'


@transaction.atomic
def populate():
    Puntuacion.objects.all().delete()
    Anime.objects.all().delete()
    Genero.objects.all().delete()

    animes_list = []
    generos_nombres = set()
    anime_generos_map = {}

    with open(DATA_DIR / 'anime.csv', 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            anime_id = int(row['anime_id'].strip())
            titulo = row['name'].strip()
            formato = row['type'].strip()
            episodios = row['episodes'].strip()
            lista_generos = [g.strip() for g in row['genre'].split(',') if g.strip()]

            animes_list.append(
                Anime(
                    animeid=anime_id,
                    titulo=titulo,
                    formato=formato,
                    episodios=episodios,
                )
            )
            anime_generos_map[anime_id] = lista_generos
            generos_nombres.update(lista_generos)

    Genero.objects.bulk_create([Genero(nombre=g) for g in sorted(generos_nombres)])
    generos_dict = {g.nombre: g.id for g in Genero.objects.all()}

    Anime.objects.bulk_create(animes_list)

    Through = Anime.generos.through
    relaciones = [
        Through(anime_id=anime_id, genero_id=generos_dict[g_nombre])
        for anime_id, lista_g in anime_generos_map.items()
        for g_nombre in lista_g
    ]
    Through.objects.bulk_create(relaciones, batch_size=2000)

    puntuaciones_list = []
    with open(DATA_DIR / 'ratings.csv', 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            puntuaciones_list.append(
                Puntuacion(
                    idUsuario=int(row['user_id'].strip()),
                    anime_id=int(row['anime_id'].strip()),
                    puntuacion=int(row['rating'].strip()),
                )
            )
    Puntuacion.objects.bulk_create(puntuaciones_list, batch_size=5000)

    return {
        'generos': Genero.objects.count(),
        'animes': Anime.objects.count(),
        'puntuaciones': Puntuacion.objects.count(),
    }
