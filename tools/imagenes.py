"""rótulos en español sobre las imágenes del juego que llevan texto dibujado.

el repo no guarda ninguna imagen: traduccion/imagenes.json solo lleva el texto de cada
rótulo. al construir se borra el rótulo original de la textura y se pinta el nuevo, y la
textura se guarda dentro de su archivo .assets (los .resS no se tocan).
"""

import io
import json
import math
import random
import re
import zlib
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageMath, ImageStat

from tools.juego import load_file

Maker = Callable[[int], ImageFont.FreeTypeFont]
Box = tuple[int, int, int, int]


class Hand(NamedTuple):
    """una letra manuscrita y la forma que se le da al pie de foto.

    letra alta, estrecha e inclinada, con las mayúsculas más altas (caps) y trazo de
    rotulador de punta biselada (nib, en cuerpos de letra).
    """

    maker: Maker
    body: int
    caps: float
    slant: float
    narrow: float
    nib: float


# con qué se pinta cada tipo de rótulo: una letra con su forma (polaroids) o una fuente
Makers = dict[str, Hand | Maker]

LABELS = "imagenes.json"
KINDS = ("polaroids", "mandos")
# letras para los pies de foto, por orden: archivo, peso (0 si la fuente no es variable)
# y forma del pie. la primera es la que eligió el usuario; viene con windows y su
# licencia no deja repartirla. la segunda es libre (ofl) y va con el mod por si falta la
# primera; su forma está ajustada para que el pie se parezca al de la otra
SCRIPTS = (
    (Path("C:/Windows/Fonts/segoesc.ttf"), 0, (52, 1.45, 0.74, 0.54, 0.06)),
    (Path(__file__).parent / "fuentes" / "Caveat.ttf", 600, (60, 1.3, 0.5, 0.8, 0.04)),
)
# fuente del propio juego para los rótulos del mando; va incrustada en resources.assets
GAME_FONT = "CormorantGaramond-Medium"
FONT_FILE = "resources.assets"

# se dibuja a cuatro veces el tamaño y se reduce: el trazo queda más limpio
OVERSAMPLE = 4
# lo que se aparta del fondo más que esto es tinta: en el papel de la foto, que tiene
# manchas, hace falta más distancia que en la barra negra del mando, donde hay que
# llevarse también la sombra de las letras
PAPER_STEP = 12
BAR_STEP = 4
# radio con que el fondo de alrededor rellena el hueco de la tinta
FILL = 12
# ventana de la mediana que reconstruye el fondo: más ancha que cualquier trazo
WINDOW = 31

# polaroid del diario: todas miden 681 por 724 y comparten marco, así que la franja del
# pie, su centro y su giro valen para todas (medidos sobre la textura)
STRIP = ((36, 500), (580, 618), (566, 706), (16, 592))
CENTRE = (292, 601)
TILT = math.degrees(math.atan2(113, 505))
INK = (62, 66, 72)
NIB_ANGLE = -38
# ancho que cabe en la franja; un pie más largo se estrecha hasta caber
LIMIT = 480
CAPTION_MAX = 28
UPPER = re.compile(r"[A-ZÁÉÍÓÚÜÑ]+|[^A-ZÁÉÍÓÚÜÑ]+")

# esquema del mando: ocho rótulos en sitios fijos, medidos sobre la textura de 1400 de
# ancho (las de 2800 son la misma al doble). cada casilla es el lado al que se alinea el
# texto y la zona de su barra que ocupa el rótulo original
WIDTH = 1400
SLOTS: tuple[tuple[str, Box], ...] = (
    ("der", (20, 40, 282, 68)),
    ("der", (20, 290, 282, 314)),
    ("der", (20, 347, 282, 371)),
    ("izq", (1074, 40, 1320, 68)),
    ("izq", (1074, 222, 1320, 246)),
    ("izq", (1074, 262, 1320, 286)),
    ("izq", (1074, 315, 1320, 339)),
    ("izq", (1074, 355, 1320, 379)),
)
LABEL_BODY = 24
# píxeles de barra que tiene un rótulo, a 1400 de ancho
LABEL_ROOM = 230
BRIGHT = 110


def load_labels(folder: Path) -> dict:
    """rótulos de un árbol de traducción; sin archivo no hay ninguno."""
    path = folder / LABELS
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def font_maker(source: Path | bytes, weight: int = 0) -> Maker:
    """la fuente a cualquier cuerpo, desde un archivo o desde los bytes de un ttf."""

    def make(size: int) -> ImageFont.FreeTypeFont:
        data = io.BytesIO(source) if isinstance(source, bytes) else str(source)
        font = ImageFont.truetype(data, size)
        if weight:
            font.set_variation_by_axes([weight])
        return font

    return make


