import time


def test_analiza_una_sola_vez_al_dejar_de_escribir(raiz, monkeypatch):
    from detector_idioma import ventana as modulo

    ventana = modulo.Ventana(raiz)
    analizados = []
    original = modulo.detectar
    monkeypatch.setattr(
        modulo, "detectar", lambda texto: analizados.append(texto) or original(texto)
    )
    frase = "Buenos días, ¿cómo amaneció usted hoy?"
    for letra in frase:
        ventana.entrada.insert("end-1c", letra)
        raiz.update()
    limite = time.monotonic() + 5
    while not analizados and time.monotonic() < limite:
        raiz.update()
        time.sleep(0.01)
    assert analizados == [frase]
    assert ventana.titular["text"] == "Español (es)"
