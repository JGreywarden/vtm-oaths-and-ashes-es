# CLAUDE.md

Mod no oficial de traducción al español de España de *Vampire: The Masquerade - Oaths & Ashes*
(versión final del juego, solo en inglés). Repo público: `JGreywarden/vtm-oaths-and-ashes-es`.

Idioma de trabajo: español. Responde al usuario siempre en español.

## Reglas que no se rompen

- El repo vive **dentro de la carpeta de instalación del juego**. El `.gitignore` ignora todo
  salvo lo listado. Nunca subas archivos del juego, texto original en inglés ni los manuales.
- Los archivos del juego solo se modifican con el comando de construcción, nunca a mano.
  Antes de tocarlos: comprobar que el juego no está abierto y que existe copia en `respaldo/`.
- `respaldo/` contiene los originales verificados por hash. No se borra ni se sobrescribe.
  Única excepción: renovarlo tras un parche del juego con `tools.respaldo`, y solo cuando el
  usuario lo pida (ver «Tras un parche del juego»).
- Los tests nunca escriben en la carpeta del juego: construyen en una carpeta temporal.
- Commit y push solo cuando el usuario lo pida. Mensajes de commit en español.
- Ninguna dependencia nueva sin que una necesidad real la justifique.

## Stack

- Python 3.12 en `.venv` (`requirements.txt` con versiones fijadas).
- UnityPy 1.25.4 para leer y escribir los archivos de Unity.
- Pillow 13.0.0 para pintar los rótulos de las imágenes. Ya venía instalado con UnityPy;
  está en `requirements.txt` porque `tools/imagenes.py` lo importa directamente.
- pytest para tests y ruff para formato y estilo (config en `pyproject.toml`).
- GitHub Actions: ruff + pytest en cada push (`tests.yml`) y, a mano o al subir una
  etiqueta `v*`, el `.exe` del instalador como artefacto (`instalador.yml`).
- PyInstaller 6.22.3 para empaquetar el instalador en un `.exe`. Va fijado aparte, en
  `requirements-build.txt`, para que la CI de tests no lo instale.

## Estructura

```
CLAUDE.md  README.md  LICENSE  requirements.txt  requirements-build.txt  pyproject.toml
traduccion/
  glosario.csv          términos: en, es, categoria, estado, notas
  personajes.csv        género, quién es y tratamiento de cada personaje
  imagenes.json         rótulos de las imágenes: pies de las polaroids y mandos
  escenas/              un .jsonl por escena (DTA0-P1-1.jsonl…)
  interfaz/             un .jsonl por tipo de texto: hablantes, requisitos, diario,
                        misiones, alquimia, influencia, textos y codigo
tools/                  código python y hashes.json (versión del juego y sha-256 de
                        sus originales)
  fuentes/              letra libre para los pies de foto (Caveat) y su licencia
tests/                  tests de pytest
docs/                   documentación para jugadores (aviso-legal.md, la captura del
                        instalador) e historial.md (registro de las fases y de los
                        parches del juego)

# solo en local, ignorado por git
.venv/  respaldo/  originales/  prueba/  manuales_referencia/  .construido.json
build/  dist/           lo que deja pyinstaller; el .exe sale en dist/
```

## Arquitectura

Tres pasos, cada uno un módulo pequeño de `tools/`:

1. **extraer** (`tools/extraer.py`): `respaldo/` → `originales/` (texto en inglés, solo local),
   con la misma estructura de carpetas que `traduccion/`. Cada fila lleva `id`, `en` y contexto
   (`tipo` y `hablante` en las escenas, `objeto` en la interfaz).
2. **traducir**: se editan los `.jsonl` de `traduccion/`.
3. **construir** (`tools/construir.py`): `respaldo/` + `traduccion/` → archivos parcheados en
   la carpeta del juego. Antes comprueba que el juego no está abierto, que la versión
   instalada es la del respaldo y que cada respaldo coincide con `tools/hashes.json`; si
   falta un respaldo, lo crea desde el original. Construye aparte, en `.construyendo/`
   (dentro de la carpeta del juego, para estar en el mismo disco), apunta en
   `.construido.json` lo que va a escribir y solo entonces sustituye cada archivo de una
   vez: un corte no deja ningún archivo a medio escribir. `--restaurar` comprueba el hash
   de cada respaldo antes de tocar nada y repone los originales de la misma forma.
4. **validar** (`tools/validar.py`): errores de los datos y recuento de cadenas sin traducir.

Módulos de apoyo: `cadenas` (cadenas serializadas e `id`), `esquemas` (formato de cada clase
con texto, solo datos), `lector` (lee un objeto con su esquema y sustituye textos), `juego`
(borde con UnityPy), `literales` (textos del código, en `global-metadata.dat`), `respaldo`,
`traducciones` (lectura de `.jsonl` y reparto por archivo) y `rutas` (`game_paths` da, a
partir de la carpeta del juego, sus datos, su respaldo, su estado y su manifiesto de
Steam; para las herramientas esa carpeta es la del repo). `letras` es la tabla de anchos
de letra de la fuente del diálogo, solo datos. `instalar` es el instalador para jugadores (lo
que decide y lo que hace) y `ventana`, la ventana que lo enseña (ver «Instalador y publicación»). `arreglos` es la lista cerrada de erratas
de datos del juego que el mod corrige (un entero que no es texto); `construir` solo
aplica un arreglo al objeto que lleva alguna traducción. `imagenes` repinta los rótulos
de las imágenes que llevan texto (ver «Imágenes con texto»).

Formato de traducción, una cadena por línea:

```json
{"id": "3f9a1c2b7d40", "es": "Texto traducido."}
```

- `id` = primeros 12 caracteres hexadecimales del SHA-1 del texto original en UTF-8.
- El `id` vale dentro de su archivo: una frase repetida en la misma escena se traduce una vez.
- Las líneas y opciones de una escena van en `escenas/<escena>.jsonl`. Las etiquetas de
  hablante de todas las escenas van juntas en `interfaz/hablantes.jsonl`, y los textos de
  opción bloqueada en `interfaz/requisitos.jsonl`.
- Una cadena del juego sin `id` en su archivo está sin traducir. Si un texto no debe cambiar
  (un nombre, un número), se pone en `es` igual que el original.
- Campo opcional `"sin_glosario": ["stake"]`: términos del glosario que en esa frase no
  tienen su sentido de ambientación («the stakes are high»).
- Campo opcional `"errata": true`: el original repite texto por error y la traducción
  lo pone una sola vez, así que no lleva sus mismos saltos de línea (hoy solo la misión
  `A3-P4-1`). Quien reescriba el archivo tiene que conservar el campo.
- Construir parte siempre de `respaldo/`, nunca de un archivo ya parcheado. Un archivo al que
  no le toca ninguna traducción se copia tal cual, así que sin traducciones el juego queda
  idéntico al original.

