import xml.etree.ElementTree as ET

import numpy as np

from profile_assets.hero import render_hero
from profile_assets.icons import draw_player
from profile_assets.orchestra import render_orchestra
from profile_assets.repertoire import render_header, render_track
from profile_assets.theme import BLACK
from profile_assets.tickets import render_ticket

SQUARE = "M0 0h24v24H0z"


def _all_text(svg):
    return "".join(ET.fromstring(svg).itertext())


def test_hero_contains_info_and_portrait():
    grid = np.zeros((8, 6), dtype=bool)
    grid[0, 0] = True
    info = {"name": "Pavithran Francis", "alias": "PaviDev",
            "lines": [["OS", "CS @ IIT"], ["Locale", "தமிழ் · English"]]}
    svg = render_hero(info, grid, BLACK)
    content = _all_text(svg)
    assert "CS @ IIT" in content and "தமிழ்" in content
    assert "pavi@colombo" not in content
    assert 'stroke-linecap="round"' in svg       # the dots
    assert "prefers-reduced-motion" in svg       # animation can be turned off
    assert BLACK.accent in svg and BLACK.spark in svg   # gold portrait, red prompt/cursor
    assert "\u2014" not in svg


def test_hero_name_uses_takeover_title_style_and_alias_is_red():
    grid = np.zeros((8, 6), dtype=bool)
    info = {"name": "Pavithran Francis", "alias": "PaviDev", "lines": [["OS", "CS @ IIT"]]}
    root = ET.fromstring(render_hero(info, grid, BLACK))
    texts = {"".join(t.itertext()): t for t in root.iter("{http://www.w3.org/2000/svg}text")}
    name = texts["PAVITHRAN FRANCIS"]   # same look as the ROBERT PATTINSON title
    assert (name.get("font-size"), name.get("font-weight"), name.get("letter-spacing"),
            name.get("fill")) == ("30", "800", "3", BLACK.accent)
    assert texts["a.k.a. PaviDev"].get("fill") == BLACK.spark


def test_draw_player_falls_back_to_monogram():
    assert "<path" in draw_player(SQUARE, "XX", 10, 10, 24, BLACK)
    mono = draw_player(None, "XG", 10, 10, 24, BLACK)
    assert "<circle" in mono and ">XG<" in mono


def test_orchestra_labels_every_player_and_escapes_section_names():
    sections = [
        {"name": "Strings", "plays": "Backend", "players": [{"name": "FastAPI", "icon": "sq"}]},
        {"name": "Keys & Harp", "plays": "ML", "note": "new", "players": [{"name": "XGBoost", "mono": "XG"}]},
    ]
    podium = {"name": "Podium", "plays": "AI tools", "players": [{"name": "Claude", "icon": "sq"}]}
    svg = render_orchestra(sections, podium, {"sq": SQUARE}, BLACK)
    content = _all_text(svg)
    for word in ("FastAPI", "XGBoost", "Claude", "KEYS & HARP · ML · NEW", "PODIUM · AI TOOLS"):
        assert word in content


def test_tracks_and_header():
    header = render_header("Repertoire", "Pavithran Francis · 3 works", BLACK)
    assert "REPERTOIRE" in _all_text(header)
    playing = render_track(1, {"title": "PAVIX", "stack": "Swift", "status": "v0.5.1"}, True, BLACK)
    idle = render_track(2, {"title": "Transposer", "stack": "FastAPI", "status": "open source"}, False, BLACK)
    assert 'class="eq"' in playing and "● v0.5.1" in _all_text(playing)
    assert 'class="eq"' not in idle and ">2<" in idle


def test_ticket_has_title_and_unique_mask():
    svg = render_ticket({"id": "email", "title": "Email", "detail": "say hello", "seat": "Row F"}, BLACK)
    content = _all_text(svg)
    assert "ADMIT ONE" in content and "Email" in content and "ROW F" in content
    assert 'id="m-email"' in svg


def test_programme_header_and_rows():
    from profile_assets.programme import COL_RIGHT, render_programme_header, render_programme_row

    header = render_programme_header("Programme", BLACK)
    assert "~ P R O G R A M M E ~" in _all_text(header)
    row = render_programme_row({"numeral": "II.", "title": "The Orchestra", "desc": "skills"}, BLACK)
    root = ET.fromstring(row)
    assert "II." in _all_text(row) and "The Orchestra" in _all_text(row)
    desc = [t for t in root.iter("{http://www.w3.org/2000/svg}text") if t.text == "skills"][0]
    assert desc.get("text-anchor") == "end" and float(desc.get("x")) == COL_RIGHT  # right-aligned column
    assert "stroke-dasharray" in row  # dotted leader


def test_programme_row_drops_leader_when_text_is_too_long():
    from profile_assets.programme import render_programme_row

    row = render_programme_row({"numeral": "I.", "title": "A" * 40, "desc": "B" * 30}, BLACK)
    assert "stroke-dasharray" not in row


def test_takeover_card_has_title_lines_and_portrait():
    from profile_assets.takeover import render_takeover

    grid = np.zeros((8, 6), dtype=bool)
    grid[2, 2] = True
    card = {"title": "Robert Pattinson", "lines": ["is taking care of", "my GitHub profile now."],
            "tagline": "On temporary assignment"}
    svg = render_takeover(card, grid, BLACK)
    content = _all_text(svg)
    assert "ROBERT PATTINSON" in content and "my GitHub profile now." in content
    assert "ON TEMPORARY ASSIGNMENT" in content
    assert 'stroke-linecap="round"' in svg and "<circle" in svg  # portrait dots + rings
    assert "—" not in svg


def test_load_icon_paths_joins_multi_path_icons(tmp_path):
    from profile_assets.icons import load_icon_paths

    (tmp_path / "two.svg").write_text(
        '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M0 0h1v1z"/><path d="M5 5h1v1z"/></svg>')
    assert load_icon_paths(tmp_path)["two"] == "M0 0h1v1zM5 5h1v1z"
