# Vampire: The Masquerade - Oaths & Ashes en español

[![tests](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/actions/workflows/tests.yml/badge.svg)](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/actions/workflows/tests.yml)
[![versión](https://img.shields.io/github/v/release/JGreywarden/vtm-oaths-and-ashes-es?label=versi%C3%B3n)](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/releases/latest)

Traducción no oficial al español de España de *Vampire: The Masquerade - Oaths & Ashes*,
que solo está en inglés. Traduce el juego entero, textos e imágenes, y se pone y se quita
con un instalador.

![Ventana del instalador](docs/instalador.png)

## Qué traduce

- **La historia completa:** el prólogo, los tres actos, los cinco finales y las misiones
  de juego político.
- **Toda la interfaz:** menús, opciones, tutoriales, diario con sus fichas, misiones,
  laboratorio de alquimia y mapa de influencia.
- **Las escenas de alimentación** de los dos protagonistas.
- **Las imágenes con texto:** los pies manuscritos de las fotos del diario y los esquemas
  del mando.

Está revisada jugando el juego entero. Lo que no traduce está en
[Limitaciones conocidas](#limitaciones-conocidas).

## Requisitos

- Windows 10 u 11 de 64 bits.
- El juego instalado, en su versión del 28 de noviembre de 2026 (compilación 26779970 de
  Steam). El instalador lo comprueba y avisa si tu versión es otra.
- Unos 400 MB libres en el disco donde está el juego.

No hay que instalar nada más: el instalador lleva dentro todo lo que necesita.

## Instalar

1. Descarga `OathsAndAshes-ES-1.0.0.exe` desde
   [Versiones](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/releases).
2. Cierra el juego si lo tienes abierto.
3. Abre el archivo descargado. La primera vez, Windows puede mostrar un aviso: mira
   [El aviso de Windows y los antivirus](#el-aviso-de-windows-y-los-antivirus).
4. El instalador busca el juego él solo. Si no lo encuentra, pulsa **Elegir carpeta…** y
   señala la carpeta del juego (en Steam: clic derecho en el juego > Administrar > Ver
   archivos locales).
5. Pulsa **Instalar**. Tarda alrededor de un minuto.
6. Cuando diga «Listo», cierra el instalador y juega.

Antes de cambiar nada, el instalador guarda una copia de los archivos originales en la
carpeta `respaldo` del juego y comprueba que son los originales. No hace falta conservar
el instalador: puedes volver a descargarlo cuando quieras.

## Quitar la traducción

Abre el instalador y pulsa **Quitar**. En unos segundos el juego vuelve a estar
exactamente como el original.

Después, si quieres, puedes borrar a mano la carpeta `respaldo` y el archivo
`.construido.json` de la carpeta del juego (ocupan unos 37 MB).

También puedes quitarla sin el instalador. En Steam: clic derecho en el juego >
Propiedades > Archivos instalados > **Verificar integridad de los archivos del juego**.

## Cuando el juego se actualice

Cada versión de la traducción vale para una versión concreta del juego. Si Steam
actualiza el juego con la traducción puesta:

- El juego puede quedar a medio traducir, porque Steam solo repone los archivos que
  cambian.
- El instalador lo detecta y no toca nada: no mezcla versiones.
- Para dejar el juego bien mientras tanto, verifica la integridad de los archivos en
  Steam (queda en inglés).
- Cuando haya una versión nueva de la traducción en
  [Versiones](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/releases), descárgala
  e instala como la primera vez.

## El aviso de Windows y los antivirus

El instalador no está firmado: un certificado de firma cuesta dinero y este es un
proyecto de fans. Por eso, al abrirlo, Windows puede decir «Windows protegió su PC».
Pulsa **Más información** y después **Ejecutar de todas formas**.

Algún antivirus puede marcarlo por el mismo motivo, sobre todo los primeros días de
cada versión. Para que puedas fiarte:

- El `.exe` no se construye en el equipo de nadie: lo hace GitHub a partir del código de
  este repositorio, con un [flujo público](.github/workflows/instalador.yml).
- Cada versión publica su huella SHA-256 y su análisis en VirusTotal.
- La procedencia va firmada. Con [GitHub CLI](https://cli.github.com/) se comprueba así:

  ```
  gh attestation verify OathsAndAshes-ES-1.0.0.exe --repo JGreywarden/vtm-oaths-and-ashes-es
  ```

- Si aun así prefieres no ejecutarlo, puedes usar la traducción desde el código: mira
  [Colaborar](#colaborar).

## Si algo no va

| El instalador dice… | Qué hacer |
| --- | --- |
| No encuentra el juego | Pulsa **Elegir carpeta…** y señala la carpeta donde está el ejecutable del juego. |
| El juego está abierto | Ciérralo y vuelve a pulsar el botón. |
| El juego se ha actualizado | Busca una versión nueva de la traducción. Mira [Cuando el juego se actualice](#cuando-el-juego-se-actualice). |
| Un archivo no es el original | Tienes otro mod o un archivo dañado. Verifica la integridad de los archivos en Steam y vuelve a instalar. |
| No se puede escribir en la carpeta | Cierra Steam y el juego, y mira que el antivirus no esté bloqueando la carpeta. |
| Falta espacio | Libera sitio en el disco del juego: hacen falta unos 400 MB. |

El instalador lo comprueba todo antes de tocar un archivo y prepara los archivos nuevos
aparte antes de sustituir los del juego, para que un fallo no lo deje a medias. Y si algo
saliera mal, **Quitar** o la verificación de Steam lo devuelven al original.

Si te pasa otra cosa, cuéntalo en
[Incidencias](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/issues) con el
mensaje que te sale.

## Limitaciones conocidas

- **Logros:** siguen en inglés. Su texto no está en el juego, sino en Steam.
- **Capturas de los tutoriales:** las imágenes que ilustran algunos tutoriales muestran
  la interfaz en inglés.
- **Lucinde en el diario:** después de algunos finales, su ficha sale dos veces en la
  lista. Es un fallo del juego original, no de la traducción.
- **Pies de foto del diario:** se escriben con Segoe Script, una letra que viene con
  Windows. Si tu equipo no la tiene, el instalador usa otra letra manuscrita (Caveat) y
  lo avisa.

## Linux y Steam Deck

El instalador es un programa de Windows y no está probado con Proton. Puede que
funcione ejecutándolo en el entorno del juego, con el `.exe` copiado a su carpeta, pero
nadie lo ha comprobado. Como allí no está Segoe Script, los pies de foto irían con Caveat.

## Colaborar

Hace falta una copia del juego y Python 3.12. El repositorio se clona **dentro de la
carpeta de instalación del juego**; el `.gitignore` deja fuera todos los archivos del
juego.

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m tools.extraer     # texto original a originales/ (solo local)
.venv/Scripts/python.exe -m tools.construir   # aplica traduccion/ a los archivos del juego
.venv/Scripts/python.exe -m tools.validar     # errores y cadenas sin traducir
.venv/Scripts/python.exe -m pytest
```

- `tools.construir --restaurar` devuelve el juego a su estado original.
- `tools.ventana` abre el instalador sin empaquetar.
- Para construir el `.exe`: instala `requirements-build.txt` y ejecuta
  `python -m PyInstaller tools/instalador.spec --noconfirm`. Sale en `dist/`.

Qué hay en cada carpeta:

- `traduccion/` — el glosario, los personajes y los textos traducidos (`escenas/` e
  `interfaz/`), más los rótulos de las imágenes.
- `tools/` — las herramientas: extraer, construir, validar y el instalador.
- `tests/` — tests de las herramientas y de los datos de la traducción.
- `docs/` — el aviso legal y el historial del proyecto.

Las normas de traducción y el funcionamiento de las herramientas están en
[CLAUDE.md](CLAUDE.md). Si encuentras una errata o una frase mejorable, abre una
[incidencia](https://github.com/JGreywarden/vtm-oaths-and-ashes-es/issues) diciendo en
qué escena o pantalla sale.

## Créditos

- Traducción y herramientas: **JGreywarden**.
- Lectura y escritura de los archivos del juego: [UnityPy](https://github.com/K0lb3/UnityPy).
- Imágenes: [Pillow](https://python-pillow.github.io/).
- Letra alternativa de los pies de foto:
  [Caveat](https://github.com/googlefonts/caveat), de The Caveat Project Authors.

## Licencia y aviso legal

El código tiene licencia [MIT](LICENSE) y la traducción,
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es).

Este es un proyecto de fans, gratuito y sin ánimo de lucro, sin relación con los
desarrolladores del juego ni con los titulares de sus derechos. No contiene archivos del
juego: necesitas una copia legítima. El detalle, con las licencias de todo lo que lleva
el instalador, está en [docs/aviso-legal.md](docs/aviso-legal.md).