```bash
.venv/Scripts/python.exe -m tools.extraer
.venv/Scripts/python.exe -m tools.construir              # aplica traduccion/
.venv/Scripts/python.exe -m tools.construir prueba       # aplica otra carpeta (pruebas)
.venv/Scripts/python.exe -m tools.construir --restaurar  # devuelve los originales al juego
.venv/Scripts/python.exe -m tools.validar                # errores y cadenas pendientes
.venv/Scripts/python.exe -m tools.validar escenas/DTA0-P1-1.jsonl  # lista las pendientes
.venv/Scripts/python.exe -m tools.respaldo               # renueva respaldo/ tras un parche
.venv/Scripts/python.exe -m tools.ventana                # el instalador, sin empaquetar
.venv/Scripts/python.exe -m tools.ventana --comprobar    # autocomprobación sin juego
.venv/Scripts/python.exe -m PyInstaller tools/instalador.spec --noconfirm   # el .exe
```

### Tras un parche del juego

Steam reescribe los archivos que cambian y deja el respaldo desfasado. `tools/hashes.json`
guarda el `buildid` de Steam al que pertenece el respaldo; si el instalado es otro, `extraer`
y `construir` (también `--restaurar`) se niegan a actuar, porque mezclarían dos versiones.

1. Con el juego cerrado y el visto bueno del usuario, `python -m tools.respaldo`: sustituye
   `respaldo/` por los archivos instalados y regenera `tools/hashes.json`. Antes hay que
   copiar `originales/` fuera del repo: es lo único que permite ver después qué cadenas ha
   cambiado el parche.
2. Si avisa de que algún archivo sigue parcheado por el mod (Steam solo repone lo que
   cambia; lo sabe por `.construido.json`), el usuario verifica la integridad de los
   archivos en Steam y se repite el paso 1.
3. `tools.extraer` y `pytest`: si un formato ha cambiado, falla el test de esquemas; si
   cambia el formato del metadato o desaparece un literal de la lista cerrada, fallan los
   tests de literales.
4. `tools.validar` dice qué traducciones han quedado huérfanas («el id no existe en el
   original») y qué cadenas nuevas hay pendientes. Después, `tools.construir`.

### Datos técnicos del juego (verificados)

- Unity 6000.3.17f1, IL2CPP, sin árboles de tipos: los `MonoBehaviour` se tratan como bytes.
- Versión de referencia: `buildid` 26779970 de Steam (instalado el 28-11-2026). Es el
  primer parche que cambió formatos (el nodo de escena, la misión y la banda; ver abajo);
  los seis anteriores solo cambiaron texto. Qué cambió cada uno está en
  `docs/historial.md`.
- Cadena serializada: longitud `int32` little-endian + UTF-8 + relleno con ceros hasta
  múltiplo de 4.
- Lectura y escritura: `obj.get_raw_data()`, `obj.set_raw_data()`, `serialized_file.save()`.
- El nombre del objeto es la cadena que empieza en el byte 28 de sus datos. En los bytes 16 a
  28 está el puntero a su script; el nombre de la clase se lee de los `MonoScript` de
  `globalgamemanagers.assets`.
- **El texto visible se localiza por esquema, no por heurística.** `tools/esquemas.py`
  describe campo a campo cada clase con texto y el lector exige consumir el objeto exacto.
  La sustitución es por posición: una línea igual a un identificador no se confunde con él.
