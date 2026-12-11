from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import re, os, shutil
from datetime import datetime
from whoosh import query
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, DATETIME, KEYWORD, NUMERIC
from whoosh.qparser import MultifieldParser, QueryParser
from datetime import datetime

import locale
import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        almacenar_datos()
            
def extraer_recetas():
    lista=[]
    locale.setlocale(locale.LC_TIME, "es_ES")
    f = urllib.request.urlopen("https://recetas.elperiodico.com/Recetas-de-Aperitivos-tapas-listado_receta-1_1.html")
    s = BeautifulSoup(f,"lxml")
    lista_link_recetas = s.find_all("a", class_="titulo titulo--resultado")
    for link_receta in lista_link_recetas:
        f = urllib.request.urlopen(link_receta['href'])
        s = BeautifulSoup(f,"lxml")
        titulo = s.find("h1", class_="titulo titulo--articulo").string.strip()
        comensales = link_receta.find("span",class_="comensales")
        if comensales:
            comensales = int(comensales.string.strip())
        else:
            comensales=-1  
        autor = s.find("div", class_='nombre_autor').a.string.strip()
        fecha_actualizacion = s.find("div", class_='nombre_autor').find('span', class_="date_publish").string
        fecha_actualizacion = fecha_actualizacion.replace('Actualizado:','').strip()
        fecha_actualizacion = datetime.strptime(fecha_actualizacion, "%d %B %Y")
        caracteristicas = s.find("div", class_="properties inline")
        if caracteristicas:
            caracteristicas = caracteristicas.text.replace("Características adicionales:","")
            caracteristicas = ",".join([c.strip() for c in caracteristicas.split(",")] )
        else:
            caracteristicas = "sin definir"
        introduccion = s.find("div", class_="intro").text
                              
        lista.append((titulo, comensales, autor, fecha_actualizacion, caracteristicas, introduccion))
    return lista

def almacenar_datos():
    #define el esquema de la información
    schem = Schema(titulo=TEXT(stored=True), comensales=NUMERIC(stored=True), autor=TEXT(stored=True), fecha=DATETIME(stored=True), caracteristicas=KEYWORD(stored=True, commas=True), introduccion=TEXT(stored=True))
    
    #eliminamos el directorio del índice, si existe
    if os.path.exists("IndexRecetas"):
        shutil.rmtree("IndexRecetas")
    os.mkdir("IndexRecetas")
    
    #creamos el índice
    ix = create_in("IndexRecetas", schema=schem)
    #creamos un writer para poder añadir documentos al indice
    writer = ix.writer()
    i=0
    lista=extraer_recetas()
    for j in lista:
        #añade cada estreno de la lista al índice
        writer.add_document(titulo=j[0], comensales=j[1], autor=j[2], fecha=j[3], caracteristicas=j[4], introduccion=j[5])  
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
        lb.insert(END,"    Comensales: "+ str(row['comensales']))
        lb.insert(END,"    Autor: "+ str(row['autor']))
        lb.insert(END,"    Fecha: "+ str(row['fecha']))
        lb.insert(END,"    Características: "+ str(row['caracteristicas']))
        lb.insert(END,"    Introducción: "+ str(row['introduccion']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)

def buscar_3_por_titulo_o_introduccion():
    def mostrar_lista(event):
            ix=open_dir("IndexRecetas")   
            with ix.searcher() as searcher:
                query = MultifieldParser(["titulo","introduccion"], ix.schema).parse('"'+ str(en.get()) + '"')
                results = searcher.search(query,limit=3)
                listar_a(results)
        
    v = Toplevel()
    v.title("Búsqueda por Título o Introducción")
            
    l1 = Label(v, text="Escriba frase del título o introducción:")
    l1.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", mostrar_lista)
    en.pack(side=LEFT)
    
def listar_a(cursor):
    v = Toplevel()
    v.title("RESULTADOS DE LA BÚSQUEDA")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Introducción: "+ str(row['introduccion']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_por_rango_de_fecha():
    def mostrar_lista(event):
        ix=open_dir("IndexRecetas")
        s = re.compile('(\d{2})/(\d{2})/(\d{4})\s+(\d{2})/(\d{2})/(\d{4})').match(str(en.get()))
        if s:
            fecha_i = s.group(3)+s.group(2)+s.group(1)
            fecha_f = s.group(6)+s.group(5)+s.group(4)
            with ix.searcher() as searcher:
                query = QueryParser("fecha", ix.schema).parse('['+fecha_i+' TO '+fecha_f+']')
                results = searcher.search(query,limit=None)
                listar_b(results)
        else:
            messagebox.showerror("ERROR", "formato de rango de fechas incorrecto DD/MM/AAAA DD/MM/AAAA")
                
    v = Toplevel()
    v.title("Búsqueda por Rango de Fecha")
                
    l1 = Label(v, text="Escriba el rango de fechas en formato DD/MM/AAAA DD/MM/AAAA:")
    l1.pack(side=LEFT)
    en = Entry(v, width=75)
    en.bind("<Return>", mostrar_lista)
    en.pack(side=LEFT)
    
def listar_b(cursor):
    v = Toplevel()
    v.title("RESULTADOS DE LA BÚSQUEDA")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        lb.insert(END,"    Comensales: "+ str(row['comensales']))
        lb.insert(END,"    Autor: "+ str(row['autor']))
        lb.insert(END,"    Fecha: "+ str(row['fecha']))
        lb.insert(END,"    Características: "+ str(row['caracteristicas']))
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_por_caracteristica_y_titulo():
    def mostrar_lista():    
        with ix.searcher() as searcher:
            entrada = '"'+str(en.get().strip())+'"'
            query = QueryParser("titulo", ix.schema).parse('caracteristicas:'+ entrada +' '+str(en1.get()))
            results = searcher.search(query,limit=10)
            listar_b(results)
    
    
    v = Toplevel()
    v.title("Búsqueda por Característica y Título")
    l = Label(v, text="Seleccione característica a buscar:")
    l.pack(side=LEFT)
    
    ix=open_dir("IndexRecetas")      
    with ix.searcher() as searcher:
        #lista de todas los directores
        lista_autores = [i.decode('utf-8') for i in searcher.lexicon('caracteristicas')]
    
    en = Spinbox(v, values=lista_autores, state="readonly")
    en.pack(side=LEFT)
    
    l1 = Label(v, text="Escriba palabras del título:")
    l1.pack(side=LEFT)
    en1 = Entry(v, width=75)
    en1.pack(side=LEFT)
    
    b =Button(v, text="Buscar", command=mostrar_lista)
    b.pack(side=LEFT)
    
def ventana_principal():     
    def listar_todo():
        ix=open_dir("IndexRecetas")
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
    buscarmenu.add_command(label="Título o Introducción", command=buscar_3_por_titulo_o_introduccion)
    buscarmenu.add_command(label="Rango de Fecha", command=buscar_por_rango_de_fecha)
    buscarmenu.add_command(label="Característica y Título", command=buscar_por_caracteristica_y_titulo)
    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()

    

if __name__ == "__main__":
    ventana_principal()