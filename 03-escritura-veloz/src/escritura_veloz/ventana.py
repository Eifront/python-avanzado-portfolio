"""La ventana: muestra la frase, colorea lo escrito y presenta el resultado."""

import random
import tkinter as tk
from tkinter import ttk

from escritura_veloz.frases import elegir_frase
from escritura_veloz.sesion import Marca, Sesion

FONDO = "#10131a"
PANEL = "#1b2030"
CLARO = "#f2f4f8"
TENUE = "#8a93a8"
ACENTO = "#4cc9f0"
COLORES = {Marca.PENDIENTE: TENUE, Marca.CORRECTA: "#80ed99", Marca.ERRONEA: "#ff8fa3"}
MILISEGUNDOS_ENTRE_LECTURAS = 100


class Ventana(ttk.Frame):
    def __init__(self, raiz: tk.Tk, azar: random.Random | None = None) -> None:
        _aplicar_estilo(raiz)
        super().__init__(raiz, padding=32)
        self.azar = azar or random.Random()
        self.mejor = 0.0

        raiz.title("Escritura veloz")
        raiz.geometry("860x520")
        raiz.minsize(640, 520)
        self.pack(fill="both", expand=True)

        ttk.Label(self, text="Escribe esta frase", style="Titulo.TLabel").pack(anchor="w")
        self.muestra = tk.Text(
            self, width=1, height=3, wrap="word", font=("Consolas", 18),
            bg=FONDO, fg=TENUE, relief="flat", highlightthickness=0, spacing3=6,
            takefocus=False,
        )
        self.muestra.pack(fill="x", pady=(12, 16))
        for marca, color in COLORES.items():
            self.muestra.tag_configure(marca.value, foreground=color)
        self.muestra.tag_configure(Marca.ERRONEA.value, underline=True)

        # Cada vez que cambia el texto del campo, tkinter llama a _al_escribir.
        self.texto = tk.StringVar()
        self.texto.trace_add("write", self._al_escribir)
        self.campo = ttk.Entry(self, textvariable=self.texto, font=("Consolas", 18))
        self.campo.pack(fill="x", ipady=8)
        self.campo.bind("<<Paste>>", lambda evento: "break")  # No se vale pegar.
        self.campo.bind("<Return>", self._al_pulsar_enter)

        self.medidas = ttk.Label(self, style="Medidas.TLabel")
        self.medidas.pack(anchor="w", pady=(24, 4))
        self.mensaje = ttk.Label(self, style="Tenue.TLabel")
        self.mensaje.pack(anchor="w")
        ttk.Button(self, text="Otra frase", command=self.nueva_sesion).pack(
            anchor="w", pady=(24, 0)
        )

        self.sesion = Sesion(elegir_frase(self.azar))
        self._preparar()
        self._refrescar()

    def nueva_sesion(self) -> None:
        self.sesion = Sesion(elegir_frase(self.azar, anterior=self.sesion.frase))
        self._preparar()

    def _preparar(self) -> None:
        self.campo.state(["!disabled"])
        self.texto.set("")
        self.mensaje["text"] = "El tiempo empieza con la primera letra."
        self.campo.focus_set()

    def _al_escribir(self, *_: str) -> None:
        self.sesion.actualizar(self.texto.get())
        self._colorear()
        if self.sesion.terminada:
            self._terminar()

    def _al_pulsar_enter(self, _: "tk.Event[tk.Misc]") -> None:
        if self.sesion.terminada:
            self.nueva_sesion()

    def _terminar(self) -> None:
        self.campo.state(["disabled"])
        velocidad = self.sesion.palabras_por_minuto
        es_record = velocidad > self.mejor
        self.mejor = max(self.mejor, velocidad)
        logro = "Nueva mejor marca" if es_record else "Mejor marca"
        self.mensaje["text"] = f"{logro}: {self.mejor:.0f} ppm. Enter para seguir."

    def _colorear(self) -> None:
        self.muestra["state"] = "normal"
        self.muestra.delete("1.0", "end")
        for letra, marca in zip(self.sesion.frase, self.sesion.marcas(), strict=True):
            self.muestra.insert("end", letra, marca.value)
        self.muestra["state"] = "disabled"

    def _refrescar(self) -> None:
        """Actualiza las medidas y se vuelve a programar, sin bloquear la ventana."""
        sesion = self.sesion
        self.medidas["text"] = (
            f"{sesion.segundos:.1f} s     {sesion.palabras_por_minuto:.0f} ppm     "
            f"{sesion.precision:.0f} % de precisión"
        )
        self.after(MILISEGUNDOS_ENTRE_LECTURAS, self._refrescar)


def _aplicar_estilo(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=FONDO, foreground=CLARO, font=("Segoe UI", 12))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"))
    estilo.configure("Medidas.TLabel", font=("Segoe UI", 20, "bold"), foreground=ACENTO)
    estilo.configure("Tenue.TLabel", foreground=TENUE)
    estilo.configure(
        "TEntry", fieldbackground=PANEL, insertcolor=CLARO, bordercolor=ACENTO, padding=6
    )
    estilo.map(
        "TEntry",
        fieldbackground=[("disabled", FONDO)],
        foreground=[("disabled", TENUE)],
    )
    estilo.configure("TButton", background=PANEL, bordercolor=PANEL, padding=(16, 8))
    estilo.map("TButton", background=[("active", "#2a3147")])
