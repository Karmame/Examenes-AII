from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import re, os, shutil
from datetime import datetime
from whoosh import query
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, DATETIME, KEYWORD
from whoosh.qparser import MultifieldParser, QueryParser
from datetime import datetime
from whoosh import qparser

# lineas para evitar error SSL
import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        almacenar_datos()
            
def extraer_noticias():
    lista=[]
    
    f = urllib.request.urlopen("https://www.elseptimoarte.net/estrenos/2025")
    s = BeautifulSoup(f,"lxml")
    lista_link_peliculas = s.find("ul", class_="elements").find_all("li")
    for link_pelicula in lista_link_peliculas:
        f = urllib.request.urlopen("https://www.elseptimoarte.net/"+link_pelicula.a['href'].replace('î','i'))
        #el replace es poqrque hay un carácter no ascii en la url de una película
        s = BeautifulSoup(f,"lxml")
        datos = s.find("main", class_="informativo").find("section",class_="highlight").div.dl
        titulo_original = datos.find("dt",string="Título original").find_next_sibling("dd").string.strip()
        #si no tiene título se pone el título original
        if (datos.find("dt",string="Título")):
            titulo = datos.find("dt",string="Título").find_next_sibling("dd").string.strip()
        else:
            titulo = titulo_original      
        fecha = datetime.strptime(datos.find("dt",string="Estreno en España").find_next_sibling("dd").string.strip(), '%d/%m/%Y')
        
        generos_director = s.find("div",id="datos_pelicula")
        generos = "".join(generos_director.find("p",class_="categorias").stripped_strings)
        director = "".join(generos_director.find("p",class_="director").stripped_strings)   
        
        sinopsis = s.find("div", class_="info", itemprop='description').text.strip()
        
                              
        lista.append((titulo, director, fecha, sinopsis))

    return lista

def almacenar_datos():
    #define el esquema de la información
    schem = Schema(
        titulo=TEXT(stored=True),
        director=KEYWORD(stored=True, commas=True),
        fecha=DATETIME(stored=True),
        sinopsis=TEXT(stored=True)
    )
    
    #eliminamos el directorio del índice, si existe
    if os.path.exists("IndexPeliculas"):
        shutil.rmtree("IndexPeliculas")
    os.mkdir("IndexPeliculas")
    
    #creamos el índice
    ix = create_in("IndexPeliculas", schema=schem)
    #creamos un writer para poder añadir documentos al indice
    writer = ix.writer()
    i=0
    lista=extraer_noticias()
    for j in lista:
        #añade cada estreno de la lista al índice
        writer.add_document(titulo=str(j[0]), director=str(j[1]), fecha=j[2], sinopsis=str(j[3]))  
        i+=1
    writer.commit()
    messagebox.showinfo("Fin de indexado", "Se han indexado "+str(i)+ " noticias")     

def listar_todos(cursor):
    v = Toplevel()
    v.title("ESTRENOS DE CINE")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,"Título: "+row['titulo'])
        lb.insert(END,"Director: "+row['director'])
        lb.insert(END,"Fecha: "+row['fecha'].strftime("%d/%m/%Y"))
        lb.insert(END,"Sinopsis: "+row['sinopsis'])
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_director():
    def mostrar_lista():
                ix=open_dir("IndexPeliculas")   
                with ix.searcher() as searcher:
                    query = QueryParser("director", ix.schema).parse('"'+ str(en.get()) + '"')
                    results = searcher.search(query,limit=None)
                    listar_a(results)
        
    v = Toplevel()
    v.title("Búsqueda por director")
    l = Label(v, text="Seleccione el director:")
    l.pack(side=LEFT)
        
    ix=open_dir("IndexPeliculas")      
    with ix.searcher() as searcher:
        #lista de todas las categorias disponibles en el campo de caracteristicas
        lista_caracteristicas = [i.decode('utf-8') for i in searcher.lexicon('director')]
        
    en = Spinbox(v, values=lista_caracteristicas, state="readonly")
    en.pack(side=LEFT)
        
    b =Button(v, text="Buscar", command=mostrar_lista)
    b.pack(side=LEFT)

