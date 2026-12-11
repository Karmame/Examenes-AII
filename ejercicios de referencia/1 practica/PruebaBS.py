from bs4 import BeautifulSoup  
import urllib.request 
from tkinter import * 
from tkinter import messagebox 
import sqlite3 
import lxml 
import re

import datetime

import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context
    
   

def extraer_elementos():
    url = "https://www.3djuegos.com/juegos/"
    f = urllib.request.urlopen(url) # descarga el HTML de la página 
    s = BeautifulSoup(f, "lxml") # convierte ese HTML en un árbol que BS puede recorrer 

    elementos = s.find("ul", class_="list_nov").find_all("li")

    return elementos

def almacenar_bd():
    
    import locale
    locale.setlocale(locale.LC_TIME, "es_ES")
    
    conn = sqlite3.connect('juegos.db')
    conn.text_factory = str
    conn.execute("DROP TABLE IF EXISTS JUEGO")
    conn.execute('''CREATE TABLE JUEGO
       (TITULO            TEXT NOT NULL,
        PLATAFORMAS            TEXT,
        DESARROLLADOR      TEXT,
        EDITOR            TEXT,          
        GENERO         TEXT,
        ANO         DATE );''')


    
    lista_juegos = extraer_elementos()

    for juego in lista_juegos:
        
        plataformas = juego.find_all("span", class_="plats3")
        plataformas = ", ".join([i.string.strip() for i in plataformas])
        
        
        url = juego.a['href']
        f = urllib.request.urlopen(url)
        s = BeautifulSoup(f, "lxml")

        titulo = s.find("h1", class_=["s22"]).string.strip()
        desarrollador = s.find("dt", string=re.compile("Desarrollador:")).find_next_sibling("dd")
       
        # print(desarrollador)
        # hemos probado poniendo ".a" porque es lo que nos salía en consola pero en el print no salía que era con span y además nos daba error así que así lo hemos dejado
        if desarrollador.span:
            desarrollador = desarrollador.span.string.strip()
        else: 
            desarrollador = "desconocido"

        editor = s.find("dt", string="Editor:").find_next_sibling("dd")
        
        if editor.span:
            editor = editor.span.string.strip()
        else: 
            editor = "desconocido"
        

        genero = s.find("dt", class_="edit_tematicas").find_next_sibling("dd")
        
        if genero.a:
            genero = genero.a.string.strip()
        else: 
            genero = "desconocido"

        lanzamiento = s.find("dt", string="Lanzamiento:").find_next_sibling("dd")

        if lanzamiento.string:
            lanzamiento = lanzamiento.string.strip()
        else:
            lanzamiento = ""

        anos = re.findall(r"\d{4}", lanzamiento)

        if anos:
            ano = int(anos[0])
        else:
            ano = None
        
        
        conn.execute("""INSERT INTO JUEGO (TITULO, PLATAFORMAS, DESARROLLADOR, EDITOR, GENERO, ANO) VALUES (?,?,?,?,?,?)""",
                     (titulo, plataformas, desarrollador, editor, genero, ano))

    conn.commit()
    
    cursor = conn.execute("SELECT COUNT(*) FROM JUEGO")
    messagebox.showinfo("Base Datos",
                        "Base de datos creada correctamente \nHay " + str(cursor.fetchone()[0]) + " juegos")
    conn.close()


def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        almacenar_bd()

def listar_juegos(cursor):
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in cursor:
        s = 'JUEGO: ' + row[0]
        lb.insert(END, s)
        lb.insert(END, "-----------------------------------------------------")
        
        if row[5] == None:
            ano = "Por determinar"
        else:
            ano = str(row[5])
            
        s = "     PLATAFORMAS: " + row[1] + "   |   DESARROLLADOR: " + row[2] + "    |    EDITOR: " + row[3] + "     |   GENERO: " + row[4]  + "     |   AÑO: " + ano
        lb.insert(END, s)
        lb.insert(END, "\n\n")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)