- Escena (`DialogueTreeSO`): lista de nodos; cada nodo tiene líneas y opciones y, desde el
  parche 26779970, acaba con el nombre de otro nodo (vacío salvo en tres nodos de
  `DTA2-P3-7`).
  - Línea: número, hablante, texto, dos claves de retrato (`THOMASGREY`), dos claves de fondo
    (`OPERABALCONY`), música y eventos.
  - Opción: texto, nodo de destino, texto de opción bloqueada, condiciones y eventos (aquí
    están las variables, los nombres de tipos de C# y los métodos).
  - El hablante es la etiqueta que se muestra (`MADAME KIEZ`, `THE LIVING ARCHIVE`), distinta
    de la clave de retrato (`MADAMEKIEZ`). Se traduce.
  - El texto de opción bloqueada mezcla mensajes (`Hunger too high`) con notas de desarrollo
    (`Alice got map`). Van todos traducidos; no consta si se ven en pantalla, y el
    usuario los dio por buenos el 19-12-2026.
  - Etiquetas presentes: solo `<i>` y `<b>`. Las escenas no tienen saltos de línea, salvo una
    línea de `DTA2-P7-2` que acaba en uno (la traducción lo conserva). Hay 15
    líneas con espacios de ancho cero y 2 hablantes con espacios duros: son restos de edición
    y no se reproducen en la traducción.
- Las 294 escenas están en `resources.assets`:
  - 165 de los actos, `DTA{acto}-P{parte}-{escena}` (actos 0 a 3: 10, 61, 72 y 22 escenas).
  - 5 finales: `DTENDINGNEUTRALA`/`B`, `DTENDINGPOSITIVE1`/`2` y `DTENDNEGATIVE`.
  - 20 de alimentación: `DTA-FEEDING*` son de Alice y `DTL-FEEDING*` de Lenz (10 y 10).
  - 104 de juego político: `DTA1-PL*` (32), `DTA2-PL*` (16), `DTA2-PLOTPL*` (41) y
    `PL-FINAL*` (15). Las 89 primeras tienen una sola línea y de una a tres opciones.
- Sufijos `H` y `HL`: `H` es la variante con Alice con mano y `HL` con Alice sin mano
  («hand lost»). Dependen de la variable `AliceLostHand` y las `HL` usan los retratos
  `ALICEHANDLESS`. Unas parejas tienen el texto casi idéntico y otras son rutas distintas
  (en la parte 5 del acto 1, la ruta `HL` tiene una escena más).
- Interfaz: diario (`JournalSubCategory`, `JournalMainCategory`), misiones
  (`MainStoryMissionData`, `PoliticalPlayMissionData`), fórmulas (`FormulaDefinitionSO`),
  distritos y bandas (`DistrictInfo`, `GangInfo`) y textos sueltos (`TextMeshProUGUI`).
- Ficha del diario (`JournalSubCategory`): clave, título, cuatro enteros, cuerpo, ficha y
  un puntero. El cuarto entero es la categoría: 1 personajes (128 fichas), 2 lugares (83),
  3 glosario (66) y 4 tutoriales (9). Una ficha se actualiza desde una escena con
  `LockItem` sobre la versión vieja y `UnlockItem` sobre la nueva (`…JournalP2`), que
  apuntan al objeto, no al título.
  - Errata del original: `JuanJournalP2` lleva categoría 0. Al final de `DTA3-P5-4` se
    actualizan las fichas de los tres Arcontes y la de Juan Rojas sale en la lista, pero
    su página queda en blanco. `tools/arreglos.py` le pone el 1 (deducido de los
    datos). El test de arreglos sobre el juego real falla si un
    parche corrige el dato o cambia el objeto: entonces se quita el arreglo.
  - La otra ficha con categoría 0, `EbreleJournalB` («Firefighter», en
    `sharedassets1.assets`), no la desbloquea ninguna escena y no se toca.
- Misión: título, nombre y descripción. El nombre es nuevo (parche 26779970) y solo lo
  llevan el prólogo y las `PLFINAL*` («Opera Auditorium», «Kreuzberg Takeover»). Por los
  literales que usa el código, es lo que el historial de autoguardado pone tras «After: »;
  en las demás misiones el nombre sale del primer renglón de la descripción, sin sus
  marcas (deducido en `GameAssembly.dll`, sin comprobar en el juego).
- Banda (`GangInfo`): acaba con dos listas de punteros; la segunda estaba vacía hasta el
  parche 26779970 y el esquema antiguo la daba por un entero.
- Archivos con texto (todos con respaldo y hash): `resources.assets`, `sharedassets1.assets`,
  `sharedassets3.assets`, `level1` a `level14` (`level8` son los créditos) y
  `il2cpp_data/Metadata/global-metadata.dat` (el respaldo conserva esa ruta).
- No se traducen: los `UI.Text` (panel de depuración de Unity) ni los logros (en los archivos
  solo hay identificadores; el nombre y la descripción están en Steam).
- Las fuentes del juego muestran bien `¿ ¡ ñ Ñ ü á é í ó ú « » — …` (comprobado en el juego).
- Las fuentes van incrustadas en `resources.assets` como objetos `Font` con su TTF
  (Cormorant Garamond Regular y Medium, Cormorant SC, OpenDyslexic). Los `TMP_FontAsset`
  son dinámicos y no guardan tabla de glifos: los anchos se leen del TTF.
- Cuadro de diálogo (`DialogueScreen/…/DialogueSection (1)/…/Content`, en
  `sharedassets1.assets`): recuadro de 800 unidades, Cormorant Garamond Regular de
  cuerpo 25, multiplicado por el «Tamaño texto» de las opciones. Con 1,1 caben
  800 / 27,5 = 29,09 cuerpos por renglón, que es lo que cuadra con las capturas del
  usuario (no consta que 1,1 sea el valor por defecto, pero la medida da los mismos
  cortes que el juego). La opción «Diálogo y diario más grandes» usa otra pantalla,
  `DialogueHugeScreen` (1218 unidades, cuerpo 34), con más sitio en cuerpos de letra
  (ver «Sitios de tamaño fijo»).
- Comprobado en el juego con una traducción de prueba (12-11-2026): se ven la línea, el texto
  de opción y la etiqueta de hablante traducidos, y cambiar la etiqueta no afecta al retrato
  ni al avance del diálogo.
- El juego muestra en versalitas los botones y las etiquetas de hablante. Los botones de los
  avisos emergentes son estrechos: «Confirmar (prueba)» se partió en dos líneas. Conviene
  que esos textos sean tan cortos como el original.
- Hay texto visible incrustado en el código (`interfaz/codigo.jsonl`): son literales de
  `global-metadata.dat` (versión 39 de metadatos). En el byte 8 de la cabecera van posición,
  tamaño y número de la tabla de literales y de su bloque de datos; la tabla son `uint32` con
  la posición de cada literal en el bloque (el último es el final) y cada literal es UTF-8
  sin longitud ni terminador.
  - Para traducir se añade un bloque nuevo al final del archivo y se apunta la cabecera a
    él: ninguna otra sección se mueve y sin traducciones el archivo sale idéntico.
  - Un literal se comparte con todo el código (motor y librerías incluidos), así que solo se
    traducen los de la lista cerrada `VISIBLE` de `tools/literales.py`, guardada por `id`.
    Entra en ella un literal que solo usa el código del juego y que no es una clave.
  - Son claves y no se tocan: `Auto` (tipo de guardado, va a `metadata.json` de la partida),
    `Slot{0}` (carpeta de la partida), los nombres de las acciones del mando (`Submit`,
    `Cancel`, `Navigate`…) y los nombres de variables. El aviso «… UPDATED!» une el título
    del diario con un literal; lo mismo «<banda> Leader:» y «Slot <n>».
  - Marcas de misión (`MARKS` en `tools/literales.py`): el código busca en el texto de la
    misión «PRESENT: ALICE\n», «EARLIER: LENZ'S ACCOUNT\n» y « - this mission ends the
    night». Se traducen con la misma forma que llevan las misiones traducidas, salto de
    línea incluido, y `tools.validar` da error si una misión no lleva la marca traducida.
  - Historial de autoguardado: una sola función une «Latest | » o «Current | », «After: »
    con el nombre de la misión, «Night {0}» y la fecha (`dd.MM HH:mm`, que no se toca).
    «Night {0}» lo usan además las funciones de guardado que ya usaban «Prologue».
  - Quién usa un literal se averigua en `GameAssembly.dll`: cada literal tiene una casilla de
    8 bytes en `.data` con el valor `0xA0000001 + 2·índice`, y el código la lee con una
    dirección relativa; las funciones se delimitan con `.pdata`. El código propio del juego
    ocupa el principio de la sección `il2cpp`.
  - El juego enlaza solo los términos del diario dentro de los diálogos: busca el título de
    cada entrada (sin «The » ni «Clan » delante) con sufijos de plural ingleses.
- El archivo reescrito pesa algo menos que el original; el juego lo carga sin problemas.
- **Imágenes con texto** (`tools/imagenes.py`, rótulos en `traduccion/imagenes.json`):
  `Texture2D` es una clase nativa y UnityPy la lee y la escribe. Los píxeles originales
  van en los `.resS` (`resources.assets.resS` pesa 9,9 GB), que no están en `respaldo/`
  ni se tocan: `construir` los lee de la carpeta del juego y, al pintar una textura,
  UnityPy deja la imagen nueva **dentro del `.assets`** (`m_StreamData` vacío). Con los
  60 rótulos, `resources.assets` pasa de 18,6 a 129 MB y `sharedassets1.assets` de 3,1
  a 14 MB; sin `imagenes.json` no cambia nada.
  - Polaroids del diario: 111 texturas de 681 × 724 (formato RGBA32) que las fichas
    usan por puntero. 56 de las 59 de personas llevan un pie manuscrito (sin pie:
    `JournalHomelessKid`, `JournalLenzHidden` y `JournalOldLady`); las 52 de lugares,
    ninguno. Todas comparten marco, así que la franja del pie, su centro y su giro
    (12,6°) son constantes del módulo. Se borra la tinta original rellenando con el
    papel de alrededor y se escribe el pie con Segoe Script, la fuente manuscrita de
    Windows (`C:/Windows/Fonts/segoesc.ttf`), estrechada, inclinada y con textura de
    rotulador. Viene con Windows desde Vista, pero su licencia no deja repartirla: si
    falta (con Proton en Linux o en Steam Deck), se usa Caveat, una letra libre (SIL
    Open Font License) que va en `tools/fuentes/` junto a su licencia, con su propia
    forma para que el pie se parezca (`SCRIPTS` en `tools/imagenes.py`). Un test
    comprueba que Caveat tiene todas las letras de los pies.
  - Esquemas de mando (`ps4_`, `ps5_`, `switch_` y `xbox_controller_callout`, en
    `sharedassets1.assets`, formato DXT5): ocho rótulos en casillas fijas, a 1400 × 600
    el de Xbox y al doble los demás. Se repintan con la Cormorant Garamond Medium que
    el juego lleva incrustada en `resources.assets`, del color del rótulo original. El
    orden de aceptar y atrás cambia de un mando a otro (en PS4 y Switch va primero
    aceptar; en PS5 y Xbox, atrás).
  - No se tocan: las capturas de los tutoriales (`tut_hyperlink` incluida), los restos
    de la demo ni «GAME OVER», que no usa ningún objeto de la interfaz.
- Volumen: 25.414 cadenas y 395.000 palabras en las escenas; 1.534 cadenas y 52.000 palabras
  en la interfaz (de ellas, 548 cadenas del diario).

## Código

- KISS, DRY, YAGNI. Lo más simple que funcione; nada «por si acaso».
- Funciones pequeñas (unas 20 líneas como máximo), una sola responsabilidad.
- Funciones puras siempre que se pueda; la lectura y escritura de archivos va en los bordes.
- Identificadores en inglés. Comentarios y docstrings en español y **en minúsculas**.
- Comenta el porqué, no el qué.
- Cada función tiene su test. Se escribe el test junto con la función, no después.
- Una única fuente de verdad por dato: el glosario para términos, los `.jsonl` para textos.

## Tests

- No se hace commit con tests en rojo ni con avisos de ruff.
- Los tests que necesitan archivos del juego se marcan `@pytest.mark.game` y se saltan solos
  si el juego no está (en GitHub Actions no hay copia del juego).
- `tests/test_juego_real.py` comprueba sobre el juego real que todos los objetos encajan en
  su esquema: si una actualización cambia un formato, falla ahí.
- Además del código se validan los datos de `traduccion/` (`tests/test_datos.py`):
  - etiquetas (`<i>`, `<b>`…) y saltos de línea iguales que en el original;
  - mismos espacios al principio y al final, sin dobles espacios ni caracteres invisibles;
  - las líneas de escena caben en el cuadro de diálogo (cuatro líneas de 29,09 cuerpos
    de letra, medidas con el ancho de cada letra en la fuente del juego),
    aunque el original se pase; las de juego político, que van a la ventana de misión del
    mapa, no ocupan más líneas que el original;
  - las opciones de escena caben en una línea (ancho 56, contando cada mayúscula como 1,4);
  - las descripciones de las misiones de historia caben en la pantalla «Próxima misión»
    (ocho renglones de 22,7 cuerpos, o los del original si tiene más);
  - las etiquetas de hablante caben en una línea (22 caracteres);
  - las etiquetas del menú de opciones caben en una línea (14 caracteres; 28 la de las
    texturas, cuyo recuadro mide el doble);
  - los textos del mapa de influencia caben en su recuadro (13 líneas de 50 caracteres);
  - el párrafo de un aviso emergente con leyenda no ocupa más líneas que el original;
  - los textos del cuaderno del laboratorio no ocupan más líneas que el original (53
    caracteres por línea; una línea de efecto puede ocupar dos);
  - las variantes H y HL de una parte, y las rutas alternativas (dos escenas de una parte
    que comparten 15 cadenas o más), traducen igual el texto que comparten; los cinco
    finales cuentan como una sola parte;
  - ninguna traducción vacía, ningún `id` repetido, mal formado o que no exista en el juego;
  - ortotipografía: sin tres puntos en vez de «…», sin punto ni coma antes de las comillas
    de cierre y sin empezar en minúscula donde el original empieza en mayúscula (un texto
    que se deja igual que el original no cuenta);
  - un mismo texto en dos archivos de la interfaz (los textos de muestra de
    `interfaz/textos.jsonl` que copian una ficha) lleva la misma traducción;
  - si el original contiene un término del glosario (`oficial` o `aprobado`), la traducción
    usa su forma aprobada, salvo excepción declarada con `sin_glosario`;
  - donde el original de una misión lleva una marca que el código busca en su texto, la
    traducción lleva esa marca tal como está traducida en `interfaz/codigo.jsonl`;
  - el glosario no tiene filas duplicadas ni mal formadas, y `personajes.csv` tampoco
    (una coma sin comillas en las notas parte el campo y la fila gana una columna);
  - los rótulos de `imagenes.json` caben: el pie de una polaroid no pasa de 28
    caracteres y cada mando lleva sus ocho rótulos, ninguno más ancho que su barra.
- Las comprobaciones que comparan con el original necesitan `originales/` y solo se ejecutan
  en local; en GitHub Actions se comprueban el formato de los `.jsonl` y el glosario.

```bash
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m ruff format .
```

## Traducción

### Criterios generales

- Español de España. Traducción **fiel**: no se suaviza el lenguaje malsonante ni la violencia,
  y no se añade ni se quita contenido.
- Se conservan exactamente las etiquetas, los saltos de línea (`\n`, `\r\n`) y cualquier
  variable. Solo cambia el texto visible.
- Hay dos narradores en primera persona: Alice (mujer) y Lenz (hombre). Cuidar la
  concordancia de género en cada escena.
- Tratamiento (tú/usted) según `personajes.csv`; no se cambia a mitad de una relación sin
  motivo en el original.
- Ortotipografía española: `¿` y `¡` de apertura, comillas angulares `« »` (dentro de ellas,
  `“ ”`), raya `—` pegada al inciso, y `…` como un solo carácter.

### Libro de estilo

Decisiones que el usuario aprobó jugando; valen para todo el juego. Cuándo se tomó cada
una, y las de vocabulario de cada bloque, están en `docs/historial.md`.

#### Voz y registro

- Narración en presente, como el original. Pretérito perfecto para lo que acaba de ocurrir
  («me has interrumpido», lo que alguien ha hecho «esta semana») y `vosotros` para el plural.
- Sin leísmo, laísmo ni loísmo: «capturarlo», «le rozo la sien».
- Palabrotas con su fuerza: «prat» → «cretino», «bastard» → «cabrón», «Damn it» → «Maldita sea».
- Alice narra en registro culto. Lenz narra con frases cortas, tacos con toda su fuerza
  («joder», «me cago en todo», «puto») y jerga de droga: «chute» (fix, hit), «mono»
  (craving, withdrawal), «colocón» y «subidón» (high), «bajón» (crash), «tanda» (batch),
  «alijo» (stash), «piti» (cig), «potar». También narran Lucinde (`DTA3-P5-1`), Hacène
  (`DTA2-P16-1`) y Thomas (el recuerdo de `DTA3-P2-3`, culto y desdeñoso).
- Los mensajes citados dentro de la narración van entre « ».
- Medidas imperiales, a métricas («half an inch» → «un centímetro»).
- Palabras que confunden fuera de contexto se evitan aunque sean correctas: «chandelier» es
  «lámpara de araña» la primera vez y «lámpara» después, nunca «araña» a secas; «squat» es
  «casa okupa» la primera vez y «okupa» después.
- Las onomatopeyas se adaptan: «ZAS», «CRAC», «Tilín, tilín», «chof, chof», «Ñam», «Ñic».
- Un juego de palabras que solo existe en inglés se lleva a la jerga española
  equivalente, sin glosar el inglés («cold turkey» → «el mono a pelo»). Donde el original
  cuenta palabras o letras, se ajusta la cuenta al español.

#### Tratamiento

El tratamiento de cada personaje está en `personajes.csv`, que es la única fuente. Aquí,
solo los principios:

- Los Vástagos se tutean entre sí. Un mortal trata de usted a un desconocido; un Vástago
  tutea al mortal al que somete y lo trata de usted mientras finge ser uno de ellos. A un
  niño, de tú.
- La jerarquía manda sobre el tuteo: a Lucinde se la trata de usted (salvo Étienne) y ella
  tutea a todos. El servicio trata de usted a Alice.
- No se cambia a mitad de una relación sin motivo en el original. Quien usa un poder sobre
  alguien lo tutea aunque lo trate de usted.
- La insolencia de un personaje va en lo que dice, no en saltarse el tratamiento.
- Alice trata de usted a Lucinde, la llame como la llame y aun peleando con ella, hasta
  sus últimas palabras antes de la ejecución, al final de `DTA3-P5-4` («No. Que te
  jodan.»). Desde ahí la tutea en todo lo que queda, finales incluidos.
- Fórmulas: «Ms» y «Mrs» son «señora» («señora Lytelton»), «Mr» es «señor» y «Lady
  Justicar Lucinde», «la dama Justicar Lucinde». «Herr Lenz», «Frau» y «Mademoiselle» no
  se traducen. «his lordship» y «her ladyship», dichos con sorna, son «su señoría».
- Alimentación: Alice trata de usted mientras finge y tutea al dominar; Lenz tutea a todos.

#### Género

- Un personaje al que el original trata de «they» (Tuyet, Doctor Morgan) se traduce con
  redacción correcta sin marcas de género, también donde el original se despista y dice
  «he» o «she». Nunca «elle» ni desdobles. Recursos: repetir el nombre, «la otra persona»,
  «quien sale de…», rehacer la frase.
- Tampoco lleva marcas quien cambia según la partida o cuyo género el original esconde:
  Fadwa antes de que Alice la vea («Boss» es «quien manda»), May en la narración de Lenz
  de `DTA1-P8-1`, el aliado que acude al consejo, el Regente de los dos finales neutrales
  («su <i>Regente</i>») y «Alguien de los recién llegados».
- Un «man» genérico dicho de una mujer o a una mujer no es «hombre»: «¿Eres persona o
  máquina?».

#### Opciones, poderes y etiquetas

- Las opciones que son acciones van en imperativo de tú («Mira el escenario.»); las que son
  frases dichas se traducen como diálogo.
- Los poderes de Disciplina entre corchetes van en mayúsculas, con el nombre del manual:
  `[COMPELER]`, `[MENTE OLVIDADIZA]`. Igual las fórmulas de alquimia, con el nombre del
  glosario (`[ALCANCE LEJANO]`), y las resonancias (`[MELANCÓLICA]`). `[RUMOR]` se deja.
  «El», la forma corta de Elevate, es «Ele» para que no se lea como artículo.
- Las etiquetas entre corchetes que el original escribe en minúscula se traducen en
  minúscula: `[Mentira]`, `[Pelea]`, `[Media verdad]`.
- Las opciones de la Bestia van en mayúsculas y en imperativo: «ATACA.», «CEDE EL
  CONTROL.», «SUELTA A LA BESTIA.».
- La pantalla de muerte «YOU ARE NO MORE...» es «YA NO EXISTES…» en todas las escenas.

#### Otros idiomas, títulos y citas

- El francés, el alemán y otros idiomas del original se dejan como están; se traduce solo
  la glosa que el original pone detrás («<i>WIR BLUTEN GLEICH</i>. Sangramos igual.»).
  Tampoco se traducen los títulos de canciones.
- Un libro o una película que el original cita por su título inglés lleva el título con que
  se publicó en España (<i>Cadáver exquisito</i>, <i>El hombre de mimbre</i>).
- El tarot lleva los nombres españoles (en el glosario); «reversed» es «invertido» y
  «upright», «al derecho».
- Una cita de la ambientación lleva el texto del diario o del manual: la Sexta Tradición
  («Tienes prohibido destruir a otro de tu especie.»), el dicho de la Viejecita («Una
  Bestia soy para en Bestia no convertirme»).
- La frase que da título al juego es «Juramentos rotos, cenizas a tu paso».

#### Erratas del original

- Se traduce lo que quiso decir («Less sweat» es «Menos dulce»; la ficha «Ebrele» es
  «Eberle»; «Salle d’Horloge» es «Salle de l’Horloge»).
- Una frase que el original duplica se traduce una sola vez; si con eso cambian los saltos
  de línea, la fila lleva `"errata": true`.
- Una línea con la etiqueta de hablante equivocada se traduce como lo que es.
- Las erratas de datos (un entero, no un texto) van en `tools/arreglos.py`.

#### Texto compartido

- Las variantes H y HL, las rutas alternativas de una parte y los finales llevan la misma
  traducción donde el original es igual: la segunda escena se ensambla reutilizando por
  `id` lo ya traducido, y `tools.validar` lo exige.
- Una escena que vuelve desde otro narrador lleva las palabras de la primera vez (el «chal
  rosa» del prólogo), y un recuerdo en cursiva, las mismas palabras que la frase recordada.
- Donde una línea de `DTA2-PLOTPL*` repite el texto de su misión, se parte de la
  traducción de la misión.

#### Interfaz

- «Opciones» para Settings y Options, «Diario», «Misiones» (no «Registro de misiones», que
  no cabe en la pestaña) y «Ranura» para los perfiles de guardado.
- Botones cortos, como el original: NAVEGAR, ATRÁS, SIGUIENTE, ELEGIR, ACEPTAR, DESTILAR.
- Menú de opciones: se abrevian «Vol.» y «Vel.» («Vol. música», «Vel. del texto»).
- Créditos: los cargos se traducen como áreas («Programación») y los nombres no se tocan.
- Fichas del diario: `<b>Nacimiento</b>`, `<b>Abrazo</b>`, `<b>Ghoul desde</b>`,
  `<b>Generación</b>: 10.ª`, `<b>Afiliación</b>: Anarquistas (…)`.
- Misiones: «Cacería:» (Alice), «Reposición:» (Lenz) y «Toma de X». La primera línea de
  las del acto 1 sitúa el relato: «PRESENTE: ALICE» y «ANTES: EL RELATO DE LENZ»; el aviso
  final es « - esta misión termina la noche». El código busca esas marcas en el texto.
- Un texto que el juego pega detrás de otro lleva una forma que no dependa del género ni
  del número de lo que tiene delante: «<título> — ACTUALIZACIÓN», «<banda> — Líder:».
- Imágenes con texto: los pies manuscritos de las polaroids del diario y los rótulos de
  los esquemas de mando (`traduccion/imagenes.json`). Las capturas de los tutoriales y los
  restos de la demo no se tocan.

### Sitios de tamaño fijo

Lo que no cabe se corta, se sale del recuadro o pisa lo de al lado, así que la traducción
se aprieta sin quitar contenido. Las medidas en caracteres son aproximadas; las que van en
cuerpos de letra se calculan con el ancho real de cada letra (`tools/letras.py`).

| Sitio | Qué cabe | Error de `tools.validar` | Visto en el juego |
| --- | --- | --- | --- |
| Línea de escena (cuadro de diálogo) | 4 renglones de 29,09 cuerpos; lo que pasa no se ve, aunque el original también se pase | «no cabe en el cuadro de diálogo» | sí (15-11, 17-11 y 16-12-2026) |
| Opción de escena | una línea: ancho 56, cada mayúscula cuenta 1,4; si se parte, pisa la opción siguiente | «no cabe en una línea de opción», salvo que el original sea igual de ancho | sí (16-11-2026) |
| Etiqueta de hablante | una línea de 22 caracteres; se quita la preposición («MIEMBRO ZAHIR-KARA») | «no cabe en la etiqueta de hablante» | sí (16-11-2026) |
| Línea de juego político (ventana de misión del mapa) | los renglones del original, a 76 caracteres (el recuadro mide 520 × 258 unidades con cuerpo 24,7; la regla sale del original, no de una captura) | «no cabe en la ventana de misión» | jugado entero sin incidencias |
| Descripción de misión (pantalla «Próxima misión») | 8 renglones de 22,7 cuerpos, o los del original si tiene más; va centrada y lo que sobra pisa el lugar y el botón | «no cabe en la pantalla de misión» | sí (17-12-2026) |
| Ficha de banda del mapa de influencia | 13 líneas de 50 caracteres, con la línea en blanco; se dejan en 12 | «no cabe en el recuadro del mapa» | sí (16-11-2026) |
| Ficha de distrito | sin medir; ninguna pasa de las 10 líneas de la más larga del original | ninguno | jugado sin incidencias |
| Panel de distrito | «Gobernante:» (unos 12 caracteres) y «Controlado por:» (unos 16) | ninguno | sí |
| Aviso emergente con leyenda: párrafo | las líneas del original, a 74 caracteres; debajo va la leyenda en posición fija | «pisa la leyenda del aviso» | sí (17-11-2026) |
| Aviso emergente con leyenda: etiquetas | una línea cada una, tan corta como la inglesa | ninguno | sí; medidas en los archivos, dos del tutorial del diario ocuparían un renglón más, y el usuario las dio por buenas el 19-12-2026 |
| Cuaderno del laboratorio | la ficha, las líneas del original (unas 19 de 53 caracteres); el efecto, dos; el nombre en «Base de:» no se toca | «no cabe en el cuaderno del laboratorio» | sí (17-11 y 16-12-2026) |
| Etiqueta del menú de opciones | 14 caracteres; 28 la de las texturas | «no cabe en la etiqueta del menú de opciones» | formas aprobadas el 16-12-2026 |
| Pantalla de máscaras | cada epígrafe, las líneas del original (unos 62 caracteres por línea): las franjas de color son fijas. «Vía: Fuerza», «Vía: Diplomacia» | ninguno | sí |
| Aviso del mapa de Berlín | título en una línea de unos 43 caracteres; la fila de cacería, unos 23 («CACERÍA: CUESTA UNA FASE») | ninguno | sí |
| Botones de los avisos | tan cortos como el original: «Confirmar (prueba)» se partía | ninguno | sí |
| Pie de una polaroid | 28 caracteres; un pie largo se estrecha hasta caber | «el pie no cabe en la foto» | sí (19-12-2026) |
| Rótulo de un esquema de mando | 230 unidades con cuerpo 24 | «no cabe en su barra» | sí (19-12-2026) |
| Opción «Diálogo y diario más grandes» | línea, opción y hablante tienen más sitio que en la pantalla normal; la ficha de personaje del diario grande es un 9 % más estrecha y 6 fichas ocuparían un renglón más | ninguno | revisado por el usuario el 19-12-2026 |

Vale para cualquier panel con adornos fijos detrás o debajo del texto: el texto no puede
ocupar más líneas que el original.

### Glosario

- `traduccion/glosario.csv` manda. Antes de traducir un término de ambientación, se consulta.
- Estados: `oficial` (atestiguado en los manuales en español), `aprobado` (decidido por el
  usuario), `propuesto` (propuesta sin validar), `pendiente` (falta decisión del usuario).
- Un término nuevo entra primero en el glosario como `propuesto` o `pendiente`, se pregunta
  al usuario y solo después se usa.
- Si un término aparece en los manuales, gana la forma del manual sobre cualquier preferencia.
- Para buscar un término: `manuales_referencia/txt/en/` y `manuales_referencia/txt/es/`.
  Solo se toman los términos; nunca se copian pasajes de los manuales al repo.

### Mayúsculas

Se usan **las palabras del manual con las mayúsculas del juego**: si el original escribe el
término en minúscula, la traducción también.

- Mayúscula: Vástago, Crepuscular, Abrazo, Beso, Bestia, Ansia, Mascarada, Tradiciones,
  Disciplinas, Camarilla, Anarquista, Vínculo de Sangre, Elíseo, Capilla y todos los cargos
  (Príncipe, Barón, Justicar, Arconte, Regente, Sheriff, Azote).
- Minúscula: sire, chiquillo, ghoul, sangre débil, refugio, dominio, ganado, recipiente,
  letargo, diablerie, vitae, no-vida, no-muerto, muerte definitiva, secta, coterie, antiguo.
- `Clan` va en mayúscula solo junto al nombre (Clan Ventrue). `Sangre` va en mayúscula solo
  cuando el original la lleva.

### Nombres propios

- Se traducen facciones, objetos y lugares descriptivos: Rosa Negra, Loto Rojo, Caza Salvaje,
  Mandato Rojo, Mercado Nocturno, Archivo Viviente.
- Se traducen los **apodos** de personas (Crow → Cuervo, sus Corvatos); se conservan los
  nombres y apellidos reales.
- No se traducen los nombres de locales (Bacchanalia, Tantalos, Namenslos) ni los topónimos
  de Berlín que no tengan forma española asentada.
- Ante un apodo o nombre nuevo dudoso, se pregunta al usuario.

## Flujo de trabajo

1. Se traduce por **bloques de escenas** seguidas, para que el usuario pueda jugar con fluidez.
2. Al terminar un bloque: tests en verde, construir y avisar al usuario.
3. El usuario revisa jugando y comunica correcciones; se aplican antes del bloque siguiente.
4. Las dudas de traducción se agrupan y se preguntan juntas, no una a una.
5. Las imágenes con texto incrustado se valoran caso por caso con el usuario.

## Fases

Cada fase se cierra solo cuando se cumple su criterio. La historia se traduce en orden de
juego y el bloque de revisión natural es la «parte» (`P{n}`) de cada acto.

0. **Preparación** (cerrada): repo, glosario, prueba técnica en el juego y este documento.
1. **Herramientas** (cerrada): `requirements.txt`, `pyproject.toml`, GitHub Actions y los módulos
   extraer, construir y validar con sus tests. *Cierre:* sin traducciones, construir deja el
   juego igual; con una, se ve en el juego; tests en verde.
2. **Piloto, el prólogo** (cerrada): acto 0, parte 1 (4 escenas) y `personajes.csv`. *Cierre:* el
   usuario lo juega y aprueba el estilo (tono, tú/usted, palabrotas, ortotipografía).
3. **Interfaz y sistemas** (cerrada): menús, opciones, tutoriales, diario, fichas de
   personaje, misiones, escenas de alimentación y textos del código. *Cierre:* todo lo que
   no es historia, revisado.
4. **Acto 0 (resto) y acto 1** (cerrada): 6 + 61 escenas, más las 32 de juego político del
   acto 1 (`DTA1-PL*`). Se tradujo en 11 bloques, uno por parte. *Cierre:* cada bloque
   jugado y revisado.
5. **Acto 2** (cerrada): 72 escenas en 13 partes, más las 72 de juego político que se
   juegan en el mapa durante el acto. Se tradujo en 11 bloques. *Cierre:* igual.
6. **Acto 3 y finales** (cerrada): 22 escenas y 5 finales. Se tradujo en 8 bloques.
   *Cierre:* el juego se completa en español.
7. **Revisión global** (cerrada): coherencia de todo el texto, imágenes con texto incrustado y
   correcciones acumuladas. *Cierre:* ninguna cadena sin traducir ni aviso de validación.
8. **Publicación** (cerrada): instalador `.exe`, instrucciones en el README y versión 1.0 en GitHub
   Releases. *Cierre:* alguien sin Python instala y desinstala el mod.

Peso aproximado del texto: acto 0, 8 %; acto 1, 37 %; acto 2, 35 %; acto 3, 20 %.

**Todas las fases están cerradas.** La fase 8 se cerró el 19-12-2026 con la versión
1.0.0 publicada en GitHub Releases (`v1.0.0`, para el `buildid` 26779970). El criterio
de cierre se dio por cumplido, por decisión del usuario, con la prueba que hace GitHub
(el `.exe` arranca con Python fuera del `PATH`) y con sus propias pruebas del instalador
sobre el juego. Lo que queda es mantenimiento: una versión nueva cuando el juego reciba
un parche o haya correcciones (ver «Publicar una versión nueva»).

El registro de cada fase (bloques, dudas aprobadas, correcciones, parches del juego y
vocabulario de cada bloque) y la tabla de versiones publicadas están en
`docs/historial.md`.

### Publicar una versión nueva

Cada paso que sale del equipo (etiqueta, borrador, publicar) lleva el sí expreso del
usuario, enseñándole antes qué se publica.

1. Si es por un parche del juego: primero «Tras un parche del juego», hasta dejar
   `tools.validar` sin errores ni cadenas pendientes.
2. Subir `VERSION` en `tools/instalar.py` (`1.0.1` para correcciones, `1.1.0` para un
   parche del juego) y el nombre del archivo en el README; anotar la versión en la
   tabla de `docs/historial.md`. Commit e integración en `main`.
3. Etiqueta `v` + `VERSION` sobre ese commit y `git push origin <etiqueta>`: el flujo
   `instalador` construye el `.exe` y falla si la etiqueta no coincide con `VERSION`.
4. `gh run download <id> --name OathsAndAshes-ES --dir dist`, comprobar el SHA-256
   contra el registro del flujo y `gh attestation verify`. El usuario lo prueba sobre
   el juego (quitar e instalar) y después `.construido.json` tiene que salir idéntico
   al de `tools.construir`.
5. El usuario sube el `.exe` a VirusTotal (pesa más de los 10 MB que pueden subir los
   navegadores de Claude). El análisis queda en
   `https://www.virustotal.com/gui/file/<sha-256>`.
6. Borrador con `gh release create <etiqueta> <exe> --draft --verify-tag`, con las
   notas de la versión anterior como plantilla (qué trae, instalar, limitaciones,
   comprobar la descarga). Publicar con `gh release edit <etiqueta> --draft=false
   --latest` y comprobar la descarga pública y su huella.

### Instalador y publicación

- El instalador ejecuta lo mismo que `tools.construir`, así que necesita el juego
  instalado: los píxeles de las imágenes se leen de sus `.resS`.
- Tiene que llevar `tools/fuentes/` con su `OFL.txt` (la licencia de Caveat obliga a
  acompañarla). La Segoe Script de Windows no se puede incluir: se usa la del equipo.
- Con las imágenes pintadas, `resources.assets` pasa de 18,6 a 129 MB. El juego lo carga
  bien (revisado por el usuario el 19-12-2026).
- El README está rehecho para jugadores (19-12-2026): qué traduce, requisitos,
  instalar, quitar, qué pasa tras un parche, el aviso de Windows, problemas,
  limitaciones, Linux, colaborar, créditos y licencia. Enlaza a GitHub Releases y
  lleva una captura de la ventana (`docs/instalador.png`, con una carpeta de Steam de
  ejemplo).
- Antivirus: el `.exe` de la 1.0.0 lo marcan en VirusTotal 3 de 69 motores, los tres
  por heurística genérica (DeepInstinct, SecureAge y SentinelOne); Microsoft Defender
  no. El usuario decidió publicar así y explicarlo en las notas. Si algún día hace
  falta bajarlo: datos de versión e icono en el `.exe`, repartirlo como carpeta en
  `.zip` o firmarlo.

Plan aprobado por el usuario el 19-12-2026 (el detalle, en `docs/historial.md`):

- Seis bloques: 1) rutas y construcción segura; 2) el instalador en Python
  (`python -m tools.ventana`); 3) empaquetado con PyInstaller; 4) GitHub Actions y
  licencias; 5) documentación; 6) publicación y cierre.
