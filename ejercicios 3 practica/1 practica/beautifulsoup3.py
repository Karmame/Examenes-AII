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
    conn = sqlite3.connect('menu.db')
    conn.text_factory = str
    conn.execute("DROP TABLE IF EXISTS MENU")
    conn.execute('''CREATE TABLE MENU
    (TITULO TEXT NOT NULL,
    DIFICULTAD TEXT,
    NUMERO_COMENSALES TEXT,
    TIEMPO TEXT,
    AUTOR TEXT,
    FECHA_ACTUALIZACION TEXT);''')
    
    f = urllib.request.urlopen("https://recetas.elperiodico.com/Recetas-de-Aperitivos-tapas-listado_receta-1_1.html")
    s = BeautifulSoup(f, "lxml")
    lista_link_recetas = s.find_all("div", class_="resultado link")
    for receta in lista_link_recetas:
        f = urllib.request.urlopen(receta.a["href"])
        s2 = BeautifulSoup(f, "lxml")
        titulo = s2.find("h1", class_="titulo").string.strip()
        elem_dificultad = s2.find("span", class_="dificultad")
        if elem_dificultad and elem_dificultad.string:
            dificultad = elem_dificultad.string.strip()
        else:
            dificultad = "No especificada"
        numero_comensales = s2.find("span", class_="comensales")
        if numero_comensales and numero_comensales.string:
            numero_comensales = numero_comensales.string.strip()
        else:
            numero_comensales = "No especificado"
        duracion = s2.find("span", class_="duracion")
        if duracion and duracion.string:
            duracion = duracion.string.strip()
        else:
            duracion = "No especificada"
        autor = s2.find("div", class_="nombre_autor").a.string.strip()
        texto_fecha = s2.find("span", class_="date_publish").string.strip()
        meses = {'enero':'01', 'febrero':'02', 'marzo':'03', 'abril':'04', 'mayo':'05', 'junio':'06',
                 'julio':'07', 'agosto':'08', 'septiembre':'09', 'octubre':'10', 'noviembre':'11', 'diciembre':'12'}
        match_barra = re.search(r'(\d{2})/(\d{2})/(\d{4})', texto_fecha)
        match_texto = re.search(r'(\d{1,2})\s+([a-zA-Z]+)\s+(\d{4})', texto_fecha)
        if match_barra:
            fecha_str = match_barra.group(0)
            fecha_actualizacion = datetime.strptime(fecha_str, "%d/%m/%Y")
        elif match_texto:
            dia = match_texto.group(1).zfill(2)
            mes = meses.get(match_texto.group(2).lower(), '01')
            anio = match_texto.group(3)
            fecha_actualizacion = datetime.strptime(f"{dia}/{mes}/{anio}", "%d/%m/%Y")
        else:
            fecha_actualizacion = datetime.now()
        conn.execute("""INSERT INTO MENU (TITULO, DIFICULTAD, NUMERO_COMENSALES, TIEMPO, AUTOR, FECHA_ACTUALIZACION) VALUES (?,?,?,?,?,?)""",
        (titulo, dificultad, numero_comensales, duracion, autor, fecha_actualizacion))
    conn.commit()
    cursor1 = conn.execute("SELECT COUNT(*) FROM MENU")
    cursor2 = conn.execute("SELECT COUNT(DISTINCT AUTOR) FROM MENU")        
    messagebox.showinfo(title="Información", message="Se han cargado "+str(cursor1.fetchone()[0])+" recetas y "+str(cursor2.fetchone()[0])+" autores" )
    conn.close()

def listar_recetas():
    conn = sqlite3.connect('menu.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT TITULO, DIFICULTAD, NUMERO_COMENSALES, TIEMPO FROM MENU")
    listar_recetas_especificas(cursor)
    conn.close()
    
def listar_recetas_especificas(cursor):
    ventana = Toplevel()
    ventana.title("Listado de películas")
    scrollbar = Scrollbar(ventana)
    scrollbar.pack(side=RIGHT, fill=Y)
    lb = Listbox(ventana, yscrollcommand=scrollbar.set, width=100)
    for row in cursor:
        s = 'TITULO: ' + row[0]
        lb.insert(END, s)
        lb.insert(END, "------------------------------------------------------------------------")
        s = " DIFICULTAD: " + str(row[1]) + ' | NUMERO COMENSALES: ' + row[2]+ ' | TIEMPO: ' + row[3]
        lb.insert(END, s)
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT, fill=BOTH)
    scrollbar.config(command=lb.yview)
    
