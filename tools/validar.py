"""comprobaciones sobre los datos de traduccion/ y listado de cadenas sin traducir."""

import csv
import re
import sys
import textwrap
import unicodedata
from collections.abc import Iterator
from itertools import combinations
from pathlib import Path

from tools.cadenas import ZERO_WIDTH
from tools.imagenes import label_errors, load_labels
from tools.letras import ADVANCES, DEFAULT
from tools.literales import MARKS
from tools.rutas import CHARACTERS, GLOSSARY, ORIGINALS, TRANSLATION
from tools.traducciones import jsonl_files, load_jsonl

TAG = re.compile(r"<[^<>]+>")
NEWLINE = re.compile(r"\r\n|\n")
ID = re.compile(r"[0-9a-f]{12}")
# escena con variante: con mano (h) o sin mano (hl); el grupo es el acto y la parte
VARIANT = re.compile(r"(.+-P\d+)-\d+HL?")
# escena de la historia, con o sin variante; el grupo es el acto y la parte
PART = re.compile(r"(.+-P\d+)-\d+(?:HL?)?")
# escena de final: su nombre no lleva parte, pero las cinco son salidas de un mismo tramo
ENDING = re.compile(r"DTEND\w+")
# escena de juego político: su línea sale en la ventana de misión del mapa, no en el cuadro
POLITICAL = re.compile(r"DTA\d+-PL|PL-FINAL")
# dos escenas de una parte que comparten al menos estas cadenas son rutas alternativas de
# un mismo tramo; por debajo, coinciden en frases sueltas que el contexto puede cambiar
TWIN_MIN = 15
COLUMNS = ["en", "es", "categoria", "estado", "notas"]
CHARACTER_COLUMNS = ["nombre", "hablante", "genero", "quien_es", "tratamiento", "notas"]
STATES = {"oficial", "aprobado", "propuesto", "pendiente"}
ENFORCED = {"oficial", "aprobado"}
INVISIBLE = ZERO_WIDTH
LETTER = re.compile(r"[^\W\d_]")
# en español el punto y la coma van después de las comillas de cierre, no antes
INSIDE_QUOTE = re.compile(r"[.,]»")
# un original que empieza así sigue una frase anterior: la minúscula inicial es correcta
CONTINUED = ("…", "...", "-", "—")
INTERFACE = "interfaz/"
# el cuadro de diálogo no desplaza el texto: caben cuatro líneas. su ancho va en cuerpos
# de letra: el recuadro mide 800 unidades y la letra 25 por el tamaño de texto de las
# opciones, 1,1. comprobado con capturas del juego: lo que cabe y lo que no coinciden
BOX_WIDTH = 800 / (25 * 1.1)
BOX_LINES = 4
# una opción va en una sola línea y la siguiente se dibuja justo debajo: si se parte, la
# pisa. medido en el juego, cabe un ancho de unos 56 caracteres contando cada mayúscula
# como 1,4, porque las etiquetas de poder en mayúsculas ocupan bastante más
OPTION_WIDTH = 56
CAPITAL = 1.4
# la etiqueta de hablante va en una línea encima del texto: si se parte, lo pisa. medido
# en el juego, 21 caracteres caben y 25 no; la etiqueta más larga del original tiene 22
SPEAKER_WIDTH = 22
SPEAKERS = "interfaz/hablantes.jsonl"
# el recuadro de una banda en el mapa de influencia no desplaza el texto: medido en el
# juego, caben 13 líneas de unos 50 caracteres, contando la línea en blanco entre párrafos
PANEL_WIDTH = 50
PANEL_LINES = 13
PANELS = "interfaz/influencia.jsonl"
# en el cuaderno del laboratorio la línea de efecto va en posición fija debajo de la ficha
# y las flechas, debajo del efecto: un texto que ocupa más líneas que el original pisa lo
# que tiene debajo. medido en el juego: unos 53 caracteres por línea y dos líneas de efecto
NOTEBOOK_WIDTH = 53
NOTEBOOK_LINES = 2
NOTEBOOK = "interfaz/alquimia.jsonl"
# archivos cuyas cadenas se muestran todas en el mismo sitio
CODE = "interfaz/codigo.jsonl"
MISSIONS = "interfaz/misiones.jsonl"

