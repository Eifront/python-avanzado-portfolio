"""Cálculos de fecha y hora, y la espera hasta la alarma.

Todo se compara con la hora que muestra el reloj de pared, sin zona horaria. Si esa noche
hay cambio de horario, la alarma suena igual cuando el reloj marque la hora pedida.
"""

import time
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta


def proxima_vez(texto: str, ahora: datetime) -> datetime:
    """La próxima vez que el reloj marque esa hora: hoy, o mañana si ya pasó."""
    try:
        hora = datetime.strptime(texto, "%H:%M").time()
    except ValueError as error:
        raise ValueError(f"{texto!r} no es una hora. Usa el formato 07:30.") from error
    objetivo = datetime.combine(ahora.date(), hora)
    if objetivo <= ahora:
        objetivo += timedelta(days=1)
    return objetivo


def cuenta_regresiva(
    objetivo: datetime,
    ahora: Callable[[], datetime] = datetime.now,
    dormir: Callable[[float], None] = time.sleep,
) -> Iterator[timedelta]:
    """Produce el tiempo que falta, más o menos una vez por segundo, hasta llegar a cero.

    Consulta el reloj en cada vuelta en lugar de dormir todo de una vez. Así, si el
    computador se suspende y despierta tarde, la alarma suena apenas vuelva.
    """
    while (falta := objetivo - ahora()) > timedelta(0):
        yield falta
        dormir(min(1.0, falta.total_seconds()))


def como_texto(falta: timedelta) -> str:
    """1 hora, 2 minutos y 3 segundos -> '01:02:03'"""
    minutos, segundos = divmod(round(falta.total_seconds()), 60)
    horas, minutos = divmod(minutos, 60)
    return f"{horas:02}:{minutos:02}:{segundos:02}"
