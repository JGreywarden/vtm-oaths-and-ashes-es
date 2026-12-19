import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

from tools import instalar
from tools.instalar import (
    FAILED,
    INSTALLED,
    LEFTOVERS,
    NOTHING,
    OTHER_FONT,
    RUNNING,
    SPACE,
    UNINSTALLED,
    Facts,
    blocker,
    can_write,
    file_hashes,
    find_game,
    game_state,
    gather,
    install_mod,
    installed_game,
    is_game,
    library_game,
    own_folder,
    perform,
    refresh_backup,
    self_check,
    state,
    steam_folder,
    steam_games,
    steps,
    uninstall_mod,
    vdf_values,
    work,
)
from tools.respaldo import load_built, save_built
from tools.rutas import DATA_FOLDER, GAME_EXE, MANIFEST_NAME, ROOT, game_paths

ORIGINAL = {"level1": b"uno", "sub/meta.dat": b"dos"}
HASHES = {name: hashlib.sha256(content).hexdigest() for name, content in ORIGINAL.items()}
READY = Facts(running=False, build="7", writable=True, free=10**12)


def make_game(root: Path) -> Path:
    """un juego inventado: el ejecutable vacío y dos archivos de datos."""
    for name, content in ORIGINAL.items():
        (root / DATA_FOLDER / name).parent.mkdir(parents=True, exist_ok=True)
        (root / DATA_FOLDER / name).write_bytes(content)
    (root / GAME_EXE).write_bytes(b"")
    return root


def translate(game) -> None:
    for name in ORIGINAL:
        (game.data / name).write_bytes(b"es")
    save_built(ORIGINAL, game.data, game.built)


@pytest.fixture
def game(tmp_path, monkeypatch):
    """el juego inventado, con construir sustituido por escribir «es» en sus archivos."""
    monkeypatch.setattr(instalar, "known_hashes", lambda: HASHES)
    monkeypatch.setattr(instalar, "known_build", lambda: "7")
    monkeypatch.setattr(instalar, "install", lambda _folder, game, _tick: translate(game))
    return game_paths(make_game(tmp_path / "steamapps" / "common" / "juego"))


def test_is_game_needs_the_executable_and_the_data_folder(tmp_path):
    assert not is_game(tmp_path)
    (tmp_path / GAME_EXE).write_bytes(b"")
    assert not is_game(tmp_path)
    assert is_game(make_game(tmp_path))


def test_own_folder_is_the_repo_or_where_the_exe_was_left(tmp_path, monkeypatch):
    assert own_folder() == ROOT
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "instalador.exe"))
    assert own_folder() == tmp_path


def test_steam_folder_is_a_folder_or_nothing():
    assert steam_folder() is None or isinstance(steam_folder(), Path)


def test_vdf_values_undoes_the_doubled_backslashes():
    text = '"libraryfolders"\n{\n\t"0"\n\t{\n\t\t"path"\t\t"C:\\\\Juegos\\\\Steam"\n\t}\n'
    text += '\t"1"\n\t{\n\t\t"path"\t\t"D:\\\\Otra"\n\t\t"label"\t\t""\n\t}\n}\n'
    assert vdf_values(text, "path") == ["C:\\Juegos\\Steam", "D:\\Otra"]
    assert vdf_values(text, "installdir") == []


def write_manifest(library: Path, folder: str) -> None:
    (library / "steamapps").mkdir(parents=True, exist_ok=True)
    text = f'"AppState"\n{{\n\t"installdir"\t\t"{folder}"\n}}\n'
    (library / "steamapps" / MANIFEST_NAME).write_text(text, encoding="utf-8")


def test_library_game_follows_the_manifest(tmp_path):
    assert library_game(tmp_path) is None
    write_manifest(tmp_path, "Mi juego")
    assert library_game(tmp_path) == tmp_path / "steamapps" / "common" / "Mi juego"


def test_steam_games_looks_in_every_library(tmp_path):
    steam, other = tmp_path / "steam", tmp_path / "otra"
    write_manifest(other, "juego")
    doubled = [str(path).replace("\\", "\\\\") for path in (steam, other)]
    index = "".join(
        f'\t"{n}"\n\t{{\n\t\t"path"\t\t"{path}"\n\t}}\n' for n, path in enumerate(doubled)
    )
    (steam / "steamapps").mkdir(parents=True)
    (steam / "steamapps" / "libraryfolders.vdf").write_text(index, encoding="utf-8")
    assert steam_games(steam) == [other / "steamapps" / "common" / "juego"]


def test_steam_games_is_empty_without_steam(tmp_path):
    assert steam_games(None) == []
    assert steam_games(tmp_path) == []


def test_find_game_takes_the_first_folder_with_the_game(tmp_path):
    game = make_game(tmp_path / "juego")
    assert find_game([tmp_path / "vacia", game, tmp_path]) == game
    assert find_game([tmp_path / "vacia"]) is None


