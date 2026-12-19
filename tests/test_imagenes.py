"""rótulos de imagen: todo con imágenes inventadas, sin arte del juego."""

import json
import random
from types import SimpleNamespace

import pytest
from PIL import Image, ImageDraw, ImageFont

from tools.imagenes import (
    BAR_STEP,
    CAPTION_MAX,
    CENTRE,
    LABEL_BODY,
    LABEL_ROOM,
    LABELS,
    LIMIT,
    PAPER_STEP,
    SCRIPTS,
    SLOTS,
    STRIP,
    WIDTH,
    WINDOW,
    Hand,
    bright_box,
    callout,
    caption,
    caption_mask,
    chisel,
    erase,
    filled,
    font_maker,
    frame,
    game_font,
    ink_mask,
    label_errors,
    label_layer,
    lettering,
    load_labels,
    makers_for,
    marker,
    noise,
    paint_file,
    painted,
    pixels,
    relabel,
    script_hand,
    share,
    slanted,
    spread,
    stamp,
    strike,
    tone,
    unpainted,
)
from tools.rutas import BACKUP, DATA, TRANSLATION

PAPER = (220, 205, 180, 255)
BAR = (12, 12, 14, 255)
GOLD = (175, 150, 120, 255)


def maker(size):
    """la fuente que trae pillow: los tests no dependen de las fuentes de windows."""
    return ImageFont.load_default(size)


HAND = Hand(maker, 52, 1.45, 0.74, 0.54, 0.06)


def paper(size=(681, 724)):
    return Image.new("RGBA", size, PAPER)


