"""erratas de los datos del juego que el mod corrige: un entero que no es texto.

el constructor solo aplica un arreglo al objeto que lleva alguna traducción: sin
traducciones el juego sigue saliendo idéntico al original.
"""

import struct

from tools.lector import Field

Fix = tuple[int, int, int, int]

# objeto: (campo de texto de referencia, bytes desde su inicio, valor original, valor bueno).
# la ficha actualizada de juan rojas lleva categoría 0 y no 1 (personajes), al contrario que
# las de los otros dos arcontes: el diario la lista, pero al abrirla la página sale en
# blanco. la categoría es el entero que va justo antes del cuerpo de la ficha
FIXES: dict[str, Fix] = {"JuanJournalP2": (1, -4, 0, 1)}


def fix_object(raw: bytes, fields: list[Field], name: str, fixes: dict[str, Fix] = FIXES) -> bytes:
    """falla si el dato ya no vale lo que valía: un parche del juego lo habrá cambiado."""
    if name not in fixes:
        return raw
    index, shift, old, new = fixes[name]
    pos = fields[index].start + shift
    if struct.unpack_from("<i", raw, pos) != (old,):
        raise ValueError(f"el arreglo de {name} ya no encaja con los datos del juego")
    return raw[:pos] + struct.pack("<i", new) + raw[pos + 4 :]
