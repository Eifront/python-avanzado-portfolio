import threading
import time

from comprobador_sitios.comprobador import Resultado
from comprobador_sitios.trabajos import Trabajos


def esperar(condicion, cada_vuelta=lambda: None, segundos=3):
    limite = time.monotonic() + segundos
    while not condicion():
        assert time.monotonic() < limite, "Tardó demasiado"
        cada_vuelta()
        time.sleep(0.01)


def test_trabajan_a_la_vez():
    # La barrera solo se abre si hay 3 tareas dentro al mismo tiempo.
    barrera = threading.Barrier(3, timeout=3)

    def tarea(url):
        barrera.wait()
        return Resultado(url, 200, 1, "OK")

    trabajos = Trabajos(tarea, hilos=3)
    for url in "abc":
        trabajos.pedir(url)
    recibidos = []
    esperar(lambda: recibidos.extend(trabajos.recoger()) or len(recibidos) == 3)
    assert {resultado.url for resultado in recibidos} == set("abc")
    trabajos.cerrar()


def test_la_ventana_sigue_viva_mientras_revisa(raiz):
    from comprobador_sitios.ventana import Ventana

    permiso = threading.Event()

    def tarea(url):
        permiso.wait(3)
        return Resultado(url, 200, 12, "OK")

    ventana = Ventana(raiz, Trabajos(tarea))
    ventana.direccion.set("python.org")
    ventana.agregar()
    url = "https://python.org"
    raiz.update()  # Si la revisión bloqueara la ventana, se quedaría aquí.
    assert ventana.tabla.set(url, "estado") == "Revisando..."

    permiso.set()
    esperar(lambda: ventana.tabla.set(url, "estado") == "Funciona", raiz.update)
    ventana.agregar()  # El campo está vacío.
    assert "no es válida" in ventana.aviso["text"]