- Un solo `.exe` con ventana y barra de progreso, en español y sin UPX. El plan decía
  consola con menú; el usuario lo probó y pidió la ventana el 19-12-2026.
- UnityPy arrastra `fmod_toolkit` con `fmod.dll`, un binario propietario que no se puede
  repartir, y lo carga al importarse. El `.exe` deja fuera `fmod_toolkit` y `pyfmodex`, y
  `tools/sin_fmod.py` (que PyInstaller ejecuta al arrancar) pone un módulo vacío en su
  lugar. Solo sirve para el audio, que el mod no toca.
- El instalador busca el juego en la carpeta del propio `.exe`, luego en las bibliotecas
  de Steam y, si no, pide la ruta. El respaldo y el estado van en la carpeta del juego,
  con los nombres de hoy (`respaldo/`, `.construido.json`).
- Solo en el instalador: un respaldo desfasado (de otra versión del juego) se renueva si
  el archivo instalado tiene el hash esperado; si no, se pide verificar la integridad
  en Steam. En el repo sigue mandando `tools.respaldo`.
- El `.exe` que se publica lo construye un flujo de GitHub Actions en Windows y lo deja
  como artefacto. Etiquetar y publicar son pasos aparte, solo cuando el usuario lo diga
  y enseñándole antes qué se publica.
