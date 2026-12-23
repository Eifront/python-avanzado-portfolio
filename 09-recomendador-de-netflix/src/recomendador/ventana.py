"""La ventana: se escribe un título y aparecen las recomendaciones."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from recomendador.catalogo import EJEMPLO, ErrorCatalogo, cargar
from recomendador.motor import Motor

FONDO = "#10131a"
PANEL = "#1b2030"
CLARO = "#f2f4f8"
TENUE = "#8a93a8"
ACENTO = "#4cc9f0"
COLUMNAS = {
    "similitud": ("Similitud", 90),
    "tipo": ("Tipo", 90),
    "nota": ("IMDb", 80),
    "motivos": ("Por qué", 480),
}


class Ventana(ttk.Frame):
    def __init__(self, raiz: tk.Tk, ruta: Path) -> None:
        _aplicar_estilo(raiz)
        super().__init__(raiz, padding=24)
        raiz.title("Recomendador de Netflix")
        raiz.minsize(1040, 560)
        self.pack(fill="both", expand=True)

        ttk.Label(self, text="¿Qué te gustó?", style="Titulo.TLabel").pack(anchor="w")
        fila = ttk.Frame(self)
        fila.pack(fill="x", pady=(12, 4))
        self.consulta = tk.StringVar()
        # Una lista desplegable donde también se puede escribir.
        self.campo = ttk.Combobox(
            fila, textvariable=self.consulta, font=("Segoe UI", 13),
            postcommand=self._sugerir,
        )
        self.campo.pack(side="left", fill="x", expand=True)
        self.campo.bind("<Return>", lambda _: self.recomendar())
        self.campo.bind("<<ComboboxSelected>>", lambda _: self.recomendar())
        ttk.Button(fila, text="Recomendar", command=self.recomendar).pack(
            side="left", padx=(8, 0)
        )
        self.aviso = ttk.Label(self, style="Tenue.TLabel")
        self.aviso.pack(anchor="w", pady=(0, 10))

        self.tabla = ttk.Treeview(self, columns=tuple(COLUMNAS), selectmode="browse")
        self.tabla.heading("#0", text="Título", anchor="w")
        self.tabla.column("#0", width=260)
        for columna, (nombre, ancho) in COLUMNAS.items():
            self.tabla.heading(columna, text=nombre, anchor="w")
            self.tabla.column(columna, width=ancho, stretch=columna == "motivos")

        pie = ttk.Frame(self)
        pie.pack(side="bottom", fill="x", pady=(12, 0))
        ttk.Button(pie, text="Abrir otro catálogo...", command=self.elegir_catalogo).pack(
            side="left"
        )
        self.origen = ttk.Label(pie, style="Tenue.TLabel")
        self.origen.pack(side="left", padx=12)
        self.tabla.pack(fill="both", expand=True)

        self.motor = Motor(cargar(ruta))
        self._al_cambiar_catalogo(ruta)

    def elegir_catalogo(self) -> None:
        elegido = filedialog.askopenfilename(
            parent=self, filetypes=[("Catálogo CSV", "*.csv")]
        )
        if not elegido:
            return
        ruta = Path(elegido)
        try:
            self.motor = Motor(cargar(ruta))
        except ErrorCatalogo as error:
            messagebox.showerror("Recomendador", str(error), parent=self)
        else:
            self._al_cambiar_catalogo(ruta)

    def recomendar(self) -> None:
        opciones = self.motor.buscar(self.consulta.get())
        self.tabla.delete(*self.tabla.get_children())
        if not opciones:
            self.aviso["text"] = "No encontré ese título. Revisa cómo está escrito."
            return

        titulo, *otras = opciones
        self.consulta.set(titulo)
        self.aviso["text"] = f"Porque te gustó {titulo}." + (
            f" También podría ser: {', '.join(otras)}." if otras else ""
        )
        for r in self.motor.recomendar(titulo):
            self.tabla.insert(
                "", "end", text=r.titulo,
                values=(f"{r.similitud:.0%}", r.tipo, r.nota, "; ".join(r.motivos)),
            )

    def _sugerir(self) -> None:
        self.campo["values"] = self.motor.buscar(self.consulta.get(), maximo=12)

    def _al_cambiar_catalogo(self, ruta: Path) -> None:
        self.consulta.set("")
        self.tabla.delete(*self.tabla.get_children())
        total = len(self.motor.catalogo)
        if ruta == EJEMPLO:
            self.origen["text"] = f"Catálogo de ejemplo: {total} títulos inventados"
            self.aviso["text"] = "Prueba con Cold Orbit o La Casa del Río."
        else:
            self.origen["text"] = f"{ruta.name}: {total} títulos"
            self.aviso["text"] = "Escribe el título como aparece en el catálogo."
        self.campo.focus_set()


def _aplicar_estilo(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=FONDO, foreground=CLARO, font=("Segoe UI", 11))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"))
    estilo.configure("Tenue.TLabel", foreground=TENUE)
    estilo.configure(
        "TCombobox", fieldbackground=PANEL, background="#2a3147", insertcolor=CLARO,
        arrowcolor=CLARO, padding=8,
    )
    raiz.option_add("*TCombobox*Listbox.background", PANEL)
    raiz.option_add("*TCombobox*Listbox.foreground", CLARO)
    estilo.configure("TButton", background="#2a3147", bordercolor=PANEL, padding=(14, 8))
    estilo.map("TButton", background=[("active", "#33415c")])
    estilo.configure(
        "Treeview", background=PANEL, fieldbackground=PANEL, foreground=CLARO,
        rowheight=32, borderwidth=0,
    )
    estilo.map("Treeview", background=[("selected", "#33415c")])
    estilo.configure(
        "Treeview.Heading", background="#2a3147", foreground=ACENTO, relief="flat",
        padding=6,
    )
    estilo.map("Treeview.Heading", background=[("active", "#33415c")])
