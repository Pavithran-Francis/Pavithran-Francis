import xml.etree.ElementTree as ET

from profile_assets.svg import document, esc, num, text, text_width


def test_esc_escapes_xml_specials():
    assert esc('Keys & Harp <"x">') == "Keys &amp; Harp &lt;&quot;x&quot;&gt;"


def test_num_is_compact_and_stable():
    assert num(12.0) == "12"
    assert num(1.25) == "1.25"
    assert num(1 / 3) == "0.33"
    assert num(-0.001) == "0"


def test_text_width_is_monospace_estimate():
    assert text_width("abcd", 10) == 24


def test_document_is_well_formed_svg():
    svg = document(100, 50, text(1, 2, "R&D", size=12, fill="#fff"), title="A & B", style=".a{opacity:0}")
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert root.get("viewBox") == "0 0 100 50"
    assert "R&D" in "".join(root.itertext())
