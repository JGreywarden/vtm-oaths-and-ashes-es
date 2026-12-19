"""ventana del instalador: enseña cómo está el juego, lanza cada acción y pinta su avance.

no decide nada: lo que se puede hacer y lo que se dice sale de tools/instalar.py.
"""

import contextlib
import ctypes
import os
import queue
import sys
import threading
import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import filedialog, font, ttk

from tools.instalar import VERSION, installed_game, is_game, self_check, steps, work
from tools.rutas import ROOT, game_paths

TITLE = "Oaths & Ashes en español"
HEADING = "Vampire: The Masquerade - Oaths & Ashes"
SUBHEADING = f"Traducción al español · versión {VERSION}"
# las medidas van en puntos («p») para que crezcan con la escala de la pantalla
WIDTH, MARGIN, GAP = "400p", "14p", "8p"
# avisos legales y licencias; solo existe dentro del .exe, que lo genera al construirse
NOTICES = ROOT / "LICENCIAS.txt"
# cada cuánto (ms) mira la ventana si el trabajo ha avanzado
POLL = 100
STATES = {
    "instalado": "La traducción está instalada.",
    "original": "El juego está en inglés, sin la traducción.",
    "desconocido": (
        "Los archivos del juego no son los originales ni los de esta traducción. Puedes "
        "instalarla o quitarla; si no se deja, verifica la integridad de los archivos "
        "del juego en Steam."
    ),
}
NO_GAME = (
    "No encuentro el juego. Pulsa «Elegir carpeta…» y señala la carpeta donde está "
    "instalado.\n(En Steam: clic derecho en el juego > Administrar > Ver archivos locales.)"
)
NOT_GAME = "En esa carpeta no está el juego. Elige la que contiene su ejecutable."
LOOKING = "Comprobando los archivos del juego…"
WORKING = {
    "instalar": "Instalando la traducción… Tarda alrededor de un minuto.",
    "desinstalar": "Quitando la traducción…",
}
BUSY = "Espera a que termine: cerrar ahora podría dejar el juego a medias."
# en qué estado acaba el juego cuando la acción ha salido bien
DONE = {"instalar": "instalado", "desinstalar": "original"}


def start(job: Callable[[Callable[[], None]], object]) -> queue.Queue:
    """lanza el trabajo en otro hilo, porque la ventana se congela si lo hace el suyo.

    por la cola llega un none por cada paso y, al final, lo que devuelve el trabajo.
    """
    events: queue.Queue = queue.Queue()

    def run() -> None:
        events.put(job(lambda: events.put(None)))

    threading.Thread(target=run, daemon=True).start()
    return events


def drain(events: queue.Queue) -> tuple[int, object]:
    """pasos dados desde la última mirada y, si el trabajo ha acabado, su resultado."""
    ticks, result = 0, None
    with contextlib.suppress(queue.Empty):
        while result is None:
            result = events.get_nowait()
            ticks += result is None
    return ticks, result


def sharpen() -> None:
    """sin esto, windows estira la ventana en las pantallas densas y el texto sale borroso."""
    with contextlib.suppress(AttributeError, OSError):
        ctypes.windll.shcore.SetProcessDpiAwareness(1)


