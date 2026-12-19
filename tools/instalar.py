"""instalador para jugadores: busca el juego, comprueba que se puede y pone o quita el mod.

aquí está lo que decide y lo que hace; la ventana que lo enseña es tools/ventana.py.
"""

import re
import shutil
import sys
import tempfile
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import NamedTuple

from PIL import Image
from UnityPy.enums import TextureFormat
from UnityPy.export.Texture2DConverter import image_to_texture2d
from UnityPy.helpers.Tpk import get_typetree

from tools.construir import build_steps, install
from tools.imagenes import SCRIPTS, caption_mask, load_labels, nothing, script_hand
from tools.juego import game_running
from tools.respaldo import (
    known_build,
    known_hashes,
    load_built,
    restore_all,
    save_built,
    sha256,
    steam_build,
)
from tools.rutas import DATA_FOLDER, GAME_EXE, MANIFEST_NAME, ROOT, TRANSLATION, Game
from tools.traducciones import load_translations

VERSION = "1.0.0"
PROJECT = "https://github.com/JGreywarden/vtm-oaths-and-ashes-es"
MB = 2**20
# instalar pide sitio para el respaldo (37 mb) y para lo que se construye aparte (145 mb);
# desinstalar, solo para la copia de los originales que se prepara antes de reponerlos
SPACE = {"instalar": 400 * MB, "desinstalar": 100 * MB}

VERIFY = (
    "En Steam: clic derecho en el juego > Propiedades > Archivos instalados > "
    "Verificar integridad de los archivos del juego."
)
RUNNING = "El juego está abierto. Ciérralo y vuelve a intentarlo. No se ha tocado nada."
OUTDATED = (
    "El juego se ha actualizado: tienes la versión {installed} y esta traducción es para "
    "la {known}. No se ha tocado nada.\n"
    f"Busca una versión nueva de la traducción en {PROJECT}/releases\n"
    "Mientras tanto, si el juego falla o sale a medio traducir, déjalo como el original. "
    f"{VERIFY}"
)
READ_ONLY = (
    "No se puede escribir en la carpeta del juego. No se ha tocado nada.\n"
    "Cierra Steam y el juego, comprueba que el antivirus no bloquea la carpeta y vuelve "
    "a intentarlo."
)
NO_SPACE = (
    "Falta espacio en el disco del juego: hacen falta {needed} MB libres y hay {free}. "
    "No se ha tocado nada."
)
NOT_ORIGINAL = (
    "El archivo «{name}» no es el original del juego ni hay copia buena de él, así que no "
    f"se puede partir de él. No se ha tocado nada.\n{VERIFY}\nDespués, vuelve a instalar."
)
INSTALLED = "Listo: la traducción está instalada. Ya puedes jugar."
OTHER_FONT = (
    "Aviso: este equipo no tiene la letra Segoe Script, así que los pies de las fotos "
    "del diario van con otra letra manuscrita."
)
UNINSTALLED = "Listo: el juego vuelve a estar como el original."
NOTHING = "La traducción no está instalada: no hay nada que quitar."
LEFTOVERS = (
    "Se han repuesto los originales que tenían copia, pero algún archivo sigue sin ser el "
    f"original.\n{VERIFY}"
)
CHECKED = "Comprobación correcta: {files} archivos de traducción y {hashes} archivos del juego."
FAILED = (
    "No se ha podido terminar: {error}\n"
    "Las copias de los originales siguen en la carpeta «respaldo» del juego. Puedes "
    f"volver a intentarlo o dejar el juego como el original. {VERIFY}\n"
    f"Si se repite, cuéntalo en {PROJECT}/issues"
)


class Facts(NamedTuple):
    """lo que hay que saber del equipo antes de tocar un archivo."""

    running: bool
    build: str | None
    writable: bool
    free: int


def is_game(root: Path) -> bool:
    return (root / GAME_EXE).is_file() and (root / DATA_FOLDER).is_dir()


def own_folder() -> Path:
    """el .exe se puede dejar en la carpeta del juego; sin empaquetar, el repo ya vive en ella."""
    return Path(sys.executable).parent if getattr(sys, "frozen", False) else ROOT


def steam_folder() -> Path | None:
    """steam apunta su carpeta en el registro; fuera de windows, o sin steam, no hay nada."""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            return Path(winreg.QueryValueEx(key, "SteamPath")[0])
    except (ImportError, OSError):
        return None


def vdf_values(text: str, key: str) -> list[str]:
    """valores de una clave en un archivo de steam, que escribe dobladas las barras."""
    found = re.findall(rf'"{key}"\s+"((?:[^"\\]|\\.)*)"', text)
    return [value.replace("\\\\", "\\") for value in found]


def library_game(library: Path) -> Path | None:
    """carpeta del juego en una biblioteca de steam, si su manifiesto está en ella."""
    manifest = library / "steamapps" / MANIFEST_NAME
    if not manifest.is_file():
        return None
    names = vdf_values(manifest.read_text(encoding="utf-8", errors="replace"), "installdir")
    return library / "steamapps" / "common" / names[0] if names else None


