def test_recomienda_desde_la_ventana(raiz):
    from recomendador.catalogo import EJEMPLO
    from recomendador.ventana import Ventana

    ventana = Ventana(raiz, EJEMPLO)
    ventana.consulta.set("casa del rio")
    ventana.recomendar()
    assert ventana.consulta.get() == "La Casa del Río"
    primera = ventana.tabla.get_children()[0]
    assert "Colombia" in ventana.tabla.set(primera, "motivos")

    ventana.consulta.set("xyzxyzxyz")
    ventana.recomendar()
    assert ventana.tabla.get_children() == ()
    assert "No encontré" in ventana.aviso["text"]
