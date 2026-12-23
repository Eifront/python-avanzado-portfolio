"""Ejecuta comprobaciones en segundo plano sin congelar la ventana."""

import queue
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor

from comprobador_sitios.comprobador import Resultado, comprobar


class Trabajos:
    """Los hilos dejan los resultados en una cola y la ventana los recoge.

    tkinter solo se puede usar desde el hilo principal. La cola es el punto de encuentro:
    está hecha para que varios hilos la usen a la vez sin pisarse.
    """

    def __init__(
        self, tarea: Callable[[str], Resultado] = comprobar, hilos: int = 8
    ) -> None:
        self._tarea = tarea
        self._grupo = ThreadPoolExecutor(max_workers=hilos)
        self._listos: queue.Queue[Resultado] = queue.Queue()

    def pedir(self, url: str) -> None:
        self._grupo.submit(lambda: self._listos.put(self._tarea(url)))

    def recoger(self) -> Iterator[Resultado]:
        """Produce los resultados que ya llegaron. Nunca espera."""
        while True:
            try:
                yield self._listos.get_nowait()
            except queue.Empty:
                return

    def cerrar(self) -> None:
        self._grupo.shutdown(wait=False, cancel_futures=True)
