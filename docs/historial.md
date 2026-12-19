# Historial del proyecto

Registro de cómo se hizo la traducción: los parches del juego, lo que se decidió en cada
bloque, las dudas que aprobó el usuario y las correcciones. No es norma: las reglas
vigentes están en `CLAUDE.md`, los términos en `traduccion/glosario.csv` y el tratamiento
de cada personaje en `traduccion/personajes.csv`. Sirve para saber por qué algo está como
está antes de tocarlo. Donde un registro dice que falta jugar un bloque, ya está jugado:
el usuario se pasó el juego entero mientras se traducía.

## Parches del juego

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

## Fase 3: puntos que quedaron por comprobar jugando

Puntos que quedaron por comprobar jugando. El usuario los dio todos por aprobados el
19-12-2026, porque se pasó el juego entero mientras se traducía; se quedan como
referencia hasta que la fase 7 reordene este documento:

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

## Fase 4: estilo aprobado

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

## Cierre de las fases 4 a 7

La fase 7 se cerró el 19-12-2026: hechos los seis bloques de la revisión global, con
todo revisado por el usuario en el juego (ver su registro).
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

## Registro de la fase 5

Plan aprobado el 17-11-2026.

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

## Registro de la fase 6

Plan aprobado el 17-12-2026.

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

## Registro de la fase 7

Plan aprobado el 19-12-2026.

- Criterio del usuario para toda la revisión: lo ya jugado y aprobado no se unifica ni se
  retoca por gusto. Solo se corrigen errores (una errata, una norma ortográfica, algo
  que no cabe, un término del glosario mal puesto), enseñados antes con su antes y su
  después. Dos traducciones válidas de una misma palabra o frase en sitios distintos se
  quedan como están.
- Inventario (sin cambios en los datos): 115 términos decididos, sin incoherencias; 13
  palabras corrientes con dos o tres formas (tejado y azotea de la Ópera, quemador,
  baza, encargo, cuadrilla, enviada, dosier, papelina, moqueta, punki, correo…), que el
  usuario deja como están; las frases repetidas con dos traducciones son ramas
  alternativas de una escena o momentos distintos, y también se quedan. «Vástago» va
  siempre con mayúscula, como manda el glosario. Las 27 filas del glosario que el texto
  no usa (términos de sistema de los manuales) se quedan.
- **Bloque 1 hecho** el 19-12-2026, 19 cadenas: 4 con tres puntos en vez de «…»
  (`DTA1-P8-3`, `DTA1-P9-1` dos y `DTA1-P9-3`); 7 con el punto antes de las comillas de
  cierre, que pasa detrás (las cuatro citas en francés de `DTA0-P3-4`, «Caliente» y
  «Frío» en `DTA1-P2-4` y una línea de `DTA1-P3-9`); la línea de `DTA2-P16-4` que
  empezaba en minúscula; «Salle de l’Horloge» en el nombre de la misión, como en el
  prólogo; y 6 textos de muestra de `interfaz/textos.jsonl` que copian una ficha y
  guardaban la redacción anterior a los ajustes de tamaño (la infusión colérica y su
  efecto, la ficha de los Zmey, una línea de diálogo, una etiqueta de hablante y una
  ficha de lugar). En el glosario, «Crow’s Nest» lleva ya el apóstrofo del juego: con el
  recto, la fila no vigilaba nada.
- Herramientas del bloque 1: `typography_errors` y `copy_errors` en `tools.validar`, con
  sus tests (208 en total). Los dos textos de relleno que siguen en inglés («Search...»,
  «Enter text...») no cuentan: son iguales que su original.
- **Bloque 2 (tratamiento y género), sin cambios**: 196 parejas de hablantes con marca
  de tú o de usted, 13 con las dos formas y todas explicadas por `personajes.csv` (un
  poder, una farsa, un «tú» impersonal o una frase dicha a otro personaje). Tuyet y
  Doctor Morgan, sin ninguna marca de género en las 120 cadenas que los nombran ni en
  sus fichas; ningún «elle».
- **Bloque 3 (erratas), sin cambios**: leídas las 3.737 palabras que salen una o dos
  veces y no están en los manuales, y pasados los barridos mecánicos (palabras dobles,
  signos sin pareja, espacios ante un signo, interrogativos sin tilde): ninguna errata.
  Lo que salta es voluntario: palabras cortadas («atmo… atmósfera»), repeticiones de
  Lenz («no no no») y el alemán y el francés que no se traducen.
