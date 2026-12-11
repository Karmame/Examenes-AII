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

dirindex = "IndexPeliculas2"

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
    
    f = urllib.request.urlopen("https://www.elseptimoarte.net/estrenos/2024")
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
        pais = "".join(datos.find("dt",string="País").find_next_sibling("dd").stripped_strings)
        fecha = datetime.strptime(datos.find("dt",string="Estreno en España").find_next_sibling("dd").string.strip(), '%d/%m/%Y')
        
        generos_director = s.find("div",id="datos_pelicula")
        generos = "".join(generos_director.find("p",class_="categorias").stripped_strings)
        director = "".join(generos_director.find("p",class_="director").stripped_strings)   
        
        sinopsis = s.find("div", class_="info", itemprop='description').text.strip()
        
                              
        lista.append((titulo, titulo_original, director, fecha, sinopsis, pais, generos, f))

    return lista

def almacenar_datos():
    #define el esquema de la información
    schem = Schema(titulo=TEXT(stored=True) , titulo_original=TEXT(stored=True), director=KEYWORD(stored=True, commas=True), fecha=DATETIME(stored=True), sinopsis=TEXT(stored=True), pais=KEYWORD(stored=True, commas=True), generos=KEYWORD(stored=True, commas=True), url=TEXT(phrase=False, stored=True))
    
    #eliminamos el directorio del índice, si existe
    if os.path.exists("IndexPeliculas2"):
        shutil.rmtree("IndexPeliculas2")
    os.mkdir("IndexPeliculas2")
    
    #creamos el índice
    ix = create_in("IndexPeliculas2", schema=schem)
    #creamos un writer para poder añadir documentos al indice
    writer = ix.writer()
    i=0
    lista=extraer_noticias()
    for j in lista:
        #añade cada estreno de la lista al índice
        writer.add_document(titulo=str(j[0]), titulo_original=str(j[1]), director=str(j[2]), fecha=j[3], sinopsis=str(j[4]), pais=str(j[5]), generos=str(j[6]), url=str(j[7]))  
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
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Título original: "+ str(row['titulo_original']))
        lb.insert(END,"    Director: "+ str(row['director']))
        lb.insert(END,"    Fecha: "+ str(row['fecha']))
        lb.insert(END,"    País: "+ str(row['pais']))
        lb.insert(END,"    Géneros: "+ str(row['generos']))
        lb.insert(END,"    Sinopsis: "+ str(row['sinopsis']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)

def listar_a(cursor):
    v = Toplevel()
    v.title("ESTRENOS DE CINE")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Título original: "+ str(row['titulo_original']))
        lb.insert(END,"    Director: "+ str(row['director']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_10_titulo_sinopsis():
    def mostrar_lista(event):
            ix=open_dir("IndexPeliculas2")   
            with ix.searcher() as searcher:
                query = MultifieldParser(["titulo","sinopsis"], ix.schema).parse('"'+ str(en.get()) + '"')
                results = searcher.search(query,limit=10)
                listar_a(results)
        
    v = Toplevel()
    v.title("Búsqueda por Título o Sinopsis")
            
    l1 = Label(v, text="Escriba frase del título o sinopsis:")
    l1.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", mostrar_lista)
    en.pack(side=LEFT)

def listar_b(cursor):
    v = Toplevel()
    v.title("ESTRENOS DE CINE")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Título original: "+ str(row['titulo_original']))
        lb.insert(END,"    País: "+ str(row['pais']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)

def buscar_20_genero(): # Si introduce +1 genero, hay error 
    def mostrar_lista(event):
            ix=open_dir("IndexPeliculas2")   
            with ix.searcher() as searcher:
                query = QueryParser("generos", ix.schema).parse('"'+ str(en.get()) + '"')
                results = searcher.search(query,limit=20)
                listar_a(results)
        
    v = Toplevel()
    v.title("Búsqueda por Género")
            
    l1 = Label(v, text="Escriba el género:")
    l1.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", mostrar_lista)
    en.pack(side=LEFT)
    
def listar_c(cursor):
    v = Toplevel()
    v.title("ESTRENOS DE CINE")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Fecha: "+ str(row['fecha']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_fecha():
    def mostrar_lista(event):
        ix=open_dir("IndexPeliculas2")
        s = re.compile('(\d{2})/(\d{2})/(\d{4})\s+(\d{2})/(\d{2})/(\d{4})').match(str(en.get()))
        if s:
            fecha_i = s.group(3)+s.group(2)+s.group(1)
            fecha_f = s.group(6)+s.group(5)+s.group(4)
            with ix.searcher() as searcher:
                query = QueryParser("fecha", ix.schema).parse('['+fecha_i+' TO '+fecha_f+']')
                results = searcher.search(query,limit=None)
                listar_c(results)
        else:
            messagebox.showerror("ERROR", "formato de rango de fechas incorrecto DD/MM/AAAA DD/MM/AAAA")
    
    v = Toplevel()
    v.title("Búsqueda por Fecha")
    l = Label(v, text="Introduzca el rango de fechas (DD/MM/AAAA DD/MM/AAAA):")
    l.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", mostrar_lista)
    en.pack(side=LEFT)
    
def modificar_fecha_por_titulo():
    def modificar():
        ix = open_dir("IndexPeliculas2")
        with ix.searcher() as searcher:
            # Comprobamos que la fecha tenga el formato AAAAMMDD (8 dígitos)
            s = re.compile('\d{8}').match(str(en1.get()))
            if s:
                nueva_fecha = datetime.strptime(str(en1.get()), '%Y%m%d')
                query = QueryParser("titulo", ix.schema).parse(str(en.get()))
                results = searcher.search(query, limit=None)
                
                if len(results) > 0:
                    # 1. Mostramos la lista con las películas y sus fechas de estreno
                    v = Toplevel()
                    v.title("Listado de Películas a Modificar")
                    v.geometry('800x150')
                    sc = Scrollbar(v)
                    sc.pack(side=RIGHT, fill=Y)
                    lb = Listbox(v, yscrollcommand=sc.set)
                    lb.pack(side=BOTTOM, fill=BOTH)
                    sc.config(command=lb.yview)
                    
                    # Guardamos los documentos en una lista antes de borrarlos
                    lista_modificar = []
                    for r in results:
                        lb.insert(END, r['titulo'])
                        lb.insert(END, "    Fecha: " + str(r['fecha']))
                        lb.insert(END, '')
                        lista_modificar.append((
                            r['titulo'], r['titulo_original'], r['director'],
                            r['sinopsis'], r['pais'], r['generos'], r['url']
                        ))
                    
                    # 2. Pedimos confirmación
                    respuesta = messagebox.askyesno(
                        title="Confirmar",
                        message="¿Está seguro que quiere modificar la fecha de estreno de estas películas?"
                    )
                    if respuesta:
                        writer = ix.writer()
                        # Borramos las películas con la fecha antigua
                        writer.delete_by_query(query)
                        # Las volvemos a insertar con la nueva fecha
                        for p in lista_modificar:
                            writer.add_document(
                                titulo=str(p[0]),
                                titulo_original=str(p[1]),
                                director=str(p[2]),
                                fecha=nueva_fecha,
                                sinopsis=str(p[3]),
                                pais=str(p[4]),
                                generos=str(p[5]),
                                url=str(p[6])
                            )
                        writer.commit()
                else:
                    messagebox.showinfo("AVISO", "No hay ninguna película con esas palabras en el título")
            else:
                messagebox.showerror("ERROR", "Formato de fecha incorrecto AAAAMMDD")

    v = Toplevel()
    v.title("Modificar fecha por título")
    
    l = Label(v, text="Introduzca palabras del título:")
    l.pack(side=LEFT)
    en = Entry(v, width=40)
    en.pack(side=LEFT)
    
    l1 = Label(v, text="Introduzca nueva fecha (AAAAMMDD):")
    l1.pack(side=LEFT)
    en1 = Entry(v, width=20)
    en1.pack(side=LEFT)
    
    b = Button(v, text="Modificar", command=modificar)
    b.pack(side=LEFT)

def ventana_principal():     
    def listar_todo():
        ix=open_dir("IndexPeliculas2")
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
    buscarmenu.add_command(label="Título o sinopsis", command=buscar_10_titulo_sinopsis)
    buscarmenu.add_command(label="Géneros", command=buscar_20_genero)
    buscarmenu.add_command(label="Fecha", command=buscar_fecha)
    buscarmenu.add_command(label="Modificar fecha", command=modificar_fecha_por_titulo)
    
    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()

    

if __name__ == "__main__":
    ventana_principal()