# Pong

El clásico Pong, para una persona contra la computadora o para dos personas. Está hecho con `turtle`, que ya viene con Python.

![Partida de Pong](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
pong                  # contra la computadora
pong --jugadores 2    # dos personas
```

| Tecla | Acción |
|-------|--------|
| Flechas arriba y abajo | Mover la paleta derecha |
| `W` y `S` | Mover la paleta izquierda (dos jugadores) |
| Espacio | Empezar, pausar o continuar |
| `Esc` | Salir |

Gana quien llegue primero a 5 puntos. La pelota acelera con cada golpe, y el ángulo de salida depende de la parte de la paleta que la toque.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `modelo.py` | Las reglas: movimiento, choques, puntos y estados |
| `controles.py` | Decide hacia dónde va cada paleta: teclado o computadora |
| `reloj.py` | Convierte el tiempo real en pasos de duración fija |
| `pantalla.py` | Dibuja y escucha el teclado |
| `cli.py` | Lee las opciones y arma el juego |

## Decisiones técnicas

- **Las reglas no conocen la pantalla.** Por eso las pruebas juegan partidas completas sin abrir una ventana.
- **Paso de tiempo fijo.** El juego va a la misma velocidad en cualquier computador, y la pelota nunca avanza tanto en un paso como para atravesar una paleta.
- **Los controles son funciones.** Una persona y la computadora se usan de la misma forma.

## Pruebas

```bash
pytest
ruff check .
mypy
```
