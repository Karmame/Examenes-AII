from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import sqlite3
import lxml
from datetime import datetime
import re 
import locale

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
    conn = sqlite3.connect('libros.db')
    conn.text_factory = str
    conn.execute("DROP TABLE IF EXISTS LIBRO")
    conn.execute('''CREATE TABLE LIBRO
    (TITULO TEXT NOT NULL,
    GENERO TEXT,
    FECHA_PUBLICACION DATE,
    PRECIO INT,
    AUTOR TEXT,
    URL_AUTOR TEXT);''')
    
    f = urllib.request.urlopen("https://editorialamarante.es/libros/narrativa")
    s = BeautifulSoup(f, "lxml")
    lista_link_libros = s.find_all("div", class_="media-body")
    for libro in lista_link_libros:
        enlace = libro.h4.a["href"]
        f1 = urllib.request.urlopen("https://editorialamarante.es"+str(enlace))
        s1 = BeautifulSoup(f1, "lxml")
        
        titulo = libro.h4.a.string.strip()
        genero = libro.find("strong", string="Género").next_sibling.strip(": ")
        locale.setlocale(locale.LC_TIME, '') # Configura el idioma local (español) en tu Windows
        fecha_str = libro.find("strong", string="Publicado").next_sibling.strip(": ")
        fecha_publicacion = datetime.strptime(fecha_str, "%B de %Y")
        precio_str = s1.find("strong", string="Precio:").next_sibling.strip()
        precio = float(re.sub(r'[^\d,]', '', precio_str).replace(',', '.'))
        autor = libro.find("a", itemprop="author").string.strip()
        url_Autor = libro.find("div", class_="col-md-4").a["href"]
        conn.execute("INSERT INTO LIBRO (TITULO, GENERO, FECHA_PUBLICACION, PRECIO, AUTOR, URL_AUTOR) VALUES (?, ?, ?, ?, ?, ?)", (titulo, genero, fecha_publicacion, precio, autor, url_Autor))
    conn.commit()
    cursor = conn.execute("SELECT COUNT(*) FROM LIBRO")
    messagebox.showinfo(title="Información", message="Se han almacenado " + str(cursor.fetchone()[0]) + " libros en la base de datos")
    conn.close()

