from types import SimpleNamespace

import pytest

from tools import licencias
from tools.licencias import (
    BUNDLED,
    is_notice,
    notices,
    package_notice,
    python_notice,
    titled,
    write,
)


def test_titled_frames_a_text_under_its_name():
    assert titled("Uno", "\ntexto\n\n").splitlines()[1:] == ["Uno", "=" * 78, "", "texto"]


def test_is_notice_only_takes_the_licence_files_next_to_the_metadata():
    assert is_notice("pkg-1.0.dist-info/licenses/LICENSE")
    assert is_notice("pkg-1.0.dist-info\\LICENSE-MIT")
    assert is_notice("pkg-1.0.dist-info/NOTICE")
    assert not is_notice("pkg-1.0.dist-info/METADATA")
    assert not is_notice("pkg/vendor/LICENSE")


@pytest.mark.parametrize("name", BUNDLED)
def test_every_bundled_package_brings_its_licence(name):
    text = package_notice(name)
    assert name.lower().replace("-", "_") in text.splitlines()[1].lower().replace("-", "_")
    assert len(text) > 500


def test_package_notice_refuses_a_package_without_licence(monkeypatch):
    bare = SimpleNamespace(name="sin", version="1.0", files=["sin-1.0.dist-info/METADATA"])
    monkeypatch.setattr(licencias.metadata, "distribution", lambda _name: bare)
    with pytest.raises(ValueError, match="sin no trae su licencia"):
        package_notice("sin")


def test_python_notice_is_the_licence_of_the_interpreter():
    assert "PYTHON SOFTWARE FOUNDATION LICENSE" in python_notice()


def test_notices_open_with_the_legal_notice_of_the_mod():
    text = notices()
    order = [
        "Esta traducción",
        "MIT License",
        "SIL OPEN FONT LICENSE",
        "PYTHON SOFTWARE FOUNDATION",
    ]
    assert sorted(order, key=text.index) == order
    assert "fmod" not in text.lower()


def test_write_leaves_the_notices_in_a_file(tmp_path):
    path = write(tmp_path / "sub" / "LICENCIAS.txt")
    assert path.read_text(encoding="utf-8") == notices()
