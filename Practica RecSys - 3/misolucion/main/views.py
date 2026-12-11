#encoding:utf-8
from main.models import Pelicula, Puntuacion
from main.populateDB import populate
from main.forms import GeneroBusquedaForm, PeliculaBusquedaForm
from django.shortcuts import render
from django.http.response import HttpResponseRedirect
from django.db.models import Count
from main.recommendations import transformPrefs, getRecommendations, topMatches
import shelve


# Funcion que carga en el diccionario Prefs todas las puntuaciones de usuarios a peliculas. Tambien carga el diccionario inverso
# Serializa los resultados en dataRS.dat
def loadDict():
    Prefs = {}  # matriz de usuarios y puntuaciones a cada item
    shelf = shelve.open("dataRS.dat")
    ratings = Puntuacion.objects.all()
    for ra in ratings:
        user = int(ra.idUsuario)
        itemid = int(ra.idPelicula_id)
        rating = float(ra.puntuacion)
        Prefs.setdefault(user, {})
        Prefs[user][itemid] = rating
    shelf['Prefs'] = Prefs
    shelf['ItemsPrefs'] = transformPrefs(Prefs)
    shelf.close()


def index(request):
    return render(request, 'index.html')


def populateDatabase(request):
    if request.method == 'POST':
        if 'Aceptar' in request.POST:
            g, p, r = populate()
            conteos = {'generos': g, 'peliculas': p, 'puntuaciones': r}
            return render(request, 'carga.html', {'conteos': conteos})
        return HttpResponseRedirect('/')
    return render(request, 'confirmacion.html')


def loadRS(request):
    loadDict()
    return render(request, 'carga_rs.html')


def peliculas_por_genero(request):
    formulario = GeneroBusquedaForm()
    peliculas = None
    genero = None

    if request.method == 'POST':
        formulario = GeneroBusquedaForm(request.POST)
        if formulario.is_valid():
            genero = formulario.cleaned_data['genero']
            peliculas = Pelicula.objects.filter(generos=genero).prefetch_related('generos').order_by('director', 'titulo')

    return render(request, 'peliculas_genero.html', {'formulario': formulario, 'peliculas': peliculas, 'genero': genero})


def peliculas_mas_puntuadas(request):
    shelf = shelve.open("dataRS.dat")
    if 'ItemsPrefs' not in shelf:
        shelf.close()
        return render(request, 'mensaje_error.html', {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'})
    ItemsPrefs = shelf['ItemsPrefs']
    shelf.close()

    top_peliculas = Pelicula.objects.annotate(num_rating=Count('puntuacion')).filter(num_rating__gt=0).order_by('-num_rating', 'titulo')[:2]

    resultados = []
    for pelicula in top_peliculas:
        peliculas = []
        similaridad = []
        if pelicula.idPelicula in ItemsPrefs:
            parecidas = topMatches(ItemsPrefs, int(pelicula.idPelicula), n=3)
            for re in parecidas:
                peliculas.append(Pelicula.objects.get(pk=re[1]))
                similaridad.append(re[0])
        similares = zip(peliculas, similaridad)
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
            pelicula = Pelicula.objects.filter(titulo__iexact=titulo).first()
            if pelicula is None:
                pelicula = Pelicula.objects.filter(titulo__icontains=titulo).first()

            if pelicula is None:
                error = f'No existe ninguna película con el título "{titulo}" en la base de datos.'
            else:
                shelf = shelve.open("dataRS.dat")
                if 'ItemsPrefs' not in shelf:
                    shelf.close()
                    return render(request, 'mensaje_error.html', {'error': 'Debe cargar primero el Sistema de Recomendación (opción Cargar RecSys).'})
                Prefs = shelf['ItemsPrefs']
                shelf.close()

                if pelicula.idPelicula not in Prefs:
                    error = f'La película "{pelicula.titulo}" no tiene puntuaciones en el sistema de recomendación.'
                else:
                    rankings = getRecommendations(Prefs, int(pelicula.idPelicula))
                    recomendadas = rankings[:2]
                    usuarios = []
                    puntuaciones = []
                    for re in recomendadas:
                        usuarios.append(re[1])
                        puntuaciones.append(re[0])
                    items = zip(usuarios, puntuaciones)

    return render(request, 'recomendar_usuarios.html', {'formulario': formulario, 'items': items, 'pelicula': pelicula, 'error': error})
