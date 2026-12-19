from tools.rutas import BACKUP, BUILT, DATA, DATA_FOLDER, GAME, MANIFEST, ROOT, game_paths


def test_game_paths_keeps_everything_inside_the_game_folder(tmp_path):
    root = tmp_path / "steamapps" / "common" / "juego"
    game = game_paths(root)
    assert game.data == root / DATA_FOLDER
    assert {game.backup.parent, game.built.parent, game.staging.parent} == {root}


def test_game_paths_finds_the_manifest_in_steamapps(tmp_path):
    root = tmp_path / "steamapps" / "common" / "juego"
    assert game_paths(root).manifest.parent == tmp_path / "steamapps"


def test_the_tools_use_the_game_where_the_repo_lives():
    assert game_paths(ROOT) == GAME
    assert (GAME.data, GAME.backup, GAME.built, GAME.manifest) == (DATA, BACKUP, BUILT, MANIFEST)
