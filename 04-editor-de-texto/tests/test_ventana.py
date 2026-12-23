import pytest


@pytest.fixture
def ventana(raiz):
    from editor_de_texto.ventana import Ventana

    return Ventana(raiz)


@pytest.fixture
def responder(monkeypatch):
    """Contesta por la persona cuando aparece '¿Quieres guardar los cambios?'."""

    def preparar(respuesta):
        monkeypatch.setattr(
            "editor_de_texto.ventana.messagebox.askyesnocancel", lambda *a, **k: respuesta
        )

    return preparar


def test_carga_edita_y_guarda(ventana, tmp_path):
    ruta = tmp_path / "nota.txt"
    ruta.write_text("hola", encoding="utf-8")
    ventana.cargar(ruta)
    ventana.editor.insert("end-1c", " mundo")
    ventana._refrescar()
    assert ventana.raiz.title().startswith("• nota.txt")
    assert ventana.guardar()
    assert ruta.read_text(encoding="utf-8") == "hola mundo"
    assert ventana.raiz.title().startswith("nota.txt")


def test_cancelar_conserva_los_cambios(ventana, responder):
    ventana.editor.insert("1.0", "importante")
    responder(None)
    ventana.nuevo()
    assert ventana.editor.get("1.0", "end-1c") == "importante"
    responder(False)
    ventana.nuevo()
    assert ventana.editor.get("1.0", "end-1c") == ""


def test_la_barra_de_busqueda_se_ve_y_se_oculta(ventana):
    ventana.busqueda.abrir()
    ventana.raiz.update()
    assert ventana.busqueda.winfo_height() > 20
    ventana.busqueda.cerrar()
    ventana.raiz.update()
    assert not ventana.busqueda.winfo_ismapped()


def test_buscar_da_la_vuelta(ventana):
    ventana.editor.insert("1.0", "Sol y sol y SOL")
    ventana.editor.mark_set("insert", "1.0")
    ventana.busqueda.buscado.set("sol")
    assert len(ventana.busqueda.coincidencias) == 3
    posiciones = []
    for _ in range(4):
        ventana.busqueda.siguiente()
        posiciones.append(ventana.editor.index("insert"))
    assert posiciones == ["1.3", "1.9", "1.15", "1.3"]


def test_reemplazar_todo_se_deshace_de_una_vez(ventana):
    ventana.editor.insert("1.0", "a.b.c")
    ventana.busqueda.buscado.set(".")
    ventana.busqueda.reemplazo.set("...")
    ventana.busqueda.reemplazar_todo()
    assert ventana.editor.get("1.0", "end-1c") == "a...b...c"
    ventana.editor.edit_undo()
    assert ventana.editor.get("1.0", "end-1c") == "a.b.c"