def listar_libros():
    conn = sqlite3.connect('libros.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT TITULO, AUTOR, GENERO, FECHA_PUBLICACION, PRECIO FROM LIBRO")
    listar_libros_especificos(cursor)
    conn.close()
    
def listar_libros_especificos(cursor):
    ventana = Toplevel()
    ventana.title("Listado de libros")
    scrollbar = Scrollbar(ventana)
    scrollbar.pack(side=RIGHT, fill=Y)
    lb = Listbox(ventana, yscrollcommand=scrollbar.set, width=100)
    for row in cursor:
        s = 'TITULO: ' + str(row[0])
        lb.insert(END, s)
        lb.insert(END, "------------------------------------------------------------------------")
        # Convertimos row[4] (y los demás) a str() para poder concatenarlos con '+'
        s = " AUTOR: " + str(row[1]) + ' | PRECIO: ' + str(row[4]) + ' | FECHA DE PUBLICACIÓN: ' + str(row[3])
        lb.insert(END, s)
        s = ' GENEROS: ' + str(row[2])
        lb.insert(END, s)
        lb.insert(END, "\n\n")
    lb.pack(side=LEFT, fill=BOTH)
    scrollbar.config(command=lb.yview)
    
def listar_5_libros_mas_baratos():
    conn = sqlite3.connect('libros.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT TITULO, AUTOR, GENERO, FECHA_PUBLICACION, PRECIO FROM LIBRO ORDER BY PRECIO ASC LIMIT 5")
    listar_libros_especificos(cursor)
    conn.close()
    
def buscar_por_genero():
    def listar(event):
        conn = sqlite3.connect('libros.db')
        conn.text_factory = str
        g_buscado = str(genero.get()).strip()
        cursor = conn.execute("SELECT TITULO, AUTOR, GENERO, FECHA_PUBLICACION, PRECIO FROM LIBRO")
        
        # Filtramos solo las filas donde g_buscado coincida exactamente con uno de los géneros tras hacer split(".")
        filas_filtradas = [
            row for row in cursor 
            if g_buscado in [g.strip() for g in row[2].split(".")]
        ]
        
        listar_libros_especificos(filas_filtradas)
        conn.close()
    conn = sqlite3.connect('libros.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT DISTINCT GENERO FROM LIBRO")
    generos = set()
    for fila in cursor:
        if fila[0]:
            generos_libro = fila[0].split(".")
            for g in generos_libro:
                g_limpio = g.strip()
                if g_limpio:
                    generos.add(g_limpio)
    v = Toplevel()
    label = Label(v,text="Seleccione el género: ")
    label.pack(side=LEFT)
    genero = Spinbox(v, width=30, values=sorted(list(generos)), state='readonly')
    genero.bind("<Return>", listar)
    genero.pack(side=LEFT)
    conn.close()
    
def buscar_por_fecha_posterior():
    def listar(event):
        conn = sqlite3.connect('libros.db')
        conn.text_factory = str
        fecha_buscada = entry.get().strip()
        try:
            # Convertimos la fecha escrita por el usuario (dd/mm/yyyy) a objeto datetime
            fecha_obj = datetime.strptime(fecha_buscada, "%d/%m/%Y")
            # SQLite compara directamente con '>'
            cursor = conn.execute(
                "SELECT TITULO, AUTOR, GENERO, FECHA_PUBLICACION, PRECIO FROM LIBRO WHERE FECHA_PUBLICACION > ?", 
                (fecha_obj,)
            )
            listar_libros_especificos(cursor)
        except ValueError:
            messagebox.showerror("Error", "Formato de fecha incorrecto. Use dd/mm/yyyy (ej: 01/02/2023)")
        conn.close()

    ventana = Toplevel()
    label = Label(ventana, text="Indique la fecha (dd/mm/yyyy): ")
    label.pack(side=LEFT)
    entry = Entry(ventana)
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)
    
def datos_autor():
    def mostrar_redes(event):
        autor_sel = autor_spin.get()
        conn = sqlite3.connect('libros.db')
        conn.text_factory = str
        cursor = conn.execute("SELECT URL_AUTOR FROM LIBRO WHERE AUTOR = ?", (autor_sel,))
        fila = cursor.fetchone()
        conn.close()
        
        if fila and fila[0]:
            url = "https://editorialamarante.es" + str(fila[0])
            f = urllib.request.urlopen(url)
            s = BeautifulSoup(f, "lxml")
            
            fb_tag = s.find("a", class_="socicon-facebook")
            tw_tag = s.find("a", class_="socicon-twitter")
            
            facebook = fb_tag["href"] if fb_tag else "No tiene"
            twitter = tw_tag["href"] if tw_tag else "No tiene"
            
            ventana = Toplevel()
            ventana.title("Datos del autor: " + autor_sel)
            scrollbar = Scrollbar(ventana)
            scrollbar.pack(side=RIGHT, fill=Y)
            lb = Listbox(ventana, yscrollcommand=scrollbar.set, width=100)
            
            lb.insert(END, "AUTOR: " + str(autor_sel))
            lb.insert(END, "------------------------------------------------------------------------")
            lb.insert(END, " TWITTER: " + str(twitter))
            lb.insert(END, " FACEBOOK: " + str(facebook))
            lb.insert(END, "\n\n")
            
            lb.pack(side=LEFT, fill=BOTH)
            scrollbar.config(command=lb.yview)

    conn = sqlite3.connect('libros.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT DISTINCT AUTOR FROM LIBRO")
    autores = [u[0] for u in cursor]
    conn.close()
    
    v = Toplevel()
    v.title("Datos de autor")
    label = Label(v, text="Seleccione el autor: ")
    label.pack(side=LEFT)
    autor_spin = Spinbox(v, width=30, values=autores, state="readonly")
    autor_spin.bind("<Return>", mostrar_redes)
    autor_spin.pack(side=LEFT)

def ventana_principal():
    raiz = Tk()
    menu = Menu(raiz)
    #Datos
    menudatos = Menu(menu, tearoff=0)
    menudatos.add_command(label="Cargar", command=cargar)
    menudatos.add_command(label="Salir", command=raiz.quit)
    menu.add_cascade(label="Datos", menu=menudatos)
    #Listar
    menulistar = Menu(menu, tearoff=0)
    menulistar.add_command(label="Libros", command=listar_libros)
    menulistar.add_command(label="Libros más baratos", command=listar_5_libros_mas_baratos)
    menu.add_cascade(label="Listar", menu=menulistar)
    #Buscar
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Libros por géneros", command=buscar_por_genero)
    menubuscar.add_command(label="Libros por fecha", command=buscar_por_fecha_posterior)
    menubuscar.add_command(label="Datos de autor", command=datos_autor)
    menu.add_cascade(label="Buscar", menu=menubuscar)
    
    raiz.config(menu=menu)
    raiz.mainloop()
    
if __name__ == "__main__":
    ventana_principal()
    
        