- **Bloque 4 (opción «Diálogo y diario más grandes»), medido en los archivos**: la
  pantalla `DialogueHugeScreen` es, en cuerpos de letra, igual de alta y más ancha que
  la normal, así que lo que cabe en la normal cabe en ella y no hace falta otra
  comprobación. Línea: 1218 por 173 unidades con cuerpo 34 (35,8 cuerpos de ancho y
  5,09 de alto, frente a 32 y 5,2 de la normal). Opción (`ChoiceHugeButtonBase`): 1200
  unidades con cuerpo 34 (35,3 cuerpos frente a 32). Etiqueta de hablante: 1218 con
  cuerpo 40 (30 cuerpos frente a 16,7). El diario grande es `JournalScreenBIG`: los
  textos largos van en recuadros con desplazamiento, pero la ficha del personaje
  (`CharacterInfoText`) tiene el recuadro un 9 % más estrecho en cuerpos (400 unidades
  con cuerpo 27,5, frente a 350 con 22) y 6 fichas ocupan ahí un renglón más que el
  original. Sin ver en el juego.
- **Bloque 5 (imágenes) hecho** el 19-12-2026, construido y sin ver en el juego: los
  pies de las 56 polaroids con rótulo y los ocho rótulos de los cuatro esquemas de
  mando. El usuario eligió la letra del pie entre varias pruebas (Segoe Script más
  estrecha, más cursiva, con las mayúsculas más altas y trazo de rotulador) y pidió
  rehacer todas las polaroids con pie, también las que solo llevan un nombre, para
  que el trazo sea el mismo en todas. Los nombres propios no cambian; los demás pies
  salen de traducciones ya aprobadas («Portero del Namenslos», «Chica del Späti»,
  «Recepcionista de noche», «Miembro de los Zahir-Kara»…). «Thomas» va tachado, como
  en el original. Mandos: DIARIO, ELEGIR ENLACE, ELEGIR DIÁLOGO, OPCIONES,
  LABORATORIO, INVENTARIO, ACEPTAR y ATRÁS.
- Pendiente de que el usuario lo vea o lo decida, del bloque 5: los pies que no son
  un nombre ni una traducción literal («Conserje del hotel», «¿Proveedor de Ceniza?»,
  «¿Muñeca de sangre?», «Archivo», «Turistas», y «Cuervo» y «Martillo» entre comillas
  angulares); lo que el pie corrige del manuscrito original («Étienne» con tilde,
  «Madame Kiez», «Dr. Morgan» con punto, «Yaşar» con cedilla); «LABORATORIO» (el botón
  del juego dice «LAB.») y «ELEGIR ENLACE»; y que el juego cargue bien el
  `resources.assets` de 129 MB.
- Para la fase 8, pedido por el usuario el 19-12-2026: el instalador no debe depender de
  que la fuente manuscrita esté en el equipo de quien lo instala. El archivo de Segoe
  Script no se puede meter en el instalador ni en el repo: su licencia (la lleva dentro
  el propio `segoesc.ttf`) deja usarla para crear contenido y prohíbe cualquier otro
  uso, y el repo es público. Decisión del usuario (19-12-2026): se usa la Segoe Script
  que trae Windows (viene de serie desde Vista) y, por si faltara (jugando con Proton
  en Linux o en Steam Deck no está), el mod lleva Caveat como alternativa libre, que
  el usuario aprobó descargar del repositorio de Google Fonts. El instalador tiene que
  incluir `tools/fuentes/` con su `OFL.txt` (la licencia obliga a acompañarla).
- Corrección del 19-12-2026: el título de la ficha del bombero pasa de «Ebrele» a
  «Eberle». Es una errata del original (el objeto y la textura también se llaman
  `Ebrele…`); en los diálogos el original dice siempre «Eberle», y el pie de su foto
  también.
- Herramientas del bloque 5: `tools/imagenes.py` con sus tests (imágenes inventadas y
  la fuente que trae Pillow; 250 tests en total), `painter` y `font_notice` en
  `tools.construir` y `label_errors` en `tools.validar`. Un test sobre el juego real
  falla si un parche quita o renombra una textura con rótulo.
