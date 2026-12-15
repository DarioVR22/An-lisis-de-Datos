# frontend.py - Interfaz gráfica (Tkinter)
import tkinter as tk
from tkinter import ttk, messagebox

import backend


class Libreria:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title("Librería")

        self.filas = []           # libros que se están mostrando en la lista
        self.seleccionado = None  # libro elegido por el usuario (o None)

        # Variables enlazadas a las cajas de texto
        self.titulo = tk.StringVar()
        self.autor = tk.StringVar()
        self.anio = tk.StringVar()
        self.isbn = tk.StringVar()

        self._crear_formulario()
        self._crear_lista()
        self._crear_botones()
        self.ver_todos()  # al abrir, mostramos todos los libros

    def _crear_formulario(self):
        campos = [
            ("Título", self.titulo, 0, 0), ("Autor", self.autor, 0, 2),
            ("Año", self.anio, 1, 0), ("ISBN", self.isbn, 1, 2),
        ]
        for texto, variable, fila, columna in campos:
            ttk.Label(self.ventana, text=texto).grid(
                row=fila, column=columna, padx=5, pady=5, sticky="e")
            ttk.Entry(self.ventana, textvariable=variable).grid(
                row=fila, column=columna + 1, padx=5, pady=5)

    def _crear_lista(self):
        columnas = ("id", "titulo", "autor", "anio", "isbn")

        self.lista = ttk.Treeview(
            self.ventana, columns=columnas, show="headings", height=8
        )

        self.lista.heading("id", text="ID")
        self.lista.heading("titulo", text="Título")
        self.lista.heading("autor", text="Autor")
        self.lista.heading("anio", text="Año")
        self.lista.heading("isbn", text="ISBN")

        self.lista.column("id", width=40, anchor="center")
        self.lista.column("titulo", width=160)
        self.lista.column("autor", width=150)
        self.lista.column("anio", width=60, anchor="center")
        self.lista.column("isbn", width=120)

        self.lista.grid(
            row=2, column=0, rowspan=6, columnspan=4,
            padx=(10, 0), pady=5, sticky="nsew"
        )

        barra = ttk.Scrollbar(
            self.ventana, orient="vertical", command=self.lista.yview
        )
        barra.grid(row=2, column=4, rowspan=6, pady=5, sticky="ns")
        self.lista.configure(yscrollcommand=barra.set)
        self.lista.bind("<<TreeviewSelect>>", self.seleccionar)

        self.contador = ttk.Label(self.ventana, text="Libros mostrados: 0")
        self.contador.grid(row=8, column=0, columnspan=4, pady=5)

    def _crear_botones(self):
        botones = [
            ("Ver todos", self.ver_todos),
            ("Buscar", self.buscar),
            ("Añadir", self.agregar),
            ("Actualizar", self.actualizar),
            ("Borrar", self.borrar),
            ("Limpiar", self.limpiar_formulario),
            ("Cerrar", self.ventana.destroy),
        ]
        for i, (texto, comando) in enumerate(botones):
            ttk.Button(self.ventana, text=texto, width=14, command=comando).grid(
                row=2 + i, column=5, padx=10, pady=2)

    def mostrar(self, filas):
        self.filas = filas

        # Borramos los libros que se estaban mostrando
        for elemento in self.lista.get_children():
            self.lista.delete(elemento)

        # Insertamos los libros en la tabla
        for fila in filas:
            self.lista.insert("", tk.END, values=fila)

        # Actualizamos el contador
        self.contador.config(text=f"Libros mostrados: {len(filas)}")

    def seleccionar(self, event):
        seleccion = self.lista.selection()
        if not seleccion:
            return

        valores = self.lista.item(seleccion[0], "values")
        self.seleccionado = valores

        _, titulo, autor, anio, isbn = valores
        self.titulo.set(titulo)
        self.autor.set(autor)
        self.anio.set(anio)
        self.isbn.set(isbn)

    # ---------- Apoyo ----------
    def leer_formulario(self):
        return (self.titulo.get().strip(), self.autor.get().strip(),
                self.anio.get().strip(), self.isbn.get().strip())

    def validar(self):
        titulo, autor, anio, isbn = self.leer_formulario()
        if not titulo or not autor:
            messagebox.showwarning("Datos incompletos", "El título y el autor son obligatorios.")
            return None
        try:
            anio = int(anio)
        except ValueError:
            messagebox.showwarning("Año no válido", "El año debe ser un número entero.")
            return None
        return titulo, autor, anio, isbn

    def limpiar_formulario(self):
        for variable in (self.titulo, self.autor, self.anio, self.isbn):
            variable.set("")
        self.seleccionado = None

    # ---------- Acciones de los botones ----------
    def ver_todos(self):
        self.mostrar(backend.view())

    def buscar(self):
        self.mostrar(backend.search(*self.leer_formulario()))

    def agregar(self):
        datos = self.validar()
        if datos is None:
            return

        titulo, autor, anio, isbn = datos

        # Comprobamos si ya existe un libro con el mismo título y autor
        libros = backend.search(title=titulo, author=autor)
        for libro in libros:
            if (
                libro[1].strip().lower() == titulo.strip().lower()
                and libro[2].strip().lower() == autor.strip().lower()
            ):
                messagebox.showwarning(
                    "Libro duplicado",
                    "Ya existe un libro con ese título y autor."
                )
                return

        backend.insert(*datos)
        self.limpiar_formulario()
        self.ver_todos()

    def actualizar(self):
        if self.seleccionado is None:
            messagebox.showinfo("Sin selección", "Selecciona primero un libro de la lista.")
            return
        datos = self.validar()
        if datos is None:
            return
        backend.update(self.seleccionado[0], *datos)
        self.ver_todos()

    def borrar(self):
        if self.seleccionado is None:
            messagebox.showinfo("Sin selección", "Selecciona primero un libro de la lista.")
            return
        if messagebox.askyesno("Confirmar", "¿Seguro que quieres borrar este libro?"):
            backend.delete(self.seleccionado[0])
            self.limpiar_formulario()
            self.ver_todos()


if __name__ == "__main__":
    ventana = tk.Tk()
    Libreria(ventana)
    ventana.mainloop()
