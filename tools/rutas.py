"""rutas del proyecto; el repo vive dentro de la carpeta de instalación del juego."""

from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
ORIGINALS = ROOT / "originales"
TRANSLATION = ROOT / "traduccion"
GLOSSARY = TRANSLATION / "glosario.csv"
CHARACTERS = TRANSLATION / "personajes.csv"
HASHES = Path(__file__).with_name("hashes.json")
# literales de texto del código; es el único archivo con texto que no está en la raíz
METADATA = "il2cpp_data/Metadata/global-metadata.dat"
GAME_EXE = "Vampire the Masquerade Oaths & Ashes.exe"
DATA_FOLDER = "Vampire the Masquerade Oaths & Ashes_Data"
MANIFEST_NAME = "appmanifest_4191110.acf"


class Game(NamedTuple):
    """lo que depende de dónde esté instalado el juego."""

    data: Path
    backup: Path
    built: Path
    manifest: Path
    staging: Path


def game_paths(root: Path) -> Game:
    """el respaldo y el estado van en la carpeta del juego: mismo disco y se mudan con él."""
    return Game(
        data=root / DATA_FOLDER,
        backup=root / "respaldo",
        # hash de los archivos que escribió la última construcción (solo local)
        built=root / ".construido.json",
        # steam apunta aquí la versión instalada; está en steamapps/, dos carpetas por encima
        manifest=root.parent.parent / MANIFEST_NAME,
        # aquí se prepara lo que se va a escribir; en el mismo disco, sustituir es atómico
        staging=root / ".construyendo",
    )


# para las herramientas, el juego es la carpeta donde vive el repo
GAME = game_paths(ROOT)
DATA, BACKUP, BUILT, MANIFEST = GAME.data, GAME.backup, GAME.built, GAME.manifest
