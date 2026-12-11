#encoding:utf-8
from main.models import Genero, Pelicula, Puntuacion

path = "data"

def populateGenero():
    Genero.objects.all().delete()

    generos_unicos = set()
    fileobj = open(path + "\\movies2.txt", "r", encoding="utf-8")
    for line in fileobj.readlines():
        rip = str(line.strip()).split('\t')
        if len(rip) > 4 and rip[4].strip():
            for g in rip[4].strip().split(','):
                if g.strip():
                    generos_unicos.add(g.strip())
    fileobj.close()

    lista = [Genero(nombre=nombre_gen) for nombre_gen in generos_unicos]
    Genero.objects.bulk_create(lista)

    return len(lista)


def populatePelicula():
    Pelicula.objects.all().delete()

    fileobj = open(path + "\\movies2.txt", "r", encoding="utf-8")
    for line in fileobj.readlines():
        rip = str(line.strip()).split('\t')
        if len(rip) < 4:
            continue
        peli = Pelicula(
            idPelicula=int(rip[0].strip()),
            titulo=str(rip[1].strip()),
            director=str(rip[2].strip()),
            idIMDB=str(rip[3].strip())
        )
        peli.save()

        if len(rip) > 4 and rip[4].strip():
            lista_aux = []
            for g in rip[4].strip().split(','):
                if g.strip():
                    lista_aux.append(Genero.objects.get(nombre=g.strip()))
            peli.generos.set(lista_aux)

    fileobj.close()

    return Pelicula.objects.count()


def populatePuntuacion():
    Puntuacion.objects.all().delete()

    lista = []
    fileobj = open(path + "\\ratings.txt", "r", encoding="utf-8")
    for line in fileobj.readlines():
        rip = str(line.strip()).split('\t')
        if len(rip) < 3:
            continue
        lista.append(Puntuacion(
            idUsuario=int(rip[0].strip()),
            idPelicula=Pelicula.objects.get(idPelicula=int(rip[1].strip())),
            puntuacion=int(rip[2].strip())
        ))
    fileobj.close()
    Puntuacion.objects.bulk_create(lista)

    return len(lista)


def populate():
    g = populateGenero()
    p = populatePelicula()
    r = populatePuntuacion()
    return (g, p, r)