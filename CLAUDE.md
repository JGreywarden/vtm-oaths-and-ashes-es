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
- pytest para tests y ruff para formato y estilo (config en `pyproject.toml`).
- GitHub Actions: ruff + pytest en cada push.
- Distribución (más adelante): instalador `.exe` con PyInstaller en GitHub Releases. No se
  instala ni se construye hasta que haya una versión que publicar.

## Estructura

```
CLAUDE.md  README.md  requirements.txt  pyproject.toml
traduccion/
  glosario.csv          términos: en, es, categoria, estado, notas
  personajes.csv        género, quién es y tratamiento de cada personaje
  escenas/              un .jsonl por escena (DTA0-P1-1.jsonl…)
  interfaz/             un .jsonl por tipo de texto: hablantes, requisitos, diario,
                        misiones, alquimia, influencia, textos y codigo
tools/                  código python y hashes.json (versión del juego y sha-256 de
                        sus originales)
tests/                  tests de pytest
docs/                   documentación para jugadores

# solo en local, ignorado por git
.venv/  respaldo/  originales/  prueba/  manuales_referencia/  .construido.json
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
   falta un respaldo, lo crea desde el original.
4. **validar** (`tools/validar.py`): errores de los datos y recuento de cadenas sin traducir.

Módulos de apoyo: `cadenas` (cadenas serializadas e `id`), `esquemas` (formato de cada clase
con texto, solo datos), `lector` (lee un objeto con su esquema y sustituye textos), `juego`
(borde con UnityPy), `literales` (textos del código, en `global-metadata.dat`), `respaldo` y
`traducciones` (lectura de `.jsonl` y reparto por archivo). `letras` es la tabla de anchos
de letra de la fuente del diálogo, solo datos. `arreglos` es la lista cerrada de erratas
de datos del juego que el mod corrige (un entero que no es texto); `construir` solo
aplica un arreglo al objeto que lleva alguna traducción.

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
- Versión de referencia: `buildid` 26779970 de Steam (instalado el 28-11-2026; reúne los
  parches publicados desde el 18-11-2026). Cambió 41 cadenas por 62 nuevas en 19 archivos
  (Oraya en `DTA1-P3-11`, una opción de `DTL-FEEDINGBOAT`, las partes 6 y 7 del acto 2,
  tres escenas sin traducir, el efecto de las cuatro infusiones y tres fichas del diario)
  y, por primera vez, **tres formatos**: el nodo de escena, la misión y la banda (ver
  abajo). Quitó las tres etiquetas del historial de autoguardado y trajo otras. Lo demás
  de sus notas (reescritura de misiones políticas, prólogo y acto 1) ya venía en los
  parches anteriores. El anterior, 26726684 (17-11-2026, sin notas), cambió 57 cadenas
  por 61 nuevas en 23 archivos: 14 líneas de 9 escenas ya traducidas de
  los actos 0 y 1 (entre ellas, la mano que pierde Alice pasa a ser la izquierda), textos
  de 12 escenas sin traducir de los actos 2 y 3, y 12 textos de misión del acto 1, que
  ahora llevan delante «PRESENT: ALICE» o «EARLIER: LENZ'S ACCOUNT»; añadió un aviso
  emergente (`FinalAct2FeedingWarning`). No cambió ningún literal de la lista `VISIBLE`.
  Más antiguos: 26698024 (16-11-2026) cambió 40 cadenas por 43 nuevas (opciones del
  prólogo y de la parte 3 del acto 1, 11 escenas sin traducir y 6 textos de misiones),
  quitó el nombre de líder añadido a la banda Zahir-Kara y cambió el literal «Older
  autosave {0}» por «Other autosave {0}»; 26674484 (15-11-2026)
  retocó textos de los actos 1 y 2, cambió la opción «Low-quality Textures» por
  «High-quality Textures» y añadió el historial de autoguardado; 26657688 (14-11-2026)
  reescribió parte del acto 1 (unas 180 cadenas nuevas en 22 escenas), eliminó `DTA1-P0-3`,
  añadió a 22 misiones el aviso «this mission ends the night» y una opción de menú;
  26625395 (12-11-2026) partió `DTA1-P2-3` en `DTA1-P2-3A` y `DTA1-P2-3B`. En los seis
  casos Steam repuso todos los archivos con texto; los esquemas valieron hasta el 26779970.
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
    (`Alice got map`); está por confirmar jugando si se ve en pantalla.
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
    datos; falta verlo en el juego). El test de arreglos sobre el juego real falla si un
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
  usuario (falta confirmar que 1,1 es el valor por defecto). La opción «Diálogo y diario
  más grandes» usa otra pantalla, `DialogueHugeScreen` (1218 unidades, cuerpo 34), sin
  medir en el juego.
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
  - si el original contiene un término del glosario (`oficial` o `aprobado`), la traducción
    usa su forma aprobada, salvo excepción declarada con `sin_glosario`;
  - donde el original de una misión lleva una marca que el código busca en su texto, la
    traducción lleva esa marca tal como está traducida en `interfaz/codigo.jsonl`;
  - el glosario no tiene filas duplicadas ni mal formadas, y `personajes.csv` tampoco
    (una coma sin comillas en las notas parte el campo y la fila gana una columna).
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

### Estilo aprobado en el piloto

Decisiones que el usuario aprobó jugando el prólogo; valen para todo el juego.

- Narración en presente, como el original. Pretérito perfecto para lo que acaba de ocurrir
  («me has interrumpido») y `vosotros` para el plural.
- Sin leísmo, laísmo ni loísmo: «capturarlo», «le rozo la sien».
- Las opciones que son acciones van en imperativo de tú («Mira el escenario.»); las que son
  frases dichas se traducen como diálogo.
- Los poderes de Disciplina entre corchetes van en mayúsculas, con el nombre del manual:
  `[COMPELER]`, `[MENTE OLVIDADIZA]`.
- Palabrotas con su fuerza: «prat» → «cretino», «bastard» → «cabrón», «Damn it» → «Maldita sea».
- Los Vástagos se tutean entre sí. Un mortal trata de usted a un desconocido; un Vástago tutea
  al mortal al que somete y lo trata de usted mientras finge ser uno de ellos.
- Los mensajes citados dentro de la narración van entre « ».
- Medidas imperiales, a métricas («half an inch» → «un centímetro»).
- Erratas del original: se traduce lo que quiso decir.
- Palabras que confunden fuera de contexto se evitan aunque sean correctas: «chandelier» es
  «lámpara de araña» la primera vez y «lámpara» después, nunca «araña» a secas.

### Estilo aprobado en la fase 3

Decisiones de la interfaz y los sistemas que el usuario aprobó; valen para todo el juego.

- Un personaje al que el original trata de «they» (Tuyet, Doctor Morgan) se traduce con
  redacción correcta sin marcas de género. Nunca «elle» ni desdobles.
- Interfaz: «Opciones» para Settings y Options, «Diario», «Misiones» (no «Registro de
  misiones», que no cabe en la pestaña) y «Ranura» para los perfiles de guardado.
- Botones cortos, como el original: NAVEGAR, ATRÁS, SIGUIENTE, ELEGIR, ACEPTAR, DESTILAR.
- Menú de opciones: las etiquetas no pasan de 14 caracteres y se abrevian «Vol.» y
  «Vel.» («Vol. música», «Vel. del texto»; aprobado el 16-12-2026).
- Créditos: los cargos se traducen como áreas («Programación») y los nombres no se tocan.
- Fichas del diario: `<b>Nacimiento</b>`, `<b>Abrazo</b>`, `<b>Ghoul desde</b>`,
  `<b>Generación</b>: 10.ª`, `<b>Afiliación</b>: Anarquistas (…)`.
- Misiones: «Cacería:» (Alice), «Reposición:» (Lenz) y «Toma de X».
- Alimentación: Alice trata de usted mientras finge y tutea al dominar; Lenz tutea a todos.
  Las palabras alemanas y los títulos de canciones no se traducen.
- Un texto que el juego pega detrás de otro lleva una forma que no dependa del género ni
  del número de lo que tiene delante: «<título> — ACTUALIZACIÓN», «<banda> — Líder:».

Pendiente de comprobar jugando (si algo se ve mal, se corrige en su bloque):

- si los textos de opción bloqueada se ven en pantalla (`DTA1-P0-2`, `DTA1-P2-1`,
  `DTA1-P2-2`): 13 parecen mensajes y 26 notas de desarrollo;
- el género del título de acto «EL TESTIGO», la etiqueta «DE LENZ» del laboratorio y cómo
  suena «de por no-vida»;
- los narradores deducidos de tres misiones (Hacène en `A2-P14-1` y `A2-P16-1`, Lucinde
  en `A3-P5-1`) y dónde sale «Bajos fondos de Berlín»;
- literales del código que siguen en inglés por si son claves: los nombres de modo
  seguidos de « Mode on», «Choose », «End Mission» y el formato de fecha de la ranura;
- las etiquetas del historial de autoguardado, que el parche 26779970 cambió enteras:
  «Último | », «Actual | », «Tras: » y «Noche {0}» (uso comprobado en `GameAssembly.dll`).
  Falta ver en la pantalla de cargar partida que la etiqueta cabe, que tras «Tras: » sale
  el nombre de la misión en español y sin marcas («PRESENTE: ALICE», « - esta misión
  termina la noche») y que los autoguardados se siguen cargando. Una partida guardada
  antes del parche puede conservar la etiqueta en inglés.
- el menú de opciones tras acortar sus etiquetas el 16-12-2026 (el usuario aprobó las
  formas, falta verlas en pantalla). Cada etiqueta va en un
  recuadro de una línea (150 unidades con letra de 24, unos 200 px en la captura del
  usuario; 200 la del ambiente y 305 la de las texturas) y la fila siguiente se dibuja
  justo debajo: «Volumen de música» y «Velocidad del texto» se partían y pisaban la fila
  de abajo. Quedan «Color de texto», «Tamaño texto», «Vel. del texto», «Animar texto»,
  «Modo dislexia» y «Vol. música», «Vol. efectos», «Vol. ambiente», «Vol. interfaz»;
  `tools.validar` da como error la que pasa de 14 caracteres («no cabe en la etiqueta
  del menú de opciones»). Sin medir: la etiqueta «Diálogo y diario más grandes», que va
  fuera de las secciones y ya en inglés ocupa más de una línea, y el valor del modo de
  pantalla (recuadro de 220 unidades; «Pantalla completa» cabe).
- el efecto de las cuatro infusiones en el cuaderno del laboratorio, que el parche alargó
  a dos renglones. El usuario lo vio el 16-12-2026: los dos renglones caben enteros, pero
  acabar en «…al elegir una» parecía un corte, así que el final pasa a ser «…las opciones
  de diálogo coléricas; al elegir una, se consume sola». Falta verlo así.

### Estilo aprobado en la fase 4

Decisiones de la historia que el usuario aprobó antes de traducir; valen para todo el juego.

- Fórmulas de tratamiento: «Ms» y «Mrs» son «señora» («señora Lytelton»), «Mr» es «señor».
  «Lady Justicar Lucinde» es «la dama Justicar Lucinde».
- La jerarquía manda sobre el tuteo entre Vástagos: a Lucinde se la trata de usted (salvo
  Étienne) y ella tutea a todos. El servicio trata de usted a Alice; ella tutea al Conductor y
  al Archivo Viviente, y trata de usted al Conserje.
- La insolencia de un personaje va en lo que dice, no en saltarse el tratamiento.
- El francés, el alemán y otros idiomas del original se dejan como están; se traduce solo la
  glosa que el original pone detrás («<i>WIR BLUTEN GLEICH</i>. Sangramos igual.»).
- Las etiquetas entre corchetes que el original escribe en minúscula se traducen en
  minúscula: `[Mentira]`, `[Pelea]`, `[Media verdad]`.
- Los motes de clan llevan la forma del diario (Rata de Alcantarilla, Costra, Tirano).
- La pantalla de muerte «YOU ARE NO MORE...» es «YA NO EXISTES…» en todas las escenas.
- «bounty» es «botín», como en el prólogo; «intelligence» es «informes» o «información».
- Las variantes H y HL de una escena llevan la misma traducción donde el original es igual.
- El cuadro de diálogo muestra cuatro líneas y no desplaza el texto: lo que pasa de ahí no
  se ve (comprobado en el juego el 15-11-2026). La letra es proporcional y contar
  caracteres falla (una línea de 71 se partía y otra de 78 cabía), así que desde el
  16-12-2026 `tools.validar` parte los renglones como el juego: suma el avance de cada
  letra (`tools/letras.py`) y corta al pasar de 29,09 cuerpos. Con las capturas del
  usuario la simulación da los mismos cortes que el juego, y peca de prudente por muy
  poco: en `DTA2-P7-1` el juego dejó en un renglón 29,107 cuerpos (la suma no cuenta el
  interletraje). Si la traducción fiel
  no cabe, se aprieta la redacción sin quitar contenido. `tools.validar` lo da como error
  («no cabe en el cuadro de diálogo») aunque el original también se pase: una línea de
  cinco renglones en inglés se corta igual en español (comprobado en el juego el
  17-11-2026 con `DTA2-P4-1`).
- Una opción ocupa una sola línea y la siguiente se dibuja justo debajo: si se parte en
  dos, su segunda línea pisa la opción siguiente (comprobado en el juego el 16-11-2026).
  Cabe un ancho de unos 56 caracteres contando cada mayúscula como 1,4, así que una etiqueta
  de poder larga (`[MIRADA ATERRADORA]`) deja poco sitio al resto. `tools.validar` lo da
  como error («no cabe en una línea de opción»), salvo que el original ya sea igual de ancho.
- La etiqueta de hablante ocupa una sola línea encima del texto: si se parte en dos, su
  segunda línea pisa el diálogo (comprobado en el juego el 16-11-2026 con «MIEMBRO DE LOS
  ZAHIR-KARA»). Caben 22 caracteres, como la etiqueta más larga del original, así que se
  quita la preposición: «MIEMBRO ZAHIR-KARA», «LÍDER ZAHIR-KARA», «MENSAJERO ROSA NEGRA».
  `tools.validar` lo da como error («no cabe en la etiqueta de hablante»).
- Tratamiento en el acto 1: Ldescu, Sofia y la Viejecita del Mercado Nocturno, de usted (corte
  y edad); Heribert, Läuschen, Cuervo, Yaşar y la Caza Salvaje, de tú. A los mortales
  desconocidos de la calle Alice los trata de usted, y a un niño, de tú.
- El dicho de la Viejecita lleva la forma del manual: «Una Bestia soy para en Bestia no
  convertirme». Adrian llama a Alice «pelirroja» (Red).
- Cuando dos escenas comparten texto (las dos versiones del encuentro con Cuervo, las
  variantes H y HL), la segunda se ensambla reutilizando por `id` lo ya traducido.
- Tratamiento en la parte 3 del acto 1: Madame Kiez y Alice, de usted; las muñecas de sangre
  tratan de usted a Alice salvo Sangría, que la tutea; Alice las tutea a todas. Con Oraya, de
  usted mientras dura la farsa de la tirada de tarot y de tú desde que Alice habla claro.
- Tarot con los nombres españoles: Arcanos Mayores, El Ermitaño, Los Enamorados, La
  Emperatriz, La Torre, Rey de Espadas, Rey de Bastos, Dos de Oros; «reversed» es «invertido».
- Un libro o una película que el original cita por su título inglés lleva el título con que
  se publicó en España (<i>Cadáver exquisito</i>, <i>El hombre de mimbre</i>).
- En la narración, los turistas de las ruinas son «el borracho», «la streamer» y «el cámara».
- Fadwa y Alice se tutean. Antes de que Alice la vea, «Boss» en boca de sus hombres es «quien
  manda», para no adelantar que es una mujer (el original juega con esa sorpresa).
- Una errata del original que duplica una frase se traduce una sola vez.
- Un miembro del Loto Rojo es «un Loto» o «una Loto», como el original dice «a Lotus». Müller y
  Alice se tutean. «Tower preserve me» es «Que la Torre me ampare». La opción de la Bestia
  «ATTACK.» es «ATACA.».
- Parte 5 del acto 1: la ruta sin mano (HL) lleva dos escenas propias y luego va desplazada
  un número respecto a la ruta con mano (`02H` ≈ `03HL`, `03H` ≈ `04HL`, `04H` ≈ `05HL`,
  `05H` ≈ `06HL`). `tools.validar` exige la misma traducción para un mismo original entre
  las escenas H y HL de una misma parte.
- Tratamiento en la parte 5: Sofia y Alice siguen de usted; Shang trata de usted a Alice y
  ella pasa a tutearlo; Heribert y May, de tú; el Conductor, de usted a Alice. Vika y el
  portero del Namenslos tutean a Alice, y ella los trata de usted salvo cuando usa un poder.
- Tuyet aparece sin nombre en el Namenslos: «la otra persona», sin marcas de género.
- «Run-off» es «Última Ronda» (forma del manual, ya usada en el diario). «Crow's hideout»
  es «la guarida de Cuervo» y «haven», «refugio».
- Segundo encuentro con Cuervo (parte 5): sigue tuteando a Alice aunque la llame «señora
  Egerton» (su nombre de casada). «Keeper» a secas es «la Guardiana»; «Elder» con mayúscula
  en el original es «Antiguo». «Hmm.» se deja igual, distinto de sus «Mm.» y «Hm.».
- Poderes de la parte 6: `[MESMERISMO]` y `[ATEMORIZAR]`, con los nombres del manual.
- Casa de empeños (parte 6): la «torch» de la Caza Salvaje es «la linterna» (ultravioleta);
  «destroy» entre vampiros es «destruir». El «uh» con que Lenz titubea es «eh».
- Lenz narrador (partes 7 a 10): tutea a todo el mundo; frases cortas, tacos con toda su
  fuerza («joder», «me cago en todo», «puto») y jerga de droga: «chute» (fix, hit), «mono»
  (craving, withdrawal), «colocón» y «subidón» (high), «bajón» (crash), «tanda» (batch),
  «alijo» (stash), «piti» (cig), «potar». Sig es «el Camello» y Alice, «la Tirana
  pelirroja». La Caza Salvaje son «los skins» o «los nazis». «unlife» es «no-vida».
- Tratamiento con Lenz: de tú con Sig, Shang, Ida, Vika, May, Oraya y Läuschen. Madame
  Kiez lo trata de usted («Herr Lenz», sin traducir) y él la tutea.
- May en la narración de Lenz (`DTA1-P8-1`) va sin marcas de género, porque ahí el
  original usa «they»; y «your master», dicho de Tuyet, se resuelve sin «amo» ni «ama»
  («a quien sirve May», «Saluda a Tuyet de mi parte»).
- Fórmulas de alquimia en las opciones, con el nombre del glosario: `[PERDICIÓN DEL
  CARCELERO]`, `[ALCANCE LEJANO]`, `[MANDAGLOIRE]`, `[NEBLINA]`, `[IMITADOR]`, `[ELEVADA]`,
  `[ESPEJO DE CONFIANZA]`, `[DETENER LA ARENA QUE CAE]` y `[ENCHUFE]`. «El», la forma corta
  de Elevate, es «Ele» para que no se lea como artículo. `[RUMOR]` se deja igual y «the
  Den», el sótano del Bacchanalia, es «el Antro» (aprobados el 16-11-2026).
- Tarot de Oraya con Lenz: El Carro, La Muerte y El Loco; «upright» es «al derecho».
- Las onomatopeyas se adaptan: «ZAS», «CRAC», «Tilín, tilín», «chof, chof», «Ñam».
- Pantalla de máscaras: «Vía: Fuerza» y «Vía: Diplomacia» («Enfoque: Diplomacia» se partía en
  dos líneas). Sus franjas de color están en posiciones fijas, así que cada epígrafe ocupa
  las mismas líneas que el original (La Azote 4, 2, 4 y 3; La Guardiana 3, 4, 4 y 3, a unos
  62 caracteres por línea). Vale para cualquier panel con adornos fijos detrás del texto.
- Aviso del mapa de Berlín: el título cabe en una línea de unos 43 caracteres («ATA BERLÍN
  CON JURAMENTOS O HAZLA CENIZAS») y el icono de la luna de la fila de cacería va en
  posición fija, a unos 23 caracteres: «CACERÍA: CUESTA UNA FASE», con «fase» en vez de
  «fase de la noche» y la excepción declarada con `sin_glosario`.
- Avisos emergentes con leyenda (alquimia, adicción, Ansia y Bestia…): la leyenda va en
  posición fija debajo del párrafo, así que el párrafo no puede ocupar más líneas que el
  original (unos 74 caracteres por línea) y cada etiqueta de la leyenda va en una sola
  línea, tan corta como la inglesa (comprobado en el juego el 17-11-2026 con el aviso de
  alquimia: «ICONO: ALQUIMIA DE SANGRE DÉBIL»). `tools.validar` da como error el párrafo
  que se pasa («pisa la leyenda del aviso»); el largo de las etiquetas no lo comprueba.
- Cuaderno del laboratorio: la línea de «Efecto» va en posición fija debajo de la ficha de
  la fórmula, y las flechas, debajo del efecto. La ficha no puede ocupar más líneas que el
  original (unas 19 de 53 caracteres) y el efecto, más de dos (comprobado en el juego el
  17-11-2026 con la infusión colérica y con la Ceniza). El nombre de la fórmula en «Base
  de:» no se toca aunque parta la línea: se recorta en el resto de la ficha, sin quitar
  ingredientes ni pasos. `tools.validar` lo da como error («no cabe en el cuaderno del
  laboratorio»).
- Textos de misión del acto 1 (desde el parche del 17-11-2026): la primera línea sitúa el
  relato. «PRESENT: ALICE» es «PRESENTE: ALICE» y «EARLIER: LENZ'S ACCOUNT», «ANTES: EL
  RELATO DE LENZ».
- La mano que pierde Alice es la izquierda desde ese mismo parche; el original solo cambió
  las líneas que lo decían (`DTA1-P3-17`, `DTA1-P5-02HL`, `DTA1-P5-05HL` y una escena de
  alimentación) y la traducción sigue en cada línea lo que diga el original.
- «squat» es «okupa», pero «casa okupa» la primera vez que Lenz se lo dice a Alice
  (`DTA1-P7-1`), donde «okupa» a secas se lee como la persona.
- Pantalla «Próxima misión» (`AliceMissionScreen/Panel/Body`, tres copias iguales en
  `sharedassets1.assets`): la descripción de la misión (`MissionDescription`) va en un
  recuadro fijo de 500 por 150 unidades, en Cormorant Garamond Regular de cuerpo 20, sin
  autoajuste y **centrada en vertical**: lo que no cabe se sale a partes iguales por
  arriba, sobre el nombre del lugar (`ActivityTitle`, a 22 unidades), y por abajo, sobre
  el botón «Iniciar misión» (a 32). Comprobado el 17-12-2026 con una captura del
  usuario: la misión `A3-P4-1`, cuyo original repite dos veces el texto, ocupaba 11
  renglones, su primer renglón tapaba el lugar y el último quedaba bajo el botón. Con
  el tamaño de texto 1,1 el renglón mide unas 26,6 unidades: siete renglones caben
  limpios y ocho llegan justo al título (diez misiones ya jugadas los tienen y el
  usuario no vio nada raro). `tools.validar` parte los renglones a 500 / (20 × 1,1)
  cuerpos y da error («no cabe en la pantalla de misión») si pasan de ocho y del
  original; la simulación peca de prudente (cuenta 7 donde el juego puso 6). Sin
  comprobar: si las marcas («PRESENTE: ALICE», « - esta misión termina la noche») se
  dibujan ahí o el código las quita; la validación las cuenta.
- Ficha de banda del mapa de influencia: el recuadro no desplaza el texto y lo que pasa de
  la línea 13 se sale por debajo (comprobado en el juego el 16-11-2026 con los Zmey). Caben
  13 líneas de unos 50 caracteres, contando la línea en blanco entre párrafos; las fichas
  se dejan en 12 para tener margen. `tools.validar` lo da como error («no cabe en el
  recuadro del mapa»). Las fichas de distrito van en otro recuadro, sin medir: la más
  larga del original ocupa 10 líneas y ninguna traducción pasa de ahí.
- Panel de distrito del mapa de influencia: las etiquetas van delante de un valor en posición
  fija: «Gobernante:» (caben unos 12 caracteres) y «Controlado por:» (unos 16, en letra más
  pequeña), sin «del distrito», que ya lo dice la cabecera del panel.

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
7. **Revisión global**: coherencia de todo el texto, imágenes con texto incrustado y
   correcciones acumuladas. *Cierre:* ninguna cadena sin traducir ni aviso de validación.
8. **Publicación**: instalador `.exe`, instrucciones en el README y versión 1.0 en GitHub
   Releases. *Cierre:* alguien sin Python instala y desinstala el mod.

Peso aproximado del texto: acto 0, 8 %; acto 1, 37 %; acto 2, 35 %; acto 3, 20 %.

**Fase actual: 7, revisión global. Sin empezar: falta acordar el plan con el usuario.
No queda ninguna cadena sin traducir en todo el juego.**
La fase 6 se cerró el 18-12-2026: el usuario jugó y aprobó los 8 bloques del acto 3 y
el final de su partida, con las dudas de cada uno; los bloques 1 a 4 no necesitaron
correcciones y los 5 y 6 llevaron tres (ver su registro), construidas después de que
terminara de jugar, así que no las ha visto en pantalla.
La fase 5 se cerró el 17-12-2026: el usuario jugó y aprobó los 11 bloques del acto 2
(con su juego político y las tomas de distrito) y las dudas de cada uno; los bloques
4 a 6 llevaron correcciones (16-12-2026) y los 7 a 11 no necesitaron ninguna.
La fase 4 se cerró el 17-11-2026: el usuario jugó y aprobó los 11 bloques (acto 0, partes
2 y 3; acto 1 entero con su juego político) y las dudas de cada uno. Los actos 0, 1 y 2
no tienen ninguna cadena sin traducir. Al cerrar una fase, se actualiza esta línea.

Registro de la fase 6, con el plan que el usuario aprobó el 17-12-2026:

- 8 bloques en orden de juego: 1) P1-1; 2) P2-1, 2, 3 y 5; 3) P3-1 y P3-2; 4) P3-3 y
  P3-4; 5) P4-1 y P4-2; 6) P5-1 a P5-4; 7) P5-5 a P5-11; 8) los cinco finales. No existe
  `DTA3-P2-4`. Son 4.500 cadenas, unas 4.020 distintas.
- El acto es lineal y alterna narrador: P1 Alice, P2 Lenz, P3 Alice, P4 Lenz, P5-1
  Lucinde (la Ópera Garnier desde su lado), P5-2 a 4 Alice y, de P5-5 a P5-11, Lenz en
  las impares y Alice en las pares. El final lo decide `cooperation_zone`, que se fija
  en `DTA3-P5-9`: negativo (`DTENDNEGATIVE`), neutral (`DTENDINGNEUTRALA` con Ldescu si
  `CrowDestroyedMandate`, `B` con Sofia si no) o positivo (`DTENDINGPOSITIVE1`, Alice en
  París, y después `2`, Lenz).
- Texto compartido: `DTA3-P3-3` y `4` (349 cadenas; la segunda añade una línea) y
  `DTA3-P5-2` y `3` (idénticas), según `MadameConvinced`; `DTENDINGNEUTRALA` y `B`
  comparten 111. Desde el bloque 8, `tools.validar` exige la misma traducción entre
  los finales que comparten texto: su nombre no lleva parte, así que `part_of` los
  cuenta a los cinco como una sola (con sus tests).
- No hay variantes H y HL: la mano de Alice se resuelve con `AliceLostHand` dentro de
  `DTA3-P1-1`.
- Líneas cuyo original pasa de cuatro renglones: 15 distintas (5 en el bloque 2, una de
  siete renglones en `DTA3-P2-5`; 5 en el 3; 3 en el 4; 1 en el 5; 1 en el 7).
- Doctor Morgan: en el acto 3 la narración dice «he» y «his» de forma constante; el
  usuario mantiene la regla (17-12-2026): sin marcas de género. «Memoriam» está en los
  manuales tal cual y entra en el glosario en el bloque 2.
- **Bloque 1 hecho** el 17-12-2026: `DTA3-P1-1` (504 cadenas). `tools.validar` sin
  errores, ruff y pytest en verde, juego construido. Falta que el usuario lo juegue.
- Estilo del bloque 1. Tratamiento: Alice, Diron y Fadwa se tutean; Fadwa llama
  «Danielle» a Diron; Hacène tutea a Diron y Alice le habla de usted; el Archivo
  Viviente trata de usted a Alice («señora Lytelton», «su misión») y ella la tutea
  («Habla.», «Haz constar que…»). «Berlín» va en masculino, como en el resto del juego
  («Berlín está unificado», «un Berlín sumiso»). «crews» es «bandas» y «my crew», «mi
  gente»; «captains», «capitanes»; «second», «segundo» («segundo al mando» de Lenz);
  «hound», «sabueso» («el perro» en boca de Lenz); «forecourt», «explanada»;
  «parapet», «pretil»; «safe houses», «pisos francos»; «dead drops», «buzones
  muertos»; «surety», «garantía»; «proxy», «intermediaria»; «assignment», «misión»;
  «Limousin», «Lemosín»; la «tag» de Yaşar que lleva Fadwa, «chapa»; «the grey lady»,
  «la señora de gris». Poderes: `[DESPEJAR EL TERRENO]`, `[IMPLANTAR SUGESTIÓN]`,
  `[DOMINACIÓN]`, `[PRESENCIA]`. Opciones de la Bestia: «SUELTA A LA BESTIA.» y «MATA
  AL ARCHIVO.». El cuadro de diálogo admite más de lo que parece: la línea más larga
  del bloque tiene 294 caracteres y ocupa 3,9 renglones.
- Dudas del bloque 1, aprobadas por el usuario el 17-12-2026 (falta que lo juegue):
  las cuatro respuestas ante Lucinde («Fight.», «Flee.», «Freeze.», «Fawn.») como
  «Lucha.», «Huye.», «Quédate quieta.» y «Complácela.»; «Mark her.» como «Márcala.»;
  «off the podium» como «fuera de la tribuna»; «clean as a whistle» como «limpio como
  una patena»; «Hold back.» como «No se lo cuentes todo.»; «bandas», «la señora de
  gris» y «chapa». No le convenció «¿Eres hombre o máquina?», dicho a una mujer: el
  «man» genérico de Diron es «persona» («Una persona sin dudas es una máquina», «¿Eres
  persona o máquina?») y la réplica de Alice sigue siendo «Soy la mujer que te está
  quitando esta ciudad». Vale para todo el juego: un «man» genérico dicho de una mujer
  o a una mujer no se traduce por «hombre».
- Scripts auxiliares rehechos el 17-12-2026 en la carpeta temporal de la sesión:
  `arbol.py` (lee la estructura completa de las escenas del respaldo, con caché; los
  demás lo importan), `compacto.py`, `busca.py` (con `-e` busca en el español),
  `aplicar.py`, `largas.py`, `resumen.py <prefijo>…` (cadenas, hablantes, variables y
  texto compartido de cada escena), `misiones.py <prefijo>…` (orden de juego: cada
  misión con la lista de las que desbloquea) y `nuevos.py` (términos con mayúscula que
  solo salen en el acto 3). Al filtrar la vista compacta no hay que quitar los
  renglones con «eventos:»: algunos son opciones. Añadidos después: `leer.py <escena>`
  (vista de lectura de la compacta, sin repetidas), `mide.py <mapa>…` (qué líneas y
  opciones de un mapa no caben, antes de aplicarlo) y `prueba.py` (renglones de las
  frases que se le pasan por la entrada). Para medir pantallas: `rects.py <ruta>…`
  (recuadros), `tmp_info.py <ruta>…` (cuerpo, autoajuste y alineación de los textos),
  `tmp_fuente.py <ruta>…` (fuente y márgenes) y `mision_lineas.py` y `mision_ver.py`
  (renglones de cada descripción de misión en la pantalla «Próxima misión»).
- **Bloques 2, 3 y 4 hechos** el 17-12-2026: bloque 2, `DTA3-P2-1`, `2`, `3` y `5` (375
  cadenas); bloque 3, `DTA3-P3-1` y `2` (449); bloque 4, `DTA3-P3-3` y `4` (350
  distintas, ensambladas por `id` en las dos). `tools.validar` sin errores, ruff y
  pytest en verde (185 tests), juego construido. Hubo que apretar 40 líneas que pasaban
  de cuatro renglones (18, 13 y 9), sin quitar contenido.
- Herramientas: `tools.validar` comprueba ya `personajes.csv` (`character_errors`, con
  sus tests). Una nota sin comillas con una coma dentro había dejado la fila de Hacène
  con siete columnas desde el bloque 1 y nada lo avisaba; `personajes.csv` se edita
  fila a fila, sin reescribirlo entero con el módulo `csv` (cambia las comillas de las
  demás filas).
- Corrección en lo ya aprobado: en `DTA2-P5-3`, «The old Duskborn I met in Warsaw» pasa
  a «La vieja Crepuscular que conocí en Varsovia» (y «a la muñeca», como el original),
  porque `DTA3-P2-5` dice que era una mujer («the old woman from Warsaw»).
- Corrección del 17-12-2026, con el usuario jugando el bloque 2: en la pantalla de la
  misión `A3-P4-1` («Segunda toma») el texto se pisaba con el nombre del lugar y con el
  botón, porque el original trae la descripción dos veces. La traducción la pone una
  vez (`"errata": true`). De paso se midió la pantalla y `tools.validar` la comprueba
  (con sus tests; 190 en total); la única otra misión que pasaba del original era
  `A1-P8-1` (10 renglones frente a 9), apretada a 9 sin quitar contenido («la
  mochila», «dar la bolsita», «no deja de restregarme»). El usuario decidió ese mismo
  día dejar el límite en ocho renglones y no bajarlo a siete, que habría obligado a
  apretar diez descripciones ya aprobadas de los actos 1 y 2.
- Tratamiento en los bloques 2 a 4: Lenz tutea a todos; Sig, atado a Alice, tiene que
  llamarlo «supervisor» y se le escapa «chaval» (boy); Ralle tutea a Lenz y a Alice.
  Thomas, narrador del recuerdo de `DTA3-P2-3`, habla en registro culto y desdeñoso.
  Hacène y Alice siguen de usted («Vi lo que se le escapó…, Lytelton»); Juan y Tamamo
  tutean a Alice; Lucinde tutea a todos, también a Hacène, que le contesta de usted.
  Alice no deja el usted con Lucinde ni al pasar de «Justicar» a «Lucinde» («¿Habla
  ahora por toda la Camarilla, Lucinde?», «La estoy corrigiendo, Lucinde»). En el
  consejo: Fadwa, Diron, Müller y Oraya se tutean con Alice; Shang y Sig la tratan de
  usted y ella los tutea. Doctor Morgan va sin marcas de género también en la
  narración de Alice: se repite «Morgan» o se rehace la frase («quien sale de nuestro
  punto ciego», «La otra persona lleva…»). El aliado que acude solo al consejo cambia
  según la partida: «la persona que tengo enfrente», «quien ha venido».
- Estilo del bloque 2 (Lenz): «el Memoriam», en masculino y ya en el glosario
  (`oficial`); los motes del Reinegger, «Seda Roja» y «Gafas Azules» (`aprobado`);
  «tie clip», «el pasador» y «el león»; «pouch», «bolsita» (de Thomas), y «packet»,
  «papelina» (las dosis de la calle); «ledger», «libro»; «account string», «cadena de
  cuenta»; «guarantor», «avalista» («BERLÍN NECESITA NUEVO AVALISTA. NOMBRE: _»);
  «runner», «mensajero»; «dead drop», «buzón muerto»; «probate», «herencias»; «shell
  companies», «empresas pantalla»; «night-side», «del lado nocturno»; «the Channel»,
  «el Canal»; «kiosk», «quiosco»; «Kindred tourists», «turistas Vástagos»;
  «cremulator», «cremulador»; «Columbo», «Colombo». «Herr Geheimdienst», «Frau
  Krüger», «Hertha», «S-Bahn», «U-Bahn» y «Benirràs» se dejan. Opciones:
  `[ALCANCE LEJANO]` y `[NEBLINA]`.
- Estilo de los bloques 3 y 4 (Alice): «hooked blade», «hoja ganchuda»; «kill box»,
  «la ratonera»; «the tell» de Juan, «el aviso»; «sedan», «sedán»; «courier slip»,
  «resguardo de mensajería»; «body camera», «cámara corporal»; «rally point», «punto
  de reunión»; «aegis», «égida»; «remain available for review», «permanecer a
  disposición para el examen» (como «examine su trabajo» en `DTA3-P1-1`); «the winter
  safehouse», «el piso franco de invierno»; «boss», dicho ya de Alice, «la jefa»;
  «sunshine», «encanto» (como en el acto 2); «colours», «colores»; «crew», «banda» o
  «los míos»; «brewers», «los cerveceros» (los de la fábrica de los Zahir-Kara);
  «made», «fichados»; «lower routes», «las rutas de abajo»; «museum marker», «la ficha
  del museo»; «leverage», «una baza»; «dirt», «trapos sucios»; «stash houses»,
  «zulos»; «bounties», «recompensas»; «burner», aquí, «móvil de prepago». Opciones:
  `[FORTALEZA]`, `[COMPELER]` y, de la Bestia, «ÚSALOS.».
- Dudas de los bloques 2 a 4, aprobadas todas por el usuario el 17-12-2026: «Seda
  Roja» y «Gafas Azules»; «avalista»; «papelina» y «bolsita»; «en vena» por «in my
  veins» en la línea de siete renglones de `DTA3-P2-5`; el usted de Alice a Lucinde
  cuando la desafía (se descartó que la tuteara desde «La estoy corrigiendo», aunque
  Lucinde le conteste «Ahora suenas igual que Étienne»); «la ratonera»; «hoja
  ganchuda»; «la jefa»; «los cerveceros»; «la ficha del museo»; «esa puta de Lucinde»
  (that whore Lucinde); «me colgaste una diablerie»; «zulos»; «O con expurgarlos»
  por «Or to curate them»; «El puto Colombo»; «encanto» (sunshine); y el usted de
  Hacène a Lucinde. El usted de Alice a Lucinde dura hasta el final de `DTA3-P5-4`
  (ver más abajo).
- **Alice y Lucinde, decisión del usuario del 18-12-2026**: Alice la trata de usted,
  la llame como la llame y aun peleando con ella, hasta sus últimas palabras antes de
  la ejecución, al final de `DTA3-P5-4`. Ahí rompe a tutearla, para que el cambio
  golpee: «No. Fuck you.» es «No. Que te jodan.», y lo que sigue en esa rama va de tú
  («No tienes derecho a esto», «Querías a Diron»). Esa respuesta es una de cuatro
  ramas paralelas con las que acaba la escena; en la otra en que Alice se dirige a
  Lucinde («Tell her what was yours») rompe igual: «Tú lo empezaste. Bien. Me
  empujaste a Berlín…». Las otras dos no llevan tratamiento. Desde ahí Alice tutea a
  Lucinde en todo lo que queda, finales incluidos (el juego no guarda qué rama se
  eligió). Primero se probó el corte en la sentencia de `DTA3-P3-2` y el usuario lo
  descartó: todo lo anterior al «Fuck you» sigue de usted.
- El usuario jugó los bloques 1 a 4 y los aprobó sin correcciones (17-12-2026).
- **Bloques 5 y 6 hechos** el 18-12-2026: bloque 5, `DTA3-P4-1` y `P4-2` (537
  cadenas); bloque 6, `DTA3-P5-1` a `P5-4` (610 distintas; `P5-2` y `P5-3` son
  idénticas y van ensambladas por `id`). `tools.validar` sin errores, ruff y pytest en
  verde (190 tests), juego construido. Hubo que apretar 11 líneas que pasaban de cuatro
  renglones (7 en el bloque 5 y 4 en `DTA3-P5-4`), sin quitar contenido. Falta que el
  usuario los juegue.
- Tratamiento en el bloque 5 (Lenz): tú mutuo con Sig, Shang, Ralle y el Chico sin
  hogar («el chaval de Kotti», «el crío»); Thomas, en el Memoriam de `DTA3-P4-1`, lo
  tutea y lo llama «Lorenz» (Lorenz von Falkenberg, sin traducir); Sang y Lenz se
  tutean en la visión de `DTA3-P4-2`, y su <i>bảo bối</i> se deja.
- Estilo del bloque 5: «Clan de la Noche» (Night Clan, de los manuales; en el
  glosario) y «las Sombras» (the Shadows, `aprobado`); «King in exile», «Rey en el
  exilio»; «black vein», «veta negra», como las «vetas negras» del diabolista en los
  manuales; «The mark of the spirit-thief», «La marca del ladrón de espíritus»;
  «line», «raya»; «tabs», «pastis»; «pouch», «bolsita»; «burner», «móvil de prepago»;
  «runner», «mensajero», y «courier», «correo»; «sweep», «batida»; «city watch»,
  «guardia urbana»; «western lines», «líneas del oeste»; «intercepts», «escuchas»;
  «the hook», «el anzuelo»; «doorway», «portal»; «the Mandate play», «la jugada del
  Mandato»; «junkie», «yonqui»; «my old man», «mi viejo»; «cat's out of the bag», «se
  descubre el pastel»; «one thousand miles», «mil kilómetros». «La Belle», <i>Life</i>
  y «El Párrafo 175» van así. Erratas del original: «Less sweat» es «Menos dulce» y
  «trance of the beer», «rastro». «elder brother» lleva `sin_glosario`. «One of the new
  arrivals» es «Alguien de los recién llegados», sin género. Onomatopeyas: «Bum-bum»,
  «Palmada», «CRAC». Opciones de la visión: «Resiste. Que mande tu propia mente.»,
  «Ríndete. Deja que te hunda.», «Ánclate. Aférrate a un punto fijo.», «Métete el
  chute.», «Súmate al sueño.», «Sal por la tangente.», «Córtalo en seco.» y, de la
  Bestia, «MUERDE.».
- Tratamiento en el bloque 6: en `DTA3-P5-1` narra Lucinde (femenino), que tutea a
  Thomas, y él la trata de usted («Envíeme a Berlín»). En `P5-2` a `P5-4` narra Alice:
  el mensajero de la Rosa Negra la tutea y ella a él; Tamamo y Alice se tutean; Diron
  tutea a Lucinde («Bienvenida, Su Puta Alteza», «zorra sádica»); Alice trata de
  usted a Lucinde («Pare. Por favor.», «Usted preparó el terreno») hasta sus últimas
  palabras, donde rompe a tutearla («No. Que te jodan.», «Tú lo empezaste.»);
  Sig sigue de usted aunque la llame «Alice» («Alice, escuche…») y ella le contesta
  de tú; Müller y Alice, de tú; Morgan trata de usted a Lucinde; Lenz la tutea por el
  altavoz. Doctor Morgan sigue sin marcas de género en toda la pelea.
- Estilo del bloque 6: «opera glasses», «gemelos de teatro»; «box», «palco»; «the
  house», «la sala»; «usher», «acomodador»; «pink scarf», «chal rosa» (es la misma
  ghoul de Étienne del prólogo, donde el original dice «pink shawl»); «herd», «rebaño»; «stronghold», «bastión»;
  «service road», «vía de servicio»; «route board», «tablero de rutas»; «ferrule» y
  «catch» del paraguas, «contera» y «cierre»; «rapier», «estoque», y su «guard»,
  «guarnición»; «the hook», aquí, «el gancho» (de la hoja ganchuda); «the tell», «el
  aviso»; «walking wounded», «heridos que pueden andar»; «triage», «triaje»; «the
  sweep», «la batida»; «stock», «el género»; «Blood slave», «esclavo de Sangre»;
  «empty chairs», «sillas vacías»; «Enough», «Basta». «Wedding», «Moabit», «Seestraße»
  y «Kotti» se dejan. Poder: `[RESILIENCIA]`. Opciones de la Bestia: «DESTRUYE A
  TAMAMO.», «DESTRUYE A LOS ESCOLTAS.» y «CEDE EL CONTROL.». La frase de Oraya, «dónde
  estarías cuando cayera la torre».
- En `DTA3-P5-4` el traidor del museo cambia según la partida (Müller, Sig o nadie), y
  Lenz interrumpe la ejecución por un altavoz: ahí acaba el bloque 6 y empieza la
  alternancia Lenz/Alice del bloque 7.
- Dudas de los bloques 5 y 6, resueltas por el usuario el 18-12-2026. Aprobadas: «las
  Sombras»; «La marca del ladrón de espíritus»; «guardia urbana»; «el anzuelo»;
  «pastis»; «El Párrafo 175»; «Súmate al sueño.»; el tuteo de Thomas a Giorgiana de
  Vries; «Alguien de los recién llegados»; «Menos dulce» por la errata «Less sweat»;
  «Su Puta Alteza»; «tablero de rutas»; y «Lorenz» sin traducir. Corregidas: «pañuelo
  rosa» pasa a «chal rosa», porque es la misma escena y la misma mujer del prólogo (una
  escena que vuelve desde otro narrador lleva las palabras de la primera vez); y
  «Váyase a la mierda» pasa a «Que te jodan», donde Alice empieza a tutear a Lucinde.
- **Bloques 7 y 8 hechos** el 18-12-2026: bloque 7, `DTA3-P5-5` a `P5-11` (667
  cadenas); bloque 8, los cinco finales (636; `DTENDINGNEUTRALA` y `B` comparten 111 y
  van ensambladas por `id`). `tools.validar` sin errores y sin cadenas pendientes, ruff
  y pytest en verde (192 tests), juego construido. Hubo que apretar 11 líneas que
  pasaban de cuatro renglones (6 en el bloque 7 y 5 en los finales), sin quitar
  contenido. Falta que el usuario los juegue.
- Tratamiento en el bloque 7: Lenz y Lucinde se tutean; ella lo llama «Crepuscular» y
  «sangre débil». Sig y Müller tratan de usted a Lucinde («¿Lo quiere a él
  negociando?»). Alice, en las escenas pares, ya tutea a Lucinde («Me preguntaste cómo
  me ocuparía de Diron») y habla de vosotros a Lenz y a ella juntos («Berlín no es
  vuestro para negociarlo»). En `DTA3-P5-5` Lenz habla un rato con la voz de Thomas:
  registro formal, pero de tú («<i>le diste instrucciones</i>»). Morgan sigue sin
  marcas de género («Ni Juan ni Morgan reciben una orden», «Lenz ve acercarse a
  Morgan»). Tres líneas de `DTA3-P5-5` traen mal la etiqueta de hablante en el
  original y se traducen como lo que son, frases de Lucinde.
- Estilo del bloque 7: «check-in», «llamada de control»; los botones «RELEASE» y
  «SEND», «LIBERAR» y «ENVIAR», y «release screen», «pantalla de envío»; «the
  package», «el paquete»; «anonymous hunter intake», «ventanilla anónima de
  cazadores»; «goes dark», «enmudece»; «dealers», «camellos» en boca de Lenz y
  «traficantes» en la de Lucinde; «stock» y «product», «género»; «handoff», «enlace»
  (el contacto) o «entrega» (la cita); «jars», «tarros»; «corners», «esquinas»;
  «Wholesale», «Al por mayor»; «Team Lenz», «Equipo Lenz»; «trip-sitter»,
  «acompañante de viajes titulado»; «the Institute», «el Instituto»; «warlock» en
  minúscula, «brujo»; «weaning process», «proceso de destete»; «staked», «estacada»,
  y «stake her», «estacarla»; «lieutenant», «lugarteniente»; «bi-monthly», «cada
  quince días»; «addendum», «<i>adenda</i>»; «sob story», «historia lacrimógena»;
  «review», «examen», como en el resto del acto («No habrá examen»). «Käpt’n
  Offensichtlich» se deja. «My patience is wearing thin, thin-blood» es «Mi paciencia
  se debilita, sangre débil». «Final Death» con mayúscula es «Muerte Definitiva».
- Despedida de `DTA3-P5-10` (narra Alice): «Te dije que no te necesitaba.», «Quería
  volver.», «De haber sido tú, yo habría hecho lo mismo.», «Intenta al menos aguantar
  hasta que yo despierte del letargo.» y «Cuando me encuentres, cuéntame lo que me he
  perdido.»; las dos últimas vuelven en cursiva como recuerdo de Lenz en los finales
  y llevan las mismas palabras. «Buenas noches, Lenz.» y «Noches, Alice.».
- Tratamiento en los finales: Lenz tutea a todos (Yaşar, Shang, Fadwa, Tuyet, Sofia,
  Lucinde por teléfono) y habla a la Capilla de vosotros («¿Y qué necesitáis de mí?»).
  Ldescu, que en el acto 2 lo tuteaba, lo trata ahora de usted («Herr Lenz. Berlín
  habla de usted con sorprendente frecuencia»); Sofia, nueva Regente, lo tutea («Seré
  breve, Lenz»). En `DTENDINGPOSITIVE1` Alice tutea a Lucinde («Tu versión.», «El
  resto es tuyo.») y Juan sigue tuteando a Alice. Tuyet va sin marcas aunque el
  original diga «she» («Vienen a la vez», «se va derecho a las hojas de ruta», «aquí
  cada cual va de víctima»). La carta de Jennifer Stone trata de usted a Lenz
  («Estimado señor von Falkenberg:»).
- Los dos finales neutrales comparten el texto que habla del ghoul de la Capilla y de
  su amo, que en uno es Ldescu y en el otro Sofia: va sin género («su <i>Regente</i>»,
  «Lo que hagan con él cuando vuelva», «a quien regenta a los Tremere», «Mi visita se
  va»).
- Estilo de los finales: «stool», «taburete», y «Sig’s chair», «la silla de Sig»;
  «ledgers», «los libros»; «route sheets», «hojas de ruta»; «allotment», «cupo»;
  «warded storage», «almacenaje protegido», y «wards», «protecciones»; «lab
  screening» y «assay», «análisis» y «ensayo»; «delivery windows», «ventanas de
  entrega», y «pickup window», «ventana de recogida»; «manifests», «manifiestos»;
  «provenance», «procedencia»; «satchel», «cartera»; «service run», «tramo de
  servicio»; «steel partition», «tabique de acero»; «utility people», «los de
  suministros»; «crossing», «cruce»; «toll», «peaje»; «turf», «territorio»; «the
  completed record», «el acta»; «settlement», «acuerdo»; «patron», «patrón»; «staves»,
  «pentagramas» (en boca de Lenz, «juego de rayas»); «bars», «compases». «Warlocks»
  es «Brujos» (glosario). <i>Dreckapotheker</i>, «S-Bahn», «Frau Gertrude» y «Jennifer
  Stone» se dejan; «the Pergamon» es «el Pérgamo» y, en la invitación, «Museo de
  Pérgamo». «Salle d’Horloge» lleva la forma del prólogo, «Salle de l’Horloge». «<i>Je
  m’achève</i>. Me acabo.», como en el prólogo. Opciones: «Prueba A.», «Prueba B.» y
  «Nada más que alegar.»; «Entrégate al sueño.» y «Vete a descansar.»; «Sal con tu
  no-vida.»; «Lee lo escrito.».
- Dudas de los bloques 7 y 8, aprobadas todas por el usuario el 18-12-2026 (falta que
  los juegue):
  «llamada de control»; «LIBERAR» y «ENVIAR»; «estacada» y «estacarla»; «proceso de
  destete»; «Equipo Lenz»; «acompañante de viajes titulado»; «Mi paciencia se
  debilita, sangre débil»; el usted de Ldescu a Lenz en el final; el tuteo de Sofia y
  Lenz; «su <i>Regente</i>» por «his master»; «el Pérgamo»; «cupo»; «el acta»; «En el
  quinto se acabó a sí mismo»; «Se piró a París, joder»; «Hazle sitio.» (Scoot over) y
  «Ponlo en la mesa.» (Put him down, la foto de Sang); y «Lee lo escrito.».
- Correcciones del 18-12-2026, con el usuario jugando los bloques 5 y 6 (construidas
  ese mismo día, cuando ya había terminado de jugar): en `DTA3-P4-1`, el mensaje cortado pasa de «hay una mujer de
  rojo esta» a «hay una mujer de rojo que está…» (el original no lleva puntos
  suspensivos, pero sin ellos no se entendía que la frase queda a medias); en
  `DTA3-P5-4`, «Las criaturas desdichadas que invoques cuando necesitas» pasa a «Sean
  cuales sean las criaturas desdichadas que invocas cuando necesitas»; y la página en
  blanco de la ficha de Juan Rojas, que es una errata de datos del original (ver «Ficha
  del diario»), se corrige con `tools/arreglos.py` (con sus tests; 198 en total).
  Sin aclarar: en esa misma captura «Lucinde» sale dos veces en la lista de personajes;
  no depende de la traducción (el título no cambia y las fichas se desbloquean por
  puntero).

Registro de la fase 5, con el plan que el usuario aprobó el 17-11-2026 (donde dice que
falta jugar algún bloque, ya está jugado):

- 11 bloques: 1) P1 + P2 + `DTA2-PL*` + `PL-FINAL*` + `DTA2-PLOTPL1` a `11`; 2) P3;
  3) P4; 4) P5; 5) P6; 6) P7; 7) P9 + P10-1 a 6; 8) P10-7 a 19; 9) P12 + P14 +
  `DTA2-PLOTPL12` a `19`; 10) P15; 11) P16. No existen las partes 8, 11 y 13.
- **Bloque 1 hecho**: 8 escenas de historia y 42 de juego político, 1.149
  cadenas; `tools.validar` sin errores, ruff y pytest en verde, juego construido (incluye
  «Ni rastro de Ida» en `DTA1-P9-6H`). El usuario aprobó sus dudas el 17-11-2026.
- **Bloques 2 y 3 hechos**: P3 (11 escenas, 915 cadenas) y P4 (4 escenas, 654
  cadenas); `tools.validar` sin errores, ruff y pytest en verde, juego construido el
  17-11-2026. El usuario jugó y aprobó los bloques 1 a 3 ese mismo día.
- **Bloques 4, 5 y 6 hechos**: P5 (5 escenas, 607 cadenas), P6 (5 escenas,
  769) y P7 (6 escenas, 951); `tools.validar` sin errores, ruff y pytest en verde.
- **Bloques 7, 8 y 9 hechos** el 28-11-2026: bloque 7, P9 y P10-1 a 6 (6
  escenas, 560 cadenas); bloque 8, P10-7 a 19 (12 escenas, 797); bloque 9, P12, P14 y las
  30 escenas de `DTA2-PLOTPL12` a `19` (37 escenas, 520). `tools.validar` sin errores,
  ruff y pytest en verde, juego construido.
- **Bloques 10 y 11 hechos** el 16-12-2026: bloque 10, P15 (2 escenas, 734
  cadenas, casi todas compartidas); bloque 11, P16 (6 escenas, 560). `tools.validar` sin
  errores, ruff y pytest en verde, juego construido. Con ellos el acto 2 no tiene ninguna
  cadena sin traducir. Quedan 4.500 cadenas (acto 3 y finales, la fase 6).
- **Correcciones del 16-12-2026**, con el usuario jugando los bloques 5 y 6:
  etiquetas del menú de opciones; dos retoques de `DTA2-P6-1` («Se aferra, cual criatura
  patética…», «No es… escucha…»); y, tras ver cortadas dos líneas de `DTA2-P7-2`, la
  medición del cuadro de diálogo por ancho real. Con ella no cabían 49 líneas ya
  traducidas (41 de diálogo, de los actos 0 a 2 y de una escena de alimentación, y 8 de
  la ventana de misión): todas apretadas sin quitar contenido. `tools.validar` sin
  errores, 182 tests en verde, juego construido.
- Con la medida real, 30 originales en inglés de lo ya traducido pasan de cuatro
  renglones (se cortan también en inglés) y 18 del acto 3; la traducción los aprieta.
- La familia `DTA2-PLOTPL12` a `19` son 30 escenas, no 8: cada misión tiene sus desenlaces
  (`12A`/`12B`, `14A`/`14CB`/`14LB`, `16A1`/`A2`/`B1`/`B2`, `19-1`, `19-1A`…), con una
  línea y el botón «Confirmar». No existen `DTA2-P10-5` ni `DTA2-P10-14`.
- Las `PL-FINAL*` («Toma de…») van en esta fase: se juegan en el mapa durante el acto 2
  (`DTA2-P4-1` ya lee la variable `Districts` que ponen).
- Variantes H y HL solo en la parte 1. Rutas alternativas sin sufijo, con texto compartido:
  P3 (ruta de Cuervo 2 a 6, ruta de Ldescu 7 a 11), P10-1/2, 3/4, 7/8, 11/12 y 17/18,
  P12-1/2, P14-2/3, P15-1/2 y P16-2/3. `tools.validar` exige ya la misma traducción entre
  dos escenas de una parte que comparten 15 cadenas o más.
- Las escenas de juego político no salen en el cuadro de diálogo sino en la ventana de
  misión del mapa (`InfluenceMapScreen/MissionPopupScreen/Body/LineText`, cuyo texto de
  relleno repite dos veces un párrafo de `DTA2-PLOTPL8`). Las líneas de `DTA2-PLOTPL*`
  ocupan hasta 6 renglones de 76 en el original y la traducción no pasa de ahí
  (`tools.validar`: «no cabe en la ventana de misión»); **falta medir esa ventana en el
  juego** para cambiar esa regla provisional por la medida real. Leído en los archivos
  el 17-12-2026, sin comprobar en el juego: el recuadro de `LineText` mide 520 por 258
  unidades, con letra de cuerpo 24,7, justificada y centrada en vertical.
- Líneas de diálogo cuyo original pasa de cuatro renglones y hay que apretar al traducir:
  en el acto 3, nueve, de ellas una de siete renglones en `DTA3-P2-5`. Las del acto 2 ya
  están apretadas: las dos de la parte 4 (tras verlas cortadas el usuario), la que
  comparten `DTA2-P15-1` y `2` y la del bombero en `DTA2-P16-2`, cuya última frase repite
  el original en la línea siguiente y se traduce solo allí.
- Donde una línea de `DTA2-PLOTPL*` repite el texto de su misión (4 y 9, y de 12 a 19), se
  parte de la traducción de la misión; si esta ocupa más renglones, se aprieta la línea.
- Tratamientos aprobados, en `personajes.csv`: Diron tutea y la tutean; Hacène y Alice, de
  usted; Tuyet y Alice, de tú; Sig trata de usted a Alice y ella lo tutea; Eberle y Alice,
  de usted. La placa «Madam Danielle Diron» se deja como está.
- Términos: entran en el glosario Racionalizar, Resiliencia, Carne Pétrea, Taumaturgo, Casa
  Tremere, el Abismo (manuales) e Implantar Sugestión, Sabor del Dominador, Ventrue Libre,
  Señor de la Guerra y Anima Visus (aprobados). «Cammy» ya era «Cami» (manual). Decididos
  por el usuario el 17-11-2026: «Instituto de Cenizas» (Cinder Institute, forma del
  manual), «Bruto» (Brutus, alias de Étienne; cambiado también en `DTA1-P2-7` y `8`) y
  «los de sangre plena» (full-bloods).
- Estilo de los bloques 2 y 3: Ldescu y Alice siguen de usted, y él la llama «niña»
  (Child); Ldescu y Cuervo tutean a Lenz («pequeño alquimista»); Thomas tutea a Diron y a
  Lenz, y Alice tutea al guardaespaldas de Thomas, que la trata de usted. El juego de
  «I»/«We» entre Lenz y Alice (`DTA2-P3-1`) va con «tengo»/«tenemos». «Sacrificial lamb»
  es «cordero sacrificial» y el insulto de Cuervo, «zorrita avariciosa»; las dos frases
  vuelven como recuerdo en `DTA2-P4-1` y `DTA2-P4-4`. La frase que da título al juego es
  «Juramentos rotos, cenizas a tu paso». El «dais» del Nido es «el estrado» y el «cravat»
  de Thomas, «pañuelo». Opciones de la Bestia: «CEDE EL CONTROL.», «CEDE.», «LUCHA.»,
  «TOMA LO QUE ES MÍO.».
- Dudas de los bloques 2 y 3, aprobadas por el usuario el 17-11-2026: «el Nido» como
  forma corta de Nido del Cuervo (en el glosario como `aprobado`), el usted de Alice a
  Ldescu en plena pelea («¡¿Qué ha hecho?!», frente al «¡¿Qué has hecho?!» que le dice a
  Cuervo), el tuteo de Alice al guardaespaldas y «estrado», «pañuelo» y «pijo estirado».
- Estilo de los bloques 4 a 6. Tratamiento: la Chica del Späti, el Camello de Kotti y los
  sangre débil de la okupa se tutean con Lenz; los ghouls de Thomas y el Conserje tratan
  de usted a Lenz («señor») y él los tutea; Alice habla a los de la okupa de vosotros y
  tutea a Ida allí; Sofia y Madame Kiez siguen de usted con Alice aunque la llamen
  «Alice», y Madame Kiez le dice «querida» (darling); Alice tutea a Shang. El «mate» del
  camello y el «man» de Lenz son «tío». En la narración el vendedor de Kotti es «el
  camello», en minúscula; «el Camello» con mayúscula sigue siendo Sig.
- Más estilo de los bloques 4 a 6: «floor-crawler» es «arrastrado»; «rebar», «barra de
  ferralla» y luego «la barra»; «brewery», «fábrica de cerveza»; «premium», «de primera»;
  «no strings», «sin ataduras»; «Tower suit», «un traje de la Torre»; «Vitae MSG», «GMS
  Vitae» (glosario). «Diablerised» es «diabolizó» (verbo de los manuales). Las opciones
  de resonancia van como las de poder: `[MELANCÓLICA]`, `[FLEMÁTICA]`. Poderes nuevos:
  `[NUBLAR LA MEMORIA]`, `[SABOR DEL DOMINADOR]`, `[IMPLANTAR SUGESTIÓN]`. Opciones de la
  Bestia: «¡HAZLO PEDAZOS! ¡DESTRÚYELO, JODER!», «VE. AL. HOTEL.», «DESGARRA Y
  DESTROZA», «A POR LA GARGANTA.». El credo de los Buscacenizas, «Nunca niegues la Ceniza
  a quien desee probarla». El juego de «cold turkey» (`DTA2-P5-4`) va con la expresión
  española: «todos los pelos de punta: el mono a pelo»; un juego de palabras que solo
  existe en inglés se lleva a la jerga española equivalente, sin glosar el inglés. Donde
  el original cuenta palabras se ajusta la cuenta al español («…gracias.» es «esa
  palabra»).
- Dudas de los bloques 4 a 6, aprobadas por el usuario el 18-11-2026: «Alguacil» (Reeve)
  y «Sangre de los Reyes» (Blood of Kings), ya `aprobado` en el glosario; la etiqueta
  CAMELLO del vendedor de Kotti frente a «el Camello» (Sig); `[MELANCÓLICA]` y
  `[FLEMÁTICA]`; «querida» para el «darling» de Madame Kiez; «arrastrado»; «diabolizó»;
  «aguzando su rencor» (`DTA2-P4-1`). El juego de «cold turkey» no le convenció como «el
  “pavo frío” de los ingleses» y aprobó «el mono a pelo». Falta que juegue los bloques
  4 a 6.
- **Parche 26779970 aplicado el 28-11-2026**: respaldo renovado, esquemas
  corregidos, 39 traducciones huérfanas quitadas y 65 cadenas nuevas traducidas en lo ya
  hecho. Cambia texto de los bloques 5 y 6 (partes 6 y 7), que el usuario aún no había
  jugado, dos líneas de Oraya en `DTA1-P3-11` y una opción de `DTL-FEEDINGBOAT`. De las
  escenas sin traducir cambian `DTA2-P10-9`, `DTA3-P2-3` y `DTA3-P5-8`; las líneas largas
  por apretar siguen siendo las mismas. `tools.validar` sin errores, ruff y pytest en
  verde, juego construido.
- Estilo de lo traducido con el parche: «leverage» con Kiez es «una baza»; el «boat» de
  Müller, «barco»; la sangre de Läuschen pasa a ser «de cordero»; la opción de prueba
  «Check the Gossip Mission.» es «Comprueba la misión del rumor.»; en `DTA2-P7-6` la
  errata «someone she wishes to call an ally», con el narrador ya en primera persona, es
  «a quien deseo llamar aliada»; la réplica de Alice a Ida, «¿Que me atragante? Vosotros
  ya os estáis ahogando.». Nombres de misión nuevos: «Auditorio de la Ópera», «Gran
  Escalera de la Ópera», «Azotea de la Ópera, parte 1», «Trayecto en coche» y «Toma de X».
- Dudas del parche, aprobadas por el usuario el 28-11-2026: la réplica de Alice a Ida, la
  errata de `DTA2-P7-6`, los nombres de misión nuevos y «una baza».
- Tratamiento en los bloques 7 a 9: Thomas tutea a Lenz y Lenz a él; Ldescu trata de usted
  a Alice («Mi querida Alice») y tutea a Sofia y a Lenz; Alice no deja el usted con Ldescu
  ni al destruirlo; Sofia y Alice, de usted; Müller («Christian») y Alice, de tú; Tuyet y
  Alice, de tú, y Tuyet sigue sin marcas de género aunque el original mezcle «they» y
  «she»; May va en femenino donde el original dice «she»; Hacène tutea a Diron y trata de
  usted a Alice; Heribert la llama «Lytelton», de tú; Sig trata de usted a Alice («su
  señoría» por «her ladyship») y llama a Lenz «el chaval» (the kid).
- Estilo de los bloques 7 a 9: <i>Dreckapotheker</i> se deja y su glosa «filth pharmacist»
  es «boticario de la mugre»; el «pin» con vitae de Alice que lleva Lenz, «ampolla»
  (solo sale en tres líneas de `DTA2-P9-1`: es de vidrio y se rompe contra el precinto
  del vial para soltar la gota que despierta la fórmula; no es un alfiler); el
  «little bird» de Cuervo, «pajarito»; «warded» y «wards» de la Mansión, «protegida» y
  «protecciones», como en su misión; «associate», «asociado»; «burner» es «quemador» y
  «lighter», «mechero»; las «shards» de la Bestia ajena, «esquirlas»; «the pit» de arena,
  «el foso»; «jar» de Sig, «tarro»; «goons», «matones»; «fence», «perista»; «hawthorn
  spike», «púa de espino»; «the duelist», «el duelista»; «dead drop», «buzón muerto».
  Fórmula nueva en opción: `[SALSA PICANTE INFERNAL DE RED]`. Opciones de la Bestia:
  «INTENTA ESCUCHARLO.» y «LUCHA CON LA ESTACA.».
- Juegos de palabras de los bloques 7 a 9: «A for asshole» es «A de anormal»; el chiste de
  que a «ash» le pusieron una «e» para hacer «Ashe» es «le pusieron la mayúscula» (Ceniza
  frente a ceniza); «Run along» y «So I run along» son «Andando» y «Así que andando». Los
  crujidos y chasquidos se adaptan: «Ñic», «Chas», «Fuuush», «Clin, clin».
- Donde `tools.validar` pide un término del glosario que en la frase tiene su sentido
  corriente se declara `sin_glosario`: «lick» (las llamas lamen, lamer el cristal) y
  «herd» («herds me»). «hunting grounds» lleva la forma del glosario en singular.
- Dudas de los bloques 7 a 9, aprobadas por el usuario el 28-11-2026: «boticario de la
  mugre», «pajarito», «A de anormal», «le pusieron la mayúscula» y «su señoría». No le
  convencieron «alfiler» ni «Leal de todos modos»: aprobó «ampolla» (el término médico
  del recipiente sellado que se rompe) y «Y aun así, leal.». Falta que juegue los bloques
  4 a 9.
- Tratamiento en los bloques 10 y 11: Madame Kiez y Thomas, de usted mutuo también en
  plena bronca («Fuera. <i>Fuera</i> de mi casa.», «¡Grandísimo <i>hijo de puta</i>!»);
  Thomas tutea a Lenz y habla de vosotros a sus ghouls («Destruidlo todo»); Lenz lo tutea
  y lo llama «su señoría» (his lordship); Hacène, narrador de `DTA2-P16-1`, y Diron se
  tutean; Eberle y Alice, de usted, y bajo un poder él contesta en tono de parte
  («Negativo.»); Vika tutea a Alice; Alice y Thomas se tutean hasta el final.
- Estilo de los bloques 10 y 11. Thomas trata a Lenz como a un perro: «Quieto.»,
  «Siéntate.», «Buen chico», «chucho» (mutt), «chuchillo» (mongrel), «alquimista de
  compañía», «tu ama», «adiestrado». Los ghouls de Thomas en boca de Lenz son «los
  cachas», «el gorila rapado» y «el rompevajillas»; en boca de Alice, su «hound» es
  «sabueso», como el perro de Diron. «leech» es «sanguijuela»; «brothel-keeper»,
  «madama»; «flock» de Cuervo, «bandada»; «upstart», «advenediza»; «parlour trick»,
  «truco de salón»; «blood debt», «deuda de sangre»; «house-hunting», «buscando casa».
  La cama rota del Reinegger da «lamas» (slats), y el arma de Alice es «la lama» o «la
  madera». «The thing in the cellar» es «la cosa del sótano». En el final de Lenz
  (`DTA2-P16-6`), «keepsake» es «recuerdo personal»; «tie clip», «pasador de corbata»;
  «the special», «el especial»; «See to the mess.», «Ocúpate del estropicio.» (igual
  en `DTA2-P16-5`). Onomatopeyas: «Fuuum» (Whoomph) y «ÑIIIIIC» (CREEEEAK).
- Más de los bloques 10 y 11: la Sexta Tradición se cita con el texto del diario («Tienes
  prohibido destruir a otro de tu especie.»). «Obtenebration» es «Obtenebración» (forma
  de Chicago Nocturno, en el glosario). El «unbound» de la opción del tercer trago es
  «libre», la forma del glosario, aunque ahí hable del Vínculo. Opciones de la Bestia:
  «HAZLO PEDAZOS.», «DESTRÚYELO.» y «QUE SE ENCARGUE LA BESTIA.». Los tiempos siguen la
  norma del piloto: lo que Thomas ha hecho «esta semana» va en pretérito perfecto.
- Dudas de los bloques 10 y 11, aprobadas por el usuario el 16-12-2026 (falta que juegue
  los bloques 4 a 11): «libre» por el «unbound» del tercer trago, «su señoría» por «his lordship»
  (como el «her ladyship» de Sig), «cachas» por «meatheads» (en `DTA1-P9-1` Lenz decía
  «cabezas huecas» de otros), el insulto de Kiez «You absolute cunt!» como «¡Grandísimo
  <i>hijo de puta</i>!», «madama», «recuerdo personal» y «pasador de corbata», «la cosa
  del sótano», «Hazte un ovillo. Sobrevive.» por «Close in. Survive it.» y el usted de
  Kiez y Thomas en la pelea.
- Scripts auxiliares (fuera del repo): la limpieza de la carpeta temporal los borra de
  una sesión a otra, mapas incluidos; se rehacen cuando hacen falta. Rehechos el
  16-12-2026 (y están los mapas `b10_*.json` y `b11_*.json`): `compacto.py <carpeta>
  <escena>…` (vista del árbol de una escena, cada cadena una vez, en
  `<carpeta>/<escena>.c.txt`), `busca.py <regex>…` (cómo se tradujo ya un patrón) y
  `aplicar.py <mapa>…`, que monta los `.jsonl` desde mapas `{archivo: {id: español}}` o
  `{"archivos": […], "cadenas": {…}}` para rutas alternativas (un valor puede ser
  `{"es": …, "sin_glosario": […]}`) y quita huérfanas. Los scripts que escriben barras
  invertidas se crean con la herramienta de escritura, no con un heredoc. De esta
  sesión: `rects.py <archivo> <ruta>` (recuadros, componentes y cuerpo de letra de una
  pantalla), `genera_letras.py` (rehace `tools/letras.py` desde el TTF incrustado; usa
  Pillow, que ya viene con UnityPy) y `largas.py` (líneas que no caben, con su
  original y lo que sobra). Para un parche
  hubo además, y habrá que rehacerlos: `volcar.py` (estructura de un objeto, para deducir
  su formato), `comparar.py` y `verdif.py` (cadenas que un parche quita y añade),
  `contexto.py` y `arbol.py` (vecinos y árbol de una escena), `usos.py` (qué funciones
  de `GameAssembly.dll` usan un literal) y `otras_clases.py` (texto en clases sin
  esquema, por si un parche trae alguna nueva).
