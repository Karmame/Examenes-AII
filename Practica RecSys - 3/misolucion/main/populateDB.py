#encoding:utf-8
from django.conf import settings
from django.db import transaction
from main.models import Genero, Pelicula, Puntuacion

DATA_DIR = settings.BASE_DIR / 'data'


@transaction.atomic
def populate():
    Puntuacion.objects.all().delete()
    Pelicula.objects.all().delete()
    Genero.objects.all().delete()

    peliculas_list = []
    generos_nombres = set()
    pelicula_generos_map = {}

    with open(DATA_DIR / 'movies2.txt', 'r', encoding='utf-8-sig') as f:
        for line in f:
            parts = line.rstrip('\r\n').split('\t')
            if len(parts) != 5:
                continue
            id_pelicula = int(parts[0].strip())
            titulo = parts[1].strip()
            director = parts[2].strip()
            id_imdb = parts[3].strip()
            lista_generos = [g.strip() for g in parts[4].split(',') if g.strip()]

            peliculas_list.append(
                Pelicula(
                    idPelicula=id_pelicula,
                    titulo=titulo,
                    director=director,
                    idIMDB=id_imdb,
                )
            )
            pelicula_generos_map[id_pelicula] = lista_generos
            generos_nombres.update(lista_generos)

    Genero.objects.bulk_create([Genero(nombre=g) for g in sorted(generos_nombres)])
    generos_dict = {g.nombre: g.id for g in Genero.objects.all()}

    Pelicula.objects.bulk_create(peliculas_list)

    Through = Pelicula.generos.through
    relaciones = [
        Through(pelicula_id=id_pelicula, genero_id=generos_dict[g_nombre])
        for id_pelicula, lista_g in pelicula_generos_map.items()
        for g_nombre in lista_g
    ]
    Through.objects.bulk_create(relaciones, batch_size=2000)

    puntuaciones_list = []
    with open(DATA_DIR / 'ratings.txt', 'r', encoding='utf-8-sig') as f:
        for line in f:
            parts = line.rstrip('\r\n').split('\t')
            if len(parts) != 3:
                continue
            puntuaciones_list.append(
                Puntuacion(
                    idUsuario=int(parts[0].strip()),
                    idPelicula_id=int(parts[1].strip()),
                    puntuacion=int(parts[2].strip()),
                )
            )
    Puntuacion.objects.bulk_create(puntuaciones_list, batch_size=5000)

    return {
        'generos': Genero.objects.count(),
        'peliculas': Pelicula.objects.count(),
        'puntuaciones': Puntuacion.objects.count(),
    }
