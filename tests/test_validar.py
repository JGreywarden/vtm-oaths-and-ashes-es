import pytest

from tools.traducciones import write_jsonl
from tools.validar import (
    BOX_LINES,
    BOX_WIDTH,
    CAPITAL,
    NOTEBOOK_LINES,
    NOTEBOOK_WIDTH,
    OPTION_WIDTH,
    PANEL_LINES,
    PANEL_WIDTH,
    POPUP_WIDTH,
    SCREEN_LINES,
    SCREEN_WIDTH,
    SETTING_WIDTH,
    SPEAKER_WIDTH,
    TWIN_MIN,
    box_lines,
    character_errors,
    clean_spacing,
    compare_errors,
    compile_terms,
    content_errors,
    copy_errors,
    edges,
    file_errors,
    fits_box,
    fits_label,
    fits_mission,
    fits_notebook,
    fits_option,
    fits_panel,
    fits_popup,
    fits_screen,
    fits_speaker,
    format_errors,
    glossary_errors,
    kinds_of,
    load_glossary,
    mark_errors,
    missing_terms,
    mission_kinds,
    mission_mark_errors,
    notebook_lines,
    option_width,
    pair_errors,
    panel_lines,
    part_of,
    pending,
    plain,
    popup_kinds,
    popup_lines,
    row_errors,
    same_newlines,
    same_tags,
    scene_kinds,
    screen_lines,
    setting_kinds,
    space_errors,
    starts_lower,
    stem,
    stems,
    story_kinds,
    term_pattern,
    text_width,
    translated,
    twin_errors,
    twin_pairs,
    typography_errors,
    untranslated,
    variant_errors,
    variant_group,
    width_lines,
    wrapped_lines,
)


def term(en, es, estado="oficial"):
    return {"en": en, "es": es, "categoria": "x", "estado": estado, "notas": ""}


TERMS = compile_terms(
    [
        term("Kindred", "Vástago / Vástagos"),
        term("the Beast", "la Bestia"),
        term("stake", "estaca / estacar"),
        term("Embrace", "Abrazo / Abrazar / Abrazado"),
        term("lick", "chupóptero", estado="propuesto"),
    ]
)


def test_load_glossary_reads_rows_as_dicts(tmp_path):
    path = tmp_path / "g.csv"
    path.write_text("en,es,categoria,estado,notas\nkine,ganado,x,oficial,\n", encoding="utf-8")
    assert load_glossary(path) == [term("kine", "ganado")]


def test_glossary_errors_accepts_good_rows():
    assert glossary_errors([term("kine", "ganado"), term("sire", "sire", "pendiente")]) == []


def test_glossary_errors_reports_duplicates_and_malformed_rows():
    rows = [
        term("kine", "ganado"),
        term("kine", "reses"),
        term("sire", ""),
        term("boon", "favor", estado="quizá"),
        {"en": "a", "es": "b", "categoria": "c", "estado": "oficial", "notas": "", None: ["z"]},
        {"en": "a", "es": "b", "categoria": None, "estado": None, "notas": None},
    ]
    errors = glossary_errors(rows)
    assert [e.split(":")[0] for e in errors] == [f"glosario, fila {n}" for n in range(3, 8)]
    assert "repetido" in errors[0] and "columnas" in errors[3] and "columnas" in errors[4]


def character(nombre, notas=""):
    row = {"nombre": nombre, "hablante": nombre.upper(), "genero": "mujer", "quien_es": "x"}
    return row | {"tratamiento": "tú", "notas": notas}


def test_character_errors_accepts_good_rows():
    assert character_errors([character("Vera"), character("Olga", "ríe, y mucho")]) == []


def test_character_errors_reports_extra_columns_and_duplicates():
    rows = [character("Vera"), character("Vera"), character("Olga") | {None: [" y mucho"]}]
    errors = character_errors(rows)
    assert [e.split(":")[0] for e in errors] == ["personajes, fila 3", "personajes, fila 4"]
    assert "repetido" in errors[0] and "columnas" in errors[1]


@pytest.mark.parametrize(
    ("glossary_term", "text", "found"),
    [
        ("Kindred", "Few Kindred would agree.", True),
        ("Kindred", "a kindred spirit", False),
        ("Anarch", "the Anarchs and the Prince’s men", True),
        ("stake", "The stakes are high", True),
        ("stake", "a mistake", False),
        ("herd", "they kept herding us", False),
        ("the Beast", "The Beast stirs.", True),
        ("the Beast", "the beast of burden", False),
        ("Crow", "Crow's hideout", True),
        ("haven", "We haven’t moved since dusk.", False),
        ("haven", "I haven't seen it.", False),
        ("haven", "The haven’s door was open.", True),
    ],
)
def test_term_pattern_matches_whole_terms(glossary_term, text, found):
    assert bool(term_pattern(glossary_term).search(text)) is found


def test_stem_accepts_gender_and_number():
    assert stem("Abrazado") in "fue abrazada"
    assert stem("Vástagos") in "los vástagos"
    assert stem("la Bestia") in "de la bestia" and stem("el Coto") in "al coto"
    assert stem("sire") == "sire"


def test_plain_drops_case_and_accents():
    assert plain("Barón") == "baron"
    assert plain("los Vástagos del ELÍSEO") == "los vastagos del eliseo"


def test_stems_gives_one_plain_stem_per_approved_form():
    assert stems("Vástago / Vástagos") == ["vastag", "vastag"]
    assert stems("Barón") == ["baron"]