- Licencias: MIT para el código y CC BY-NC-SA 4.0 para la traducción; el aviso legal
  habla de «sus respectivos titulares». Sin firma de código en la 1.0.
- Versión `1.0.0`, etiqueta `v1.0.0`, archivo `OathsAndAshes-ES-1.0.0.exe`. Linux y
  Steam Deck se documentan como «sin probar».
- Créditos: el usuario figura como JGreywarden. El `.exe` se sube a VirusTotal antes de
  publicar (aprobado el 19-12-2026).
- Prueba sin Python: el usuario decidió el 19-12-2026 que basta con la de GitHub (el
  flujo ejecuta el `.exe` con Python fuera del `PATH`), más su propia prueba del `.exe`
  sobre el juego. El criterio de cierre de la fase se cumple así.
- Bloque 5: el README rehecho cubre toda la documentación para jugadores; no hay un
  `docs/instalacion.md` aparte.
- Bloque 6, por este orden y cada paso con el sí expreso del usuario: etiqueta `v1.0.0`
  (su flujo construye el `.exe` que se publica), prueba del usuario sobre el juego,
  VirusTotal, borrador de la versión con las notas enseñadas antes, y publicar.

El instalador (`tools/instalar.py` y `tools/ventana.py`):

- `instalar` no sabe nada de la ventana y `ventana` no decide nada. El estado del juego
  sale de comparar el hash de cada archivo con `tools/hashes.json` y con
  `.construido.json`: instalado, original o desconocido.
