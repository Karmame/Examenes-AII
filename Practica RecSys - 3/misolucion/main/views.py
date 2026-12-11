#encoding:utf-8
import shelve

from django.conf import settings
from django.db.models import Count
from django.http import HttpResponseRedirect
from django.shortcuts import render
from main.forms import GeneroBusquedaForm, PeliculaBusquedaForm
from main.models import Genero, Pelicula, Puntuacion
from main.populateDB import populate
from main.recommendations import getRecommendations, topMatches, transformPrefs

DATA_RS_PATH = str(settings.BASE_DIR / 'dataRS.dat')


def loadDict():
    Prefs = {}
    for user_id, pelicula_id, rating in Puntuacion.objects.values_list('idUsuario', 'idPelicula_id', 'puntuacion'):
        Prefs.setdefault(int(user_id), {})
        Prefs[int(user_id)][int(pelicula_id)] = float(rating)

    ItemsPrefs = transformPrefs(Prefs)

    with shelve.open(DATA_RS_PATH, flag='n') as shelf:
        shelf['Prefs'] = Prefs
        shelf['ItemsPrefs'] = ItemsPrefs

    return {
        'usuarios': len(Prefs),
        'peliculas': len(ItemsPrefs),
    }


def index(request):
    return render(request, 'index.html')


def populateDatabase(request):
    if request.method == 'POST':
        if 'Aceptar' in request.POST:
            conteos = populate()
            return render(request, 'carga.html', {'conteos': conteos})
        return HttpResponseRedirect('/')
    return render(request, 'confirmacion.html')


def loadRS(request):
    if Puntuacion.objects.count() == 0:
        return render(
            request,
            'mensaje_error.html',
            {'error': 'La base de datos está vacía. Cargue primero la base de datos.'},
        )
    resumen = loadDict()
    return render(request, 'carga_rs.html', {'resumen': resumen})


def peliculas_por_genero(request):
    formulario = GeneroBusquedaForm()
    peliculas = None
    genero_seleccionado = None

    if request.method == 'POST':
        formulario = GeneroBusquedaForm(request.POST)
        if formulario.is_valid():
            id_genero = int(formulario.cleaned_data['genero'])
            genero_seleccionado = Genero.objects.filter(pk=id_genero).first()
            peliculas = (
                Pelicula.objects.filter(generos__id=id_genero)
                .prefetch_related('generos')
                .order_by('director', 'titulo')
            )

    return render(
        request,
        'peliculas_genero.html',
        {
            'formulario': formulario,
            'peliculas': peliculas,
            'genero': genero_seleccionado,
        },
    )


def peliculas_mas_puntuadas(request):
    try:
        with shelve.open(DATA_RS_PATH, flag='r') as shelf:
            ItemsPrefs = shelf['ItemsPrefs']
    except Exception:
        return render(
            request,
            'mensaje_error.html',
            {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'},
        )

    top_peliculas = (
        Pelicula.objects.annotate(num_rating=Count('puntuacion'))
        .filter(num_rating__gt=0)
        .order_by('-num_rating', 'titulo')[:2]
    )

    resultados = []
    for pelicula in top_peliculas:
        similares = []
        if pelicula.idPelicula in ItemsPrefs:
            parecidas = topMatches(ItemsPrefs, pelicula.idPelicula, n=3)
            for similitud, similar_id in parecidas:
                pelicula_similar = Pelicula.objects.filter(pk=similar_id).first()
                if pelicula_similar:
                    similares.append((pelicula_similar, similitud))
        resultados.append((pelicula, similares))

    return render(request, 'peliculas_mas_puntuadas.html', {'resultados': resultados})


def recomendar_usuarios(request):
    formulario = PeliculaBusquedaForm()
    items = None
    pelicula = None
    error = None

    if request.method == 'POST':
        formulario = PeliculaBusquedaForm(request.POST)
        if formulario.is_valid():
            titulo = formulario.cleaned_data['titulo'].strip()
            try:
                with shelve.open(DATA_RS_PATH, flag='r') as shelf:
                    ItemsPrefs = shelf['ItemsPrefs']
            except Exception:
                return render(
                    request,
                    'mensaje_error.html',
                    {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'},
                )

            pelicula = Pelicula.objects.filter(titulo__iexact=titulo).first()
            if pelicula is None:
                pelicula = Pelicula.objects.filter(titulo__icontains=titulo).first()

            if pelicula is None:
                error = f'No existe ninguna película con el título "{titulo}" en la base de datos.'
            elif pelicula.idPelicula not in ItemsPrefs:
                error = f'La película "{pelicula.titulo}" no tiene puntuaciones en el sistema de recomendación.'
            else:
                rankings = getRecommendations(ItemsPrefs, pelicula.idPelicula)
                recomendados = []
                for puntuacion_propuesta, id_usuario in rankings[:2]:
                    recomendados.append((id_usuario, puntuacion_propuesta))
                items = recomendados

    return render(
        request,
        'recomendar_usuarios.html',
        {
            'formulario': formulario,
            'items': items,
            'pelicula': pelicula,
            'error': error,
        },
    )