def test_missing_terms_accepts_a_plural_that_loses_its_accent():
    terms = compile_terms([term("Baron", "Barón")])
    assert missing_terms("The Barons agree.", "Los Barones están de acuerdo.", terms) == []
    assert missing_terms("The Barons agree.", "Los jefes están de acuerdo.", terms) == ["Baron"]


def test_compile_terms_keeps_only_decided_terms():
    assert [t[0] for t in TERMS] == ["Kindred", "the Beast", "stake", "Embrace"]


def test_missing_terms_reports_terms_without_their_approved_form():
    assert missing_terms(
        "Most Kindred fear the Beast.", "Los vampiros temen a la Bestia.", TERMS
    ) == ["Kindred"]
    assert missing_terms("Kindred fear the Beast.", "Los Vástagos temen a la Bestia.", TERMS) == []
    assert missing_terms("A lick.", "Un vampiro.", TERMS) == []


def test_same_tags():
    assert same_tags("a <i>b</i> c", "x <i>y</i>")
    assert not same_tags("a <i>b</i>", "a <i>b")
    assert not same_tags("a <b>b</b>", "a <i>b</i>")


def test_same_newlines():
    assert same_newlines("a\n\nb", "x\n\ny")
    assert not same_newlines("a\nb", "a b")
    assert not same_newlines("a\r\nb", "a\nb")


def test_edges_ignores_invisible_characters():
    assert edges("​​Hola ") == ("", " ")
    assert edges(" The Camarilla") == (" ", "")


def test_clean_spacing():
    assert clean_spacing("​Hello.", "Hola.")
    assert clean_spacing(" The Camarilla", " La Camarilla")
    assert not clean_spacing("Hello.", "Hola. ")
    assert not clean_spacing("Hello.", "Hola,  qué tal.")
    assert not clean_spacing("Hello.", "Ho​la.")
    assert clean_spacing("a  b", "x  y")


def test_row_errors():
    assert row_errors({"id": "3f9a1c2b7d40", "es": "Texto."}) == []
    assert row_errors({"id": "3F9A", "es": "Texto."}) == ["id mal formado"]
    assert row_errors({"id": "3f9a1c2b7d40", "es": "  "}) == ["traducción vacía"]
    assert row_errors({"es": None}) == ["id mal formado", "traducción vacía"]


def test_file_errors_reports_repeated_ids_and_bad_rows():
    rows = [
        {"id": "3f9a1c2b7d40", "es": "a"},
        {"id": "3f9a1c2b7d40", "es": "b"},
        {"id": "000000000001", "es": ""},
    ]
    assert file_errors(rows) == ["3f9a1c2b7d40: id repetido", "000000000001: traducción vacía"]


def test_pair_errors_of_a_good_translation():
    row = {"id": "x", "es": "Pocos <i>Vástagos</i> estarían de acuerdo."}
    assert pair_errors("Few <i>Kindred</i> would agree.", row, TERMS) == []


def test_pair_errors_reports_each_problem():
    row = {"id": "x", "es": "Pocos vampiros estarían de acuerdo. "}
    errors = pair_errors("Few <i>Kindred</i>\nwould agree.", row, TERMS)
    assert len(errors) == 4 and errors[3] == "falta el término del glosario: Kindred"


def test_starts_lower_compares_the_first_letter_with_the_original():
    assert starts_lower("We wait.", "esperamos.")
    assert starts_lower("<i>We</i> wait.", "«<i>esperamos</i>».")
    assert not starts_lower("We wait.", "Esperamos.")
    assert not starts_lower("we wait.", "esperamos.")
    assert not starts_lower("12 nights.", "12 noches.")


def test_starts_lower_allows_a_line_that_continues_another():
    assert not starts_lower("…And then?", "…¿y luego?")
    assert not starts_lower("— So it goes.", "— así va.")


def test_typography_errors_of_a_good_translation():
    assert typography_errors("“Wait…” he says.", "«Espera…», dice.") == []
    assert typography_errors("“Wait.”", "«Espera».") == []


def test_typography_errors_reports_three_dots_and_marks_inside_the_quote():
    assert typography_errors("Dusk...", "Ocaso...") == [
        "tres puntos en vez de puntos suspensivos (…)"
    ]
    inside = ["punto o coma antes de las comillas de cierre"]
    assert typography_errors("“Wait.”", "«Espera.»") == inside
    assert typography_errors("“<i>Wait.</i>” Now.", "«<i>Espera.</i>» Ya.") == inside
    assert typography_errors("“Wait,” he says.", "«Espera,» dice.") == inside


def test_typography_errors_reports_a_lowercase_start():
    assert typography_errors("We wait.", "esperamos.") == [
        "empieza en minúscula y el original, en mayúscula"
    ]


def test_typography_errors_ignores_a_text_left_as_the_original():
    assert typography_errors("Loading...", "Loading...") == []


def test_pair_errors_includes_the_typography():
    row = {"id": "x", "es": "esperamos..."}
    assert len(pair_errors("We wait…", row, TERMS)) == 2


def test_pair_errors_allows_a_declared_erratum_to_change_the_newlines():
    en, row = "Dusk\n\nWe wait.\nDusk\nWe wait.", {"id": "x", "es": "Ocaso\n\nEsperamos."}
    assert pair_errors(en, row, TERMS) == ["saltos de línea distintos del original"]
    assert pair_errors(en, row | {"errata": True}, TERMS) == []