def test_installed_game_looks_next_to_the_installer_and_then_in_steam(tmp_path, monkeypatch):
    steam, game = tmp_path / "steam", make_game(tmp_path / "steamapps" / "common" / "juego")
    write_manifest(tmp_path, "juego")
    (steam / "steamapps").mkdir(parents=True)
    index = '\t"path"\t\t"{}"\n'.format(str(tmp_path).replace("\\", "\\\\"))
    (steam / "steamapps" / "libraryfolders.vdf").write_text(index, encoding="utf-8")
    monkeypatch.setattr(instalar, "own_folder", lambda: tmp_path / "descargas")
    monkeypatch.setattr(instalar, "steam_folder", lambda: None)
    assert installed_game() is None
    monkeypatch.setattr(instalar, "steam_folder", lambda: steam)
    assert installed_game() == game
    monkeypatch.setattr(instalar, "own_folder", lambda: make_game(tmp_path / "descargas"))
    assert installed_game() == tmp_path / "descargas"


def test_can_write_tries_to_create_a_file(tmp_path):
    assert can_write(tmp_path)
    assert not can_write(tmp_path / "no_existe")
    assert list(tmp_path.iterdir()) == []


def test_gather_looks_at_the_game_and_its_disk(game, monkeypatch):
    monkeypatch.setattr(instalar, "game_running", lambda: False)
    game.manifest.write_text('"AppState"\n{\n\t"buildid"\t\t"7"\n}\n', encoding="utf-8")
    facts = gather(game)
    assert (facts.running, facts.build, facts.writable) == (False, "7", True)
    assert facts.free > 0


def test_blocker_lets_through_what_is_ready():
    assert blocker(READY, 1, "7") is None
    assert blocker(READY._replace(build=None), 1, "7") is None


def test_blocker_gives_the_first_reason_not_to_start():
    assert blocker(READY._replace(running=True, build="8"), 1, "7") == RUNNING
    outdated = blocker(READY._replace(build="8", writable=False), 1, "7")
    assert "tienes la versión 8" in outdated and "para la 7" in outdated
    assert "escribir" in blocker(READY._replace(writable=False, free=0), 1, "7")
    short = blocker(READY._replace(free=5 * 2**20), 400 * 2**20, "7")
    assert "400 MB" in short and "hay 5" in short


def test_file_hashes_marks_what_is_missing(game):
    (game.data / "level1").unlink()
    assert file_hashes(HASHES, game.data) == {
        "level1": None,
        "sub/meta.dat": HASHES["sub/meta.dat"],
    }


def test_state_tells_the_mod_from_the_original():
    original = {"a": "1", "b": "2"}
    assert state(original, original, {}) == "original"
    assert state({"a": "x", "b": "2"}, original, {"a": "x"}) == "instalado"
    assert state({"a": "x", "b": "2"}, original, {}) == "desconocido"
    assert state({"a": "x", "b": None}, original, {"a": "x"}) == "desconocido"


def test_state_is_original_when_steam_has_put_the_files_back():
    original = {"a": "1"}
    assert state(original, original, {"a": "x"}) == "original"


def test_game_state_reads_the_real_files(game):
    assert game_state(game) == "original"
    translate(game)
    assert game_state(game) == "instalado"
    (game.data / "level1").write_bytes(b"otra cosa")
    assert game_state(game) == "desconocido"


def test_refresh_backup_copies_a_verified_original(game):
    refresh_backup("sub/meta.dat", HASHES["sub/meta.dat"], game)
    assert (game.backup / "sub" / "meta.dat").read_bytes() == ORIGINAL["sub/meta.dat"]


def test_refresh_backup_keeps_a_good_backup_whatever_the_game_has(game):
    refresh_backup("level1", HASHES["level1"], game)
    (game.data / "level1").write_bytes(b"es")
    refresh_backup("level1", HASHES["level1"], game)
    assert (game.backup / "level1").read_bytes() == ORIGINAL["level1"]


def test_refresh_backup_replaces_the_backup_of_an_older_version(game):
    game.backup.mkdir()
    (game.backup / "level1").write_bytes(b"de antes del parche")
    refresh_backup("level1", HASHES["level1"], game)
    assert (game.backup / "level1").read_bytes() == ORIGINAL["level1"]


def test_refresh_backup_never_trusts_a_file_that_is_not_the_original(game):
    game.backup.mkdir()
    (game.backup / "level1").write_bytes(b"de antes del parche")
    (game.data / "level1").write_bytes(b"de otro mod")
    with pytest.raises(ValueError, match="level1"):
        refresh_backup("level1", HASHES["level1"], game)
    assert (game.backup / "level1").read_bytes() == b"de antes del parche"
    (game.data / "level1").unlink()
    with pytest.raises(ValueError, match="level1"):
        refresh_backup("level1", HASHES["level1"], game)