def bar_image(scale=1):
    """un mando inventado: fondo transparente y ocho barras con un rótulo de palotes claros."""
    image = Image.new("RGBA", (WIDTH * scale, 600 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for side, (x0, y0, x1, y1) in SLOTS:
        draw.rectangle((x0 * scale, (y0 - 5) * scale, x1 * scale, (y1 + 5) * scale), fill=BAR)
        left = (x1 - 120) if side == "der" else (x0 + 12)
        for x in range(left, left + 100, 8):
            stroke = (x * scale, (y0 + 4) * scale, (x + 3) * scale - 1, (y1 - 4) * scale)
            draw.rectangle(stroke, fill=GOLD)
    return image


def test_load_labels_reads_the_file_or_nothing(tmp_path):
    assert load_labels(tmp_path) == {}
    (tmp_path / LABELS).write_text(json.dumps({"polaroids": {"Foto": "Ñu"}}), encoding="utf-8")
    assert load_labels(tmp_path) == {"polaroids": {"Foto": "Ñu"}}


def test_font_maker_gives_the_font_at_any_size(tmp_path):
    data = ImageFont.load_default(20).path.getvalue()
    (tmp_path / "letra.ttf").write_bytes(data)
    for make in (font_maker(data), font_maker(tmp_path / "letra.ttf")):
        assert make(40).getlength("Hola") > make(20).getlength("Hola")


def ink(font, text):
    """el texto dibujado, para comparar dos fuentes o dos caracteres."""
    image = Image.new("L", (120, 120), 0)
    ImageDraw.Draw(image).text((10, 10), text, font=font, fill=255)
    return image.tobytes()


def test_font_maker_sets_the_weight_of_a_variable_font():
    file = SCRIPTS[-1][0]
    assert ink(font_maker(file, 700)(60), "m") != ink(font_maker(file, 400)(60), "m")


def test_script_hand_takes_the_first_font_there_is(tmp_path):
    missing = (tmp_path / "no.ttf", 0, (10, 1.0, 0.0, 1.0, 0.0))
    assert script_hand((missing,)) is None
    hand = script_hand((missing, SCRIPTS[-1]))
    assert hand[1:] == SCRIPTS[-1][2] and hand.maker(40).getlength("Hola") > 0


def drawn(file, char):
    """si la fuente tiene el carácter: uno que falta sale como el recuadro de «no está»."""
    font = ImageFont.truetype(str(file), 60)
    return ink(font, char) != ink(font, "\uffff")


def test_the_bundled_font_goes_with_its_licence_and_draws_every_caption():
    """la letra libre va con el mod: si a un pie le falta un glifo, saldría un recuadro."""
    file = SCRIPTS[-1][0]
    assert file.exists() and (file.parent / "OFL.txt").exists()
    labels = load_labels(TRANSLATION)
    letters = set("".join(labels.get("polaroids", {}).values())) - {" "}
    assert not drawn(file, "\u4e2d")
    assert letters and not sorted(c for c in letters if not drawn(file, c))


def test_frame_adds_a_margin_inside_the_image():
    assert frame(((10, 20), (50, 60)), (100, 100), 5) == (5, 15, 55, 65)
    assert frame(((2, 3), (98, 97)), (100, 100), 10) == (0, 0, 100, 100)


def test_ink_mask_marks_only_what_differs_inside_the_zone():
    grey = Image.new("L", (120, 120), 200)
    ImageDraw.Draw(grey).line((20, 60, 100, 60), fill=40, width=3)
    zone = Image.new("L", grey.size, 0)
    ImageDraw.Draw(zone).rectangle((0, 0, 60, 119), fill=255)
    mask = ink_mask(grey, zone, PAPER_STEP, WINDOW)
    assert mask.getpixel((40, 60)) == 255
    assert mask.getpixel((40, 20)) == 0
    assert mask.getpixel((90, 60)) == 0


def test_share_divides_by_the_weight():
    band, weight = Image.new("L", (4, 4), 50), Image.new("L", (4, 4), 128)
    assert share(band, weight).getpixel((0, 0)) == 50 * 255 // 128
    assert share(band, Image.new("L", (4, 4), 0)).getpixel((0, 0)) == 255


def test_spread_averages_only_the_kept_pixels():
    image = Image.new("RGB", (60, 60), (200, 100, 50))
    ImageDraw.Draw(image).rectangle((25, 25, 35, 35), fill=(0, 0, 0))
    keep = Image.new("L", image.size, 255)
    ImageDraw.Draw(keep).rectangle((25, 25, 35, 35), fill=0)
    mean, weight = spread(image, keep, 6)
    assert (
        max(abs(a - b) for a, b in zip(mean.getpixel((30, 30)), (200, 100, 50), strict=True)) <= 3
    )
    assert weight.getpixel((30, 30)) < weight.getpixel((5, 5))


def test_filled_reaches_the_middle_of_a_wide_hole():
    image = Image.new("RGB", (200, 80), (180, 170, 150))
    keep = Image.new("L", image.size, 255)
    ImageDraw.Draw(keep).rectangle((40, 0, 160, 79), fill=0)
    assert min(filled(image, keep, 12).getpixel((100, 40))) > 140


def test_erase_removes_the_ink_and_keeps_the_rest():
    image = paper((300, 200))
    draw = ImageDraw.Draw(image)
    draw.line((60, 100, 240, 100), fill=(40, 40, 40, 255), width=5)
    draw.line((60, 20, 240, 20), fill=(40, 40, 40, 255), width=5)
    clean = erase(image, ((40, 60), (260, 60), (260, 140), (40, 140)), PAPER_STEP)
    assert min(clean.getpixel((150, 100))[:3]) > 170
    assert clean.getpixel((150, 20)) == image.getpixel((150, 20))
    assert clean.size == image.size and clean.getpixel((5, 5)) == PAPER


def test_erase_rebuilds_the_transparency_too():
    image = Image.new("RGBA", (300, 120), (10, 10, 10, 120))
    ImageDraw.Draw(image).rectangle((100, 56, 200, 63), fill=(180, 160, 130, 255))
    clean = erase(image, ((20, 30), (280, 30), (280, 90), (20, 90)), BAR_STEP)
    assert clean.getpixel((150, 60))[3] < 160


def test_lettering_makes_capitals_taller_than_lowercase():
    capital = lettering("X", maker, 80, 1.45).getbbox()
    small = lettering("x", maker, 80, 1.45).getbbox()
    plain = maker(80).getbbox("X", anchor="ls")
    assert capital[3] - capital[1] > plain[3] - plain[1] > small[3] - small[1]


def test_chisel_thickens_the_stroke_along_the_nib():
    mask = Image.new("L", (60, 60), 0)
    mask.putpixel((30, 30), 255)
    wide = chisel(mask, 8, 0)
    assert wide.getpixel((36, 30)) == 255 and wide.getpixel((30, 36)) == 0


def test_slanted_leans_the_top_to_the_right():
    mask = Image.new("L", (100, 100), 0)
    ImageDraw.Draw(mask).line((50, 10, 50, 90), fill=255, width=3)
    leaning = slanted(mask, 0.5)
    top = leaning.crop((0, 10, 100, 20)).getbbox()
    bottom = leaning.crop((0, 80, 100, 90)).getbbox()
    assert top[0] > bottom[0]


def test_strike_draws_a_line_across_the_text():
    mask = Image.new("L", (200, 80), 0)
    ImageDraw.Draw(mask).rectangle((20, 20, 40, 60), fill=255)
    ImageDraw.Draw(mask).rectangle((160, 20, 180, 60), fill=255)
    assert mask.getpixel((100, 45)) == 0
    assert strike(mask).getpixel((100, 45)) == 255


def test_caption_mask_narrows_a_long_caption_to_the_strip():
    short, long = (
        caption_mask("Ana", HAND),
        caption_mask("Un pie de foto muy largo de verdad", HAND),
    )
    assert 0 < short.width < long.width <= LIMIT
    assert short.getbbox() is not None


def test_noise_stays_between_its_floor_and_white():
    image = noise((80, 40), (8, 4), 200, random.Random(1))
    low, high = image.getextrema()
    assert image.size == (80, 40) and 190 <= low <= high <= 255


def test_marker_is_repeatable_and_never_adds_ink():
    mask = caption_mask("Hola", HAND)
    inked = marker(mask, 3)
    assert inked.tobytes() == marker(mask, 3).tobytes() != marker(mask, 4).tobytes()
    assert inked.getextrema()[1] <= mask.getextrema()[1]
    assert inked.getpixel((0, 0)) == 0


def test_stamp_darkens_the_paper_under_the_mask_only():
    mask = Image.new("L", (40, 40), 255)
    out = stamp(paper(), mask, CENTRE)
    assert sum(out.getpixel(CENTRE)[:3]) < sum(PAPER[:3]) - 200
    assert out.getpixel((40, 40)) == PAPER and out.getpixel(CENTRE)[3] == 255


def test_caption_writes_in_the_strip_and_touches_nothing_else():
    image = paper()
    out = caption(image, "Portera", HAND)
    xs, ys = [x for x, _ in STRIP], [y for _, y in STRIP]
    box = (min(xs), min(ys), max(xs), max(ys))
    assert out.crop(box).tobytes() != image.crop(box).tobytes()
    assert out.crop((0, 0, 681, 400)).tobytes() == image.crop((0, 0, 681, 400)).tobytes()
    assert caption(image, "Portera", HAND, struck=True).tobytes() != out.tobytes()


def test_bright_box_finds_the_label_of_a_bar():
    image = bar_image()
    side, zone = SLOTS[0]
    left, top, right, bottom = bright_box(image, zone)
    assert (left, right) == (zone[2] - 120, zone[2] - 21) and zone[1] < top < bottom < zone[3]
    assert bright_box(image, (400, 100, 500, 200)) is None


def test_tone_is_the_colour_of_the_letters():
    image = bar_image()
    assert tone(image, bright_box(image, SLOTS[0][1])) == GOLD[:3]


def test_label_layer_draws_the_text_in_its_colour():
    layer, rise = label_layer("AREA", maker, 24, GOLD)
    assert layer.mode == "RGBA" and rise >= 1
    inked = {p[:3] for p in layer.get_flattened_data() if p[3]}
    assert inked == {GOLD[:3]}


def test_relabel_keeps_the_edge_the_label_is_aligned_to():
    image = bar_image()
    for index in (0, 3):
        side, zone = SLOTS[index]
        old = bright_box(image, zone)
        new = bright_box(relabel(image, zone, side, "NUEVO", maker), zone)
        edge = 2 if side == "der" else 0
        assert abs(new[edge] - old[edge]) <= 3 and new != old


def test_relabel_leaves_a_bar_without_label_alone():
    image = Image.new("RGBA", (WIDTH, 600), BAR)
    assert relabel(image, SLOTS[0][1], "der", "NUEVO", maker) is image


def test_callout_changes_every_slot_at_both_sizes():
    texts = ["UNO", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO"]
    for scale in (1, 2):
        image = bar_image(scale)
        out = callout(image, texts, maker)
        for _side, zone in SLOTS:
            box = tuple(v * scale for v in zone)
            assert out.crop(box).tobytes() != image.crop(box).tobytes()
        assert out.crop((400 * scale, 0, 900 * scale, 600 * scale)).getbbox() is None


def test_label_errors_accepts_what_fits():
    labels = {"polaroids": {"Foto": "Ana"}, "mandos": {"mando": ["A"] * len(SLOTS)}}
    assert label_errors(labels, lambda text: len(text) * 0.6) == []
    assert label_errors({}, len) == []


def test_label_errors_reports_what_does_not_fit():
    wide = "M" * (LABEL_ROOM // LABEL_BODY + 1)
    labels = {
        "polaroids": {"Foto": "x" * (CAPTION_MAX + 1), "Otra": " "},
        "mandos": {"mando": [wide], "otro": ["A"] * len(SLOTS)},
    }
    errors = label_errors(labels, len)
    assert len(errors) == 4 and all(error.startswith(LABELS) for error in errors)


class FakeTexture:
    """textura mínima: nombre, datos y el flujo donde unity guarda los píxeles."""

    def __init__(self, name, image, path="", data=b""):
        self.m_Name, self._image, self.image_data = name, image, data
        self.m_StreamData = SimpleNamespace(path=path, offset=4, size=3)
        self.saved = False

    @property
    def image(self):
        return self._image

    @image.setter
    def image(self, value):
        self._image = value

    def save(self):
        self.saved = True


class FakeObject:
    def __init__(self, kind, name, content):
        self.type, self._name, self._content = SimpleNamespace(name=kind), name, content

    def peek_name(self):
        return self._name

    def read(self):
        return self._content


def fake_file(*objects):
    return SimpleNamespace(objects=dict(enumerate(objects)))


def test_pixels_reads_the_stream_when_the_data_is_elsewhere(tmp_path):
    (tmp_path / "datos.resS").write_bytes(b"0123abcdef")
    texture = FakeTexture("Foto", paper((4, 4)), path="archive:/x/datos.resS")
    assert pixels(texture, tmp_path).size == (4, 4)
    assert texture.image_data == b"abc"
    inline = FakeTexture("Foto", paper((4, 4)), data=b"zz")
    assert pixels(inline, tmp_path).mode == "RGBA" and inline.image_data == b"zz"


def test_game_font_finds_an_embedded_font_by_name():
    font = FakeObject("Font", "Letra", SimpleNamespace(m_FontData=[1, 2, 3]))
    other = FakeObject("Texture2D", "Letra", None)
    assert game_font(fake_file(other, font), "Letra") == b"\x01\x02\x03"
    assert game_font(fake_file(other), "Letra") is None


def test_painted_paints_only_what_has_label_and_font():
    labels = {"polaroids": {"Foto": "Ana"}, "tachadas": [], "mandos": {"mando": ["A"] * 8}}
    makers = {"polaroids": HAND, "mandos": maker}
    assert painted(paper(), "Foto", labels, makers).tobytes() != paper().tobytes()
    assert painted(bar_image(), "mando", labels, makers).tobytes() != bar_image().tobytes()
    assert painted(paper(), "Otra", labels, makers) is None
    assert painted(paper(), "Foto", labels, {}) is None


def test_paint_file_saves_the_textures_it_changes(tmp_path):
    labelled, other = (
        FakeTexture("Foto", paper(), data=b"x"),
        FakeTexture("Otra", paper(), data=b"x"),
    )
    file = fake_file(
        FakeObject("Texture2D", "Foto", labelled),
        FakeObject("Texture2D", "Otra", other),
        FakeObject("Sprite", "Foto", None),
    )
    labels = {"polaroids": {"Foto": "Ana"}}
    assert paint_file(file, labels, {"polaroids": HAND}, tmp_path)
    assert labelled.saved and not other.saved
    assert not paint_file(file, {}, {"polaroids": HAND}, tmp_path)
    assert not paint_file(file, labels, {}, tmp_path)


def test_paint_file_reports_each_image_it_paints(tmp_path):
    file = fake_file(
        FakeObject("Texture2D", "Foto", FakeTexture("Foto", paper(), data=b"x")),
        FakeObject("Texture2D", "Otra", FakeTexture("Otra", paper(), data=b"x")),
    )
    labels, ticks = {"polaroids": {"Foto": "Ana"}}, []
    paint_file(file, labels, {"polaroids": HAND}, tmp_path, lambda: ticks.append("Foto"))
    assert ticks == ["Foto"]


def test_makers_for_skips_a_kind_without_font(tmp_path):
    labels = {"polaroids": {"Foto": "Ana"}, "mandos": {"mando": ["A"] * 8}}
    assert makers_for(labels, tmp_path / "no.assets", ()) == {}
    assert makers_for({}, tmp_path / "no.assets") == {}
    assert makers_for(labels, tmp_path / "no.assets")["polaroids"].body > 0


def test_unpainted_lists_the_kinds_left_without_font():
    labels = {"polaroids": {"Foto": "Ana"}, "mandos": {}}
    assert unpainted(labels, {}) == ["polaroids"]
    assert unpainted(labels, {"polaroids": HAND}) == []


@pytest.mark.game
def test_label_layer_leaves_room_for_an_accent_with_the_game_font():
    """la fuente de pillow no tiene tildes: se prueba con la del juego."""
    make = makers_for({"mandos": {"mando": []}}, BACKUP / "resources.assets")["mandos"]
    plain, rise = label_layer("AREA", make, 24, GOLD)
    accented, higher = label_layer("ÁREA", make, 24, GOLD)
    assert higher > rise and accented.height > plain.height


@pytest.mark.game
def test_every_label_names_a_texture_of_the_game():
    """si un parche renombra o quita una imagen, su rótulo se queda sin pintar: falla aquí."""
    from tools.juego import load_file
    from tools.rutas import TRANSLATION

    labels = load_labels(TRANSLATION)
    wanted = set(labels.get("polaroids", {})) | set(labels.get("mandos", {}))
    found = set()
    for name in ("resources.assets", "sharedassets1.assets"):
        objects = load_file(DATA / name).objects.values()
        found |= {o.peek_name() for o in objects if o.type.name == "Texture2D"}
    assert wanted <= found