def test_pair_errors_allows_declared_glossary_exceptions():
    row = {"id": "x", "es": "Hay mucho en juego.", "sin_glosario": ["stake"]}
    assert pair_errors("The stakes are high.", row, TERMS) == []
    assert pair_errors("The stakes are high.", {"id": "x", "es": row["es"]}, TERMS) != []


def full_line() -> str:
    """palabra inventada que llena un renglón del cuadro: no cabe ni una letra más."""
    return "x" * int(BOX_WIDTH / text_width("x"))


def filled(lines: int) -> str:
    """texto inventado que ocupa justo ese número de líneas del cuadro."""
    return " ".join([full_line()] * lines)


def test_text_width_adds_the_advance_of_each_letter():
    assert text_width("") == 0
    assert text_width("mi") == pytest.approx(text_width("m") + text_width("i"))
    assert text_width("m") > text_width("i")
    assert text_width("\u2603") == pytest.approx(0.5)


def test_width_lines_breaks_between_words_when_the_width_runs_out():
    word, space = text_width("mano"), text_width(" ")
    assert width_lines("", word) == 0
    assert width_lines("mano", word / 2) == 1
    assert width_lines("mano mano", 2 * word + space) == 1
    assert width_lines("mano mano", 2 * word + space - 0.01) == 2
    assert width_lines("mano mano mano", 2 * word + space) == 2


def test_box_lines_wraps_at_the_box_width_and_ignores_tags():
    assert box_lines("Hola.") == 1
    assert box_lines(filled(3)) == 3
    assert box_lines("<i>" + full_line() + "</i> y") == 2
    assert box_lines("<i>" + full_line()[:-3] + "</i> y") == 1


