#encoding:utf-8
import shelve

from django.conf import settings
from django.db.models import Avg, Count
from django.http import HttpResponseRedirect
from django.shortcuts import render
from main.forms import GeneroBusquedaForm, RecomendarAnimesForm
from main.models import Anime, Genero, Puntuacion
from main.populateDB import populate
from main.recommendations import getRecommendations, topMatches, transformPrefs

DATA_RS_PATH = str(settings.BASE_DIR / 'dataRS.dat')


def loadDict():
    Prefs = {}
    for user_id, anime_id, rating in Puntuacion.objects.values_list('idUsuario', 'anime_id', 'puntuacion'):
        Prefs.setdefault(int(user_id), {})
        Prefs[int(user_id)][int(anime_id)] = float(rating)

    ItemsPrefs = transformPrefs(Prefs)

    with shelve.open(DATA_RS_PATH, flag='n') as shelf:
        shelf['Prefs'] = Prefs
        shelf['ItemsPrefs'] = ItemsPrefs

    return {
        'usuarios': len(Prefs),
        'animes': len(ItemsPrefs),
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


def animes_por_genero(request):
    formulario = GeneroBusquedaForm()
    animes = None
    genero_seleccionado = None

    if request.method == 'POST':
        formulario = GeneroBusquedaForm(request.POST)
        if formulario.is_valid():
            id_genero = int(formulario.cleaned_data['genero'])
            genero_seleccionado = Genero.objects.filter(pk=id_genero).first()
            animes = (
                Anime.objects.filter(generos__id=id_genero)
                .prefetch_related('generos')
                .order_by('formato', 'titulo')
            )

    return render(
        request,
        'animes_genero.html',
        {
            'formulario': formulario,
            'animes': animes,
            'genero': genero_seleccionado,
        },
    )


def mejores_animes(request):
    try:
        with shelve.open(DATA_RS_PATH, flag='r') as shelf:
            ItemsPrefs = shelf['ItemsPrefs']
    except Exception:
        return render(
            request,
            'mensaje_error.html',
            {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'},
        )

    top_animes = (
        Anime.objects.annotate(avg_rating=Avg('puntuacion__puntuacion'), num_rating=Count('puntuacion'))
        .filter(num_rating__gt=0)
        .order_by('-avg_rating', '-num_rating')[:3]
    )

    resultados = []
    for anime in top_animes:
        similares = []
        if anime.animeid in ItemsPrefs:
            parecidos = topMatches(ItemsPrefs, anime.animeid, n=2)
            for similitud, similar_id in parecidos:
                anime_similar = Anime.objects.filter(pk=similar_id).first()
                if anime_similar:
                    similares.append((anime_similar, similitud))
        resultados.append((anime, similares))

    return render(request, 'mejores_animes.html', {'resultados': resultados})


def recomendar_animes(request):
    formulario = RecomendarAnimesForm()
    items = None
    id_usuario = None
    formato_seleccionado = None
    error = None

    if request.method == 'POST':
        formulario = RecomendarAnimesForm(request.POST)
        if formulario.is_valid():
            id_usuario = formulario.cleaned_data['idUsuario']
            formato_seleccionado = formulario.cleaned_data['formato']
            try:
                with shelve.open(DATA_RS_PATH, flag='r') as shelf:
                    Prefs = shelf['Prefs']
            except Exception:
                return render(
                    request,
                    'mensaje_error.html',
                    {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'},
                )

            if id_usuario not in Prefs:
                error = f'No existe el usuario con Id {id_usuario} en el sistema de recomendación.'
            else:
                rankings = getRecommendations(Prefs, id_usuario)
                animes_formato = {
                    a.animeid: a
                    for a in Anime.objects.filter(formato=formato_seleccionado)
                }
                recomendados = []
                for puntuacion_propuesta, anime_id in rankings:
                    if anime_id in animes_formato:
                        recomendados.append((animes_formato[anime_id], puntuacion_propuesta))
                        if len(recomendados) == 2:
                            break
                items = recomendados

    return render(
        request,
        'recomendar_animes.html',
        {
            'formulario': formulario,
            'items': items,
            'id_usuario': id_usuario,
            'formato': formato_seleccionado,
            'error': error,
        },
    )