def buscar_por_autor():
    def listar(event):
        conn = sqlite3.connect('menu.db')
        conn.text_factory = str
        cursor = conn.execute("SELECT TITULO, DIFICULTAD, NUMERO_COMENSALES, TIEMPO, AUTOR FROM MENU where AUTOR LIKE '%" + str(autor.get()) + "%'")
        conn.close
        listar_recetas_autor(cursor)
    conn = sqlite3.connect('menu.db')
    conn.text_factory = str
    cursor = conn.execute("SELECT DISTINCT AUTOR FROM MENU")
    autores=[u[0] for u in cursor]
    v = Toplevel()
    label = Label(v,text="Seleccione el autor: ")
    label.pack(side=LEFT)
    autor = Spinbox(v, width= 30, values=autores)
    autor.bind("<Return>", listar)
    autor.pack(side=LEFT)
    conn.close()
    
def listar_recetas_autor(cursor):
    ventana = Toplevel()
    ventana.title("RECETAS DEL AUTOR")
    scrollbar = Scrollbar(ventana)
    scrollbar.pack(side=RIGHT, fill=Y)
    lb = Listbox(ventana, yscrollcommand=scrollbar.set, width=120)
    for row in cursor:
        lb.insert(END, 'TITULO: ' + row[0])
        lb.insert(END, "------------------------------------------------------------------------")
        s = (" DIFICULTAD: " + str(row[1]) + 
             " | COMENSALES: " + str(row[2]) + 
             " | TIEMPO: " + str(row[3]) +
             " | AUTOR: " + str(row[4]))
        lb.insert(END, s)
        lb.insert(END, "\n\n")
    lb.pack(side=LEFT, fill=BOTH)
    scrollbar.config(command=lb.yview)

def buscar_por_fecha():
    def listar(event):
        conn = sqlite3.connect('menu.db')
        conn.text_factory = str
        texto_entry = entry.get().strip()
        # Comprobamos formato dd/mm/aaaa
        if re.match(r"^\d{2}/\d{2}/\d{4}$", texto_entry):
            try:
                fecha = datetime.strptime(texto_entry, "%d/%m/%Y")
                cursor = conn.execute(
                    "SELECT TITULO, DIFICULTAD, NUMERO_COMENSALES, TIEMPO, FECHA_ACTUALIZACION FROM MENU WHERE FECHA_ACTUALIZACION < ?", 
                    (fecha,)
                )
                listar_recetas_fecha(cursor, texto_entry)
            except ValueError:
                messagebox.showerror("Error", "Fecha no válida")
        else:
            messagebox.showerror("Error", "Formato de fecha incorrecto. Use dd/mm/aaaa")
        conn.close()

    ventana = Toplevel()
    label = Label(ventana, text="Escriba la fecha (dd/mm/aaaa): ")
    label.pack(side=LEFT)
    entry = Entry(ventana)
    entry.bind("<Return>", listar)
    entry.pack(side=LEFT)

def listar_recetas_fecha(cursor, fecha_introducida):
    ventana = Toplevel()
    ventana.title("RECETAS ANTERIORES AL " + fecha_introducida)
    scrollbar = Scrollbar(ventana)
    scrollbar.pack(side=RIGHT, fill=Y)
    lb = Listbox(ventana, yscrollcommand=scrollbar.set, width=120)
    for row in cursor:
        lb.insert(END, 'TITULO: ' + row[0])
        lb.insert(END, "------------------------------------------------------------------------")
        # Convertimos la fecha que SQLite devuelve como string ("YYYY-MM-DD HH:MM:SS") a "DD/MM/YYYY"
        fecha_obj = datetime.strptime(row[4], "%Y-%m-%d %H:%M:%S")
        fecha_formateada = datetime.strftime(fecha_obj, "%d/%m/%Y")
        
        s = (" DIFICULTAD: " + str(row[1]) + 
             " | COMENSALES: " + str(row[2]) + 
             " | TIEMPO: " + str(row[3]) + 
             " | FECHA PUBLICACIÓN: " + fecha_formateada)
        lb.insert(END, s)
        lb.insert(END, "\n\n")
    lb.pack(side=LEFT, fill=BOTH)
    scrollbar.config(command=lb.yview)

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
    menulistar.add_command(label="Recetas", command=listar_recetas)
    menu.add_cascade(label="Listar", menu=menulistar)
    #Buscar
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Recetas por autor", command=buscar_por_autor)
    menubuscar.add_command(label="Recetas por fecha", command=buscar_por_fecha)
    menu.add_cascade(label="Buscar", menu=menubuscar)
    
    raiz.config(menu=menu)
    raiz.mainloop()
    
if __name__ == "__main__":
    ventana_principal()