- La ventana (tkinter, que viene con Python: ninguna dependencia nueva) enseña la
  carpeta del juego, el estado, una barra y un mensaje, con los botones «Elegir
  carpeta…», «Instalar» (o «Reinstalar»), «Quitar» y «Salir». Cada acción corre en
  otro hilo (`start`) y la ventana mira su avance cada 100 ms (`drain`); mientras
  trabaja no deja pulsar nada ni cerrarse.
- La barra avanza con los avisos de la construcción (`tick`): uno por respaldo
  comprobado, uno por archivo construido y uno por imagen pintada, 96 en total
  (`steps`). Quitar y mirar el juego no avisan y llevan una barra que va y viene. La
  barra acaba llena solo si el juego queda como se pretendía.
- El hueco del mensaje tiene alto fijo (7 renglones): un test comprueba que caben todos
  los textos de `instalar`.
- Antes de tocar nada mira, por este orden: juego abierto, versión de Steam distinta de
  la del mod, carpeta sin permiso de escritura y espacio libre (400 MB para instalar,
  100 para quitar). Ningún error llega al jugador como traza: `perform` lo convierte
  en un mensaje.
- Instalar: `refresh_backup` deja un respaldo verificado de cada archivo y luego llama
  al mismo `install` que `tools.construir`. Quitar: `restore_all`, vacía el estado y
  comprueba que el juego ha quedado como el original. No borra `respaldo/`.
