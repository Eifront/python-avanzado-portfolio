"""Barra para buscar y reemplazar."""

import tkinter as tk
from tkinter import ttk

RESALTADO = "resaltado"
ACTUAL = "actual"


class BarraDeBusqueda(ttk.Frame):
    def __init__(self, padre: tk.Misc, editor: tk.Text) -> None:
        super().__init__(padre, padding=(12, 8))
        self.editor = editor
        self.buscado = tk.StringVar()
        self.reemplazo = tk.StringVar()
        self.coincidencias: list[tuple[str, str]] = []
        self.buscado.trace_add("write", lambda *_: self.resaltar())

        editor.tag_configure(RESALTADO, background="#5c4d12")
        editor.tag_configure(ACTUAL, background="#4cc9f0", foreground="#10131a")

        ttk.Label(self, text="Buscar").pack(side="left")
        self.campo = ttk.Entry(self, textvariable=self.buscado, width=20)
        self.campo.pack(side="left", padx=(8, 4))
        ttk.Button(self, text="Siguiente", command=self.siguiente).pack(side="left")
        ttk.Label(self, text="Reemplazar por").pack(side="left", padx=(16, 8))
        ttk.Entry(self, textvariable=self.reemplazo, width=20).pack(side="left")
        ttk.Button(self, text="Reemplazar todo", command=self.reemplazar_todo).pack(
            side="left", padx=4
        )
        self.estado = ttk.Label(self)
        self.estado.pack(side="left", padx=8)
        self.campo.bind("<Return>", lambda _: self.siguiente())

    def abrir(self) -> None:
        # Va antes que el editor; si no, él ya ocupó todo el espacio y la barra no cabe.
        self.pack(side="bottom", fill="x", before=self.editor.master)
        self.resaltar()
        self.campo.focus_set()
        self.campo.selection_range(0, "end")

    def cerrar(self) -> None:
        self._quitar_marcas()
        self.pack_forget()
        self.editor.focus_set()

    def resaltar(self) -> None:
        """Marca todas las coincidencias, sin distinguir mayúsculas."""
        self._quitar_marcas()
        self.coincidencias = self._buscar_todas()
        for inicio, fin in self.coincidencias:
            self.editor.tag_add(RESALTADO, inicio, fin)
        total = len(self.coincidencias)
        self.estado["text"] = f"{total} encontradas" if self.buscado.get() else ""

    def siguiente(self) -> None:
        self.resaltar()
        if not self.coincidencias:
            return
        # La primera después del cursor. Si no hay más, vuelve a empezar.
        posteriores = (
            par for par in self.coincidencias
            if self.editor.compare(par[0], ">=", "insert")
        )
        inicio, fin = next(posteriores, self.coincidencias[0])
        self.editor.tag_add(ACTUAL, inicio, fin)
        self.editor.mark_set("insert", fin)
        self.editor.see(inicio)

    def reemplazar_todo(self) -> None:
        self.resaltar()
        total = len(self.coincidencias)
        self.editor.configure(autoseparators=False)
        self.editor.edit_separator()
        # De atrás hacia adelante, para que las posiciones pendientes sigan sirviendo.
        for inicio, fin in reversed(self.coincidencias):
            self.editor.replace(inicio, fin, self.reemplazo.get())
        self.editor.edit_separator()
        self.editor.configure(autoseparators=True)
        self.resaltar()
        self.estado["text"] = f"{total} reemplazadas"

    def _buscar_todas(self) -> list[tuple[str, str]]:
        buscado = self.buscado.get()
        encontradas: list[tuple[str, str]] = []
        posicion = "1.0"
        largo = tk.IntVar(self)
        while buscado and (
            inicio := self.editor.search(
                buscado, posicion, "end", nocase=True, count=largo
            )
        ):
            posicion = self.editor.index(f"{inicio}+{largo.get()}c")
            encontradas.append((inicio, posicion))
        return encontradas

    def _quitar_marcas(self) -> None:
        for etiqueta in (RESALTADO, ACTUAL):
            self.editor.tag_remove(etiqueta, "1.0", "end")