def listar_a(cursor):
    v = Toplevel()
    v.title("ESTRENOS DE CINE")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,"Título: "+row['titulo'])
        lb.insert(END,"Director: "+row['director'])
        lb.insert(END,"Fecha: "+row['fecha'].strftime("%d/%m/%Y"))
        lb.insert(END,"Sinopsis: "+str(row['sinopsis'])[:100])
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)

def eliminar_por_sinopsis():
    def modificar(event):
        ix = open_dir("IndexPeliculas")
        with ix.searcher() as searcher:
                query = QueryParser("sinopsis", ix.schema).parse(str(en.get()))
                results = searcher.search(query, limit=None)
                
                if len(results) > 0:
                    # 1. Mostramos la lista con las películas y sus fechas de estreno
                    v = Toplevel()
                    v.title("Listado de Películas a eliminar")
                    v.geometry('800x150')
                    sc = Scrollbar(v)
                    sc.pack(side=RIGHT, fill=Y)
                    lb = Listbox(v, yscrollcommand=sc.set)
                    lb.pack(side=BOTTOM, fill=BOTH)
                    sc.config(command=lb.yview)
                    
                    # Insertamos los títulos en la lista
                    for r in results:
                        lb.insert(END, r['titulo'])
                        lb.insert(END, '')
                    
                    # 2. Pedimos confirmación
                    respuesta = messagebox.askyesno(
                        title="Confirmar",
                        message="¿Está seguro que quiere eliminar estas películas?"
                    )
                    if respuesta:
                        writer = ix.writer()
                        # Borramos las películas
                        writer.delete_by_query(query)
                        writer.commit()
                else:
                    messagebox.showinfo("AVISO", "No se encontraron películas con la sinopsis proporcionada.")

    v = Toplevel()
    v.title("Eliminar por sinopsis")
    l = Label(v, text="Introduzca una/s palabra de la sinopsis:")
    l.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", modificar)
    en.pack(side=LEFT)
    
def buscar_fecha_y_titulo():
    def mostrar_lista():  
        s = re.compile('\d{8}').match(str(en.get()))
        if s:
            with ix.searcher() as searcher: 
                query = QueryParser("titulo", ix.schema).parse('fecha:' + str(en.get()) +' '+ str(en1.get()))
                results = searcher.search(query,limit=None)
                listar_a(results)
        else:
            messagebox.showerror("ERROR", "Formato de fecha incorrecto. Debe ser AAAAMMDD.")
            
    v = Toplevel()
    v.title("Búsqueda por título y fecha")
    
    l = Label(v, text="Introduzca la fecha AAAAMMDD:")
    l.pack(side=LEFT)
    en = Entry(v, width=75)
    en.pack(side=LEFT)
    
    ix=open_dir("IndexPeliculas") 
    
    l1 = Label(v, text="Escriba palabras del título:")
    l1.pack(side=LEFT)
    en1 = Entry(v, width=75)
    en1.pack(side=LEFT)
    
    b =Button(v, text="Buscar", command=mostrar_lista)
    b.pack(side=LEFT)

def ventana_principal():     
    def listar_todo():
        ix=open_dir("IndexPeliculas")
        with ix.searcher() as searcher:
            results = searcher.search(query.Every(),limit=None)
            listar_todos(results)      
    root = Tk()
    root.geometry("150x100")

    menubar = Menu(root)
    
    datosmenu = Menu(menubar, tearoff=0)
    datosmenu.add_command(label="Cargar", command=cargar)
    datosmenu.add_command(label="Listar", command=listar_todo)
    datosmenu.add_separator()   
    datosmenu.add_command(label="Salir", command=root.quit)
    
    menubar.add_cascade(label="Datos", menu=datosmenu)
    
    buscarmenu = Menu(menubar, tearoff=0)
    buscarmenu.add_command(label="Director", command=buscar_director)
    buscarmenu.add_command(label="Eliminar por sinopsis", command=eliminar_por_sinopsis)
    buscarmenu.add_command(label="Fecha y Título", command=buscar_fecha_y_titulo)

    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()

    

if __name__ == "__main__":
    ventana_principal()