def test_install_mod_backs_up_before_building(game):
    assert install_mod(game, script=Path(__file__)) == INSTALLED
    assert (game.backup / "level1").read_bytes() == ORIGINAL["level1"]
    assert (game.backup / "sub" / "meta.dat").read_bytes() == ORIGINAL["sub/meta.dat"]
    assert game_state(game) == "instalado"


def test_install_mod_reports_each_backup_it_checks(game):
    ticks = []
    install_mod(game, lambda: ticks.append(1))
    assert len(ticks) == len(ORIGINAL)


def test_install_mod_warns_when_the_handwriting_font_is_missing(game, tmp_path):
    assert install_mod(game, script=tmp_path / "sin_fuente.ttf") == f"{INSTALLED}\n{OTHER_FONT}"


def test_install_mod_builds_nothing_from_a_file_that_is_not_the_original(game):
    (game.data / "sub" / "meta.dat").write_bytes(b"de otro mod")
    with pytest.raises(ValueError, match="meta.dat"):
        install_mod(game)
    assert (game.data / "level1").read_bytes() == ORIGINAL["level1"]
    assert load_built(game.built) == {}


def test_uninstall_mod_puts_the_originals_back(game):
    install_mod(game)
    assert uninstall_mod(game) == UNINSTALLED
    assert game_state(game) == "original"
    assert load_built(game.built) == {}
    assert (game.backup / "level1").read_bytes() == ORIGINAL["level1"]


def test_uninstall_mod_has_nothing_to_do_on_an_untouched_game(game):
    assert uninstall_mod(game) == NOTHING
    assert not game.built.exists()


def test_uninstall_mod_says_so_when_a_file_is_left_without_its_original(game):
    install_mod(game)
    (game.backup / "level1").unlink()
    assert uninstall_mod(game) == LEFTOVERS
    assert (game.data / "sub" / "meta.dat").read_bytes() == ORIGINAL["sub/meta.dat"]


def test_perform_checks_everything_before_acting(game):
    assert perform("instalar", game, READY._replace(running=True)) == RUNNING
    assert game_state(game) == "original"
    assert not game.backup.exists()


def test_perform_returns_what_the_action_says(game):
    assert perform("instalar", game, READY).startswith(INSTALLED)
    assert perform("desinstalar", game, READY) == UNINSTALLED


def test_perform_turns_any_error_into_a_message(game, monkeypatch):
    (game.data / "level1").write_bytes(b"de otro mod")
    assert "level1" in perform("instalar", game, READY)

    def broken(_game, _tick):
        raise PermissionError("acceso denegado")

    monkeypatch.setitem(instalar.ACTIONS, "desinstalar", broken)
    assert perform("desinstalar", game, READY) == FAILED.format(error="acceso denegado")


def test_steps_only_counts_what_installing_reports(monkeypatch):
    monkeypatch.setattr(instalar, "known_hashes", lambda: HASHES)
    monkeypatch.setattr(instalar, "build_steps", lambda _folder: 5)
    assert steps("instalar") == len(HASHES) + 5
    assert steps("desinstalar") == steps(None) == 0


def test_work_acts_and_says_how_the_game_is_left(game, monkeypatch):
    monkeypatch.setattr(instalar, "gather", lambda _game: READY)
    assert work(None, game) == ("", "original")
    ticks = []
    message, left = work("instalar", game, lambda: ticks.append(1))
    assert message.startswith(INSTALLED) and left == "instalado"
    assert ticks
    assert work("desinstalar", game) == (UNINSTALLED, "original")


def test_work_never_lets_an_error_out_of_its_thread(game, monkeypatch):
    def broken(_game):
        raise OSError("disco desconectado")

    monkeypatch.setattr(instalar, "gather", broken)
    assert work("instalar", game) == (FAILED.format(error="disco desconectado"), "desconocido")


def test_perform_asks_for_the_space_of_each_action(game):
    facts = READY._replace(free=SPACE["desinstalar"])
    assert "Falta espacio" in perform("instalar", game, facts)
    assert perform("desinstalar", game, facts) == NOTHING


def test_self_check_finds_every_piece_without_the_game():
    assert self_check().startswith("Comprobación correcta")


def test_self_check_fails_when_a_piece_is_missing(monkeypatch):
    monkeypatch.setattr(instalar, "load_translations", lambda _folder: {})
    with pytest.raises(ValueError, match="falta"):
        self_check()


def test_unitypy_loads_with_the_empty_module_the_exe_puts_in_place_of_fmod():
    """en otro proceso: el módulo vacío no debe colarse en el resto de los tests."""
    code = "import tools.sin_fmod, UnityPy, fmod_toolkit; print(vars(fmod_toolkit).get('__file__'))"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert result.stdout.strip() == "None", result.stderr
