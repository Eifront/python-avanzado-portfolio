"""Herramientas compartidas por las pruebas."""

import pytest


@pytest.fixture
def raiz():
    """Una ventana real. Si el equipo no tiene pantalla, la prueba se omite."""
    tk = pytest.importorskip("tkinter", exc_type=ImportError)
    try:
        ventana = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"No hay pantalla disponible: {error}")
    yield ventana
    try:
        ventana.destroy()
    except tk.TclError:
        pass  # La prueba ya la cerró.