- **Bloque 6 (glosario, pendientes y este documento)**, el 19-12-2026. Glosario: 32
  filas `aprobado` para términos de ambientación que el texto ya usaba y no tenían
  fila (lugares de Berlín, el tarot, la Gran Guerra y la Guerra Fría, «Keeper», «the
  Lotus», «the Archive», «Mandate Malarkey», <i>Dreckapotheker</i>), con dos
  categorías nuevas, `historia` y `tarot`; ninguna traducción cambia y `tools.validar`
  sigue sin errores. Las decisiones de vocabulario corriente de cada bloque no pasan
  al glosario: se quedan en el registro, porque muchas dependen del contexto y el
  usuario no quiere que se unifiquen. `personajes.csv`: la nota de Volkhv decía «por
  decidir» y no habla con Alice en ninguna escena.
- «Lucinde» dos veces en el diario, mirado en los datos: su ficha tiene siete
  versiones. `DTA0-P2-2` pasa de la `P1` a la `P2` y `DTA3-P3-2`, de la `P2` a la
  `P3`. Los dos finales neutrales y el negativo bloquean la `P2`, que ya no está, y
  desbloquean la `P6` o la `P7`: la `P3` se queda en la lista junto a la nueva. El
  final positivo sí bloquea la `P3`. Cuadra si la captura del usuario era de después
  de su final (sin confirmar). Que una escena desbloquee dos veces la misma ficha no
  la duplica: pasa en 30 fichas de todo el juego y no se ven dobles.
- Etiquetas de leyenda de los avisos, medidas en los archivos (recuadros de 100 a 600
  unidades, cuerpo 20): 20 de las 22 ocupan los mismos renglones que su original o
  menos. Las otras dos son del tutorial del diario: «El diario tiene una página
  nueva» (dos renglones; el original, uno) y la del texto resaltado (tres; el
  original, dos). No se añade comprobación: la simulación no está calibrada en esa
  pantalla (da dos renglones a una etiqueta inglesa que el usuario vio en uno).
- **Revisión en el juego y cierre** (19-12-2026). Con la lista de pendientes delante,
  el usuario dijo «Todo revisado dentro del juego y bien»: las 56 polaroids y los
  cuatro esquemas de mando, la carga del `resources.assets` de 129 MB, las dos
  etiquetas del tutorial del diario y la ficha de personaje con «Diálogo y diario más
  grandes». Aprobó sustituir `CLAUDE.md` por el reordenado y pidió cerrar la fase. La
  ficha doble de Lucinde se queda como en el original: el arreglo se le ofreció y no
  lo pidió. La regla de la ventana de misión (los renglones del original, a 76
  caracteres) se queda como está: el juego político se jugó entero sin que nada se
  saliera. El README dice ya que todo el juego está traducido.
- Scripts auxiliares de la fase 7, en la carpeta temporal de la sesión (se pierden de una
  sesión a otra): `datos.py` (una fila por cadena, con su original; lo importan los
  demás), `busca.py`, `rinde.py` (formas españolas de un término, por acto),
  `repetidas.py` y `ecos.py` (frases repetidas con dos traducciones), `trato.py`
  (tú y usted por pareja de hablantes), `genero.py`, `orto.py`, `erratas.py`, `glos.py`,
  `texturas.py` y `hojas.py` (hojas de contacto de las texturas) `pantalla.py
  <archivo> <regex>` (recuadros y cuerpo de letra de una pantalla), `uso.py <regex>`
  (qué objetos usan una textura), `polaroids.py` (textura, fichas y títulos),
  `pinta_todo.py` (pinta todos los rótulos sobre los PNG exportados) y
  `construye_prueba.py` (construye en la carpeta temporal y saca hojas de las
  texturas pintadas, leídas de los archivos construidos), `eventos.py <ficha>` (qué
  escenas bloquean y desbloquean una ficha del diario), `fichas.py`, `candidatos.py`
  y `formas.py <término>…` (filas candidatas del glosario y cómo se tradujo cada
  aparición).

## Registro de la fase 8

Plan aprobado el 19-12-2026, con las once dudas resueltas como se recomendaba.

- Punto de partida comprobado: `buildid` 26779970 instalado, igual que el del respaldo;
  `main` limpio y al día; la CI del commit de la fase 7 pasó (los primeros tests de
  imágenes en Linux, sin el juego ni las fuentes de Windows).
- Seis bloques: 1) rutas y construcción segura; 2) el instalador en Python; 3)
  empaquetado; 4) GitHub Actions y licencias; 5) documentación; 6) publicación y cierre.