class Window:
    """la ventana entera: un estado, una barra, un mensaje y cuatro botones."""

    def __init__(self, root: tk.Tk | tk.Toplevel, folder: Path | None) -> None:
        self.root, self.folder = root, folder
        self.events, self.action, self.total, self.done = None, None, 0, 0
        root.title(TITLE)
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.layout(ttk.Frame(root, padding=MARGIN))
        if folder:
            self.launch(None)
        else:
            self.show(None, NO_GAME)

    def layout(self, frame: ttk.Frame) -> None:
        frame.grid()
        big = font.nametofont("TkDefaultFont").copy()
        big.configure(size=13, weight="bold")
        ttk.Label(frame, text=HEADING, font=big).grid(sticky="w")
        ttk.Label(frame, text=SUBHEADING).grid(sticky="w", pady=(0, MARGIN))
        self.path = ttk.Label(frame, wraplength=WIDTH)
        self.status = ttk.Label(frame, wraplength=WIDTH)
        self.bar = ttk.Progressbar(frame, length=WIDTH)
        # alto fijo: la ventana no cambia de tamaño con cada mensaje
        self.message = tk.Label(frame, wraplength=WIDTH, justify="left", anchor="nw", height=7)
        for row in (self.path, self.status, self.bar, self.message):
            row.grid(sticky="we", pady=(0, GAP))
        self.buttons(ttk.Frame(frame))

    def buttons(self, row: ttk.Frame) -> None:
        """las licencias, a la izquierda y siempre a mano; lo que toca el juego, a la derecha."""
        row.grid(sticky="we")
        row.columnconfigure(0, weight=1)
        # con el margen de serie, el rótulo más largo toca los bordes de su botón
        ttk.Style(row).configure("Wide.TButton", padding=("6p", 0))
        self.legal = ttk.Button(row, text="Licencias", command=self.licenses)
        self.legal["state"] = "normal" if NOTICES.is_file() else "disabled"
        self.install = ttk.Button(row, command=lambda: self.launch("instalar"))
        self.remove = ttk.Button(row, text="Quitar", command=lambda: self.launch("desinstalar"))
        self.pick = ttk.Button(row, text="Elegir carpeta…", command=self.choose)
        self.pick["style"] = "Wide.TButton"
        self.leave = ttk.Button(row, text="Salir", command=self.close)
        self.legal.grid(row=0, column=0, sticky="w")
        for column, button in enumerate((self.pick, self.install, self.remove, self.leave), 1):
            button.grid(row=0, column=column, padx=(GAP, 0))

    def licenses(self) -> None:
        """abre los avisos con el programa que windows tenga para los archivos de texto."""
        os.startfile(NOTICES)

    def enable(self, actions: bool, others: bool) -> None:
        """mientras se trabaja no se puede pulsar nada; sin juego, tampoco instalar ni quitar."""
        for button in (self.install, self.remove):
            button["state"] = "normal" if actions else "disabled"
        for button in (self.pick, self.leave):
            button["state"] = "normal" if others else "disabled"

    def show(self, state: str | None, message: str) -> None:
        """pinta lo que se sabe del juego y deja pulsar solo lo que tiene sentido."""
        self.path["text"] = f"Juego: {self.folder}" if self.folder else "Juego: sin encontrar"
        self.status["text"] = STATES.get(state, "")
        self.message["text"] = message
        self.install["text"] = "Reinstalar" if state == "instalado" else "Instalar"
        self.enable(self.folder is not None, True)

    def launch(self, action: str | None) -> None:
        """manda el trabajo a otro hilo y deja la ventana libre para pintar el avance.

        sin acción, solo se mira el juego. lo que no avisa de sus pasos lleva una barra
        que va y viene.
        """
        game = game_paths(self.folder)
        self.action, self.total, self.done = action, steps(action), 0
        self.enable(False, False)
        self.message["text"] = WORKING.get(action, LOOKING)
        mode = "determinate" if self.total else "indeterminate"
        self.bar.configure(mode=mode, maximum=self.total or 100, value=0)
        if not self.total:
            self.bar.start()
        self.events = start(lambda tick: work(action, game, tick))
        self.root.after(POLL, self.poll)

    def poll(self) -> None:
        ticks, result = drain(self.events)
        self.done = min(self.done + ticks, self.total)
        if self.total:
            self.bar["value"] = self.done
        if result is None:
            self.root.after(POLL, self.poll)
        else:
            self.finish(*result)

    def finish(self, message: str, state: str) -> None:
        """la barra acaba llena solo si la acción ha dejado el juego como se pretendía."""
        self.events = None
        self.bar.stop()
        self.bar.configure(mode="determinate", maximum=1, value=int(DONE.get(self.action) == state))
        self.show(state, message)

    def choose(self) -> None:
        answer = filedialog.askdirectory(title="Carpeta del juego", mustexist=True)
        if answer and is_game(Path(answer)):
            self.folder = Path(answer)
            self.launch(None)
        elif answer:
            self.message["text"] = NOT_GAME

    def close(self) -> None:
        """cerrar a mitad de una instalación cortaría el trabajo: se espera a que acabe."""
        if self.events is None:
            self.root.destroy()
        else:
            self.message["text"] = BUSY


def main(args: list[str]) -> None:
    if args == ["--comprobar"]:
        print(self_check())
        return
    sharpen()
    root = tk.Tk()
    Window(root, installed_game())
    root.mainloop()


if __name__ == "__main__":
    main(sys.argv[1:])