def steam_games(steam: Path | None) -> list[Path]:
    """el juego puede estar en cualquiera de las bibliotecas que steam tiene apuntadas."""
    index = steam / "steamapps" / "libraryfolders.vdf" if steam else None
    if index is None or not index.is_file():
        return []
    libraries = vdf_values(index.read_text(encoding="utf-8", errors="replace"), "path")
    return [game for game in map(library_game, map(Path, libraries)) if game]


def find_game(candidates: Iterable[Path]) -> Path | None:
    return next((path for path in candidates if is_game(path)), None)


def installed_game() -> Path | None:
    """primero la carpeta del propio instalador; después, las bibliotecas de steam."""
    return find_game([own_folder(), *steam_games(steam_folder())])


def can_write(folder: Path) -> bool:
    try:
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


def gather(game: Game) -> Facts:
    free = shutil.disk_usage(game.data).free
    return Facts(game_running(), steam_build(game.manifest), can_write(game.data), free)


def blocker(facts: Facts, needed: int, known: str) -> str | None:
    """el primer motivo para no empezar; se mira todo antes de tocar un solo archivo."""
    if facts.running:
        return RUNNING
    if facts.build not in (None, known):
        return OUTDATED.format(installed=facts.build, known=known)
    if not facts.writable:
        return READ_ONLY
    if facts.free < needed:
        return NO_SPACE.format(needed=needed // MB, free=facts.free // MB)
    return None


def file_hashes(names: Iterable[str], data: Path) -> dict[str, str | None]:
    return {name: sha256(data / name) if (data / name).is_file() else None for name in names}


def state(current: dict, original: dict[str, str], built: dict[str, str]) -> str:
    """cómo está el juego: con el mod, como el original o de ninguna de las dos formas."""
    if built and current == original | built:
        return "instalado"
    return "original" if current == original else "desconocido"


def game_state(game: Game) -> str:
    hashes = known_hashes()
    return state(file_hashes(hashes, game.data), hashes, load_built(game.built))


def refresh_backup(name: str, expected: str, game: Game) -> None:
    """deja en el respaldo el original de la versión del juego a la que pertenece el mod.

    tras un parche del juego, el respaldo de un archivo que ha cambiado ya no sirve: se
    sustituye solo si el archivo instalado es el original que se espera.
    """
    target, source = game.backup / name, game.data / name
    if target.is_file() and sha256(target) == expected:
        return
    if not source.is_file() or sha256(source) != expected:
        raise ValueError(NOT_ORIGINAL.format(name=name))
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def install_mod(
    game: Game, tick: Callable[[], None] = nothing, script: Path = SCRIPTS[0][0]
) -> str:
    for name, expected in known_hashes().items():
        refresh_backup(name, expected, game)
        tick()
    install(TRANSLATION, game, tick)
    return INSTALLED if script.is_file() else f"{INSTALLED}\n{OTHER_FONT}"


def uninstall_mod(game: Game, _tick: Callable[[], None] = nothing) -> str:
    """repone los originales y comprueba que el juego ha quedado como el original."""
    restored = restore_all(known_hashes(), game)
    if restored:
        save_built([], game.data, game.built)
    if game_state(game) != "original":
        return LEFTOVERS
    return UNINSTALLED if restored else NOTHING


ACTIONS = {"instalar": install_mod, "desinstalar": uninstall_mod}


def steps(action: str | None) -> int:
    """avisos que da cada acción, para la barra de progreso; solo instalar tarda y avisa."""
    return len(known_hashes()) + build_steps(TRANSLATION) if action == "instalar" else 0


def perform(action: str, game: Game, facts: Facts, tick: Callable[[], None] = nothing) -> str:
    """pase lo que pase, el jugador ve un mensaje y no una traza."""
    problem = blocker(facts, SPACE[action], known_build())
    if problem:
        return problem
    try:
        return ACTIONS[action](game, tick)
    except ValueError as error:
        return str(error)
    except Exception as error:
        return FAILED.format(error=str(error) or type(error).__name__)


def work(action: str | None, game: Game, tick: Callable[[], None] = nothing) -> tuple[str, str]:
    """lo que la ventana manda hacer: la acción, si la hay, y mirar cómo queda el juego.

    corre en otro hilo, así que no puede dejar escapar ningún error: nadie lo vería.
    """
    try:
        message = perform(action, game, gather(game), tick) if action else ""
        return message, game_state(game)
    except Exception as error:
        return FAILED.format(error=str(error) or type(error).__name__), "desconocido"


def self_check() -> str:
    """sin juego: prueba que van dentro los datos y las librerías que usa la construcción.

    es lo único que se puede comprobar del .exe donde no hay juego (github actions).
    """
    files, hashes = load_translations(TRANSLATION), known_hashes()
    labels, hand = load_labels(TRANSLATION), script_hand(SCRIPTS[1:])
    packed, _format = image_to_texture2d(Image.new("RGBA", (8, 8)), TextureFormat.DXT5)
    parts = (files, hashes, labels, hand and caption_mask("Prueba", hand), packed, get_typetree())
    if not all(parts):
        raise ValueError("al instalador le falta alguna pieza")
    return CHECKED.format(files=len(files), hashes=len(hashes))
