# Vampire: The Masquerade - Oaths & Ashes — Traducción al español

Mod no oficial de traducción al español del videojuego *Vampire: The Masquerade - Oaths & Ashes*.

## Estado

El juego está traducido entero y revisado jugando:

- la historia completa: los cuatro actos, con el prólogo, los cinco finales y las
  misiones de juego político;
- toda la interfaz: menús, opciones, tutoriales, diario con sus fichas de personaje,
  misiones, laboratorio de alquimia y mapa de influencia;
- las escenas de alimentación de los dos protagonistas;
- las imágenes que llevan texto: los pies de las fotos del diario y los esquemas del mando.

Todavía no hay una versión instalable: de momento el mod se aplica con las herramientas
de este repositorio. Traducción hecha sobre la versión del juego del 28 de noviembre de 2026.

## Estructura del repositorio

- `traduccion/` — glosario y textos traducidos (`escenas/` e `interfaz/`).
- `tools/` — herramientas en Python para extraer, construir y validar.
- `tests/` — tests de las herramientas y de los datos de la traducción.
- `docs/` — documentación para jugadores e historial del proyecto.

## Para quien quiera colaborar

Hace falta una copia del juego y Python 3.12. El repositorio se clona dentro de la carpeta de
instalación del juego.

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m tools.extraer     # texto original a originales/ (solo local)
.venv/Scripts/python.exe -m tools.construir   # aplica traduccion/ a los archivos del juego
.venv/Scripts/python.exe -m tools.validar     # errores y cadenas sin traducir
.venv/Scripts/python.exe -m pytest
```

`tools.construir --restaurar` devuelve el juego a su estado original. Antes de modificar nada,
las herramientas guardan una copia de cada archivo original en `respaldo/` y comprueban su hash.

Si el juego recibe un parche, las herramientas lo detectan y se niegan a actuar hasta que se
renueve la copia con `tools.respaldo`.

## Aviso legal

Este es un proyecto de fans sin ánimo de lucro, sin relación con los desarrolladores ni con los
titulares de los derechos del juego. El repositorio no contiene archivos originales del juego:
necesitas una copia legítima para usar el mod.