- Los textos que ve el jugador son constantes de los dos módulos, con mayúsculas y
  puntuación normales; los mensajes en minúscula del resto de `tools/` son para quien
  usa Python.
- Los tests usan un juego inventado en la carpeta temporal y sustituyen la construcción
  por una de mentira. Los de la ventana abren ventanas ocultas y se saltan solos donde
  no hay pantalla (GitHub Actions). Sobre el juego real, el instalador solo lo ejecuta
  el usuario.

El `.exe` (`tools/instalador.spec`, bloque 3):

- Un solo archivo sin consola y sin UPX, de 24,7 MB: Python con tkinter, UnityPy, Pillow,
  las 302 traducciones, `imagenes.json`, `tools/hashes.json` y `tools/fuentes/`. No lleva el
  glosario, los personajes, los tests ni nada del juego. El nombre sale de `VERSION`.
- Ni UnityPy ni archspec ni las librerías de texturas tienen receta propia en
  PyInstaller: el `.spec` añade sus archivos de datos y las variantes por procesador
  de `etcpak` y `astc_encoder`.
- `--comprobar` es la autocomprobación sin juego: carga las traducciones y los hashes,
  pinta un pie con Caveat, comprime una textura DXT5 y lee los formatos de UnityPy. Es
  lo que ejecutará GitHub Actions, donde no hay juego.