def test_box_lines_counts_wide_letters_as_wider_than_narrow_ones():
    letters = len(full_line())
    assert box_lines(" ".join(["m" * letters] * 2)) == 2
    assert box_lines(" ".join(["i" * (letters // 2)] * 2)) == 1


def test_fits_box_allows_only_what_the_box_holds():
    assert fits_box(filled(BOX_LINES))
    assert not fits_box(filled(BOX_LINES + 1))


def test_fits_mission_allows_what_the_box_or_the_original_holds():
    assert fits_mission("Hello.", filled(BOX_LINES))
    assert not fits_mission("Hello.", filled(BOX_LINES + 1))
    assert fits_mission(filled(BOX_LINES + 1), filled(BOX_LINES + 1))
    assert not fits_mission(filled(BOX_LINES + 1), filled(BOX_LINES + 2))


def screen_text(lines: int) -> str:
    """descripción inventada de misión: título, renglón en blanco y párrafo, con esos renglones."""
    word = "x" * int(SCREEN_WIDTH / text_width("x"))
    return "Dusk\n\n" + " ".join([word] * (lines - 2))


def test_screen_lines_counts_each_paragraph_and_the_blank_ones():
    assert screen_lines("Dusk") == 1
    assert screen_lines("Dusk\n\nWe <b>wait</b>.  ") == 3
    assert screen_lines(screen_text(6)) == 6


def test_fits_screen_allows_what_the_screen_or_the_original_holds():
    assert fits_screen("Dusk\n\nWe wait.", screen_text(SCREEN_LINES))
    assert not fits_screen("Dusk\n\nWe wait.", screen_text(SCREEN_LINES + 1))
    assert fits_screen(screen_text(SCREEN_LINES + 1), screen_text(SCREEN_LINES + 1))
    assert not fits_screen(screen_text(SCREEN_LINES + 1), screen_text(SCREEN_LINES + 2))


def test_option_width_counts_capitals_as_wider_and_ignores_tags():
    assert option_width("abc.") == 4
    assert option_width("ABC.") == pytest.approx(3 * CAPITAL + 1)
    assert option_width(" <i>abc</i> ") == 3


def test_fits_option_allows_what_the_line_or_the_original_holds():
    assert fits_option("Go.", "x" * OPTION_WIDTH)
    assert not fits_option("Go.", "x" * (OPTION_WIDTH + 1))
    assert fits_option("x" * (OPTION_WIDTH + 5), "y" * (OPTION_WIDTH + 5))
    assert not fits_option("x" * (OPTION_WIDTH + 5), "y" * (OPTION_WIDTH + 6))
    assert not fits_option("Go.", "[" + "X" * OPTION_WIDTH + "]")


def test_fits_label_allows_what_the_width_or_the_original_holds():
    assert fits_label("Sound", "x" * 10, 10)
    assert not fits_label("Sound", "x" * 11, 10)
    assert fits_label("x" * 12, "y" * 12, 10)
    assert not fits_label("x" * 12, "y" * 13, 10)
    assert fits_label("Sound", " " + "x" * 10 + " ", 10)


def test_fits_speaker_allows_what_the_label_or_the_original_holds():
    assert fits_speaker("GUARD", "X" * SPEAKER_WIDTH)
    assert not fits_speaker("GUARD", "X" * (SPEAKER_WIDTH + 1))
    assert fits_speaker("X" * (SPEAKER_WIDTH + 3), "Y" * (SPEAKER_WIDTH + 3))
    assert not fits_speaker("X" * (SPEAKER_WIDTH + 3), "Y" * (SPEAKER_WIDTH + 4))


def paragraphs(first: int, second: int) -> str:
    """dos párrafos de esas líneas en un recuadro del mapa, separados por una en blanco."""
    line = "x" * (PANEL_WIDTH - 1)
    return " ".join([line] * first) + "\n\n" + " ".join([line] * second)


def test_panel_lines_counts_the_blank_line_between_paragraphs():
    assert panel_lines("Zona norte.") == 1
    assert panel_lines(paragraphs(3, 2)) == 3 + 1 + 2
    assert panel_lines("<b>" + "x" * PANEL_WIDTH + "</b>") == 1


def test_fits_panel_allows_what_the_panel_or_the_original_holds():
    assert fits_panel("Short.", paragraphs(7, PANEL_LINES - 8))
    assert not fits_panel("Short.", paragraphs(7, PANEL_LINES - 7))
    assert fits_panel(paragraphs(8, PANEL_LINES - 7), paragraphs(7, PANEL_LINES - 6))
    assert not fits_panel(paragraphs(8, PANEL_LINES - 7), paragraphs(8, PANEL_LINES - 6))


def test_space_errors_reports_a_map_panel_text_that_overflows():
    long_text = paragraphs(7, PANEL_LINES - 7)
    assert space_errors("Short.", long_text, "") == []
    assert space_errors("Short.", long_text, "panel") == [
        f"no cabe en el recuadro del mapa: ocupa {PANEL_LINES + 1} líneas"
    ]


def test_wrapped_lines_wraps_each_paragraph_and_ignores_tags():
    assert wrapped_lines("uno dos tres", 7) == 2
    assert wrapped_lines("uno\n\ndos", 7) == 3
    assert wrapped_lines("<i>uno dos</i>", 7) == 1


def popup_text(lines: int) -> str:
    """párrafo de aviso que ocupa esas líneas."""
    return " ".join(["x" * (POPUP_WIDTH - 1)] * lines)


def test_popup_lines_wraps_at_the_popup_width():
    assert popup_lines("Usa la fórmula.") == 1
    assert popup_lines(popup_text(3)) == 3


def test_fits_popup_allows_no_more_lines_than_the_original():
    assert fits_popup(popup_text(3), popup_text(3))
    assert fits_popup(popup_text(3), popup_text(2))
    assert not fits_popup(popup_text(3), popup_text(4))


def test_space_errors_reports_a_popup_paragraph_longer_than_the_original():
    assert space_errors(popup_text(2), popup_text(3), "") == []
    assert space_errors(popup_text(2), popup_text(3), "aviso") == [
        "pisa la leyenda del aviso: ocupa 3 líneas y el original 2"
    ]
    assert space_errors(popup_text(2), popup_text(2), "aviso") == []


def notebook_text(lines: int) -> str:
    """texto que ocupa esas líneas en el cuaderno del laboratorio."""
    return " ".join(["x" * (NOTEBOOK_WIDTH - 1)] * lines)


def test_notebook_lines_wraps_at_the_notebook_width():
    assert notebook_lines("Efecto: calma.") == 1
    assert notebook_lines(notebook_text(4)) == 4


def test_fits_notebook_allows_the_lines_of_the_original_or_of_an_effect():
    assert fits_notebook("Effect.", notebook_text(NOTEBOOK_LINES))
    assert not fits_notebook("Effect.", notebook_text(NOTEBOOK_LINES + 1))
    assert fits_notebook(notebook_text(9), notebook_text(9))
    assert not fits_notebook(notebook_text(9), notebook_text(10))


def test_space_errors_reports_a_notebook_text_longer_than_the_original():
    assert space_errors(notebook_text(9), notebook_text(10), "") == []
    assert space_errors(notebook_text(9), notebook_text(10), "cuaderno") == [
        "no cabe en el cuaderno del laboratorio: ocupa 10 líneas y el original 9"
    ]


def test_popup_kinds_keeps_the_paragraphs_of_popups_with_a_legend():
    rows = [
        {"id": "a", "en": "x", "objeto": "BrewTutorial/Bg/Body/Description/Text (TMP)"},
        {"id": "b", "en": "y", "objeto": "BrewTutorial/Bg/Body/Text (TMP) (1)"},
        {"id": "c", "en": "z", "objeto": "LinksTutorial/Bg/Body/Description/Text (TMP)"},
        {"id": "d", "en": "w", "objeto": "BrewTutorial/Bg/Heading/Text (TMP)"},
    ]
    assert popup_kinds(rows) == {"a": "aviso"}


def test_setting_kinds_keeps_the_labels_of_the_settings_menu():
    settings = "SettingsScreen/Panel/Body/Settings/"
    rows = [
        {"id": "a", "en": "x", "objeto": settings + "AudioSection/VoiceSetting/Heading"},
        {"id": "b", "en": "y", "objeto": settings + "AudioSection/VoiceSetting (1)/Heading"},
        {"id": "c", "en": "z", "objeto": settings + "AudioSection/VoiceSetting/Component/Text"},
        {
            "id": "d",
            "en": "w",
            "objeto": settings + "VideoSection/FullTexResolutionSetting/Heading",
        },
        {"id": "e", "en": "v", "objeto": "SettingsScreen/Panel/Heading"},
        {"id": "f", "en": "u"},
    ]
    assert setting_kinds(rows) == {"a": "ajuste", "b": "ajuste", "d": "ajuste doble"}


def test_space_errors_reports_a_settings_label_that_is_too_long():
    long_label = "x" * (SETTING_WIDTH + 1)
    assert space_errors("Voices", long_label, "ajuste") == [
        f"no cabe en la etiqueta del menú de opciones: {SETTING_WIDTH + 1} caracteres"
    ]
    assert space_errors("Voices", long_label, "ajuste doble") == []
    assert space_errors("Voices", "x" * (2 * SETTING_WIDTH + 1), "ajuste doble") != []
    assert space_errors("Voices", "Voces", "ajuste") == []


def test_space_errors_reports_a_speaker_label_that_is_too_long():
    long_label = "X" * (SPEAKER_WIDTH + 1)
    assert space_errors("GUARD", long_label, "") == []
    assert space_errors("GUARD", long_label, "hablante") == [
        f"no cabe en la etiqueta de hablante: {SPEAKER_WIDTH + 1} caracteres"
    ]
    assert space_errors("GUARD", "GUARDIA", "hablante") == []


def test_space_errors_depends_on_where_the_string_is_shown():
    long_line, long_option = filled(BOX_LINES + 1), "x" * (OPTION_WIDTH + 1)
    assert space_errors("Hello.", long_line, "") == []
    assert space_errors("Hello.", long_line, "linea") == [
        f"no cabe en el cuadro de diálogo: ocupa {BOX_LINES + 1} líneas"
    ]
    assert space_errors("Go.", long_option, "linea") == []
    assert space_errors("Go.", long_option, "opcion") == [
        f"no cabe en una línea de opción: ancho {OPTION_WIDTH + 1}"
    ]


def test_space_errors_holds_a_dialogue_line_to_the_box_even_if_the_original_overflows():
    long_line = filled(BOX_LINES + 1)
    assert space_errors(long_line, long_line, "linea") == [
        f"no cabe en el cuadro de diálogo: ocupa {BOX_LINES + 1} líneas"
    ]
    assert space_errors(long_line, long_line, "mision") == []
    assert space_errors("Hello.", long_line, "mision") == [
        f"no cabe en la ventana de misión: ocupa {BOX_LINES + 1} líneas y el original 1"
    ]


def test_mission_kinds_sends_the_line_of_a_political_scene_to_the_mission_window():
    kinds = {"a": "linea", "b": "opcion"}
    assert mission_kinds("escenas/DTA2-PLOTPL3.jsonl", kinds) == {"a": "mision", "b": "opcion"}
    assert mission_kinds("escenas/DTA1-PL7.jsonl", kinds) == {"a": "mision", "b": "opcion"}
    assert mission_kinds("escenas/PL-FINAL2.jsonl", kinds) == {"a": "mision", "b": "opcion"}
    assert mission_kinds("escenas/DTA2-P4-1.jsonl", kinds) == kinds


def test_pair_errors_reports_overflow_only_where_it_is_shown():
    row = {"id": "x", "es": filled(BOX_LINES + 1)}
    assert pair_errors("hello.", row, TERMS) == []
    overflow = f"no cabe en el cuadro de diálogo: ocupa {BOX_LINES + 1} líneas"
    assert pair_errors("hello.", row, TERMS, "linea") == [overflow]
    option = {"id": "x", "es": "x" * (OPTION_WIDTH + 1)}
    assert pair_errors("go.", option, TERMS) == []
    assert len(pair_errors("go.", option, TERMS, "opcion")) == 1


def test_scene_kinds_keeps_lines_and_options_of_a_scene():
    rows = [
        {"id": "a", "en": "x", "tipo": "linea"},
        {"id": "b", "en": "y", "tipo": "opcion"},
        {"id": "c", "en": "z", "objeto": "Menu"},
    ]
    assert scene_kinds(rows) == {"a": "linea", "b": "opcion"}


def test_story_kinds_takes_story_missions_only_from_the_missions_file():
    rows = [
        {"id": "a", "en": "Dusk\n\nWe wait.", "objeto": "A1-P2-3H"},
        {"id": "b", "en": "Riot\n\nWe move.", "objeto": "A1-PL3"},
        {"id": "c", "en": "Takeover", "objeto": "PLFINAL2"},
    ]
    assert story_kinds("interfaz/misiones.jsonl", rows) == {"a": "pantalla"}
    assert kinds_of("interfaz/misiones.jsonl", rows) == {"a": "pantalla"}
    assert story_kinds("interfaz/textos.jsonl", rows) == {}


def test_pair_errors_reports_what_does_not_fit_the_mission_screen():
    en, row = "Dusk\n\nWe wait.", {"id": "x", "es": screen_text(SCREEN_LINES + 1)}
    error = f"no cabe en la pantalla de misión: ocupa {SCREEN_LINES + 1} renglones y el original 3"
    assert pair_errors(en, row, TERMS, "pantalla") == [error]
    assert pair_errors(en, row, TERMS) == []


def test_kinds_of_treats_the_whole_speakers_file_as_labels():
    labels = [{"id": "a", "en": "GUARD", "objeto": "S"}, {"id": "b", "en": "MAN", "objeto": "S"}]
    assert kinds_of("interfaz/hablantes.jsonl", labels) == {"a": "hablante", "b": "hablante"}
    assert kinds_of("interfaz/influencia.jsonl", labels) == {"a": "panel", "b": "panel"}
    assert kinds_of("interfaz/alquimia.jsonl", labels) == {"a": "cuaderno", "b": "cuaderno"}
    assert kinds_of("interfaz/textos.jsonl", labels) == {}
    popup = [
        {"id": "a", "en": "x", "objeto": "BrewTutorial/Bg/Body/Description/Text (TMP)"},
        {"id": "b", "en": "y", "objeto": "BrewTutorial/Bg/Body/Text (TMP)"},
    ]
    assert kinds_of("interfaz/textos.jsonl", popup) == {"a": "aviso"}
    heading = "SettingsScreen/Panel/Body/Settings/AudioSection/VoiceSetting/Heading"
    setting = [{"id": "a", "en": "x", "objeto": heading}]
    assert kinds_of("interfaz/textos.jsonl", setting) == {"a": "ajuste"}
    scene = [{"id": "a", "en": "x", "tipo": "linea"}]
    assert kinds_of("escenas/S.jsonl", scene) == {"a": "linea"}
    assert kinds_of("escenas/DTA2-PL4.jsonl", scene) == {"a": "mision"}


def test_compare_errors_reports_unknown_ids():
    rows = [{"id": "a", "es": "Hola."}, {"id": "b", "es": "Adiós."}]
    assert compare_errors(rows, {"a": "Hello."}, TERMS) == ["b: el id no existe en el original"]


def test_compare_errors_checks_the_box_for_the_given_ids():
    rows = [{"id": "a", "es": filled(BOX_LINES + 1)}, {"id": "b", "es": filled(BOX_LINES + 1)}]
    errors = compare_errors(rows, {"a": "hello.", "b": "bye."}, TERMS, {"a": "linea"})
    assert len(errors) == 1 and errors[0].startswith("a: no cabe en el cuadro")


def test_compare_errors_checks_the_option_line_for_the_given_ids():
    rows = [{"id": "a", "es": "x" * (OPTION_WIDTH + 1)}, {"id": "b", "es": "Vete."}]
    kinds = {"a": "opcion", "b": "opcion"}
    errors = compare_errors(rows, {"a": "go.", "b": "Leave."}, TERMS, kinds)
    assert len(errors) == 1 and errors[0].startswith("a: no cabe en una línea de opción")


def test_untranslated():
    originals = [{"id": "a", "en": "x"}, {"id": "b", "en": "y"}]
    assert untranslated(originals, {"a"}) == [{"id": "b", "en": "y"}]


@pytest.fixture
def trees(tmp_path):
    originals, folder = tmp_path / "originales", tmp_path / "traduccion"
    rows = [{"id": "aaaaaaaaaaaa", "en": "Hello."}, {"id": "bbbbbbbbbbbb", "en": "Bye."}]
    write_jsonl(originals / "escenas" / "S.jsonl", rows)
    write_jsonl(originals / "interfaz" / "textos.jsonl", [{"id": "cccccccccccc", "en": "BACK"}])
    write_jsonl(folder / "escenas" / "S.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Hola."}])
    return folder, originals


def test_format_errors_names_the_file(trees):
    folder, _originals = trees
    assert format_errors(folder) == []
    write_jsonl(folder / "escenas" / "S.jsonl", [{"id": "aaaaaaaaaaaa", "es": ""}])
    assert format_errors(folder) == ["escenas/S.jsonl: aaaaaaaaaaaa: traducción vacía"]


def test_variant_group_is_the_part_of_a_scene_with_h_or_hl():
    assert variant_group("escenas/DTA1-P5-01H.jsonl") == "DTA1-P5"
    assert variant_group("escenas/DTA1-P5-06HL.jsonl") == "DTA1-P5"
    assert variant_group("escenas/DTA1-P6-1HL.jsonl") == "DTA1-P6"
    assert variant_group("escenas/DTA1-P3-4.jsonl") is None
    assert variant_group("interfaz/textos.jsonl") is None


def test_variant_errors_asks_for_the_same_translation_within_a_part():
    files = {
        "escenas/DTA1-P5-01H.jsonl": [{"id": "a", "es": "Hola."}, {"id": "b", "es": "Vete."}],
        "escenas/DTA1-P5-02HL.jsonl": [{"id": "a", "es": "Buenas."}, {"id": "b", "es": "Vete."}],
        "escenas/DTA1-P6-1H.jsonl": [{"id": "a", "es": "Saludos."}],
        "escenas/DTA1-P3-4.jsonl": [{"id": "a", "es": "Qué tal."}],
    }
    wrong = "escenas/DTA1-P5-02HL.jsonl: a: traducción distinta de la de escenas/DTA1-P5-01H.jsonl"
    assert variant_errors(files) == [wrong]


def test_format_errors_compares_the_variants_of_a_part(tmp_path):
    folder = tmp_path / "traduccion"
    write_jsonl(folder / "escenas" / "DTA1-P5-01H.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Sí."}])
    write_jsonl(folder / "escenas" / "DTA1-P5-01HL.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Sí."}])
    assert format_errors(folder) == []
    write_jsonl(folder / "escenas" / "DTA1-P5-01HL.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Ya."}])
    assert len(format_errors(folder)) == 1


