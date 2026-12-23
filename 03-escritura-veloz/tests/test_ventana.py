def test_una_prueba_de_principio_a_fin(raiz):
    from escritura_veloz.ventana import Ventana

    ventana = Ventana(raiz)
    primera = ventana.sesion.frase
    ventana.texto.set(primera)
    assert ventana.sesion.terminada
    assert "mejor marca" in ventana.mensaje["text"]
    assert ventana.campo.instate(["disabled"])

    ventana.nueva_sesion()
    assert ventana.sesion.frase != primera
    assert ventana.texto.get() == ""
    assert ventana.campo.instate(["!disabled"])
