"""avisos legales que viajan dentro del .exe: el del mod y las licencias de lo que lleva dentro.

se genera al construir el .exe, a partir de lo instalado: así cada texto es el de la versión
que de verdad va dentro.
"""

import sys
from importlib import metadata
from pathlib import Path

from tools.rutas import ROOT

# lo que pyinstaller mete en el .exe además de python; si cambia, cambia esta lista
BUNDLED = (
    "UnityPy",
    "pillow",
    "archspec",
    "astc-encoder-py",
    "attrs",
    "brotli",
    "etcpak",
    "fsspec",
    "lz4",
    "texture2ddecoder",
    "tpk_ar",
)
# textos propios del repo que abren el archivo, por orden, con el título que ve el jugador
OWN = (
    ("Esta traducción", "docs/aviso-legal.md"),
    ("Código del instalador", "LICENSE"),
    ("Caveat (letra de los pies de foto)", "tools/fuentes/OFL.txt"),
)
RULE = "=" * 78


def titled(title: str, text: str) -> str:
    return f"{RULE}\n{title}\n{RULE}\n\n{text.strip()}\n"


def is_notice(path: str) -> bool:
    """los archivos de licencia que un paquete instala junto a sus metadatos."""
    folder, _, name = path.replace("\\", "/").rpartition("/")
    return ".dist-info" in folder and name.upper().startswith(("LICENSE", "NOTICE", "COPYING"))


def package_notice(name: str) -> str:
    """las licencias de un paquete instalado; sin ninguna, no se puede repartir."""
    dist = metadata.distribution(name)
    texts = [file.read_text(encoding="utf-8") for file in dist.files if is_notice(str(file))]
    if not texts:
        raise ValueError(f"{name} no trae su licencia")
    return titled(f"{dist.name} {dist.version}", "\n\n".join(texts))


def python_notice(prefix: Path | None = None) -> str:
    """la licencia de python, que incluye las de lo que python lleva dentro (tcl/tk, openssl…)."""
    prefix, version = prefix or Path(sys.base_prefix), f"python{sys.version_info.major}"
    places = [prefix / "LICENSE.txt", *prefix.glob(f"lib/{version}*/LICENSE.txt")]
    found = next(path for path in places if path.is_file())
    return titled(f"Python {sys.version.split()[0]}", found.read_text(encoding="utf-8"))


def notices(root: Path = ROOT) -> str:
    own = [titled(title, (root / name).read_text(encoding="utf-8")) for title, name in OWN]
    return "\n".join([*own, python_notice(), *map(package_notice, BUNDLED)])


def write(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(notices(), encoding="utf-8")
    return path
