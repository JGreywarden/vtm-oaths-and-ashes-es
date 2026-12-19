# Aviso legal y licencias

Traducción no oficial al español de *Vampire: The Masquerade - Oaths & Ashes*, hecha por
JGreywarden.

## Aviso legal

- Es un proyecto de fans, gratuito y sin ánimo de lucro. No tiene relación con los
  desarrolladores del juego, con su editora ni con los titulares de sus derechos, ni cuenta
  con su aprobación.
- *Vampire: The Masquerade*, *Oaths & Ashes* y los demás nombres y marcas pertenecen a sus
  respectivos titulares.
- Ni el instalador ni el repositorio contienen archivos del juego ni su texto original.
  Hace falta una copia legítima del juego.
- El instalador modifica archivos del juego en tu equipo y antes guarda una copia de los
  originales. Se ofrece tal cual, sin garantía de ningún tipo: lo usas bajo tu
  responsabilidad.

## Licencias del proyecto

- **Código** (`tools/` y `tests/`): licencia MIT, en el archivo `LICENSE`.
- **Traducción** (`traduccion/`): Creative Commons Atribución-NoComercial-CompartirIgual
  4.0 Internacional (CC BY-NC-SA 4.0),
  <https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es>. Cubre solo el trabajo de
  traducción; el texto original del juego es de sus titulares.

## Lo que lleva dentro el instalador

| Componente | Para qué | Licencia |
| --- | --- | --- |
| Python | ejecutar el instalador | PSF License |
| UnityPy | leer y escribir los archivos del juego | MIT |
| Pillow | pintar los rótulos de las imágenes | MIT-CMU |
| Caveat | letra de los pies de foto cuando falta Segoe Script | SIL Open Font License 1.1 |
| archspec | elegir las rutinas según el procesador | Apache 2.0 o MIT |
| astc-encoder-py, etcpak, texture2ddecoder | comprimir y descomprimir texturas | MIT |
| brotli, tpk_ar, attrs | compresión y datos de UnityPy | MIT |
| lz4, fsspec | compresión y archivos de UnityPy | BSD de 3 cláusulas |

El instalador se empaqueta con PyInstaller (GPL 2.0 con una excepción que permite
distribuir el programa empaquetado con cualquier licencia).

El texto completo de cada licencia va dentro del instalador: se abre con el botón
«Licencias».
