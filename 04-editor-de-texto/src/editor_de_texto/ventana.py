"""La ventana del editor: menús, atajos y barra de estado."""

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from editor_de_texto.busqueda import BarraDeBusqueda
from editor_de_texto.documento import Documento, ErrorDocumento

FONDO = "#10131a"
PANEL = "#1b2030"
CLARO = "#f2f4f8"
TIPOS = [("Archivos de texto", "*.txt *.md *.py *.csv *.json"), ("Todos", "*.*")]


class Ventana:
    def __init__(self, raiz: tk.Tk, ruta: Path | None = None) -> None:
        self.raiz = raiz
        self.documento = Documento()
        raiz.geometry("1040x640")
        _aplicar_estilo(raiz)

        self.estado = ttk.Label(raiz, padding=(12, 6))
        self.estado.pack(side="bottom", fill="x")
        marco = ttk.Frame(raiz)
        self.editor = tk.Text(
            marco, undo=True, wrap="word", font=("Consolas", 13), bg=FONDO, fg=CLARO,
            insertbackground=CLARO, selectbackground="#33415c", relief="flat",
            highlightthickness=0, padx=16, pady=12,
        )
        barra = ttk.Scrollbar(marco, command=self.editor.yview)
        self.editor.configure(yscrollcommand=barra.set)
        self.busqueda = BarraDeBusqueda(raiz, self.editor)
        barra.pack(side="right", fill="y")
        self.editor.pack(side="left", fill="both", expand=True)
        marco.pack(fill="both", expand=True)

        self._crear_menus()
        self.editor.bind("<<Modified>>", self._refrescar)
        self.editor.bind("<KeyRelease>", self._refrescar)
        self.editor.bind("<ButtonRelease>", self._refrescar)
        raiz.bind("<Escape>", lambda _: self.busqueda.cerrar())
        raiz.protocol("WM_DELETE_WINDOW", self.salir)

        self._mostrar(Documento(), "")
        if ruta:
            self.cargar(ruta)
        self.editor.focus_set()

    # Acciones del menú

    def nuevo(self) -> None:
        if self._puede_descartar():
            self._mostrar(Documento(), "")

    def abrir(self) -> None:
        if not self._puede_descartar():
            return
        if elegido := filedialog.askopenfilename(parent=self.raiz, filetypes=TIPOS):
            self.cargar(Path(elegido))

    def cargar(self, ruta: Path) -> None:
        try:
            documento, texto = Documento.abrir(ruta)
        except ErrorDocumento as error:
            messagebox.showerror("Editor de texto", str(error), parent=self.raiz)
        else:
            self._mostrar(documento, texto)

    def guardar(self) -> bool:
        """Devuelve False si no se guardó, por un error o porque la persona canceló."""
        if self.documento.ruta is None:
            return self.guardar_como()
        return self._escribir(self.documento.ruta)

    def guardar_como(self) -> bool:
        elegido = filedialog.asksaveasfilename(
            parent=self.raiz, filetypes=TIPOS, defaultextension=".txt",
            initialfile=self.documento.nombre,
        )
        return self._escribir(Path(elegido)) if elegido else False

    def salir(self) -> None:
        if self._puede_descartar():
            self.raiz.destroy()

    # Detalles internos

    def _escribir(self, ruta: Path) -> bool:
        try:
            # tkinter siempre agrega un salto al final; "end-1c" lo deja por fuera.
            self.documento.guardar(self.editor.get("1.0", "end-1c"), ruta)
        except ErrorDocumento as error:
            messagebox.showerror("Editor de texto", str(error), parent=self.raiz)
            return False
        self.editor.edit_modified(False)
        self._refrescar()
        return True

    def _puede_descartar(self) -> bool:
        """Si hay cambios sin guardar, pregunta antes de perderlos."""
        if not self.editor.edit_modified():
            return True
        respuesta = messagebox.askyesnocancel(
            "Editor de texto",
            f"¿Quieres guardar los cambios de {self.documento.nombre}?",
            parent=self.raiz,
        )
        if respuesta is None:  # Cancelar
            return False
        return self.guardar() if respuesta else True

    def _mostrar(self, documento: Documento, texto: str) -> None:
        self.documento = documento
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", texto)
        self.editor.mark_set("insert", "1.0")
        self.editor.edit_reset()  # Deshacer no debe volver al archivo anterior.
        self.editor.edit_modified(False)
        self._refrescar()

    def _refrescar(self, _: object = None) -> None:
        marca = "• " if self.editor.edit_modified() else ""
        self.raiz.title(f"{marca}{self.documento.nombre} — Editor de texto")
        linea, columna = self.editor.index("insert").split(".")
        palabras = len(self.editor.get("1.0", "end").split())
        saltos = "CRLF" if self.documento.fin_de_linea == "\r\n" else "LF"
        self.estado["text"] = (
            f"Línea {linea}, columna {int(columna) + 1}     {palabras} palabras     "
            f"{self.documento.codificacion.upper()}     {saltos}"
        )

    def _crear_menus(self) -> None:
        barra = tk.Menu(self.raiz)
        self.raiz.configure(menu=barra)

        archivo = tk.Menu(barra, tearoff=False)
        barra.add_cascade(label="Archivo", menu=archivo)
        self._agregar(archivo, "Nuevo", "Ctrl+N", "<Control-n>", self.nuevo)
        self._agregar(archivo, "Abrir...", "Ctrl+O", "<Control-o>", self.abrir)
        self._agregar(archivo, "Guardar", "Ctrl+S", "<Control-s>", self.guardar)
        self._agregar(
            archivo, "Guardar como...", "Ctrl+Mayús+S", "<Control-Shift-S>",
            self.guardar_como,
        )
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.salir)

        edicion = tk.Menu(barra, tearoff=False)
        barra.add_cascade(label="Edición", menu=edicion)
        # Ctrl+Z, X, C y V ya vienen incluidos en el widget Text.
        for nombre, atajo, evento in (
            ("Deshacer", "Ctrl+Z", "<<Undo>>"),
            ("Rehacer", "Ctrl+Y", "<<Redo>>"),
            ("Cortar", "Ctrl+X", "<<Cut>>"),
            ("Copiar", "Ctrl+C", "<<Copy>>"),
            ("Pegar", "Ctrl+V", "<<Paste>>"),
        ):
            edicion.add_command(
                label=nombre, accelerator=atajo,
                command=lambda evento=evento: self.editor.event_generate(evento),  # type: ignore[misc]
            )
        edicion.add_separator()
        self._agregar(
            edicion, "Buscar y reemplazar", "Ctrl+F", "<Control-f>", self.busqueda.abrir
        )

    def _agregar(
        self, menu: tk.Menu, nombre: str, atajo: str, tecla: str,
        accion: Callable[[], object],
    ) -> None:
        """Conecta una acción al menú y también a su atajo de teclado."""

        def al_pulsar(_: "tk.Event[tk.Misc]") -> str:
            accion()
            return "break"  # Evita que tkinter ejecute además su atajo propio.

        menu.add_command(label=nombre, accelerator=atajo, command=accion)
        self.editor.bind(tecla, al_pulsar)


def _aplicar_estilo(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=PANEL, foreground=CLARO, font=("Segoe UI", 10))
    estilo.configure("TEntry", fieldbackground=FONDO, insertcolor=CLARO)
    estilo.configure("TButton", background="#2a3147", bordercolor=PANEL)
    estilo.map("TButton", background=[("active", "#33415c")])
    estilo.configure("Vertical.TScrollbar", troughcolor=FONDO, background="#2a3147")
