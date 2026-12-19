import contextlib
import time
import tkinter as tk
from tkinter import filedialog

import pytest

from tools import instalar, ventana
from tools.rutas import DATA_FOLDER, GAME_EXE
from tools.ventana import (
    BUSY,
    LOOKING,
    NO_GAME,
    NOT_GAME,
    STATES,
    TITLE,
    WIDTH,
    WORKING,
    Window,
    drain,
    main,
    sharpen,
    start,
)


@pytest.fixture(scope="session")
def display():
    """una sola raíz de tk para todos los tests; sin pantalla (github actions) se saltan."""
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no hay pantalla donde abrir una ventana")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def top(display):
    top = tk.Toplevel(display)
    top.withdraw()
    yield top
    with contextlib.suppress(tk.TclError):
        top.destroy()


@pytest.fixture
def script(monkeypatch):
    """instalar de mentira: da dos pasos y deja el juego como diga el guion."""
    script = {
        None: ("", "original"),
        "instalar": ("Listo.", "instalado"),
        "desinstalar": ("Quitada.", "original"),
    }

    def work(action, _game, tick):
        tick()
        tick()
        return script[action]

    monkeypatch.setattr(ventana, "work", work)
    monkeypatch.setattr(ventana, "steps", lambda action: 2 if action == "instalar" else 0)
    monkeypatch.setattr(ventana, "POLL", 1)
    return script


def settle(window: Window, seconds: float = 5) -> None:
    """deja correr la ventana hasta que acaba el trabajo que tiene en marcha."""
    limit = time.monotonic() + seconds
    while window.events is not None and time.monotonic() < limit:
        window.root.update()
        time.sleep(0.005)
    assert window.events is None


def states(*buttons) -> list[str]:
    return [str(button["state"]) for button in buttons]


def make_game(root):
    (root / DATA_FOLDER).mkdir(parents=True)
    (root / GAME_EXE).write_bytes(b"")
    return root


def test_start_and_drain_carry_the_steps_and_the_result_across_threads():
    events = start(lambda tick: (tick(), tick(), "fin")[-1])
    ticks, result, limit = 0, None, time.monotonic() + 5
    while result is None and time.monotonic() < limit:
        more, result = drain(events)
        ticks += more
    assert (ticks, result) == (2, "fin")


def test_drain_of_a_job_that_has_not_moved():
    events = start(lambda _tick: time.sleep(0.05) or "fin")
    assert drain(events) == (0, None)


def test_sharpen_never_fails_where_there_is_nothing_to_sharpen():
    sharpen()


def test_window_without_a_game_only_lets_you_choose_a_folder(top):
    window = Window(top, None)
    assert window.message["text"] == NO_GAME
    assert states(window.install, window.remove) == ["disabled", "disabled"]
    assert states(window.pick, window.leave) == ["normal", "normal"]


def test_window_looks_at_the_game_as_soon_as_it_opens(top, script, tmp_path):
    window = Window(top, tmp_path)
    assert window.message["text"] == LOOKING
    assert states(window.install, window.pick, window.leave) == ["disabled"] * 3
    settle(window)
    assert str(tmp_path) in window.path["text"]
    assert window.status["text"] == STATES["original"]
    assert window.install["text"] == "Instalar"
    assert states(window.install, window.remove, window.pick, window.leave) == ["normal"] * 4


def test_window_offers_to_reinstall_what_is_already_installed(top, script, tmp_path):
    script[None] = ("", "instalado")
    window = Window(top, tmp_path)
    settle(window)
    assert window.install["text"] == "Reinstalar"


def test_window_fills_the_bar_when_the_translation_goes_in(top, script, tmp_path):
    window = Window(top, tmp_path)
    settle(window)
    window.launch("instalar")
    assert window.message["text"] == WORKING["instalar"]
    assert str(window.bar["mode"]) == "determinate" and float(window.bar["maximum"]) == 2
    settle(window)
    assert window.done == 2
    assert window.message["text"] == "Listo."
    assert window.status["text"] == STATES["instalado"]
    assert float(window.bar["value"]) == float(window.bar["maximum"])


