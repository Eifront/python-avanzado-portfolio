"""La ventana: una lista de sitios y su estado."""

import tkinter as tk
from tkinter import ttk

from comprobador_sitios.comprobador import Resultado, normalizar
from comprobador_sitios.trabajos import Trabajos

FONDO = "#10131a"
PANEL = "#1b2030"
CLARO = "#f2f4f8"
TENUE = "#8a93a8"
COLUMNAS = {
    "estado": ("Estado", 130),
    "codigo": ("Código", 80),
    "tiempo": ("Tiempo", 90),
    "detalle": ("Detalle", 270),
}
MILISEGUNDOS_ENTRE_REVISIONES = 100


class Ventana(ttk.Frame):
    def __init__(self, raiz: tk.Tk, trabajos: Trabajos | None = None) -> None:
        _aplicar_estilo(raiz)
        super().__init__(raiz, padding=24)
        self.trabajos = trabajos or Trabajos()
        raiz.title("Comprobador de sitios web")
        raiz.minsize(900, 460)
        self.pack(fill="both", expand=True)

        ttk.Label(self, text="¿Está funcionando?", style="Titulo.TLabel").pack(anchor="w")
        fila = ttk.Frame(self)
        fila.pack(fill="x", pady=(12, 4))
        self.direccion = tk.StringVar()
        self.campo = ttk.Entry(fila, textvariable=self.direccion, font=("Segoe UI", 13))
        self.campo.pack(side="left", fill="x", expand=True)
        self.campo.bind("<Return>", lambda _: self.agregar())
        ttk.Button(fila, text="Comprobar", command=self.agregar).pack(
            side="left", padx=(8, 0)
        )
        self.aviso = ttk.Label(self, style="Tenue.TLabel")
        self.aviso.pack(anchor="w", pady=(0, 8))
        self._avisar("Escribe una dirección, por ejemplo python.org")

        self.tabla = ttk.Treeview(self, columns=tuple(COLUMNAS), selectmode="extended")
        self.tabla.heading("#0", text="Sitio", anchor="w")
        self.tabla.column("#0", width=260)
        for columna, (titulo, ancho) in COLUMNAS.items():
            self.tabla.heading(columna, text=titulo, anchor="w")
            self.tabla.column(columna, width=ancho, stretch=columna == "detalle")
        self.tabla.tag_configure("bien", foreground="#80ed99")
        self.tabla.tag_configure("mal", foreground="#ff8fa3")
        self.tabla.tag_configure("esperando", foreground=TENUE)

        botones = ttk.Frame(self)
        botones.pack(side="bottom", fill="x", pady=(12, 0))
        ttk.Button(botones, text="Comprobar todos", command=self.comprobar_todos).pack(
            side="left"
        )
        ttk.Button(botones, text="Quitar seleccionados", command=self.quitar).pack(
            side="left", padx=8
        )
        self.tabla.pack(fill="both", expand=True)

        self.campo.focus_set()
        self._recoger()

    def agregar(self) -> None:
        try:
            url = normalizar(self.direccion.get())
        except ValueError as error:
            self._avisar(str(error))
            return
        self._avisar("")
        self.direccion.set("")
        # La URL sirve de identificador, así que un sitio nunca aparece dos veces.
        if not self.tabla.exists(url):
            self.tabla.insert("", "end", iid=url, text=url)
        self._comprobar(url)

    def comprobar_todos(self) -> None:
        for url in self.tabla.get_children():
            self._comprobar(url)

    def quitar(self) -> None:
        self.tabla.delete(*self.tabla.selection())

    def destroy(self) -> None:
        self.trabajos.cerrar()
        super().destroy()

    def _comprobar(self, url: str) -> None:
        self.tabla.item(url, values=("Revisando...", "", "", ""), tags=("esperando",))
        self.trabajos.pedir(url)

    def _recoger(self) -> None:
        """Pasa por la cola diez veces por segundo y muestra lo que encuentre."""
        for resultado in self.trabajos.recoger():
            self._mostrar(resultado)
        self.after(MILISEGUNDOS_ENTRE_REVISIONES, self._recoger)

    def _mostrar(self, resultado: Resultado) -> None:
        if not self.tabla.exists(resultado.url):
            return  # La persona lo quitó mientras se revisaba.
        estado = "Funciona" if resultado.disponible else "No disponible"
        self.tabla.item(
            resultado.url,
            values=(
                estado, resultado.codigo or "—", f"{resultado.milisegundos} ms",
                resultado.detalle,
            ),
            tags=("bien" if resultado.disponible else "mal",),
        )

    def _avisar(self, texto: str) -> None:
        self.aviso["text"] = texto


def _aplicar_estilo(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=FONDO, foreground=CLARO, font=("Segoe UI", 11))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"))
    estilo.configure("Tenue.TLabel", foreground=TENUE)
    estilo.configure("TEntry", fieldbackground=PANEL, insertcolor=CLARO, padding=8)
    estilo.configure("TButton", background="#2a3147", bordercolor=PANEL, padding=(14, 8))
    estilo.map("TButton", background=[("active", "#33415c")])
    estilo.configure(
        "Treeview", background=PANEL, fieldbackground=PANEL, foreground=CLARO,
        rowheight=32, borderwidth=0,
    )
    estilo.map("Treeview", background=[("selected", "#33415c")])
    estilo.configure("Treeview.Heading", background="#2a3147", relief="flat", padding=6)
    estilo.map("Treeview.Heading", background=[("active", "#33415c")])
