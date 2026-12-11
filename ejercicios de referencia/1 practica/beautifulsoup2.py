from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import sqlite3
import lxml
from datetime import datetime

#evitar errores ssl
import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
 ssl._create_default_https_context = ssl._create_unverified_context 
 
def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        almacenar_bd()
        
def almacenar_bd():
    conn = sqlite3.connect('peliculas.db')
    conn.text_factory = str
    conn.execute("DROP TABLE IF EXISTS PELICULA")
    conn.execute('''CREATE TABLE PELICULA
    (TITULO TEXT NOT NULL,
    TITULO_ORIGINAL TEXT,
    PAIS TEXT,
    FECHA_ESTRENO DATE,
    DIRECTOR TEXT,
    GENEROS TEXT);''')
    
    f = urllib.request.urlopen("https://www.elseptimoarte.net/estrenos/2025/")
    s = BeautifulSoup(f, "lxml")
    lista_link_peliculas = s.find_all("li", attrs={"data-puntuacion":True})
    for pelicula in lista_link_peliculas:
        f = urllib.request.urlopen("https://www.elseptimoarte.net/"+pelicula.a["href"])
        s2 = BeautifulSoup(f, "lxml")
        titulo = s2.find("dt", string="Título").find_next_sibling("dd").string.strip()
        titulo_original = s2.find("dt", string="Título original").find_next_sibling("dd").string.strip()
        pais = "".join(s2.find("dt", string="País").find_next_sibling("dd").stripped_strings)
        fecha_texto = s2.find("dt", string="Estreno en España").find_next_sibling("dd").string.strip()
        fecha_estreno = datetime.strptime(fecha_texto, '%d/%m/%Y')
        director = "".join(s2.find("div", id="datos_pelicula").find("p", class_="director").stripped_strings)
        p_categorias = s2.find("p", class_="categorias")
        generos = "".join(p_categorias.stripped_strings)
        conn.execute("""INSERT INTO PELICULA (TITULO, TITULO_ORIGINAL, PAIS, FECHA_ESTRENO, DIRECTOR, GENEROS) VALUES (?,?,?,?,?,?)""",
        (titulo, titulo_original, pais, fecha_estreno, director, generos))
    conn.commit()
    cursor = conn.execute("SELECT COUNT(*) FROM PELICULA")
    messagebox.showinfo(title="Información", message="Se han cargado "+str(cursor.fetchone()[0])+" películas")
    conn.close()

def listar_peliculas():
    conn = sqlite3.connect('peliculas.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT TITULO, PAIS, DIRECTOR FROM PELICULA")
    listar_peliculas_especificas(cursor)
    conn.close()
    
def listar_peliculas_especificas(cursor):
    ventana = Toplevel()
    ventana.title("Listado de películas")
    scrollbar = Scrollbar(ventana)
    scrollbar.pack(side=RIGHT, fill=Y)
    listbox = Listbox(ventana, yscrollcommand=scrollbar.set, width=100)
    for row in cursor:
        listbox.insert(END, row[0]+" - "+row[1]+" - "+row[2])
    listbox.pack(side=LEFT, fill=BOTH)
    scrollbar.config(command=listbox.yview)
    
def buscar_por_titulo():
    def listar(event):
            conn = sqlite3.connect('peliculas.db')
            conn.text_factory = str
            cursor = conn.execute("SELECT TITULO, PAIS, DIRECTOR FROM PELICULA WHERE TITULO LIKE '%" + str(entry.get()) + "%'")
            listar_peliculas_especificas(cursor)
            conn.close()
    ventana = Toplevel()
    label = Label(ventana,text="Escriba el título de la película: ")
    label.pack(side=LEFT)
    entry = Entry(ventana)
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)
    
def buscar_por_fecha():
    def listar(event):
            conn = sqlite3.connect('peliculas.db')
            conn.text_factory = str
            cursor = conn.execute("SELECT TITULO, PAIS, DIRECTOR FROM PELICULA WHERE FECHA_ESTRENO >= ?", (str(entry.get()),))
            listar_peliculas_especificas(cursor)
            conn.close()
    ventana = Toplevel()
    label = Label(ventana,text="Escriba la fecha de estreno (AAAA-MM-DD): ")
    label.pack(side=LEFT)
    entry = Entry(ventana)
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)
    
def buscar_por_genero():
    def listar(event):
            conn = sqlite3.connect('peliculas.db')
            conn.text_factory = str
            cursor = conn.execute("SELECT TITULO, PAIS, DIRECTOR FROM PELICULA WHERE GENEROS LIKE '%" + str(spinbox.get()) + "%'")
            listar_peliculas_especificas(cursor)
            conn.close()
    conn = sqlite3.connect('peliculas.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT GENEROS FROM PELICULA")
    generos = set()
    for row in cursor:
        generos_pelicula = row[0].split(",") 
        for g in generos_pelicula:
            generos.add(g.strip())           
    conn.close()
    ventana = Toplevel()
    label = Label(ventana, text="Seleccione un género: ")
    label.pack(side=LEFT)
    spinbox = Spinbox(ventana, values=sorted(list(generos)), state="readonly")
    spinbox.bind("<Return>", listar)
    spinbox.pack(side=LEFT)
    
def ventana_principal():
    raiz = Tk()
    menu = Menu(raiz)
    #Datos
    menudatos = Menu(menu, tearoff=0)
    menudatos.add_command(label="Cargar datos", command=cargar)
    menudatos.add_command(label="Listar peliculas", command=listar_peliculas)
    menudatos.add_command(label="Salir", command=raiz.quit)
    menu.add_cascade(label="Datos", menu=menudatos)
    #Buscar
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Buscar por título", command=buscar_por_titulo)
    menubuscar.add_command(label="Buscar por fecha de estreno", command=buscar_por_fecha)
    menubuscar.add_command(label="Buscar por género", command=buscar_por_genero)
    menu.add_cascade(label="Buscar", menu=menubuscar)
    
    raiz.config(menu=menu)
    raiz.mainloop()
    
if __name__ == "__main__":
    ventana_principal()