def test_window_leaves_the_bar_empty_when_nothing_was_done(top, script, tmp_path):
    script["instalar"] = ("El juego está abierto.", "original")
    window = Window(top, tmp_path)
    settle(window)
    window.launch("instalar")
    settle(window)
    assert window.message["text"] == "El juego está abierto."
    assert float(window.bar["value"]) == 0


def test_window_shows_a_moving_bar_for_what_does_not_report_steps(top, script, tmp_path):
    script[None] = ("", "instalado")
    window = Window(top, tmp_path)
    settle(window)
    window.launch("desinstalar")
    assert str(window.bar["mode"]) == "indeterminate"
    settle(window)
    assert window.message["text"] == "Quitada."
    assert float(window.bar["value"]) == float(window.bar["maximum"])


def test_window_does_not_close_while_it_works(top, script, tmp_path):
    window = Window(top, tmp_path)
    window.close()
    assert window.message["text"] == BUSY and top.winfo_exists()
    settle(window)
    window.close()
    assert not top.winfo_exists()


def test_window_only_takes_a_folder_with_the_game(top, script, tmp_path, monkeypatch):
    window = Window(top, None)
    monkeypatch.setattr(filedialog, "askdirectory", lambda **_options: "")
    window.choose()
    assert window.message["text"] == NO_GAME
    monkeypatch.setattr(filedialog, "askdirectory", lambda **_options: str(tmp_path))
    window.choose()
    assert window.message["text"] == NOT_GAME and window.folder is None
    game = make_game(tmp_path / "juego")
    monkeypatch.setattr(filedialog, "askdirectory", lambda **_options: str(game))
    window.choose()
    settle(window)
    assert window.folder == game and window.status["text"] == STATES["original"]


def test_main_checks_itself_on_request(monkeypatch, capsys):
    monkeypatch.setattr(ventana, "Window", lambda *_args: pytest.fail("no debe abrir la ventana"))
    main(["--comprobar"])
    assert "Comprobación correcta" in capsys.readouterr().out


def test_main_opens_the_window(top, monkeypatch):
    top.mainloop = lambda: None
    monkeypatch.setattr(ventana.tk, "Tk", lambda: top)
    monkeypatch.setattr(ventana, "installed_game", lambda: None)
    main([])
    assert top.title() == TITLE


def test_every_message_fits_in_the_space_the_window_keeps_for_it(top):
    """el hueco del mensaje tiene alto fijo: lo que no cabe se corta por abajo."""
    window = Window(top, None)
    texts = [text for text in vars(instalar).values() if isinstance(text, str)]
    texts += [NO_GAME, NOT_GAME, LOOKING, BUSY, *WORKING.values()]
    room = window.message.winfo_reqheight()
    probe = tk.Label(top, wraplength=WIDTH, justify="left")
    for text in texts:
        probe["text"] = text.format(
            installed="26779970",
            known="26779971",
            name="x" * 40,
            needed=400,
            free=399,
            error="e" * 120,
            files=302,
            hashes=18,
        )
        assert probe.winfo_reqheight() <= room, text


def test_window_opens_the_licences_the_exe_carries(top, tmp_path, monkeypatch):
    assert str(Window(top, None).legal["state"]) == "disabled"
    notices, opened = tmp_path / "LICENCIAS.txt", []
    notices.write_text("MIT", encoding="utf-8")
    monkeypatch.setattr(ventana, "NOTICES", notices)
    monkeypatch.setattr(ventana.os, "startfile", opened.append, raising=False)
    window = Window(tk.Toplevel(top), None)
    assert str(window.legal["state"]) == "normal"
    window.legal.invoke()
    assert opened == [notices]
