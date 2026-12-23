# Editor de texto

Un editor sencillo que abre, edita y guarda archivos sin dañarlos.

![Editor con una búsqueda activa](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
editor-de-texto              # documento nuevo
editor-de-texto notas.md     # abre un archivo
```

| Atajo | Acción |
|-------|--------|
| `Ctrl+N`, `Ctrl+O` | Nuevo, abrir |
| `Ctrl+S`, `Ctrl+Mayús+S` | Guardar, guardar como |
| `Ctrl+Z`, `Ctrl+Y` | Deshacer, rehacer |
| `Ctrl+F`, `Esc` | Buscar y reemplazar, cerrar la búsqueda |

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `documento.py` | Abre y guarda; recuerda la codificación y los saltos de línea |
| `busqueda.py` | La barra para buscar y reemplazar |
| `ventana.py` | Menús, atajos y barra de estado |

## Decisiones técnicas

- **Guardado atómico.** Escribe en un archivo temporal y solo al final reemplaza el original. Si algo falla a la mitad, el original queda intacto.
- **Respeta el archivo.** Abrir y guardar sin cambios no modifica ni un byte, salvo que mezcle distintos tipos de salto de línea.
- **Pregunta antes de perder cambios**, tanto al salir como al abrir otro archivo.

## Límites

- Abre UTF-8 y las codificaciones antiguas de Windows. No abre UTF-16.
- No está pensado para archivos de muchos megabytes.

## Pruebas

```bash
pytest
ruff check .
mypy
```