- Decisiones: instalador de consola con menú, en un solo `.exe` sin UPX; PyInstaller
  6.22.3 en `requirements-build.txt`; respaldo y estado en la carpeta del juego con los
  nombres de siempre; `tools.construir` usa el mismo camino seguro que el instalador;
  MIT para el código y CC BY-NC-SA 4.0 para la traducción; aviso legal con «sus
  respectivos titulares»; versión `1.0.0` y archivo `OathsAndAshes-ES-1.0.0.exe`; el
  `.exe` publicado lo construye GitHub Actions; sin firma de código; Linux y Steam Deck,
  «sin probar».
- Hallazgos del inventario: UnityPy arrastra `fmod.dll` (propietario; se excluye del
  `.exe`); el repo no tenía `LICENSE`; el Windows del usuario es Home y no tiene Windows
  Sandbox, así que la prueba sin Python necesita otro equipo u otra persona.
- **Bloque 1 hecho** el 19-12-2026. `tools/rutas.py` saca de la carpeta del juego todo
  lo que depende de ella (`game_paths`); `build` recibe el juego y ya no escribe en él;
  `install` construye en `.construyendo/`, apunta el estado y sustituye al final con
  `os.replace`; `restore_all` comprueba el hash de cada respaldo antes de tocar nada y
  repone del mismo modo. 11 tests nuevos (261 en total). Comprobado sobre el juego real:
  la construcción nueva tarda 57 s y deja los 18 archivos con los mismos hashes que la
  anterior (`.construido.json` idéntico byte a byte).
- Límite conocido del camino seguro: si una reconstrucción se corta justo durante la
  sustitución (unos milisegundos), los archivos aún sin sustituir son los de la
  construcción anterior y ya no constan en `.construido.json`. Volver a construir o
  restaurar lo arregla, porque los dos parten del respaldo verificado.
- **Bloque 2 hecho** el 19-12-2026: `tools/instalar.py` con 37 tests (298 en total).
  Busca el juego en su propia carpeta, en las bibliotecas de Steam (registro,
  `libraryfolders.vdf` y manifiesto) y, si no, lo pide; comprueba juego abierto,
  versión, permisos y espacio; instala con respaldo verificado y quita comprobando que
  el juego queda como el original. En el equipo del usuario encuentra el juego por las
  dos vías y da el estado «instalada»; instalar y quitar sobre el juego real quedan
  para la prueba del usuario.
- Respuestas del usuario el 19-12-2026: en los créditos figura como JGreywarden; el
  `.exe` se sube a VirusTotal antes de publicar.
- **Bloque 3 hecho** el 19-12-2026. PyInstaller 6.22.3 en `requirements-build.txt`;
  `tools/instalador.spec` da `dist/OathsAndAshes-ES-1.0.0.exe`, de 21,6 MB, en unos 35 s.
  La primera construcción no arrancaba: UnityPy importa `fmod_toolkit`, que carga
  `fmod.dll` nada más importarse, y la DLL (propietaria) no va dentro. Lo cazó la
  autocomprobación (`--comprobar`); se resuelve con `tools/sin_fmod.py`, que pone un
  módulo vacío en su lugar al arrancar el `.exe`. 302 tests en total.
- Pruebas del `.exe` (19-12-2026), sin tocar el juego real: en un juego de prueba
  montado en `build/` instaló en 78 s y dejó un `.construido.json` idéntico byte a byte
  al de `tools.construir` (los 18 archivos, iguales que los del juego real), con el
  respaldo creado y verificado; quitar tardó 4 s y dejó los 18 originales. Se negó con
  el mensaje correcto ante un archivo ajeno sin respaldo y ante otra versión del juego.
  La autocomprobación pasa sin Python en el `PATH` y arranca en unos 4 s.
- El usuario pidió el 19-12-2026 que el instalador lleve dentro todo lo que necesite de
  Python para funcionar en cualquier PC: es lo que hace el `.exe`.
- **Cambio a ventana** (19-12-2026). El usuario probó el `.exe` de consola sobre su
  juego (quitar y aplicar, sin incidencias; el estado quedó idéntico al de
  `tools.construir`) y pidió una interfaz con barra de progreso en vez de la terminal.
  El menú de consola se quita entero: `tools/ventana.py` (tkinter) enseña carpeta,
  estado, barra y mensaje, lanza cada acción en otro hilo y no se deja cerrar mientras
  trabaja. La construcción avisa de su avance (`tick` en `paint_file`, `build` e
  `install`): 96 pasos al instalar. El `.exe` pasa a 24,7 MB y ya no abre consola.
  316 tests. Probado con la ventana real y la construcción real en el juego de prueba:
  50 s, 96 pasos de 96, los 18 archivos idénticos a los del juego real, y quitar deja
  los 18 originales; el `.exe` nuevo abre su ventana, se cierra bien y pasa la
  autocomprobación sin Python en el `PATH`.