def test_part_of_is_the_act_and_part_of_a_story_scene():
    assert part_of("escenas/DTA2-P10-7.jsonl") == "DTA2-P10"
    assert part_of("escenas/DTA1-P5-06HL.jsonl") == "DTA1-P5"
    assert part_of("escenas/DTA2-PLOTPL19-1.jsonl") is None
    assert part_of("escenas/DTA-FEEDINGPARK.jsonl") is None
    assert part_of("interfaz/textos.jsonl") is None


def test_part_of_puts_the_endings_in_one_part():
    assert part_of("escenas/DTENDINGNEUTRALA.jsonl") == "DTEND"
    assert part_of("escenas/DTENDNEGATIVE.jsonl") == "DTEND"
    assert part_of("escenas/DTENDINGPOSITIVE2.jsonl") == "DTEND"


def shared_rows(count, changed=()):
    """filas inventadas con ids seguidos; las de changed llevan otra traducción."""
    return [
        {"id": f"id{n}", "es": "Otra." if n in changed else f"Frase {n}."} for n in range(count)
    ]


def test_twin_pairs_are_scenes_of_one_part_not_already_compared_as_variants():
    files = {
        "escenas/DTA2-P10-7.jsonl": [],
        "escenas/DTA2-P10-8.jsonl": [],
        "escenas/DTA2-P12-1.jsonl": [],
        "escenas/DTA2-P1-1.jsonl": [],
        "escenas/DTA2-P1-1H.jsonl": [],
        "escenas/DTA2-P1-1HL.jsonl": [],
        "interfaz/textos.jsonl": [],
    }
    pairs = [(one, other) for one, _first, other, _second in twin_pairs(files)]
    assert pairs == [
        ("escenas/DTA2-P10-7.jsonl", "escenas/DTA2-P10-8.jsonl"),
        ("escenas/DTA2-P1-1.jsonl", "escenas/DTA2-P1-1H.jsonl"),
        ("escenas/DTA2-P1-1.jsonl", "escenas/DTA2-P1-1HL.jsonl"),
    ]


