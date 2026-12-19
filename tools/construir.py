"""aplica traduccion/ sobre los originales de respaldo/ y escribe los archivos del juego."""

import shutil
import sys
from collections.abc import Callable
from pathlib import Path

from tools.arreglos import fix_object
from tools.cadenas import text_id
from tools.imagenes import (
    FONT_FILE,
    KINDS,
    load_labels,
    makers_for,
    nothing,
    paint_file,
    unpainted,
)
from tools.juego import game_running, load_file, object_name, script_classes, text_objects
from tools.lector import Field, read_fields, replace_texts
from tools.literales import VISIBLE, patch_literals
from tools.respaldo import (
    check_build,
    ensure_backup,
    known_build,
    known_hashes,
    restore_all,
    save_built,
    steam_build,
    swap,
)
from tools.rutas import BACKUP, DATA, GAME, METADATA, TRANSLATION, Game
from tools.traducciones import load_translations, target_file

Translations = dict[str, dict[str, str]]
Painter = Callable[[object], bool]


def translator(translations: Translations, name: str) -> Callable[[Field], str | None]:
    """busca cada texto en el archivo que le toca; sin traducción devuelve none."""

    def translate(field: Field) -> str | None:
        table = translations.get(target_file(field.group, name), {})
        return table.get(text_id(field.text)) if field.text else None

    return translate


def patch_object(schema: tuple, raw: bytes, translations: Translations) -> bytes:
    """un objeto sin traducciones sale como el original, también sin su arreglo."""
    name, fields = object_name(raw), read_fields(schema, raw)
    fixed = fix_object(raw, fields, name)
    patched = replace_texts(fixed, fields, translator(translations, name))
    return raw if patched == fixed else patched


def patch_file(
    source: Path, translations: Translations, classes: dict[int, str], paint: Painter | None = None
) -> bytes | None:
    """el archivo parcheado, o none si ninguna traducción ni ningún rótulo lo toca."""
    file, changed = load_file(source), False
    for obj, schema, raw in text_objects(file, classes):
        patched = patch_object(schema, raw, translations)
        if patched != raw:
            obj.set_raw_data(patched)
            changed = True
    if paint and paint(file):
        changed = True
    return file.save() if changed else None


def painter(
    folder: Path, streams: Path = DATA, backup: Path = BACKUP, tick: Callable[[], None] = nothing
) -> Painter | None:
    """pinta en un archivo los rótulos de imagen de la carpeta; sin rótulos no hay pintor.

    los píxeles originales se leen de los .resS del juego, que el mod nunca modifica.
    """
    labels = load_labels(folder)
    if not labels:
        return None
    makers = makers_for(labels, backup / FONT_FILE)
    return lambda file: paint_file(file, labels, makers, streams, tick)


def patch_metadata(
    data: bytes, translations: Translations, visible: frozenset[str] = VISIBLE
) -> bytes | None:
    """el metadato con los literales traducidos, o none si ninguna traducción lo toca."""
    table = translations.get(target_file("codigo", ""), {})
    patched = patch_literals(data, table, visible)
    return None if patched is data else patched


def patch_source(
    source: Path, translations: Translations, classes: dict, paint: Painter | None = None
) -> bytes | None:
    """el metadato no es un archivo de unity: se parchea con su propio formato."""
    if source.name == Path(METADATA).name:
        return patch_metadata(source.read_bytes(), translations)
    return patch_file(source, translations, classes, paint)


def build_file(
    name: str,
    source: Path,
    translations: Translations,
    classes: dict,
    out: Path,
    paint: Painter | None = None,
) -> bool:
    """un archivo sin cambios se copia tal cual: así queda idéntico al original."""
    patched = patch_source(source, translations, classes, paint)
    (out / name).parent.mkdir(parents=True, exist_ok=True)
    if patched is None:
        shutil.copyfile(source, out / name)
    else:
        (out / name).write_bytes(patched)
    return patched is not None


def build_steps(folder: Path) -> int:
    """avisos que da una construcción entera: uno por archivo y otro por imagen pintada."""
    labels = load_labels(folder)
    return len(known_hashes()) + sum(len(labels.get(kind, {})) for kind in KINDS)


def build(
    folder: Path, out: Path, game: Game = GAME, tick: Callable[[], None] = nothing
) -> list[str]:
    """parte siempre de respaldo/; devuelve los archivos que llevan alguna traducción."""
    translations, classes = load_translations(folder), script_classes(game.data)
    paint, hashes = painter(folder, game.data, game.backup, tick), known_hashes()
    sources = {name: ensure_backup(name, hashes[name], game.data, game.backup) for name in hashes}
    patched = []
    for name, source in sources.items():
        if build_file(name, source, translations, classes, out, paint):
            patched.append(name)
        tick()
    return patched


def install(folder: Path, game: Game = GAME, tick: Callable[[], None] = nothing) -> list[str]:
    """construye aparte y sustituye al final: un corte no deja ningún archivo a medio escribir.

    el estado se apunta antes de sustituir, para que un archivo ya cambiado no pase nunca
    por original.
    """
    shutil.rmtree(game.staging, ignore_errors=True)
    try:
        patched = build(folder, game.staging, game, tick)
        save_built(patched, game.staging, game.built)
        swap(known_hashes(), game.staging, game.data)
    finally:
        shutil.rmtree(game.staging, ignore_errors=True)
    return patched


def font_notice(folder: Path, backup: Path = BACKUP) -> str:
    """aviso de los rótulos de imagen que no se pintan porque falta su fuente."""
    labels = load_labels(folder)
    missing = unpainted(labels, makers_for(labels, backup / FONT_FILE))
    return f"sin fuente para pintar: {', '.join(missing)}" if missing else ""


def main(args: list[str]) -> None:
    if game_running():
        sys.exit("el juego está abierto: ciérralo antes de tocar sus archivos")
    check_build(steam_build(), known_build())
    if args == ["--restaurar"]:
        print("restaurados:", ", ".join(restore_all(known_hashes())))
        save_built([])
        return
    folder = Path(args[0]) if args else TRANSLATION
    patched = install(folder)
    if notice := font_notice(folder):
        print(notice)
    print("archivos con traducciones:", ", ".join(patched) or "ninguno (juego original)")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except ValueError as error:
        sys.exit(str(error))