- El usuario preguntó si el instalador busca el juego solo: lo hace desde el bloque 2
  (su propia carpeta y después las bibliotecas de Steam).
- El usuario probó la ventana sobre su juego el 19-12-2026 (quitar, instalar, cerrar a
  mitad y juego abierto) y la dio por buena.
- **Bloque 4 hecho** el 19-12-2026. `LICENSE` (MIT, a nombre de JGreywarden) y
  `docs/aviso-legal.md` (aviso legal, CC BY-NC-SA 4.0 para la traducción y tabla de lo
  que lleva el instalador). `tools/licencias.py` genera `LICENCIAS.txt` al construir
  (150 KB: el aviso, la MIT, la OFL de Caveat, la licencia de Python y las de las 11
  librerías que van dentro) y la ventana gana el botón «Licencias», que lo abre.
  `.github/workflows/instalador.yml` construye el `.exe` como artefacto, con la
  autocomprobación sin Python (el paso está probado en local) y la procedencia
  firmada; queda por ver en GitHub, que exige subirlo. El `.exe` pesa 24,8 MB.
- README rehecho el 19-12-2026, a petición del usuario, antes del bloque 5: pensado
  para jugadores, con las instrucciones de instalar y quitar, el aviso de Windows, la
  tabla de problemas y las limitaciones conocidas, y una captura de la ventana. Con
  la captura delante se dio margen al botón «Elegir carpeta…», que quedaba justo.
- Bloques 1 a 4 integrados en `main` el 19-12-2026 (PR #10). En GitHub: los tests pasan
  en Linux (293, con 41 saltados: los del juego y los de la ventana, que no tiene
  pantalla) y el flujo `instalador` pasa entero en Windows (304 tests, con las ventanas
  incluidas; autocomprobación del `.exe` sin Python correcta; procedencia firmada;
  artefacto `OathsAndAshes-ES` de 24,4 MB). No se ha creado ninguna etiqueta ni versión.
- El usuario decidió el 19-12-2026 que para la prueba sin Python basta con la de
  GitHub. El bloque 5 se da por hecho con el README; queda el bloque 6, publicar.
- **Bloque 6, en curso** (19-12-2026). Etiqueta `v1.0.0` sobre `b8eba13`; su flujo
  construyó `OathsAndAshes-ES-1.0.0.exe` (24,8 MB, SHA-256 `4858dad2…a4f82c`), con la
  procedencia firmada y verificada con `gh attestation verify`. El usuario lo subió a
  VirusTotal (los navegadores de Claude no suben más de 10 MB): lo marcan 3 de 69
  motores (DeepInstinct, SecureAge y SentinelOne, los tres por heurística genérica) y
  no lo marcan Microsoft, Kaspersky, BitDefender ni ESET. El usuario decidió publicar
  así, explicándolo en las notas, sin firma ni cambios en el empaquetado. Creado el
  borrador de la versión en GitHub con el `.exe` y las notas.
- **Versión 1.0.0 publicada** el 19-12-2026 a las 18:17 UTC, con el sí expreso del
  usuario: <https://github.com/JGreywarden/vtm-oaths-and-ashes-es/releases/tag/v1.0.0>.
  Descargado el archivo público sin sesión: mismo SHA-256 que el del flujo y el de
  VirusTotal. El usuario no llegó a quitar e instalar con ese `.exe` exacto (lo abrió;
  el estado del juego era de antes de descargarlo) y decidió publicar igualmente: había
  probado el mismo código en el `.exe` construido en su equipo, que dejó los archivos
  idénticos a los de `tools.construir`.
- **Fase 8 cerrada** el 19-12-2026. Con ella están cerradas todas las fases.

## Versiones publicadas

| Versión | Fecha | Juego (`buildid`) | SHA-256 del `.exe` | Notas |
| --- | --- | --- | --- | --- |
| 1.0.0 | 19-12-2026 | 26779970 | `4858dad25f4eddd333067ea065be819de3d95d01b274685b45a9960ab6a4f82c` | Primera versión completa. VirusTotal: 3 de 69. |
