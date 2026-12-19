import json
import os
from types import SimpleNamespace

import pytest
from conftest import make_metadata

from tools import construir
from tools.cadenas import text_id
from tools.construir import (
    build_steps,
    font_notice,
    install,
    painter,
    patch_metadata,
    patch_object,
    patch_source,
    translator,
)
from tools.esquemas import SCHEMAS
from tools.lector import Field, read_fields
from tools.literales import read_literals
from tools.respaldo import load_built, sha256
from tools.rutas import METADATA, game_paths

SCHEMA = SCHEMAS["DialogueTreeSO"]
TRANSLATIONS = {
    "escenas/DTA0-P1-1.jsonl": {text_id("Go."): "Ve.", text_id("ALICE"): "no es un hablante"},
    "interfaz/hablantes.jsonl": {text_id("ALICE"): "ALICIA"},
    "escenas/OTRA.jsonl": {text_id("Hello <i>there</i>."): "de otra escena"},
}


def test_translator_looks_in_the_file_of_each_group():
    translate = translator(TRANSLATIONS, "DTA0-P1-1")
    assert translate(Field(0, 0, "Go.", "opcion")) == "Ve."
    assert translate(Field(0, 0, "ALICE", "hablantes")) == "ALICIA"


def test_translator_returns_none_without_translation():
    translate = translator(TRANSLATIONS, "DTA0-P1-1")
    assert translate(Field(0, 0, "Hello <i>there</i>.", "linea")) is None
    assert (
        translator({"interfaz/textos.jsonl": {text_id(""): "x"}}, "")(Field(0, 0, "", "textos"))
        is None
    )


def test_patch_object_without_translations_is_identical(scene):
    assert patch_object(SCHEMA, scene, {}) == scene


def test_patch_object_translates_only_what_has_translation(scene):
    patched = patch_object(SCHEMA, scene, TRANSLATIONS)
    texts = [f.text for f in read_fields(SCHEMA, patched)]
    assert texts == ["ALICIA", "Hello <i>there</i>.", "Ve.", "Not hungry enough"]


def test_patch_object_keeps_identifiers(scene):
    patched = patch_object(SCHEMA, scene, TRANSLATIONS)
    assert patched.count(b"ALICE") == scene.count(b"ALICE") - 1


CODE = {"interfaz/codigo.jsonl": {text_id("Door "): "Puerta ", text_id("internal_key"): "x"}}
DOORS = frozenset({text_id("Door ")})


def test_patch_metadata_without_translations_touches_nothing():
    data = make_metadata(["Door ", "internal_key"])
    assert patch_metadata(data, {}, DOORS) is None
    assert patch_metadata(data, TRANSLATIONS, DOORS) is None


def test_patch_metadata_translates_only_the_closed_list():
    data = make_metadata(["Door ", "internal_key"])
    assert patch_metadata(data, CODE, frozenset()) is None
    assert read_literals(patch_metadata(data, CODE, DOORS)) == [b"Puerta ", b"internal_key"]


def test_patch_source_reads_the_metadata_with_its_own_format(tmp_path):
    source = tmp_path / METADATA.rsplit("/", 1)[-1]
    source.write_bytes(make_metadata(["internal_key"]))
    assert patch_source(source, CODE, {}) is None


def image_labels(folder, labels):
    folder.mkdir(exist_ok=True)
    (folder / "imagenes.json").write_text(json.dumps(labels), encoding="utf-8")
    return folder


def test_painter_needs_image_labels(tmp_path):
    assert painter(tmp_path, tmp_path, tmp_path) is None


def test_painter_paints_nothing_without_its_font(tmp_path):
    folder = image_labels(tmp_path / "t", {"mandos": {"mando": ["A"] * 8}})
    paint = painter(folder, tmp_path, tmp_path)
    assert paint(SimpleNamespace(objects={})) is False


def test_font_notice_names_the_labels_left_without_font(tmp_path):
    assert font_notice(tmp_path, tmp_path) == ""
    folder = image_labels(tmp_path / "t", {"mandos": {"mando": ["A"] * 8}})
    assert font_notice(folder, tmp_path) == "sin fuente para pintar: mandos"


@pytest.fixture
def game(tmp_path, monkeypatch):
    """un juego inventado con dos archivos; construir se sustituye por dejar «es» en los dos."""
    game = game_paths(tmp_path)
    game.data.mkdir()
    for name in ("level1", "level2"):
        (game.data / name).write_bytes(b"en")

    def fake_build(_folder, out, _game, tick):
        out.mkdir()
        for name in ("level1", "level2"):
            (out / name).write_bytes(b"es")
            tick()
        return ["level1"]

    monkeypatch.setattr(construir, "build", fake_build)
    monkeypatch.setattr(construir, "known_hashes", lambda: {"level1": "", "level2": ""})
    return game


def test_install_replaces_the_game_files_with_what_was_built_apart(game):
    assert install(game.data, game) == ["level1"]
    assert (game.data / "level1").read_bytes() == (game.data / "level2").read_bytes() == b"es"
    assert load_built(game.built) == {"level1": sha256(game.data / "level1")}
    assert not game.staging.exists()


def test_install_touches_nothing_if_the_build_fails(game, monkeypatch):
    def broken_build(_folder, out, _game, _tick):
        out.mkdir()
        (out / "level1").write_bytes(b"a medias")
        raise ValueError("no es el original")

    monkeypatch.setattr(construir, "build", broken_build)
    with pytest.raises(ValueError):
        install(game.data, game)
    assert (game.data / "level1").read_bytes() == b"en"
    assert load_built(game.built) == {}
    assert not game.staging.exists()


def test_install_cut_halfway_leaves_whole_files_and_the_state_written(game, monkeypatch):
    replace = os.replace

    def cut_at_the_second(source, target):
        if target.name == "level2":
            raise OSError("corte")
        replace(source, target)

    monkeypatch.setattr(os, "replace", cut_at_the_second)
    with pytest.raises(OSError):
        install(game.data, game)
    assert (game.data / "level1").read_bytes() == b"es"
    assert (game.data / "level2").read_bytes() == b"en"
    assert load_built(game.built) == {"level1": sha256(game.data / "level1")}


def test_install_discards_what_an_interrupted_build_left_behind(game):
    game.staging.mkdir()
    (game.staging / "resto").write_bytes(b"de un corte anterior")
    install(game.data, game)
    assert not game.staging.exists()


def test_install_passes_on_the_progress_of_the_build(game):
    ticks = []
    install(game.data, game, lambda: ticks.append(1))
    assert len(ticks) == 2


def test_build_steps_counts_files_and_labelled_images(tmp_path, monkeypatch):
    monkeypatch.setattr(construir, "known_hashes", lambda: {"level1": "", "level2": ""})
    assert build_steps(tmp_path) == 2
    labels = {"polaroids": {"a": "A", "b": "B"}, "mandos": {"mando": ["A"] * 8}}
    assert build_steps(image_labels(tmp_path / "t", labels)) == 5
