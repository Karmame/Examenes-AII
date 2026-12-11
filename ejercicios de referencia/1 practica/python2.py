import csv
import tkinter 
from tkinter import Menu, messagebox
import sqlite3
from tkinter import simpledialog

def extraer_datos(fichero):
    try:
        with open(fichero) as f:
            l = [row for row in csv.reader(f, delimiter=';',quotechar='"')]
        return l[1:]
    except:
        messagebox.showerror("Error", "No se ha podido abrir el fichero")
        return None
    
def almacenar_bd(libros):
    conn = sqlite3.connect("books.db")
    conn.text_factory = str
    conn.execute("DROP TABLE IF EXISTS BOOKS")
    conn.execute('''CREATE TABLE BOOKS 
                (ISBN CHAR(9) PRIMARY KEY NOT NULL, 
                 TITLE TEXT NOT NULL, 
                 AUTHOR TEXT NOT NULL, 
                 YEAR INTEGER NOT NULL, 
                 PUBLISHER TEXT NOT NULL);''')
    for i in libros:
        conn.execute("INSERT INTO BOOKS (ISBN, TITLE, AUTHOR, YEAR, PUBLISHER) VALUES (?,?,?,?,?)", i)
    conn.commit()
    cursor = conn.execute("SELECT COUNT(*) FROM BOOKS")
    messagebox.showinfo("Base Datos", "Se han almacenado {0} libros en la base de datos".format(cursor.fetchone()[0]))
    conn.close()
    
def cargar():
    respuesta = messagebox.askyesno("Cargar datos", "¿Desea cargar los datos en la base de datos?")
    if respuesta:
        libros = extraer_datos("books.csv")
        if libros:
            almacenar_bd(libros)

def listar(cursor):
    cursor.execute("SELECT * FROM BOOKS")
    libros = cursor.fetchall()
    if libros:
        for i in libros:
            print ("ISBN: {0}, Título: {1}, Autor: {2}, Año: {3}, Editorial: {4}".format(i[0],i[1],i[2],i[3],i[4]))
    else:
        print ("No hay libros en la base de datos")

def listar_editorial(cursor):
    editorial = input("Introduzca la editorial:")
    cursor.execute("SELECT * FROM BOOKS WHERE PUBLISHER=?", (editorial,))
    libros = cursor.fetchall()
    if libros:
        for i in libros:
            print ("ISBN: {0}, Título: {1}, Autor: {2}, Año: {3}, Editorial: {4}".format(i[0],i[1],i[2],i[3],i[4]))
    else:
        print ("No hay libros de esa editorial en la base de datos")
        
def listar_completo():
    conn = sqlite3.connect("books.db")
    conn.text_factory = str
    cursor = conn.cursor()
    listar(cursor)
    conn.close()
    
def listar_ordenado():
    conn = sqlite3.connect("books.db")
    conn.text_factory = str
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM BOOKS ORDER BY TITLE")
    libros = cursor.fetchall()
    if libros:
        for i in libros:
            print ("ISBN: {0}, Título: {1}, Autor: {2}, Año: {3}, Editorial: {4}".format(i[0],i[1],i[2],i[3],i[4]))
    else:
        print ("No hay libros en la base de datos")
    conn.close()
    
def buscar_editorial():
    editorial = simpledialog.askstring("Editorial", "Introduzca la editorial del libro:")
    if not editorial:
        return
    conn = sqlite3.connect("books.db")
    conn.text_factory = str
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM BOOKS WHERE PUBLISHER LIKE ?", ('%'+editorial+'%',))
    libros = cursor.fetchall()
    if libros:
        for i in libros:
            print ("ISBN: {0}, Título: {1}, Autor: {2}, Año: {3}, Editorial: {4}".format(i[0],i[1],i[2],i[3],i[4]))
    else:
        print ("No hay libros de esa editorial en la base de datos")
    conn.close()
    
def buscar_titulo():
    titulo = simpledialog.askstring("Título", "Introduzca el título del libro:")
    if not titulo:
        return
    conn = sqlite3.connect("books.db")
    conn.text_factory = str
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM BOOKS WHERE TITLE LIKE ?", ('%'+titulo+'%',))
    libros = cursor.fetchall()
    if libros:
        for i in libros:
            print ("ISBN: {0}, Título: {1}, Autor: {2}, Año: {3}, Editorial: {4}".format(i[0],i[1],i[2],i[3],i[4]))
    else:
        print ("No hay libros con ese título en la base de datos")
    conn.close()
    
def ventana_principal():
    root = tkinter.Tk()
    menu = tkinter.Menu(root)
    #DATOS
    menudatos = Menu(menu, tearoff=0)
    menudatos.add_command(label="Cargar", command=cargar)
    menudatos.add_command(label="Salir", command=root.quit)
    menu.add_cascade(label="Datos", menu=menudatos)
    #LISTAR 
    menulistar = Menu(menu, tearoff=0)
    menulistar.add_command(label="Listar todos", command=listar_completo)
    menulistar.add_command(label="Listar ordenados", command=listar_ordenado)
    menu.add_cascade(label="Listar", menu=menulistar)
    #BUSCAR
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Buscar por título", command=buscar_titulo)
    menubuscar.add_command(label="Buscar por editorial", command=buscar_editorial)
    menu.add_cascade(label="Buscar", menu=menubuscar)
    
    root.config(menu=menu)
    root.mainloop()
    
if __name__ == "__main__":
    ventana_principal()