FILE_KINDS = {SPEAKERS: "hablante", PANELS: "panel", NOTEBOOK: "cuaderno"}
# la descripción de una misión de historia va centrada en un recuadro fijo de la pantalla
# «próxima misión»: lo que no cabe se sale por arriba, sobre el título, y por abajo, sobre
# el botón. medido en los archivos del juego y con una captura: el recuadro mide 500 por
# 150 unidades y la letra, 20 por el tamaño de texto de las opciones, 1,1. con ocho
# renglones, los del original más largo sin erratas, el primero llega justo al título
SCREEN_WIDTH = 500 / (20 * 1.1)
SCREEN_LINES = 8
# misión de historia; las de juego político (a1-pl3, plfinal…) van a otra ventana
STORY_MISSION = re.compile(r"A\d+-P\d+")
# en un aviso emergente con leyenda, la leyenda va en posición fija debajo del párrafo: si
# el párrafo ocupa más líneas que el original, la pisa. se compara con unos 74 caracteres
POPUP_WIDTH = 74
DESCRIPTION = re.compile(r"(.+)/Bg/Body/Description\d*/Text \(TMP\)")
LEGEND = re.compile(r"(.+)/Bg/Body/Text \(TMP\)")
# en el menú de opciones cada etiqueta va en un recuadro de una línea y la fila
# siguiente se dibuja justo debajo: si se parte, la pisa. medido en los archivos del
# juego y en una captura: el recuadro mide 150 unidades y caben unos 14 caracteres,
# los de la etiqueta más larga del original; el de las texturas mide el doble
SETTING = re.compile(r"SettingsScreen/Panel/Body/Settings/\w+Section/(\w+)[^/]*/Heading")
SETTING_WIDTH = 14
DOUBLE_SETTINGS = {"FullTexResolutionSetting"}
SETTING_WIDTHS = {"ajuste": SETTING_WIDTH, "ajuste doble": 2 * SETTING_WIDTH}

Term = tuple[str, re.Pattern, list[str]]


