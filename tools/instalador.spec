# receta de pyinstaller para el instalador: un solo .exe con su ventana y python dentro.
# se construye desde la raíz del repo:
#   .venv/Scripts/python.exe -m PyInstaller tools/instalador.spec --noconfirm

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

root = Path(SPECPATH).parent
sys.path.insert(0, str(root))

from tools.instalar import VERSION  # noqa: E402
from tools.licencias import write  # noqa: E402

# lo único del repo que viaja dentro: las traducciones, los hashes de los originales y
# la letra libre con su licencia. ni el glosario, ni los tests, ni nada del juego
datas = [
    (str(root / "traduccion" / "escenas"), "traduccion/escenas"),
    (str(root / "traduccion" / "interfaz"), "traduccion/interfaz"),
    (str(root / "traduccion" / "imagenes.json"), "traduccion"),
    (str(root / "tools" / "hashes.json"), "tools"),
    (str(root / "tools" / "fuentes"), "tools/fuentes"),
    # avisos legales y licencias de todo lo que va dentro; los abre el botón «licencias»
    (str(write(Path(workpath) / "LICENCIAS.txt")), "."),
]
# unitypy lee los formatos de unity de un archivo de datos, y archspec (con el que las
# librerías de texturas eligen su variante según el procesador) lleva los suyos en json
datas += collect_data_files("UnityPy") + collect_data_files("archspec")
# esas variantes se importan según el procesador del equipo: van todas
hidden = collect_submodules("etcpak") + collect_submodules("astc_encoder")

# fmod.dll (lo arrastra unitypy para el audio) es propietario y no se puede repartir: se
# deja fuera con su envoltorio, y sin_fmod.py pone un módulo vacío en su lugar al arrancar
analysis = Analysis(
    [str(root / "tools" / "ventana.py")],
    pathex=[str(root)],
    datas=datas,
    hiddenimports=hidden,
    runtime_hooks=[str(root / "tools" / "sin_fmod.py")],
    excludes=["fmod_toolkit", "pyfmodex", "pytest", "pip", "setuptools"],
)

# sin upx, que es lo que más falsos positivos da en los antivirus; sin consola, porque
# el instalador es una ventana
EXE(
    PYZ(analysis.pure),
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    name=f"OathsAndAshes-ES-{VERSION}",
    console=False,
    upx=False,
)
