import numpy as np
import pytest

from recomendador.catalogo import EJEMPLO, ErrorCatalogo, cargar
from recomendador.cli import main
from recomendador.indice import Indice
from recomendador.motor import CARACTERISTICAS, Motor
from recomendador.texto import raices, separar_lista, simplificar


@pytest.fixture(scope="module")
def motor():
    return Motor(cargar(EJEMPLO))


def test_simplificar_y_separar():
    assert simplificar("  La Casa del RÍO ") == "la casa del rio"
    assert separar_lista("Dramas, , Sci-Fi & Fantasy") == ["dramas", "sci-fi & fantasy"]
    assert separar_lista("") == []


def test_raices_une_variantes_y_quita_palabras_vacias():
    assert raices("The detectives") == raices("a detective") == ["detect"]


def test_indice_coincide_con_el_calculo_directo():
    """Compara el índice invertido con la tabla completa, que es fácil de verificar."""
    documentos = [["a", "b", "b"], ["b", "c"], ["d"], []]
    piezas = sorted({pieza for documento in documentos for pieza in documento})
    tabla = np.array([[d.count(p) for p in piezas] for d in documentos], dtype=float)
    tabla *= np.log((1 + 4) / (1 + (tabla > 0).sum(axis=0))) + 1
    longitudes = np.linalg.norm(tabla, axis=1, keepdims=True)
    tabla = np.divide(tabla, longitudes, out=np.zeros_like(tabla), where=longitudes > 0)

    indice = Indice(documentos)
    for fila in range(4):
        assert indice.similitudes(fila) == pytest.approx(tabla @ tabla[fila])


def test_los_pesos_suman_uno():
    assert sum(c.peso for c in CARACTERISTICAS) == pytest.approx(1)


def test_recomienda_lo_parecido_y_explica_por_que(motor):
    primera, *resto = motor.recomendar("Frost and Bone")
    assert primera.titulo == "Silent Fjord"
    assert "dirección: Oskar Bellweather" in primera.motivos
    similitudes = [primera.similitud, *(r.similitud for r in resto)]
    assert similitudes == sorted(similitudes, reverse=True)
    assert all(0 < s <= 1 for s in similitudes)
    assert "Frost and Bone" not in {r.titulo for r in resto}


def test_un_titulo_con_datos_vacios_tambien_sirve(motor):
    assert motor.recomendar("Deep Blue Archive")[0].titulo == "Voices of the Reef"


def test_titulo_desconocido(motor):
    with pytest.raises(KeyError):
        motor.recomendar("No existe")


@pytest.mark.parametrize(
    ("consulta", "esperado"),
    [
        ("la casa del rio", "La Casa del Río"),
        ("dragon school", "Dragon School Dropouts"),
        ("Cold Orbti", "Cold Orbit"),
    ],
)
def test_buscar(motor, consulta, esperado):
    assert motor.buscar(consulta)[0] == esperado


def test_buscar_sin_resultados(motor):
    assert motor.buscar("") == []
    assert motor.buscar("xyzxyzxyz") == []


def test_acepta_el_otro_formato_de_kaggle(tmp_path):
    ruta = tmp_path / "netflix_titles.csv"
    ruta.write_text(
        "show_id,type,title,country,listed_in\n"
        "s1,Movie,Uno,Colombia,Dramas\n"
        "s2,Movie,Dos,Colombia,Dramas\n"
        "s2,Movie,Dos,Colombia,Dramas\n"
        "s3,Movie,,Colombia,Dramas\n"
    )
    catalogo = cargar(ruta)
    assert list(catalogo["titulo"]) == ["Uno", "Dos"]
    assert Motor(catalogo).recomendar("Uno")[0].titulo == "Dos"


@pytest.mark.parametrize("contenido", ["", "a,b\n1,2\n", "title,genres\n"])
def test_catalogos_que_no_sirven(tmp_path, contenido):
    ruta = tmp_path / "malo.csv"
    ruta.write_text(contenido)
    with pytest.raises(ErrorCatalogo):
        cargar(ruta)


def test_en_la_terminal(capsys):
    assert main(["cold orbit", "--catalogo", str(EJEMPLO)]) == 0
    assert "Porque te gustó Cold Orbit" in capsys.readouterr().out
    assert main(["cold orbit", "--catalogo", "nada.csv"]) == 1
