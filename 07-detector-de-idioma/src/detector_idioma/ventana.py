"""La ventana: detecta el idioma mientras la persona escribe."""

import tkinter as tk
from tkinter import ttk

from detector_idioma.detector import detectar, es_confiable

FONDO = "#10131a"
PANEL = "#1b2030"
CLARO = "#f2f4f8"
TENUE = "#8a93a8"
ACENTO = "#4cc9f0"
PAUSA_AL_ESCRIBIR = 300  # milisegundos
MAXIMO_DE_IDIOMAS = 3


class Ventana(ttk.Frame):
    def __init__(self, raiz: tk.Tk) -> None:
        _aplicar_estilo(raiz)
        super().__init__(raiz, padding=28)
        self._pendiente: str | None = None
        raiz.title("Detector de idioma")
        raiz.minsize(680, 520)
        self.pack(fill="both", expand=True)

        ttk.Label(self, text="Escribe o pega un texto", style="Titulo.TLabel").pack(
            anchor="w"
        )
        self.entrada = tk.Text(
            self, height=7, wrap="word", font=("Segoe UI", 13), bg=PANEL, fg=CLARO,
            insertbackground=CLARO, relief="flat", padx=14, pady=12, undo=True,
            highlightthickness=1, highlightbackground=PANEL, highlightcolor=ACENTO,
        )
        self.entrada.pack(fill="both", expand=True, pady=(12, 20))
        self.entrada.bind("<<Modified>>", self._al_cambiar)

        self.titular = ttk.Label(self, style="Resultado.TLabel")
        self.titular.pack(anchor="w")
        self.nota = ttk.Label(self, style="Tenue.TLabel")
        self.nota.pack(anchor="w", pady=(2, 12))
        self.barras = ttk.Frame(self)
        self.barras.columnconfigure(1, weight=1)
        self.barras.pack(fill="x")

        self.analizar()
        self.entrada.focus_set()

    def _al_cambiar(self, _: "tk.Event[tk.Misc]") -> None:
        if not self.entrada.edit_modified():
            return
        self.entrada.edit_modified(False)  # Para que tkinter vuelva a avisar.
        # Cada letra cancela el análisis anterior: solo se hace al dejar de escribir.
        if self._pendiente:
            self.after_cancel(self._pendiente)
        self._pendiente = self.after(PAUSA_AL_ESCRIBIR, self.analizar)

    def analizar(self) -> None:
        self._pendiente = None
        texto = self.entrada.get("1.0", "end").strip()
        detecciones = detectar(texto)
        for barra in self.barras.winfo_children():
            barra.destroy()

        if not detecciones:
            self.titular["text"] = "—"
            self.nota["text"] = "El resultado aparecerá aquí."
            return

        principal = detecciones[0]
        self.titular["text"] = f"{principal.idioma} ({principal.codigo})"
        self.nota["text"] = (
            "Resultado confiable." if es_confiable(texto, detecciones)
            else "Escribe un poco más para estar seguros."
        )
        for fila, deteccion in enumerate(detecciones[:MAXIMO_DE_IDIOMAS]):
            porcentaje = deteccion.probabilidad * 100
            ttk.Label(self.barras, text=deteccion.idioma).grid(
                row=fila, column=0, sticky="w", pady=4
            )
            ttk.Progressbar(self.barras, value=porcentaje).grid(
                row=fila, column=1, sticky="ew", padx=12
            )
            ttk.Label(self.barras, text=f"{porcentaje:.0f} %").grid(
                row=fila, column=2, sticky="e"
            )


def _aplicar_estilo(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=FONDO, foreground=CLARO, font=("Segoe UI", 12))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"))
    estilo.configure(
        "Resultado.TLabel", font=("Segoe UI", 24, "bold"), foreground=ACENTO
    )
    estilo.configure("Tenue.TLabel", foreground=TENUE)
    estilo.configure(
        "Horizontal.TProgressbar", background=ACENTO, troughcolor=PANEL,
        bordercolor=PANEL, lightcolor=ACENTO, darkcolor=ACENTO,
    )