def script_hand(scripts: tuple = SCRIPTS) -> Hand | None:
    """la primera letra manuscrita que hay en el equipo, con su forma."""
    for file, weight, shape in scripts:
        if file.exists():
            return Hand(font_maker(file, weight), *shape)
    return None


def ink_mask(grey: Image.Image, zone: Image.Image, step: int, window: int) -> Image.Image:
    """lo que se aparta del fondo dentro de la zona: la tinta del rótulo y su sombra."""
    background = grey.filter(ImageFilter.MedianFilter(window))
    apart = ImageChops.difference(grey, background).point(lambda v: 255 if v > step else 0)
    return ImageChops.multiply(apart, zone).filter(ImageFilter.MaxFilter(9))


def frame(polygon: tuple, size: tuple[int, int], margin: int) -> Box:
    """recuadro que contiene el polígono con un margen, sin salirse de la imagen."""
    xs, ys = [x for x, _ in polygon], [y for _, y in polygon]
    left, top = max(min(xs) - margin, 0), max(min(ys) - margin, 0)
    return left, top, min(max(xs) + margin, size[0]), min(max(ys) + margin, size[1])


def share(band: Image.Image, weight: Image.Image) -> Image.Image:
    """divide una banda difuminada entre el peso de los píxeles que la formaron."""

    def ratio(args: dict):
        return args["convert"](
            args["min"](args["band"] * 255 / args["max"](args["weight"], 1), 255), "L"
        )

    return ImageMath.lambda_eval(ratio, band=band, weight=weight)


def spread(image: Image.Image, keep: Image.Image, radius: int) -> tuple[Image.Image, Image.Image]:
    """media de los píxeles que se conservan alrededor de cada punto, y cuánto pesan."""
    held = Image.composite(image, Image.new(image.mode, image.size), keep)
    blur = ImageFilter.GaussianBlur(radius)
    weight = keep.filter(blur)
    bands = [share(band, weight) for band in held.filter(blur).split()]
    return Image.merge(image.mode, bands), weight


def filled(image: Image.Image, keep: Image.Image, radius: int) -> Image.Image:
    """la imagen rehecha solo con los píxeles que se conservan.

    en mitad de un hueco grande casi no llega nada de cerca: ahí se toma de más lejos.
    """
    near, weight = spread(image, keep, radius)
    far, _ = spread(image, keep, radius * 4)
    return Image.composite(near, far, weight.point(lambda v: min(v * 4, 255)))


def erase(image: Image.Image, polygon: tuple, step: int, scale: int = 1) -> Image.Image:
    """borra un rótulo: tapa su tinta con el fondo de su zona; lo demás no cambia.

    se rehace también la transparencia: en el mando las letras son más opacas que su barra.
    """
    window = WINDOW * scale // 2 * 2 + 1
    box = frame(polygon, image.size, window)
    piece = image.crop(box)
    zone = Image.new("L", piece.size, 0)
    ImageDraw.Draw(zone).polygon([(x - box[0], y - box[1]) for x, y in polygon], fill=255)
    ink = ink_mask(piece.convert("L"), zone, step, window)
    clean = filled(piece, ImageChops.subtract(zone, ink), FILL * scale)
    out = image.copy()
    out.paste(Image.composite(clean, piece, ink.filter(ImageFilter.GaussianBlur(2))), box[:2])
    return out


def lettering(text: str, maker: Maker, body: int, caps: float) -> Image.Image:
    """el texto en blanco sobre negro, con las mayúsculas más altas que las minúsculas."""
    small, large = maker(body), maker(int(body * caps))
    runs = [(run, large if run[0].isupper() else small) for run in UPPER.findall(text)]
    width = int(sum(font.getlength(run) for run, font in runs)) + 2 * body
    mask = Image.new("L", (width, int(body * 4 * caps)), 0)
    draw, x = ImageDraw.Draw(mask), float(body)
    for run, font in runs:
        draw.text((x, mask.height * 0.62), run, font=font, fill=255, anchor="ls")
        x += font.getlength(run)
    return mask


def chisel(mask: Image.Image, length: int, degrees: float = NIB_ANGLE) -> Image.Image:
    """punta biselada: engorda el trazo en una dirección y lo deja fino en la otra."""
    out, angle = mask, math.radians(degrees)
    for step in range(-length, length + 1, 2):
        shifted = ImageChops.offset(
            mask, round(step * math.cos(angle)), round(step * math.sin(angle))
        )
        out = ImageChops.lighter(out, shifted)
    return out


def slanted(mask: Image.Image, slant: float) -> Image.Image:
    """inclina la letra hacia la derecha."""
    matrix = (1, slant, -slant * mask.height / 2, 0, 1, 0)
    return mask.transform(mask.size, Image.Transform.AFFINE, matrix, Image.Resampling.BICUBIC)


