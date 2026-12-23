# Reloj despertador

Un despertador para la terminal que abre un video de YouTube al azar.

## Instalación

Necesita Python 3.11 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
despertador 07:30                       # hoy o mañana a las 7:30
despertador --en 10                     # dentro de 10 minutos
despertador 07:30 --videos otra.txt     # otra lista de videos
```

Los enlaces van en `videos.txt`, uno por línea. `Ctrl+C` cancela la alarma.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `videos.py` | Lee y valida la lista de enlaces |
| `horario.py` | Calcula la hora de la alarma y hace la cuenta regresiva |
| `cli.py` | Lee las opciones y abre el video |

## Decisiones técnicas

- **La lista se revisa al programar la alarma**, no al sonar. Es mejor descubrir un error de noche que quedarse dormido.
- **Solo abre enlaces `https` de YouTube.** Compara el servidor completo, así que `youtube.com.otro-sitio.com` no pasa.
- **El tiempo se recibe como parámetro.** Las pruebas simulan ocho horas en un instante.

## Límites

- El computador debe estar encendido y con la terminal abierta. Si se suspende, la alarma suena al volver.
- Según el navegador, puede que el video no empiece a sonar solo. Conviene probarlo antes con `--en 1`.

## Pruebas

```bash
pytest
ruff check .
mypy
```