def test_twin_errors_asks_for_the_same_translation_in_alternative_routes():
    files = {
        "escenas/DTA2-P10-7.jsonl": shared_rows(TWIN_MIN),
        "escenas/DTA2-P10-8.jsonl": shared_rows(TWIN_MIN, changed={3}),
    }
    wrong = "escenas/DTA2-P10-8.jsonl: id3: traducción distinta de la de escenas/DTA2-P10-7.jsonl"
    assert twin_errors(files) == [wrong]


def test_twin_errors_compares_the_endings_that_share_their_text():
    files = {
        "escenas/DTENDINGNEUTRALA.jsonl": shared_rows(TWIN_MIN),
        "escenas/DTENDINGNEUTRALB.jsonl": shared_rows(TWIN_MIN, changed={2}),
        "escenas/DTENDNEGATIVE.jsonl": shared_rows(TWIN_MIN - 1, changed={4}),
    }
    name = "escenas/DTENDINGNEUTRALB.jsonl"
    assert twin_errors(files) == [
        f"{name}: id2: traducción distinta de la de escenas/DTENDINGNEUTRALA.jsonl"
    ]


def test_twin_errors_ignores_scenes_that_only_share_a_few_phrases():
    files = {
        "escenas/DTA2-P10-7.jsonl": shared_rows(TWIN_MIN - 1),
        "escenas/DTA2-P10-8.jsonl": shared_rows(TWIN_MIN - 1, changed={3}),
        "escenas/DTA2-P12-1.jsonl": shared_rows(TWIN_MIN, changed={5}),
    }
    assert twin_errors(files) == []