def load_glossary(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def glossary_errors(rows: list[dict]) -> list[str]:
    """filas mal formadas o repetidas; la fila 1 es la cabecera."""
    errors, seen = [], set()
    for number, row in enumerate(rows, start=2):
        if list(row) != COLUMNS or None in row.values():
            errors.append(f"glosario, fila {number}: número de columnas incorrecto")
        elif not row["en"] or not row["es"] or row["estado"] not in STATES:
            errors.append(f"glosario, fila {number}: término vacío o estado desconocido")
        elif row["en"] in seen:
            errors.append(f"glosario, fila {number}: término repetido ({row['en']})")
        seen.add(row.get("en"))
    return errors


def character_errors(rows: list[dict]) -> list[str]:
    """filas de personajes.csv con columnas de más o de menos, o repetidas.

    una coma sin comillas en las notas parte el campo y nadie lo ve hasta que se lee mal.
    """
    errors, seen = [], set()
    for number, row in enumerate(rows, start=2):
        if list(row) != CHARACTER_COLUMNS or None in row.values():
            errors.append(f"personajes, fila {number}: número de columnas incorrecto")
        elif row["nombre"] in seen:
            errors.append(f"personajes, fila {number}: personaje repetido ({row['nombre']})")
        seen.add(row.get("nombre"))
    return errors


def term_pattern(term: str) -> re.Pattern:
    """el término entero, con plural o posesivo; un término en mayúscula exige la mayúscula.

    una contracción no es el término: «haven’t» no contiene «haven».
    """
    body = re.escape(term)
    if term.startswith("the "):
        body = "[Tt]" + body[1:]
    flags = re.IGNORECASE if term == term.lower() else 0
    return re.compile(rf"\b{body}(?:e?s|['’]s)?\b(?!['’]\w)", flags)


def stem(form: str) -> str:
    """raíz aproximada, para aceptar género y número: abrazado, abrazada, abrazados."""
    form = re.sub(r"^(el|la|los|las) ", "", form.lower())
    root = form.rstrip("s").rstrip("aeo")
    return root if len(root) >= 4 else form


def plain(text: str) -> str:
    """minúsculas y sin tildes: el plural de «barón» es «barones» y pierde la suya."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def stems(forms: str) -> list[str]:
    """raíz sin tildes de cada forma aprobada de un término («a / b»)."""
    return [plain(stem(form)) for form in forms.split(" / ")]


def compile_terms(glossary: list[dict]) -> list[Term]:
    """solo obligan los términos ya decididos; los propuestos y pendientes aún no."""
    rows = [row for row in glossary if row["estado"] in ENFORCED]
    return [(r["en"], term_pattern(r["en"]), stems(r["es"])) for r in rows]


def missing_terms(en: str, es: str, terms: list[Term]) -> list[str]:
    """términos del glosario presentes en el original cuya forma aprobada falta."""
    lowered = plain(es)
    found = (t for t in terms if t[1].search(en))
    return [term for term, _pattern, stems in found if not any(s in lowered for s in stems)]


def same_tags(en: str, es: str) -> bool:
    return sorted(TAG.findall(en)) == sorted(TAG.findall(es))


def same_newlines(en: str, es: str) -> bool:
    return NEWLINE.findall(en) == NEWLINE.findall(es)


def edges(text: str) -> tuple[str, str]:
    """espacios y saltos del principio y del final, sin contar los caracteres invisibles."""
    text = text.replace(INVISIBLE, "")
    return text[: len(text) - len(text.lstrip())], text[len(text.rstrip()) :]


def clean_spacing(en: str, es: str) -> bool:
    """sin caracteres invisibles ni dobles espacios nuevos, y con los mismos bordes."""
    doubled = "  " in es and "  " not in en
    return INVISIBLE not in es and not doubled and edges(en) == edges(es)


def starts_lower(en: str, es: str) -> bool:
    """la traducción empieza en minúscula y su original, en mayúscula."""
    source = TAG.sub("", en).lstrip()
    first_en, first_es = LETTER.search(source), LETTER.search(TAG.sub("", es))
    if not first_en or not first_es or source.startswith(CONTINUED):
        return False
    return first_en[0].isupper() and first_es[0].islower()


def typography_errors(en: str, es: str) -> list[str]:
    """ortotipografía que se comprueba sola; un texto igual que su original no cuenta."""
    shown, errors = TAG.sub("", es), []
    if es == en:
        return errors
    if "..." in shown:
        errors.append("tres puntos en vez de puntos suspensivos (…)")
    if INSIDE_QUOTE.search(shown):
        errors.append("punto o coma antes de las comillas de cierre")
    if starts_lower(en, es):
        errors.append("empieza en minúscula y el original, en mayúscula")
    return errors


def text_width(text: str) -> float:
    """ancho de un texto en cuerpos de letra, con los avances de la fuente del juego."""
    return sum(ADVANCES.get(char, DEFAULT) for char in text) / 1000


def width_lines(text: str, width: float) -> int:
    """líneas que ocupa un texto que se parte entre palabras al llegar a ese ancho."""
    lines, used, space = 0, 0.0, text_width(" ")
    for size in map(text_width, text.split()):
        fits = lines and used + space + size <= width
        lines, used = (lines, used + space + size) if fits else (lines + 1, size)
    return lines


def box_lines(text: str) -> int:
    """líneas que ocupa un texto en el cuadro de diálogo; las etiquetas no ocupan sitio."""
    return width_lines(TAG.sub("", text), BOX_WIDTH)


def fits_box(es: str) -> bool:
    """lo que pasa de la última línea del cuadro no se ve, aunque el original también se pase."""
    return box_lines(es) <= BOX_LINES


def fits_mission(en: str, es: str) -> bool:
    """la ventana de misión del mapa está sin medir: no ocupar más líneas que el original."""
    return box_lines(es) <= max(BOX_LINES, box_lines(en))


def screen_lines(text: str) -> int:
    """renglones de un texto en la pantalla de misión; un párrafo vacío ocupa uno."""
    paragraphs = NEWLINE.split(TAG.sub("", text).rstrip())
    return sum(max(1, width_lines(part, SCREEN_WIDTH)) for part in paragraphs)


def fits_screen(en: str, es: str) -> bool:
    """lo que pasa de ahí pisa el título y el botón; un original más largo ya los pisa."""
    return screen_lines(es) <= max(SCREEN_LINES, screen_lines(en))


def option_width(text: str) -> float:
    """ancho aproximado de una opción; las etiquetas no ocupan sitio."""
    shown = TAG.sub("", text).strip()
    return sum(CAPITAL if char.isupper() else 1 for char in shown)


def fits_option(en: str, es: str) -> bool:
    """una opción que se parte en dos líneas pisa la siguiente.

    si el original ya es más ancho, basta con no pasarse de él.
    """
    return option_width(es) <= max(OPTION_WIDTH, option_width(en))


def fits_label(en: str, es: str, width: int) -> bool:
    """una etiqueta de una sola línea que se parte en dos pisa lo que tiene debajo.

    si el original ya es más largo, basta con no pasarse de él.
    """
    return len(es.strip()) <= max(width, len(en.strip()))


def fits_speaker(en: str, es: str) -> bool:
    """la etiqueta de hablante va en una línea encima del texto del diálogo."""
    return fits_label(en, es, SPEAKER_WIDTH)


def wrapped_lines(text: str, width: int) -> int:
    """líneas que ocupa un texto con ese ancho; un párrafo vacío ocupa una."""
    paragraphs = NEWLINE.split(TAG.sub("", text))
    return sum(max(1, len(textwrap.wrap(p, width))) for p in paragraphs)


def panel_lines(text: str) -> int:
    """líneas que ocupa un texto en un recuadro del mapa de influencia."""
    return wrapped_lines(text, PANEL_WIDTH)


def popup_lines(text: str) -> int:
    """líneas que ocupa el párrafo de un aviso emergente."""
    return wrapped_lines(text, POPUP_WIDTH)


def notebook_lines(text: str) -> int:
    """líneas que ocupa un texto en el cuaderno del laboratorio."""
    return wrapped_lines(text, NOTEBOOK_WIDTH)


def fits_notebook(en: str, es: str) -> bool:
    """caben las líneas del original o, si es más corto, las de una línea de efecto."""
    return notebook_lines(es) <= max(NOTEBOOK_LINES, notebook_lines(en))


def fits_popup(en: str, es: str) -> bool:
    """el párrafo de un aviso con leyenda no puede ocupar más líneas que el original."""
    return popup_lines(es) <= popup_lines(en)


def fits_panel(en: str, es: str) -> bool:
    """lo que pasa de la última línea del recuadro se sale por debajo.

    si el original ya se pasa, basta con no ocupar más líneas que él.
    """
    return panel_lines(es) <= max(PANEL_LINES, panel_lines(en))


def row_errors(row: dict) -> list[str]:
    """lo que se puede comprobar sin el original."""
    errors = []
    if not ID.fullmatch(str(row.get("id"))):
        errors.append("id mal formado")
    if not isinstance(row.get("es"), str) or not row["es"].strip():
        errors.append("traducción vacía")
    return errors


def file_errors(rows: list[dict]) -> list[str]:
    ids = [row.get("id") for row in rows]
    repeated = sorted({i for i in ids if ids.count(i) > 1})
    errors = [f"{i}: id repetido" for i in repeated]
    return errors + [f"{row.get('id')}: {e}" for row in rows for e in row_errors(row)]


def space_errors(en: str, es: str, kind: str) -> list[str]:
    """lo que no cabe donde se muestra; kind dice dónde: una línea, una opción, un aviso…"""
    if kind == "panel" and not fits_panel(en, es):
        return [f"no cabe en el recuadro del mapa: ocupa {panel_lines(es)} líneas"]
    if kind == "cuaderno" and not fits_notebook(en, es):
        lines = f"ocupa {notebook_lines(es)} líneas y el original {notebook_lines(en)}"
        return [f"no cabe en el cuaderno del laboratorio: {lines}"]
    if kind == "aviso" and not fits_popup(en, es):
        lines = f"ocupa {popup_lines(es)} líneas y el original {popup_lines(en)}"
        return [f"pisa la leyenda del aviso: {lines}"]
    if kind == "linea" and not fits_box(es):
        return [f"no cabe en el cuadro de diálogo: ocupa {box_lines(es)} líneas"]
    if kind == "mision" and not fits_mission(en, es):
        lines = f"ocupa {box_lines(es)} líneas y el original {box_lines(en)}"
        return [f"no cabe en la ventana de misión: {lines}"]
    if kind == "pantalla" and not fits_screen(en, es):
        lines = f"ocupa {screen_lines(es)} renglones y el original {screen_lines(en)}"
        return [f"no cabe en la pantalla de misión: {lines}"]
    if kind == "opcion" and not fits_option(en, es):
        return [f"no cabe en una línea de opción: ancho {option_width(es):.0f}"]
    if kind == "hablante" and not fits_speaker(en, es):
        return [f"no cabe en la etiqueta de hablante: {len(es.strip())} caracteres"]
    if kind in SETTING_WIDTHS and not fits_label(en, es, SETTING_WIDTHS[kind]):
        return [f"no cabe en la etiqueta del menú de opciones: {len(es.strip())} caracteres"]
    return []


def pair_errors(en: str, row: dict, terms: list[Term], kind: str = "") -> list[str]:
    """compara una traducción con su original; kind dice dónde se muestra la cadena.

    una fila con «errata» declara que el original repite texto y la traducción no: no
    lleva sus mismos saltos de línea.
    """
    es, errors = row["es"], []
    if not same_tags(en, es):
        errors.append("etiquetas distintas del original")
    if not row.get("errata") and not same_newlines(en, es):
        errors.append("saltos de línea distintos del original")
    if not clean_spacing(en, es):
        errors.append("espacios distintos del original o caracteres invisibles")
    errors += typography_errors(en, es) + space_errors(en, es, kind)
    missing = set(missing_terms(en, es, terms)) - set(row.get("sin_glosario", []))
    return errors + [f"falta el término del glosario: {term}" for term in sorted(missing)]


def compare_errors(
    rows: list[dict],
    originals: dict[str, str],
    terms: list[Term],
    kinds: dict[str, str] | None = None,
) -> list[str]:
    """kinds: de cada id, si es línea u opción de una escena."""
    errors, kinds = [], kinds or {}
    for row in rows:
        en = originals.get(row["id"])
        if en is None:
            found = ["el id no existe en el original"]
        else:
            found = pair_errors(en, row, terms, kinds.get(row["id"], ""))
        errors += [f"{row['id']}: {e}" for e in found]
    return errors


def scene_kinds(rows: list[dict]) -> dict[str, str]:
    """las líneas van al cuadro de diálogo y las opciones a su lista; la interfaz no lleva tipo."""
    return {row["id"]: row["tipo"] for row in rows if row.get("tipo")}


def mission_kinds(name: str, kinds: dict[str, str]) -> dict[str, str]:
    """en una escena de juego político la línea va a la ventana de misión del mapa."""
    if not POLITICAL.match(Path(name).stem):
        return kinds
    return {key: "mision" if kind == "linea" else kind for key, kind in kinds.items()}


def popup_kinds(rows: list[dict]) -> dict[str, str]:
    """párrafos de los avisos emergentes que llevan una leyenda debajo."""
    names = {row["id"]: str(row.get("objeto")) for row in rows}
    legends = {match[1] for match in map(LEGEND.match, names.values()) if match}
    paragraphs = {key: DESCRIPTION.match(name) for key, name in names.items()}
    return {key: "aviso" for key, match in paragraphs.items() if match and match[1] in legends}


def setting_kinds(rows: list[dict]) -> dict[str, str]:
    """etiquetas del menú de opciones; la de las texturas va en un recuadro el doble de ancho."""
    found = {row["id"]: SETTING.fullmatch(str(row.get("objeto"))) for row in rows}
    return {
        key: "ajuste doble" if match[1] in DOUBLE_SETTINGS else "ajuste"
        for key, match in found.items()
        if match
    }


def story_kinds(name: str, rows: list[dict]) -> dict[str, str]:
    """textos de las misiones de historia: salen en la pantalla «próxima misión»."""
    if name != MISSIONS:
        return {}
    story = [row for row in rows if STORY_MISSION.match(str(row.get("objeto")))]
    return {row["id"]: "pantalla" for row in story}


def kinds_of(name: str, rows: list[dict]) -> dict[str, str]:
    """dónde se muestra cada cadena: hay archivos enteros de etiquetas o de recuadros."""
    if name in FILE_KINDS:
        return {row["id"]: FILE_KINDS[name] for row in rows}
    scene = mission_kinds(name, scene_kinds(rows))
    return setting_kinds(rows) | popup_kinds(rows) | story_kinds(name, rows) | scene


def untranslated(originals: list[dict], translated: set[str]) -> list[dict]:
    return [row for row in originals if row["id"] not in translated]


def variant_group(name: str) -> str | None:
    """parte a la que pertenece una escena con variante h o hl; none si no tiene variante.

    las dos rutas de una parte no se emparejan por número: la hl puede ir desplazada.
    """
    match = VARIANT.fullmatch(Path(name).stem)
    return match[1] if match else None


def variant_errors(files: dict[str, list[dict]]) -> list[str]:
    """entre las variantes de una parte, mismo id (mismo original) pide misma traducción."""
    errors, seen = [], {}
    for name, rows in files.items():
        group = variant_group(name)
        for row in rows if group else []:
            first, es = seen.setdefault((group, row.get("id")), (name, row.get("es")))
            if es != row.get("es"):
                errors.append(f"{name}: {row.get('id')}: traducción distinta de la de {first}")
    return errors


def part_of(name: str) -> str | None:
    """acto y parte de una escena de la historia; none si el archivo no es una.

    los finales cuentan como una sola parte: dos de ellos comparten casi todo el texto.
    """
    stem = Path(name).stem
    if ENDING.fullmatch(stem):
        return "DTEND"
    match = PART.fullmatch(stem)
    return match[1] if match else None


def twin_pairs(files: dict[str, list[dict]]) -> Iterator[tuple[str, dict, str, dict]]:
    """parejas de escenas de una misma parte, salvo las que ya se comparan como h y hl."""
    scenes = {
        name: {row.get("id"): row.get("es") for row in rows}
        for name, rows in files.items()
        if part_of(name)
    }
    for (one, first), (other, second) in combinations(scenes.items(), 2):
        variants = variant_group(one) and variant_group(other)
        if part_of(one) == part_of(other) and not variants:
            yield one, first, other, second


def twin_errors(files: dict[str, list[dict]]) -> list[str]:
    """dos rutas alternativas de un mismo tramo traducen igual el texto que comparten."""
    errors = []
    for one, first, other, second in twin_pairs(files):
        shared = sorted(key for key in first.keys() & second.keys() if key)
        if len(shared) >= TWIN_MIN:
            wrong = [key for key in shared if first[key] != second[key]]
            errors += [f"{other}: {key}: traducción distinta de la de {one}" for key in wrong]
    return errors


def copy_errors(files: dict[str, list[dict]]) -> list[str]:
    """un mismo texto en dos archivos de la interfaz lleva la misma traducción.

    el juego guarda textos de muestra que copian una ficha (una fórmula, una banda): si
    se corrige la ficha y no la copia, la versión vieja sigue dentro del juego. el id es
    el del texto original, así que el mismo id es el mismo texto.
    """
    errors, seen = [], {}
    for name, rows in files.items():
        for row in rows if name.startswith(INTERFACE) else []:
            first, es = seen.setdefault(row.get("id"), (name, row.get("es")))
            if es != row.get("es"):
                errors.append(f"{name}: {row.get('id')}: traducción distinta de la de {first}")
    return errors


def mark_errors(marks: list[tuple[str, str]], missions: list[tuple[str, str, str]]) -> list[str]:
    """el código busca su marca en el texto de la misión: la traducción lleva la marca traducida."""
    return [
        f"{key}: falta la marca «{es.strip()}», que el código busca en la misión"
        for key, text, done in missions
        for en, es in marks
        if en in text and es not in done
    ]


def translated(folder: Path, originals: Path, name: str) -> list[tuple[str, str, str | None]]:
    """id, original y traducción (none si falta) de cada cadena de un archivo del juego."""
    if not (originals / name).exists():
        return []
    done = load_jsonl(folder / name) if (folder / name).exists() else []
    texts = {row["id"]: row["es"] for row in done if not row_errors(row)}
    return [(row["id"], row["en"], texts.get(row["id"])) for row in load_jsonl(originals / name)]


def mission_mark_errors(folder: Path, originals: Path, ids: frozenset[str] = MARKS) -> list[str]:
    """una marca sin traducir sigue en inglés en el código y no está en la misión traducida."""
    code = translated(folder, originals, CODE)
    marks = [(en, es or en) for key, en, es in code if key in ids]
    missions = [row for row in translated(folder, originals, MISSIONS) if row[2]]
    return [f"{MISSIONS}: {error}" for error in mark_errors(marks, missions)]


def format_errors(folder: Path) -> list[str]:
    """errores de formato de todos los archivos; no necesita los originales."""
    loaded = {name: load_jsonl(path) for name, path in jsonl_files(folder).items()}
    errors = [f"{name}: {e}" for name, rows in loaded.items() for e in file_errors(rows)]
    errors += variant_errors(loaded) + twin_errors(loaded) + copy_errors(loaded)
    return errors + label_errors(load_labels(folder), text_width)


def content_errors(folder: Path, originals: Path, terms: list[Term]) -> list[str]:
    """errores frente al texto original, que solo existe en local."""
    errors, sources = [], jsonl_files(originals)
    for name, path in jsonl_files(folder).items():
        if name not in sources:
            errors.append(f"{name}: no corresponde a ningún archivo del juego")
            continue
        source = load_jsonl(sources[name])
        texts = {row["id"]: row["en"] for row in source}
        well_formed = [row for row in load_jsonl(path) if not row_errors(row)]
        found = compare_errors(well_formed, texts, terms, kinds_of(name, source))
        errors += [f"{name}: {e}" for e in found]
    return errors + mission_mark_errors(folder, originals)


def pending(folder: Path, originals: Path) -> dict[str, list[dict]]:
    """cadenas sin traducir de cada archivo del juego."""
    done = jsonl_files(folder)
    result = {}
    for name, path in jsonl_files(originals).items():
        ids = {row.get("id") for row in load_jsonl(done[name])} if name in done else set()
        result[name] = untranslated(load_jsonl(path), ids)
    return result


def main(args: list[str]) -> None:
    glossary = load_glossary(GLOSSARY)
    errors = glossary_errors(glossary) + character_errors(load_glossary(CHARACTERS))
    errors += format_errors(TRANSLATION)
    errors += content_errors(TRANSLATION, ORIGINALS, compile_terms(glossary))
    todo = pending(TRANSLATION, ORIGINALS)
    for name in args:
        print("\n".join(f"{name}: {row['id']}: {row['en']!r}" for row in todo.get(name, [])))
    print("\n".join(errors))
    left = sum(len(rows) for rows in todo.values())
    print(f"{len(errors)} errores; {left} cadenas sin traducir en {len(todo)} archivos")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
