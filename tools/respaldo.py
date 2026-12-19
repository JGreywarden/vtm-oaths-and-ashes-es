"""copias de los archivos originales, verificadas por hash y ligadas a una versión del juego."""

import hashlib
import json
import os
import re
import shutil
import sys
from collections.abc import Iterable
from pathlib import Path

from tools.juego import game_running, load_file, script_classes, text_objects
from tools.lector import read_fields
from tools.rutas import BACKUP, BUILT, DATA, GAME, HASHES, MANIFEST, METADATA, Game


def sha256(path: Path) -> str:
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def known_hashes() -> dict[str, str]:
    """hash del original de cada archivo con texto, por su ruta dentro del juego."""
    return json.loads(HASHES.read_text(encoding="utf-8"))["files"]


def known_build() -> str:
    """versión del juego a la que pertenecen los hashes y el respaldo."""
    return json.loads(HASHES.read_text(encoding="utf-8"))["build"]


def steam_build(manifest: Path = MANIFEST) -> str | None:
    """versión instalada según steam; none si la copia no es de steam."""
    if not manifest.exists():
        return None
    found = re.search(r'"buildid"\s+"(\d+)"', manifest.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def check_build(installed: str | None, known: str) -> None:
    """tras un parche, el respaldo es de otra versión y no se puede mezclar con el juego."""
    if installed is not None and installed != known:
        raise ValueError(
            f"el juego se ha actualizado (versión {installed}, respaldo de la {known}): "
            "renueva el respaldo con python -m tools.respaldo"
        )


def check_original(path: Path, expected: str) -> None:
    if sha256(path) != expected:
        raise ValueError(f"{path} no es el original: verifica los archivos del juego en steam")


def ensure_backup(name: str, expected: str, data: Path = DATA, backup: Path = BACKUP) -> Path:
    """crea el respaldo si falta y comprueba siempre que es el original."""
    target = backup / name
    if not target.exists():
        check_original(data / name, expected)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(data / name, target)
    check_original(target, expected)
    return target


def swap(names: Iterable[str], staging: Path, data: Path) -> None:
    """cada archivo pasa de golpe a ser el preparado: en un mismo disco, sustituir es atómico."""
    for name in names:
        os.replace(staging / name, data / name)


def stage(names: Iterable[str], source: Path, staging: Path) -> None:
    """copia aparte lo que se va a escribir: una copia cortada nunca es un archivo del juego."""
    for name in names:
        (staging / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, staging / name)


def restore_all(hashes: dict[str, str], game: Game = GAME) -> list[str]:
    """devuelve al juego los originales que tengan respaldo, comprobados antes de tocar nada."""
    restored = [name for name in hashes if (game.backup / name).exists()]
    for name in restored:
        check_original(game.backup / name, hashes[name])
    try:
        stage(restored, game.backup, game.staging)
        swap(restored, game.staging, game.data)
    finally:
        shutil.rmtree(game.staging, ignore_errors=True)
    return restored


def load_built(path: Path = BUILT) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_built(names: Iterable[str], data: Path = DATA, path: Path = BUILT) -> None:
    """apunta qué archivos del juego son ahora obra del mod, para no respaldarlos nunca."""
    hashes = {name: sha256(data / name) for name in names}
    path.write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")


def natural(path: Path) -> list:
    """orden con los números como números: level2 va antes que level10."""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", path.name)]


def has_text(path: Path, classes: dict[int, str]) -> bool:
    objects = text_objects(load_file(path), classes)
    return any(f.text for _obj, schema, raw in objects for f in read_fields(schema, raw))


def text_files(data: Path, classes: dict[int, str]) -> list[Path]:
    """archivos del juego con algún texto visible."""
    paths = [*data.glob("*.assets"), *(p for p in data.glob("level*") if not p.suffix)]
    return [path for path in sorted(paths, key=natural) if has_text(path, classes)]


def still_patched(hashes: dict[str, str], built: dict[str, str]) -> list[str]:
    """archivos que siguen siendo los que escribió el mod: steam no los ha repuesto."""
    return [name for name, value in hashes.items() if built.get(name) == value]


def backup_names(data: Path, classes: dict[int, str]) -> list[str]:
    """lo que se respalda: los archivos de unity con texto y el metadato con los literales."""
    return [path.name for path in text_files(data, classes)] + [METADATA]


def replace_backups(names: list[str], data: Path, backup: Path) -> None:
    """los respaldos de una versión anterior del juego ya no sirven para la instalada."""
    shutil.rmtree(backup, ignore_errors=True)
    for name in names:
        (backup / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(data / name, backup / name)


def renew(build: str, built: dict[str, str], backup: Path = BACKUP, target: Path = HASHES) -> None:
    """respalda la versión instalada; se niega si queda algún archivo parcheado por el mod."""
    names = backup_names(DATA, script_classes())
    hashes = {name: sha256(DATA / name) for name in names}
    patched = still_patched(hashes, built)
    if patched:
        raise ValueError(f"verifica la integridad en steam; siguen parcheados: {patched}")
    replace_backups(names, DATA, backup)
    content = json.dumps({"build": build, "files": hashes}, indent=2)
    target.write_text(content + "\n", encoding="utf-8")


def main() -> None:
    build = steam_build()
    if build is None or build == known_build():
        sys.exit("no hay una versión nueva del juego que respaldar")
    if game_running():
        sys.exit("el juego está abierto: ciérralo antes de renovar el respaldo")
    renew(build, load_built())
    print(f"respaldo renovado con la versión {build}: {len(known_hashes())} archivos")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(str(error))