def test_format_errors_compares_alternative_routes(tmp_path):
    folder = tmp_path / "traduccion"
    rows = [{"id": f"{n:012x}", "es": f"Frase {n}."} for n in range(TWIN_MIN)]
    write_jsonl(folder / "escenas" / "DTA2-P10-7.jsonl", rows)
    write_jsonl(folder / "escenas" / "DTA2-P10-8.jsonl", rows)
    assert format_errors(folder) == []
    write_jsonl(folder / "escenas" / "DTA2-P10-8.jsonl", [{**rows[0], "es": "Otra."}, *rows[1:]])
    assert len(format_errors(folder)) == 1


def test_copy_errors_asks_for_the_same_translation_across_interface_files():
    card = [{"id": "aaaaaaaaaaaa", "es": "Efecto: calma."}]
    files = {"interfaz/alquimia.jsonl": card, "interfaz/textos.jsonl": card}
    assert copy_errors(files) == []
    files["interfaz/textos.jsonl"] = [{"id": "aaaaaaaaaaaa", "es": "Efecto: te calma."}]
    assert copy_errors(files) == [
        "interfaz/textos.jsonl: aaaaaaaaaaaa: traducción distinta de la de interfaz/alquimia.jsonl"
    ]


def test_copy_errors_leaves_the_scenes_alone():
    files = {
        "escenas/DTA1-P1-1.jsonl": [{"id": "aaaaaaaaaaaa", "es": "Vete."}],
        "escenas/DTA2-P1-1.jsonl": [{"id": "aaaaaaaaaaaa", "es": "Márchese."}],
        "interfaz/textos.jsonl": [{"id": "aaaaaaaaaaaa", "es": "Salir."}],
    }
    assert copy_errors(files) == []


def test_format_errors_compares_the_copies_of_an_interface_text(tmp_path):
    folder = tmp_path / "traduccion"
    write_jsonl(folder / "interfaz" / "alquimia.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Calma."}])
    write_jsonl(folder / "interfaz" / "textos.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Calma."}])
    assert format_errors(folder) == []
    write_jsonl(folder / "interfaz" / "textos.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Sosiego."}])
    assert len(format_errors(folder)) == 1


def test_content_errors_compares_with_the_originals(trees):
    folder, originals = trees
    assert content_errors(folder, originals, TERMS) == []
    write_jsonl(folder / "escenas" / "S.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Hola.\n"}])
    write_jsonl(folder / "escenas" / "X.jsonl", [{"id": "aaaaaaaaaaaa", "es": "Hola."}])
    errors = content_errors(folder, originals, TERMS)
    assert errors[0].startswith("escenas/S.jsonl: aaaaaaaaaaaa: saltos de línea")
    assert errors[-1] == "escenas/X.jsonl: no corresponde a ningún archivo del juego"