def strike(mask: Image.Image) -> Image.Image:
    """tacha el texto con una raya, como hace el original con un nombre."""
    out, box = mask.copy(), mask.getbbox()
    height = box[3] - box[1]
    y, thick = (box[1] + box[3]) // 2 + height // 8, max(2, height // 10)
    ImageDraw.Draw(out).line((box[0], y - thick, box[2], y + thick), fill=255, width=thick)
    return out


def caption_mask(text: str, hand: Hand, struck: bool = False) -> Image.Image:
    """el pie con su forma final: biselado, inclinado y estrechado hasta caber en la franja."""
    big = hand.body * OVERSAMPLE
    mask = chisel(lettering(text, hand.maker, big, hand.caps), int(big * hand.nib))
    mask = slanted(mask, hand.slant)
    mask = mask.crop(mask.getbbox())
    mask = strike(mask) if struck else mask
    width = min(int(mask.width * hand.narrow / OVERSAMPLE), LIMIT)
    return mask.resize((width, mask.height // OVERSAMPLE), Image.Resampling.LANCZOS)


def noise(
    size: tuple[int, int], cell: tuple[int, int], low: int, rng: random.Random
) -> Image.Image:
    """manchas suaves entre low y 255: ruido grueso ampliado."""
    small = Image.new("L", (max(2, size[0] // cell[0]), max(2, size[1] // cell[1])))
    small.putdata([rng.randint(low, 255) for _ in range(small.width * small.height)])
    return small.resize(size, Image.Resampling.BICUBIC)


def marker(mask: Image.Image, seed: int) -> Image.Image:
    """tinta de rotulador: vetas a lo largo del trazo y presión desigual."""
    rng = random.Random(seed)
    streaks = noise(mask.size, (34, 3), 205, rng)
    pressure = noise(mask.size, (40, 20), 200, rng)
    return ImageChops.multiply(ImageChops.multiply(mask, streaks), pressure)


def stamp(image: Image.Image, mask: Image.Image, centre: tuple[int, int]) -> Image.Image:
    """entinta el papel donde manda la máscara, girada como la foto; se ve su textura."""
    turned = mask.rotate(-TILT, expand=True, resample=Image.Resampling.BICUBIC)
    layer = Image.new("L", image.size, 0)
    layer.paste(turned, (centre[0] - turned.width // 2, centre[1] - turned.height // 2))
    rgb, flat = image.convert("RGB"), Image.new("RGB", image.size, INK)
    inked = Image.blend(ImageChops.multiply(rgb, flat), flat, 0.55)
    out = Image.composite(inked, rgb, layer.point(lambda v: v * 92 // 100))
    out.putalpha(image.getchannel("A"))
    return out


def caption(image: Image.Image, text: str, hand: Hand, struck: bool = False) -> Image.Image:
    """la polaroid con el pie nuevo en lugar del original."""
    mask = marker(caption_mask(text, hand, struck), zlib.crc32(text.encode("utf-8")))
    return stamp(erase(image, STRIP, PAPER_STEP), mask, CENTRE)


def bright_box(image: Image.Image, zone: Box) -> Box | None:
    """recuadro del rótulo claro que hay en una zona oscura, en coordenadas de la imagen."""
    box = image.crop(zone).convert("L").point(lambda v: 255 if v > BRIGHT else 0).getbbox()
    return box and (zone[0] + box[0], zone[1] + box[1], zone[0] + box[2], zone[1] + box[3])


def tone(image: Image.Image, box: Box) -> tuple[int, ...]:
    """color medio de las letras de un rótulo."""
    piece = image.crop(box)
    letters = piece.convert("L").point(lambda v: 255 if v > BRIGHT else 0)
    return tuple(round(v) for v in ImageStat.Stat(piece.convert("RGB"), letters).mean)


def label_layer(text: str, maker: Maker, body: int, colour: tuple) -> tuple[Image.Image, int]:
    """un rótulo del mando en su color y lo que sus tildes suben sobre las mayúsculas."""
    font, edge = maker(body * OVERSAMPLE), OVERSAMPLE
    _left, top, right, bottom = font.getbbox(text, anchor="la")
    rise = max(font.getbbox("H", anchor="la")[1] - top, 0) + edge
    mask = Image.new("L", (right + 2 * edge, bottom - top + 2 * edge), 0)
    # el trazo fino imita la negrita del rótulo original
    ImageDraw.Draw(mask).text(
        (edge, edge - top), text, font=font, fill=255, stroke_width=body // 24
    )
    size = (mask.width // OVERSAMPLE, mask.height // OVERSAMPLE)
    layer = Image.new("RGBA", size, tuple(colour[:3]) + (0,))
    # se reduce solo la forma: así el color de las letras es exactamente el del original
    layer.putalpha(mask.resize(size, Image.Resampling.LANCZOS))
    return layer, rise // OVERSAMPLE


def relabel(image: Image.Image, zone: Box, side: str, text: str, maker: Maker) -> Image.Image:
    """cambia el rótulo de una barra: el nuevo empieza (o acaba) donde el original."""
    old = bright_box(image, zone)
    if old is None:
        return image
    scale = image.width // WIDTH
    layer, rise = label_layer(text, maker, LABEL_BODY * scale, tone(image, old))
    x0, y0, x1, y1 = zone
    out = erase(image, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), BAR_STEP, scale)
    x = old[2] - layer.width + 1 if side == "der" else old[0] - 1
    out.alpha_composite(layer, (x, old[1] - rise))
    return out


def callout(image: Image.Image, texts: list[str], maker: Maker) -> Image.Image:
    """el esquema del mando con sus ocho rótulos en español."""
    scale = image.width // WIDTH
    for (side, zone), text in zip(SLOTS, texts, strict=True):
        image = relabel(image, tuple(v * scale for v in zone), side, text, maker)
    return image


def label_errors(labels: dict, width: Callable[[str], float]) -> list[str]:
    """rótulos que no caben; width mide un texto en cuerpos de la letra del juego."""
    errors = []
    for name, text in labels.get("polaroids", {}).items():
        if not text.strip() or len(text) > CAPTION_MAX:
            errors.append(f"{LABELS}: {name}: el pie no cabe en la foto ({len(text)} caracteres)")
    for name, texts in labels.get("mandos", {}).items():
        if len(texts) != len(SLOTS):
            errors.append(
                f"{LABELS}: {name}: lleva {len(texts)} rótulos y el mando tiene {len(SLOTS)}"
            )
        for text in texts:
            if width(text) * LABEL_BODY > LABEL_ROOM:
                errors.append(f"{LABELS}: {name}: «{text}» no cabe en su barra")
    return errors


def pixels(texture, streams: Path) -> Image.Image:
    """la imagen de una textura; si sus píxeles van en un .resS, se leen de ahí."""
    stream = texture.m_StreamData
    if not texture.image_data and stream.path:
        with (streams / Path(stream.path).name).open("rb") as handle:
            handle.seek(stream.offset)
            texture.image_data = handle.read(stream.size)
    return texture.image.convert("RGBA")


def game_font(file, name: str = GAME_FONT) -> bytes | None:
    """el ttf de una fuente incrustada en un archivo del juego."""
    for obj in file.objects.values():
        if obj.type.name == "Font" and obj.peek_name() == name:
            return bytes(obj.read().m_FontData)
    return None


def painted(image: Image.Image, name: str, labels: dict, makers: Makers) -> Image.Image | None:
    """la textura con su rótulo nuevo, o none si no lleva o falta su fuente."""
    polaroids, callouts = labels.get("polaroids", {}), labels.get("mandos", {})
    if name in polaroids and "polaroids" in makers:
        struck = name in labels.get("tachadas", [])
        return caption(image, polaroids[name], makers["polaroids"], struck)
    if name in callouts and "mandos" in makers:
        return callout(image, callouts[name], makers["mandos"])
    return None


def nothing() -> None:
    """el aviso de avance cuando nadie lo mira."""


def paint_file(
    file, labels: dict, makers: Makers, streams: Path, tick: Callable[[], None] = nothing
) -> bool:
    """pinta los rótulos de las texturas de un archivo; dice si ha cambiado alguna.

    avisa tras cada imagen pintada: es lo que más tarda de toda la construcción.
    """
    wanted = set(labels.get("polaroids", {})) | set(labels.get("mandos", {}))
    changed = False
    for obj in file.objects.values():
        if obj.type.name != "Texture2D" or obj.peek_name() not in wanted:
            continue
        texture = obj.read()
        image = painted(pixels(texture, streams), texture.m_Name, labels, makers)
        if image is not None:
            texture.image = image
            texture.save()
            changed = True
            tick()
    return changed


def makers_for(labels: dict, fonts: Path, scripts: tuple = SCRIPTS) -> Makers:
    """fuente de cada tipo de rótulo; el tipo cuya fuente falta se queda sin pintar."""
    makers = {}
    hand = script_hand(scripts) if labels.get("polaroids") else None
    if hand:
        makers["polaroids"] = hand
    data = game_font(load_file(fonts)) if labels.get("mandos") and fonts.exists() else None
    if data:
        makers["mandos"] = font_maker(data)
    return makers


def unpainted(labels: dict, makers: Makers) -> list[str]:
    """tipos de rótulo que se quedan como en el original porque falta su fuente."""
    return [kind for kind in KINDS if labels.get(kind) and kind not in makers]