- Licencias (bloque 4): `LICENSE` es la MIT del código; `docs/aviso-legal.md` lleva el
  aviso legal, la licencia de la traducción (CC BY-NC-SA 4.0) y la tabla de lo que va
  dentro del instalador. `tools/licencias.py` junta esos textos, la OFL de Caveat, la
  licencia de Python y las de las 11 librerías de `BUNDLED` (leídas de lo instalado)
  en `LICENCIAS.txt`, que el `.spec` genera al construir y mete en el `.exe`; lo abre
  el botón «Licencias» de la ventana. Si cambia lo que PyInstaller mete dentro, hay
  que cambiar `BUNDLED` y la tabla del aviso legal.
- `.github/workflows/instalador.yml` construye el `.exe` en `windows-latest`: pasa los
  tests, comprueba que la etiqueta es `v` + `VERSION`, ejecuta `--comprobar` con Python
  fuera del `PATH`, firma la procedencia y sube el artefacto. No publica nada.
- Para probar el `.exe` sin tocar el juego real se monta un juego de prueba en
  `build/`: copias de los originales de `respaldo/`, `globalgamemanagers.assets` y
  enlaces duros a los dos `.resS` que se leen. Lo que instala ahí tiene que dar el
  mismo `.construido.json` que `tools.construir` en el juego real.

### Erratas del original que el mod no corrige

- «Lucinde» sale dos veces en el diario tras los dos finales neutrales y el negativo.
  En `DTA3-P3-2` la ficha pasa de `LucindeJournalP2` a `LucindeJournalP3`, pero esos
  finales bloquean la `P2` (que ya no está) y desbloquean la `P6` o la `P7`, así que la
  `P3` se queda en la lista junto a la nueva. El final positivo sí bloquea la `P3`. Se
  arreglaría en `tools/arreglos.py` cambiando el puntero de esas tres llamadas; el
  usuario no lo ha pedido.
