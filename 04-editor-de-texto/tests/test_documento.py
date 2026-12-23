import pytest

from editor_de_texto.documento import Documento, ErrorDocumento, escritura_atomica


@pytest.mark.parametrize(
    ("datos", "texto", "codificacion"),
    [
        ("año\nñandú".encode(), "año\nñandú", "utf-8"),
        ("año\r\nñandú\r\n".encode("cp1252"), "año\nñandú\n", "cp1252"),
        ("año".encode("utf-8-sig"), "año", "utf-8-sig"),
        (b"raro \x81", "raro \x81", "latin-1"),
        (b"", "", "utf-8"),
    ],
)
def test_abrir_y_guardar_no_cambia_ni_un_byte(tmp_path, datos, texto, codificacion):
    ruta = tmp_path / "nota.txt"
    ruta.write_bytes(datos)
    documento, leido = Documento.abrir(ruta)
    assert (leido, documento.codificacion) == (texto, codificacion)
    documento.guardar(leido)
    assert ruta.read_bytes() == datos


def test_pasa_a_utf8_si_la_codificacion_no_alcanza(tmp_path):
    ruta = tmp_path / "nota.txt"
    ruta.write_bytes("año".encode("cp1252"))
    documento, _ = Documento.abrir(ruta)
    documento.guardar("año 🎉")
    assert ruta.read_text(encoding="utf-8") == "año 🎉"
    assert documento.codificacion == "utf-8"


def test_guardar_como_cambia_la_ruta(tmp_path):
    documento = Documento()
    assert documento.nombre == "Sin título"
    documento.guardar("hola", tmp_path / "nueva.txt")
    assert documento.nombre == "nueva.txt"


def test_sin_ruta_no_se_puede_guardar():
    with pytest.raises(ErrorDocumento):
        Documento().guardar("hola")


def test_rechaza_archivos_que_no_son_texto(tmp_path):
    ruta = tmp_path / "foto.png"
    ruta.write_bytes(b"\x89PNG\0\0")
    with pytest.raises(ErrorDocumento, match="no parece"):
        Documento.abrir(ruta)


def test_archivo_inexistente(tmp_path):
    with pytest.raises(ErrorDocumento, match="No se pudo abrir"):
        Documento.abrir(tmp_path / "nada.txt")


def test_si_falla_a_la_mitad_el_original_queda_intacto(tmp_path):
    ruta = tmp_path / "nota.txt"
    ruta.write_text("original")
    with pytest.raises(RuntimeError), escritura_atomica(ruta) as archivo:
        archivo.write(b"a medias")
        raise RuntimeError("se fue la luz")
    assert ruta.read_text() == "original"
    assert list(tmp_path.iterdir()) == [ruta]  # Tampoco queda el temporal.
