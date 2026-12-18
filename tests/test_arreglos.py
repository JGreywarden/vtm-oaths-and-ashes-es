import struct

import pytest
from conftest import make_head

from tools.arreglos import FIXES, fix_object
from tools.cadenas import pack_string, text_id
from tools.construir import patch_object
from tools.esquemas import SCHEMAS
from tools.lector import read_fields

SCHEMA = SCHEMAS["Adhik.JournalSystem.JournalSubCategory"]
CATEGORY = (1, -4, 0, 1)
TRANSLATIONS = {"interfaz/diario.jsonl": {text_id("A quiet man."): "Un hombre callado."}}


def make_entry(name: str, category: int = 0) -> bytes:
    """ficha mínima del diario: clave, título, cuatro enteros (el último, la categoría)."""
    texts = [pack_string(text) for text in ["9", "Somebody", "A quiet man.", "<i>Clerk</i>"]]
    middle = bytes(12) + struct.pack("<i", category)
    return make_head(name) + texts[0] + texts[1] + middle + texts[2] + texts[3] + bytes(12)


def category_of(raw: bytes) -> int:
    body = read_fields(SCHEMA, raw)[1]
    return struct.unpack_from("<i", raw, body.start - 4)[0]


def test_fix_object_changes_only_the_number_of_its_object():
    raw = make_entry("EntryP2")
    fixed = fix_object(raw, read_fields(SCHEMA, raw), "EntryP2", {"EntryP2": CATEGORY})
    assert category_of(fixed) == 1 and len(fixed) == len(raw)
    assert [f.text for f in read_fields(SCHEMA, fixed)] == [
        "Somebody",
        "A quiet man.",
        "<i>Clerk</i>",
    ]


def test_fix_object_leaves_other_objects_alone():
    raw = make_entry("EntryP1")
    assert fix_object(raw, read_fields(SCHEMA, raw), "EntryP1", {"EntryP2": CATEGORY}) is raw


def test_fix_object_fails_if_the_game_no_longer_has_the_old_value():
    raw = make_entry("EntryP2", category=1)
    with pytest.raises(ValueError, match="EntryP2"):
        fix_object(raw, read_fields(SCHEMA, raw), "EntryP2", {"EntryP2": CATEGORY})


def test_patch_object_fixes_the_object_it_translates(monkeypatch):
    monkeypatch.setitem(FIXES, "EntryP2", CATEGORY)
    patched = patch_object(SCHEMA, make_entry("EntryP2"), TRANSLATIONS)
    assert category_of(patched) == 1
    assert read_fields(SCHEMA, patched)[1].text == "Un hombre callado."


def test_patch_object_without_translations_does_not_apply_the_fix(monkeypatch):
    monkeypatch.setitem(FIXES, "EntryP2", CATEGORY)
    raw = make_entry("EntryP2")
    assert patch_object(SCHEMA, raw, {}) == raw