def test_content_errors_checks_the_box_only_for_scene_lines(tmp_path):
    originals, folder = tmp_path / "originales", tmp_path / "traduccion"
    rows = [
        {"id": "aaaaaaaaaaaa", "en": "hello.", "tipo": "linea"},
        {"id": "bbbbbbbbbbbb", "en": "Bye.", "tipo": "opcion"},
    ]
    write_jsonl(originals / "escenas" / "S.jsonl", rows)
    long = filled(BOX_LINES + 1)
    done = [{"id": "aaaaaaaaaaaa", "es": long}, {"id": "bbbbbbbbbbbb", "es": "Adiós."}]
    write_jsonl(folder / "escenas" / "S.jsonl", done)
    errors = content_errors(folder, originals, TERMS)
    assert len(errors) == 1 and "aaaaaaaaaaaa: no cabe en el cuadro" in errors[0]


def test_content_errors_checks_the_width_only_for_scene_options(tmp_path):
    originals, folder = tmp_path / "originales", tmp_path / "traduccion"
    rows = [
        {"id": "aaaaaaaaaaaa", "en": "hello.", "tipo": "linea"},
        {"id": "bbbbbbbbbbbb", "en": "bye.", "tipo": "opcion"},
    ]
    write_jsonl(originals / "escenas" / "S.jsonl", rows)
    wide = "x" * (OPTION_WIDTH + 1)
    done = [{"id": "aaaaaaaaaaaa", "es": wide}, {"id": "bbbbbbbbbbbb", "es": wide}]
    write_jsonl(folder / "escenas" / "S.jsonl", done)
    errors = content_errors(folder, originals, TERMS)
    assert len(errors) == 1 and "bbbbbbbbbbbb: no cabe en una línea de opción" in errors[0]


def test_content_errors_checks_the_length_only_for_speaker_labels(tmp_path):
    originals, folder = tmp_path / "originales", tmp_path / "traduccion"
    rows = [{"id": "aaaaaaaaaaaa", "en": "GUARD", "objeto": "S"}]
    long = "X" * (SPEAKER_WIDTH + 1)
    for name in ("hablantes", "textos"):
        write_jsonl(originals / "interfaz" / f"{name}.jsonl", rows)
        write_jsonl(folder / "interfaz" / f"{name}.jsonl", [{"id": "aaaaaaaaaaaa", "es": long}])
    errors = content_errors(folder, originals, TERMS)
    assert len(errors) == 1 and errors[0].startswith("interfaz/hablantes.jsonl: aaaaaaaaaaaa")


def test_pending_lists_untranslated_strings_per_file(trees):
    folder, originals = trees
    assert pending(folder, originals) == {
        "escenas/S.jsonl": [{"id": "bbbbbbbbbbbb", "en": "Bye."}],
        "interfaz/textos.jsonl": [{"id": "cccccccccccc", "en": "BACK"}],
    }


MARK = ("NOW: ANA\n", "AHORA: ANA\n")


def test_mark_errors_asks_for_the_translated_mark_where_the_original_has_one():
    missions = [
        ("aaaaaaaaaaaa", "NOW: ANA\nThe Door", "AHORA: ANA\nLa puerta"),
        ("bbbbbbbbbbbb", "NOW: ANA\nThe Key", "AHORA, ANA\nLa llave"),
        ("cccccccccccc", "The Window", "La ventana"),
    ]
    assert mark_errors([MARK], missions) == [
        "bbbbbbbbbbbb: falta la marca «AHORA: ANA», que el código busca en la misión"
    ]


def test_translated_pairs_each_original_with_its_translation_if_any(trees):
    folder, originals = trees
    assert translated(folder, originals, "escenas/S.jsonl") == [
        ("aaaaaaaaaaaa", "Hello.", "Hola."),
        ("bbbbbbbbbbbb", "Bye.", None),
    ]
    assert translated(folder, originals, "interfaz/textos.jsonl") == [
        ("cccccccccccc", "BACK", None)
    ]
    assert translated(folder, originals, "escenas/X.jsonl") == []


def test_mission_mark_errors_reads_the_marks_from_the_code_texts(tmp_path):
    originals, folder = tmp_path / "originales", tmp_path / "traduccion"
    mission = {"id": "aaaaaaaaaaaa", "en": "NOW: ANA\nThe Door"}
    write_jsonl(originals / "interfaz" / "codigo.jsonl", [{"id": "dddddddddddd", "en": MARK[0]}])
    write_jsonl(originals / "interfaz" / "misiones.jsonl", [mission])
    assert mission_mark_errors(folder, originals, frozenset({"dddddddddddd"})) == []
    done = [{"id": "aaaaaaaaaaaa", "es": "AHORA: ANA\nLa puerta"}]
    write_jsonl(folder / "interfaz" / "misiones.jsonl", done)
    errors = mission_mark_errors(folder, originals, frozenset({"dddddddddddd"}))
    assert errors == [
        "interfaz/misiones.jsonl: aaaaaaaaaaaa: "
        "falta la marca «NOW: ANA», que el código busca en la misión"
    ]
    write_jsonl(folder / "interfaz" / "codigo.jsonl", [{"id": "dddddddddddd", "es": MARK[1]}])
    assert mission_mark_errors(folder, originals, frozenset({"dddddddddddd"})) == []
    assert mission_mark_errors(folder, originals, frozenset()) == []