def listar_todos():
    conn = sqlite3.connect('juegos.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT * FROM JUEGO ORDER BY DESARROLLADOR ASC, ANO DESC ")
    conn.close
    listar_juegos(cursor)
    
def listar_multiplataforma():
    conn = sqlite3.connect('juegos.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT * FROM JUEGO ORDER BY LENGTH(PLATAFORMAS) - LENGTH(REPLACE(PLATAFORMAS, ',', '')) DESC LIMIT 5  ")
    conn.close
    listar_juegos(cursor)
    
def buscar_por_desarrollador():
    def listar(event):
        conn = sqlite3.connect('juegos.db')
        conn.text_factory = str
        cursor = conn.execute("SELECT * FROM JUEGO WHERE DESARROLLADOR LIKE '%" + str(entry.get()) + "%'")
        conn.close
        listar_juegos(cursor)   
    
    conn = sqlite3.connect('juegos.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT DISTINCT DESARROLLADOR FROM JUEGO")
    desarrolladores = [d[0] for d in cursor]

    ventana = Toplevel()
    label = Label(ventana,text="Seleccione un desarrollador por el que filtrar: ")
    label.pack(side=LEFT)
    
    entry = Spinbox(ventana, width= 30, values=list(desarrolladores))
    
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)
    
    conn.close
    
def buscar_por_ano():
    def listar(event):
        conn = sqlite3.connect('juegos.db')
        conn.text_factory = str
        ano = re.match(r"\d{4}", entry.get().strip())
        try:
            ano = int(entry.get().strip())
            cursor = conn.execute("SELECT * FROM JUEGO WHERE ANO > ?", (ano,))
            conn.close
            listar_juegos(cursor)
        except:
            conn.close
            messagebox.showerror(title="Error",message="Error en la fecha\nFormato aaaa")  
            
    ventana = Toplevel()
    label = Label(ventana, text="Indique el año por la que quiere buscar: ")
    label.pack(side=LEFT)
    entry = Entry(ventana)
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)

def buscar_por_varios():
    def listar(event):
        conn = sqlite3.connect('juegos.db')
        conn.text_factory = str
        
        plataforma = entry1.get().strip()
        genero = entry2.get().strip()
        ano = entry3.get().strip()
        
        cursor = conn.execute("SELECT * FROM JUEGO WHERE PLATAFORMAS LIKE ? AND GENERO LIKE ? AND ANO >= ? """, ('%' + plataforma + '%', '%' + genero + '%', int(ano)))
        conn.close
        listar_juegos(cursor)   
        
    ventana = Toplevel()

    label1 = Label(ventana, text="Plataforma: ")
    label1.pack(side=LEFT)
    entry1 = Entry(ventana, width=15)
    entry1.pack(side=LEFT)

    label2 = Label(ventana, text="Género: ")
    label2.pack(side=LEFT)
    entry2 = Entry(ventana, width=15)
    entry2.pack(side=LEFT)

    label3 = Label(ventana, text="Año mínimo (aaaa): ")
    label3.pack(side=LEFT)
    entry3 = Entry(ventana, width=10)
    entry3.pack(side=LEFT)

    entry3.bind("<Return>", listar)
    
    
def ventana_principal():
    raiz = Tk()

    menu = Menu(raiz)

    #DATOS
    menudatos = Menu(menu, tearoff=0)
    menudatos.add_command(label="Cargar", command=cargar)
    menudatos.add_command(label="Salir", command=raiz.quit)
    menu.add_cascade(label="Datos", menu=menudatos)
    
    #LISTAR
    menulistar = Menu(menu, tearoff=0)
    menulistar.add_command(label="Todos los juegos", command=listar_todos)
    menulistar.add_command(label="Juegos multiplataforma", command=listar_multiplataforma)
    menu.add_cascade(label="Listar", menu=menulistar)

    #BUSCAR
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Juegos por desarrollador", command=buscar_por_desarrollador)
    menubuscar.add_command(label="Juegos por año", command=buscar_por_ano)
    menubuscar.add_command(label="Juegos por plataforma, género y año", command=buscar_por_varios)
    menu.add_cascade(label="Buscar", menu=menubuscar)

    raiz.config(menu=menu)

    raiz.mainloop()



if __name__ == "__main__":
    ventana_principal()


