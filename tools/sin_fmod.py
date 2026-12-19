"""arranque del .exe: pone un módulo vacío donde unitypy espera fmod_toolkit.

unitypy lo importa al cargarse y él carga fmod.dll, un binario propietario que el mod no
puede repartir. solo sirve para convertir audio, que aquí no se toca nunca. pyinstaller
ejecuta este archivo antes que nada (no se importa desde el resto de tools/).
"""

import sys
import types

sys.modules["fmod_toolkit"] = types.ModuleType("fmod_toolkit")
