# Concert + Terminal Profile README Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the badge/stats README with the approved "Concert + Terminal" design: an animated braille-portrait neofetch hero, a skills seating chart, a Spotify-style tracklist, a rehearsal table, ticket contact links and a contribution snake.

**Architecture:** A small Python package (`scripts/profile_assets/`) renders every SVG from `profile.yml` and the cut-out portrait, in a dark and a light version. `scripts/build.py` writes them to `assets/`, and they are committed. `README.md` is hand-written markdown that embeds the SVGs with `<picture>` light/dark switching. A separate GitHub Action draws the contribution snake onto an `output` branch.

**Tech Stack:** Python 3.9+, Pillow, NumPy, PyYAML, pytest; Simple Icons 16.39.0 (CC0) vendored SVGs; GitHub Actions (`Platane/snk@v3`, `crazy-max/ghaction-github-pages@v5`).

**Spec:** `docs/superpowers/specs/2026-12-01-profile-readme-design.md`

## Global Constraints

- Colours (dark / light): bg `#0d1117` / `#faf6ee` · text `#e6e1d6` / `#1f1a14` · accent `#d4a54a` / `#9a7425` · muted `#6e6658` / `#8a8070`.
- Every SVG ships as `<name>-dark.svg` + `<name>-light.svg`, embedded with `<picture><source media="(prefers-color-scheme: dark)" …><img …></picture>`.
- SVG text font stack: `ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace` (GitHub serves SVGs as images, so web fonts cannot load).
- All section titles are real markdown `##` headings: `I. Overture`, `II. The Orchestra`, `III. Repertoire`, `IV. In Rehearsal`, `V. Finale 𝄐`, each followed by its italic tempo line.
- Never mention IFS. No stats cards, trophies, visitor counter, achievements, Instagram, portfolio or Serendib Learn.
- Python 3.9 compatible: `from __future__ import annotations`, `typing.List`/`Dict`/`Tuple`, no `match`, no runtime `X | Y`.
- Build output must be deterministic: re-running `python scripts/build.py` with no input changes produces no git diff.
- Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Work on branch `readme-redesign`; never push without the user's go-ahead.

## File map

| Path | Responsibility |
|---|---|
| `scripts/profile_assets/theme.py` | `Theme` dataclass + `DARK`, `LIGHT`, `THEMES` |
| `scripts/profile_assets/svg.py` | escaping, number formatting, `<text>` and `<svg>` document helpers |
| `scripts/profile_assets/braille.py` | portrait → bool dot grid (dither, outline) → SVG path data per braille row |
| `scripts/profile_assets/hero.py` | animated neofetch hero card |
| `scripts/profile_assets/icons.py` | load vendored Simple Icons; draw logo or monogram |
| `scripts/profile_assets/orchestra.py` | semicircle seating chart + podium |
| `scripts/profile_assets/repertoire.py` | tracklist header + one row per track |
| `scripts/profile_assets/tickets.py` | "ADMIT ONE" tickets |
| `scripts/build.py` | read `profile.yml`, write all 16 SVGs |
| `scripts/tests/*` | pytest suite |
| `profile.yml` | all editable content |
| `assets/icons/*.svg` | vendored Simple Icons 16.39.0 |
| `assets/src/portrait.png` | cut-out CV photo (RGBA, transparent background) |
| `assets/*.svg` | generated output (committed) |
| `.github/workflows/snake.yml` | daily contribution snake → `output` branch |
| `README.md` | the profile page |

---

### Task 1: Scaffold, theme and SVG helpers

**Files:**
- Create: `.gitignore`, `scripts/requirements.txt`, `scripts/profile_assets/__init__.py` (empty), `scripts/profile_assets/theme.py`, `scripts/profile_assets/svg.py`, `scripts/tests/conftest.py`
- Test: `scripts/tests/test_svg.py`

**Interfaces:**
- Produces: `Theme(name, bg, surface, text, accent, muted, blocks)`, `DARK`, `LIGHT`, `THEMES`; `esc(str) -> str`, `num(float) -> str`, `text_width(str, size) -> float`, `text(x, y, value, *, size, fill, weight="", anchor="", spacing=0, cls="", delay=-1) -> str`, `document(width, height, body, *, title, style="") -> str`, constants `FONT`, `CHAR_W`.

- [ ] **Step 1: Create the branch and environment**

```bash
cd /Users/pavithranfrancis/Documents/PaviDev/Pavithran-Francis
git checkout -b readme-redesign
mkdir -p scripts/profile_assets scripts/tests assets/icons assets/src .github/workflows
touch scripts/profile_assets/__init__.py
python3 -m venv .venv && .venv/bin/pip install -q pillow numpy pyyaml pytest
```

- [ ] **Step 2: Write `.gitignore`, `scripts/requirements.txt` and `scripts/tests/conftest.py`**

`.gitignore`:
```
__pycache__/
.pytest_cache/
.venv/
```

`scripts/requirements.txt`:
```
pillow>=10
numpy>=1.24
pyyaml>=6
pytest>=7
```

`scripts/tests/conftest.py`:
```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

- [ ] **Step 3: Write the failing test `scripts/tests/test_svg.py`**

```python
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
```

- [ ] **Step 4: Run it to verify it fails**

Run: `.venv/bin/python -m pytest scripts/tests/test_svg.py -q`
Expected: collection error `ModuleNotFoundError: No module named 'profile_assets.svg'`.

- [ ] **Step 5: Implement `scripts/profile_assets/theme.py`**

```python
"""Concert-hall-gold colour tokens, one Theme per GitHub colour scheme."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    surface: str
    text: str
    accent: str
    muted: str
    blocks: Tuple[str, ...]


DARK = Theme(
    name="dark",
    bg="#0d1117",
    surface="#161b22",
    text="#e6e1d6",
    accent="#d4a54a",
    muted="#6e6658",
    blocks=("#3a342b", "#6e6658", "#8c6d2f", "#b08a3e", "#d4a54a", "#e2c27f", "#e6e1d6", "#f5f1e8"),
)

LIGHT = Theme(
    name="light",
    bg="#faf6ee",
    surface="#f1e9d8",
    text="#1f1a14",
    accent="#9a7425",
    muted="#8a8070",
    blocks=("#1f1a14", "#4a4034", "#8a8070", "#6e541a", "#9a7425", "#c19a4a", "#e0c98f", "#efe6d2"),
)

THEMES = (DARK, LIGHT)
```

- [ ] **Step 6: Implement `scripts/profile_assets/svg.py`**

```python
"""Tiny helpers for writing SVG markup as strings."""
from __future__ import annotations

from xml.sax.saxutils import escape

FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
CHAR_W = 0.6  # monospace advance width as a fraction of font size


def esc(value: str) -> str:
    """Escape text for use in SVG element content or a double-quoted attribute."""
    return escape(str(value), {'"': "&quot;"})


def num(value: float) -> str:
    """Format a coordinate compactly and deterministically: 12.0 -> '12', 1.25 -> '1.25'."""
    out = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if out == "-0" else out


def text_width(value: str, size: float) -> float:
    """Approximate rendered width of monospace text."""
    return len(value) * size * CHAR_W


def text(x: float, y: float, value: str, *, size: float, fill: str, weight: str = "",
         anchor: str = "", spacing: float = 0, cls: str = "", delay: float = -1) -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'font-size="{num(size)}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if spacing:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if delay >= 0:
        attrs.append(f'style="animation-delay:{num(delay)}s"')
    return f"<text {' '.join(attrs)}>{esc(value)}</text>"


def document(width: int, height: int, body: str, *, title: str, style: str = "") -> str:
    style_block = f"<style>{style}</style>" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" '
        f'font-family="{esc(FONT)}">'
        f"<title>{esc(title)}</title>{style_block}{body}</svg>\n"
    )
```

- [ ] **Step 7: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest scripts/tests/test_svg.py -q`
Expected: `4 passed`.

- [ ] **Step 8: Commit**

```bash
git add .gitignore scripts/requirements.txt scripts/profile_assets/__init__.py scripts/profile_assets/theme.py scripts/profile_assets/svg.py scripts/tests/conftest.py scripts/tests/test_svg.py
git commit -m "feat(readme): add theme tokens and SVG helpers

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Braille portrait engine

**Files:**
- Create: `scripts/profile_assets/braille.py`
- Test: `scripts/tests/test_braille.py`

**Interfaces:**
- Consumes: `num` from `svg.py`.
- Produces: `dot_grid(image_path: Path, cols: int, rows: int, *, invert: bool, gamma: float = 1.0, outline: bool = False) -> np.ndarray[bool]` of shape `(rows*4, cols*2)`; `dot_rows(grid, x0, y0) -> List[str]` (one SVG path `d` per braille row, `''` when empty); constants `CELL_W=7.0`, `CELL_H=14.0`, `DOT_X=(2.0, 5.0)`, `DOT_Y=(2.0, 5.0, 8.0, 11.0)`, `DOT_SIZE=2.2`.

Design notes: dots are drawn as round-capped zero-length path segments (`M x y h0`) instead of braille font glyphs, so alignment can't drift between fonts. `invert=False` puts dots on light areas (dark theme); `invert=True` puts dots on dark areas (light theme). `outline=True` adds the silhouette edge on the top, left and right only (the bottom is a crop line through the shoulders), so dark hair stays visible on the dark theme.

- [ ] **Step 1: Write the failing test `scripts/tests/test_braille.py`**

```python
import numpy as np
from PIL import Image

from profile_assets.braille import CELL_H, CELL_W, DOT_X, DOT_Y, dot_grid, dot_rows


def _png(tmp_path, rgba, size=(40, 40)):
    path = tmp_path / "p.png"
    Image.new("RGBA", size, rgba).save(path)
    return path


def test_transparent_image_has_no_dots(tmp_path):
    grid = dot_grid(_png(tmp_path, (255, 255, 255, 0)), 10, 5, invert=False)
    assert grid.shape == (20, 20)
    assert not grid.any()


def test_white_subject_gives_dots_for_light_and_none_for_dark_theme(tmp_path):
    path = tmp_path / "half.png"
    img = Image.new("RGBA", (40, 40), (0, 0, 0, 255))
    img.paste((255, 255, 255, 255), (0, 0, 20, 40))  # left half white, right half black
    img.save(path)
    light_dots = dot_grid(path, 10, 5, invert=False)
    dark_dots = dot_grid(path, 10, 5, invert=True)
    assert light_dots[:, :8].all() and not light_dots[:, 12:].any()
    assert dark_dots[:, 12:].all() and not dark_dots[:, :8].any()


def test_outline_marks_silhouette_edge(tmp_path):
    path = tmp_path / "black.png"
    Image.new("RGBA", (40, 40), (0, 0, 0, 255)).save(path)
    assert not dot_grid(path, 10, 5, invert=False).any()
    edged = dot_grid(path, 10, 5, invert=False, outline=True)
    assert edged[0].all() and edged[:, 0].all() and edged[:, -1].all()  # top, left, right
    assert not edged[-1, 5]  # bottom is a crop line, not an edge
    assert not edged[5, 5]   # interior


def test_dot_rows_positions_follow_braille_cells():
    grid = np.zeros((8, 4), dtype=bool)  # 2 braille rows x 2 braille cols
    grid[0, 0] = True   # cell (0,0), top-left dot
    grid[7, 3] = True   # cell (1,1), bottom-right dot
    rows = dot_rows(grid, 10, 20)
    assert rows[0] == f"M{10 + DOT_X[0]:g} {20 + DOT_Y[0]:g}h0"
    assert rows[1] == f"M{10 + CELL_W + DOT_X[1]:g} {20 + CELL_H + DOT_Y[3]:g}h0"
```

- [ ] **Step 2: Run it to verify it fails**

Run: `.venv/bin/python -m pytest scripts/tests/test_braille.py -q`
Expected: `ModuleNotFoundError: No module named 'profile_assets.braille'`.

- [ ] **Step 3: Implement `scripts/profile_assets/braille.py`**

```python
"""Turn a cut-out portrait into a braille dot grid and draw it as SVG paths."""
from __future__ import annotations

from pathlib import Path
from typing import List

import numpy as np
from PIL import Image, ImageFilter

from .svg import num

CELL_W = 7.0   # one braille character cell, in px
CELL_H = 14.0
DOT_X = (2.0, 5.0)                # dot column offsets inside a cell
DOT_Y = (2.0, 5.0, 8.0, 11.0)     # dot row offsets inside a cell
DOT_SIZE = 2.2                    # stroke width of a round-capped zero-length line = dot diameter


def _fit(img: Image.Image, width: int, height: int) -> Image.Image:
    """Scale img to fit inside width x height, centred horizontally, anchored to the bottom."""
    scale = min(width / img.width, height / img.height)
    w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.paste(img.resize((w, h), Image.LANCZOS), ((width - w) // 2, height - h))
    return canvas


def _dither(values: np.ndarray) -> np.ndarray:
    """Floyd-Steinberg dither a 0..1 float array to booleans."""
    a = values.astype(float).copy()
    rows, cols = a.shape
    out = np.zeros_like(a, dtype=bool)
    for y in range(rows):
        for x in range(cols):
            old = a[y, x]
            new = 1.0 if old >= 0.5 else 0.0
            out[y, x] = new == 1.0
            err = old - new
            if x + 1 < cols:
                a[y, x + 1] += err * 7 / 16
            if y + 1 < rows:
                if x > 0:
                    a[y + 1, x - 1] += err * 3 / 16
                a[y + 1, x] += err * 5 / 16
                if x + 1 < cols:
                    a[y + 1, x + 1] += err * 1 / 16
    return out


def dot_grid(image_path: Path, cols: int, rows: int, *, invert: bool, gamma: float = 1.0,
             outline: bool = False) -> np.ndarray:
    """Return a bool array of shape (rows*4, cols*2); True = draw a dot.

    invert=False: dots mark light areas (for dark backgrounds).
    invert=True:  dots mark dark areas (for light backgrounds).
    Transparent pixels never get dots. outline=True also dots the silhouette edge, so dark
    hair stays visible when dots mark light areas.
    """
    img = Image.open(image_path).convert("RGBA")
    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        return np.zeros((rows * 4, cols * 2), dtype=bool)
    img = _fit(img.crop(bbox), cols * 2, rows * 4)
    alpha = np.asarray(img.getchannel("A")).astype(float) / 255.0
    gray = img.convert("L").filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=0))
    lum = np.asarray(gray).astype(float) / 255.0
    subject = alpha > 0.5
    lo, hi = np.percentile(lum[subject], [2, 98]) if subject.any() else (0.0, 1.0)
    lum = np.clip((lum - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    value = (1.0 - lum) if invert else lum
    value = np.power(value, gamma) * alpha
    dots = _dither(value)
    if outline:
        solid = alpha > 0.5
        # outside the canvas counts as background on top/left/right; the bottom edge is a crop
        # line through the shoulders, so it counts as subject (no outline drawn along it)
        padded = np.pad(solid, 1, constant_values=False)
        padded[-1, :] = padded[-2, :]
        inner = (padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:])
        dots |= solid & ~inner
    return dots


def dot_rows(grid: np.ndarray, x0: float, y0: float) -> List[str]:
    """One SVG path 'd' string per braille text row (4 dot rows). Empty rows give ''."""
    out = []
    for cell_row in range(grid.shape[0] // 4):
        parts = []
        for dy in range(4):
            y = y0 + cell_row * CELL_H + DOT_Y[dy]
            for gx in np.flatnonzero(grid[cell_row * 4 + dy]):
                x = x0 + (gx // 2) * CELL_W + DOT_X[gx % 2]
                parts.append(f"M{num(x)} {num(y)}h0")
        out.append("".join(parts))
    return out
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest scripts/tests/test_braille.py -q`
Expected: `4 passed`.

- [ ] **Step 5: Commit**

```bash
git add scripts/profile_assets/braille.py scripts/tests/test_braille.py
git commit -m "feat(readme): braille dot engine for the portrait

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Renderers — hero, seating chart, tracklist, tickets

**Files:**
- Create: `scripts/profile_assets/hero.py`, `scripts/profile_assets/icons.py`, `scripts/profile_assets/orchestra.py`, `scripts/profile_assets/repertoire.py`, `scripts/profile_assets/tickets.py`
- Test: `scripts/tests/test_renderers.py`

**Interfaces:**
- Consumes: `Theme`, `DARK`, `LIGHT`; `esc`, `num`, `text`, `text_width`, `document`, `CHAR_W`; `CELL_W`, `CELL_H`, `DOT_SIZE`, `dot_rows`.
- Produces:
  - `render_hero(info: Dict, grid: np.ndarray, theme: Theme) -> str`, where `info = {"user": str, "lines": [[key, value], ...]}`.
  - `load_icon_paths(icon_dir: Path) -> Dict[str, str]` (slug → path d); `draw_player(icon_d: Optional[str], mono: str, cx, cy, size, theme) -> str`.
  - `render_orchestra(sections: List[Dict], podium: Dict, icons: Dict[str, str], theme) -> str`. Sections are ordered front row first; each is `{name, plays, note?, players: [{name, icon | mono}]}`.
  - `render_header(title: str, subtitle: str, theme) -> str`; `render_track(number: int, track: {title, stack, status}, playing: bool, theme) -> str`.
  - `render_ticket(ticket: {id, title, detail, seat}, theme) -> str`.

Hero animation (CSS in the SVG, about 3 s, plays once): `$ neofetch` types out, then the portrait rows fade in top to bottom, then the info lines and colour blocks appear, then the cursor blinks forever. `prefers-reduced-motion` turns all of it off. The tracklist's first row is "now playing", with animated equaliser bars.

- [ ] **Step 1: Write the failing test `scripts/tests/test_renderers.py`**

```python
import xml.etree.ElementTree as ET

import numpy as np

from profile_assets.hero import render_hero
from profile_assets.icons import draw_player
from profile_assets.orchestra import render_orchestra
from profile_assets.repertoire import render_header, render_track
from profile_assets.theme import DARK, LIGHT
from profile_assets.tickets import render_ticket

SQUARE = "M0 0h24v24H0z"


def _all_text(svg):
    return "".join(ET.fromstring(svg).itertext())


def test_hero_contains_info_and_portrait():
    grid = np.zeros((8, 6), dtype=bool)
    grid[0, 0] = True
    info = {"user": "pavi@colombo", "lines": [["OS", "CS @ IIT"], ["Locale", "தமிழ் · English"]]}
    svg = render_hero(info, grid, DARK)
    content = _all_text(svg)
    assert "pavi@colombo" in content and "CS @ IIT" in content and "தமிழ்" in content
    assert 'stroke-linecap="round"' in svg       # the dots
    assert "prefers-reduced-motion" in svg       # animation can be turned off
    assert DARK.accent in svg


def test_draw_player_falls_back_to_monogram():
    assert "<path" in draw_player(SQUARE, "XX", 10, 10, 24, LIGHT)
    mono = draw_player(None, "XG", 10, 10, 24, LIGHT)
    assert "<circle" in mono and ">XG<" in mono


def test_orchestra_labels_every_player_and_escapes_section_names():
    sections = [
        {"name": "Strings", "plays": "Backend", "players": [{"name": "FastAPI", "icon": "sq"}]},
        {"name": "Keys & Harp", "plays": "ML", "note": "new", "players": [{"name": "XGBoost", "mono": "XG"}]},
    ]
    podium = {"name": "Podium", "plays": "AI tools", "players": [{"name": "Claude", "icon": "sq"}]}
    svg = render_orchestra(sections, podium, {"sq": SQUARE}, DARK)
    content = _all_text(svg)
    for word in ("FastAPI", "XGBoost", "Claude", "KEYS & HARP · ML · NEW", "PODIUM · AI TOOLS"):
        assert word in content


def test_tracks_and_header():
    header = render_header("Repertoire", "Pavithran Francis · 3 works", LIGHT)
    assert "REPERTOIRE" in _all_text(header)
    playing = render_track(1, {"title": "PAVIX", "stack": "Swift", "status": "v0.5.1"}, True, DARK)
    idle = render_track(2, {"title": "Transposer", "stack": "FastAPI", "status": "open source"}, False, DARK)
    assert 'class="eq"' in playing and "● v0.5.1" in _all_text(playing)
    assert 'class="eq"' not in idle and ">2<" in idle


def test_ticket_has_title_and_unique_mask():
    svg = render_ticket({"id": "email", "title": "Email", "detail": "say hello", "seat": "Row F"}, DARK)
    content = _all_text(svg)
    assert "ADMIT ONE" in content and "Email" in content and "ROW F" in content
    assert 'id="m-email"' in svg
```

- [ ] **Step 2: Run it to verify it fails**

Run: `.venv/bin/python -m pytest scripts/tests/test_renderers.py -q`
Expected: `ModuleNotFoundError: No module named 'profile_assets.hero'`.

- [ ] **Step 3: Implement `scripts/profile_assets/hero.py`**

```python
"""Hero card: `$ neofetch`, braille portrait on the left, system info on the right."""
from __future__ import annotations

from typing import Dict, List

import numpy as np

from .braille import CELL_H, CELL_W, DOT_SIZE, dot_rows
from .svg import CHAR_W, document, esc, num, text
from .theme import Theme

WIDTH = 860
PAD = 28
PROMPT_Y = 40
PORTRAIT_Y = 60
FONT = 13
GAP = 36  # space between portrait and info column
KEY_COLS = 11  # info keys are padded to this many characters

TYPE_STEP = 0.06   # s per typed character
ROW_STEP = 0.06    # s per portrait row
LINE_STEP = 0.12   # s per info line

STYLE = (
    ".a{opacity:0;animation:in .35s ease-out forwards}"
    ".k{opacity:0;animation:in 0s forwards}"
    ".cur{opacity:0;animation:blink 1.1s linear infinite}"
    "@keyframes in{to{opacity:1}}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.a,.k{animation:none;opacity:1}"
    ".cur{animation:none;opacity:1}}"
)


def render_hero(info: Dict, grid: np.ndarray, theme: Theme) -> str:
    """info = {"user": str, "lines": [[key, value], ...]}; grid from braille.dot_grid."""
    rows = grid.shape[0] // 4
    cols = grid.shape[1] // 2
    portrait_h = rows * CELL_H
    height = int(max(PORTRAIT_Y + portrait_h, 380) + PAD)
    char = FONT * CHAR_W
    info_x = PAD + cols * CELL_W + GAP
    parts: List[str] = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="14" '
        f'fill="{theme.bg}" stroke="{theme.muted}" stroke-opacity=".45"/>'
    ]

    # 1. the typed command
    t = 0.0
    parts.append(text(PAD, PROMPT_Y, "$", size=FONT, fill=theme.accent, weight="700"))
    for i, ch in enumerate("neofetch"):
        t = 0.2 + i * TYPE_STEP
        parts.append(text(PAD + (2 + i) * char, PROMPT_Y, ch, size=FONT, fill=theme.text, cls="k", delay=t))

    # 2. portrait, one braille row at a time
    t += 0.25
    for i, d in enumerate(dot_rows(grid, PAD, PORTRAIT_Y)):
        if d:
            parts.append(
                f'<path class="a" style="animation-delay:{num(t + i * ROW_STEP)}s" d="{d}" '
                f'stroke="{theme.accent}" stroke-width="{num(DOT_SIZE)}" stroke-linecap="round" fill="none"/>'
            )
    t += rows * ROW_STEP

    # 3. info column
    y = PORTRAIT_Y + 22
    user = info["user"]
    parts.append(text(info_x, y, user, size=FONT + 4, fill=theme.accent, weight="700", cls="a", delay=t))
    t += LINE_STEP
    y += 20
    rule = "─" * max(len(user) + 12, 30)
    parts.append(text(info_x, y, rule, size=FONT, fill=theme.muted, cls="a", delay=t))
    for key, value in info["lines"]:
        t += LINE_STEP
        y += 28
        parts.append(
            f'<text x="{info_x}" y="{y}" font-size="{FONT}" class="a" style="animation-delay:{num(t)}s" '
            f'xml:space="preserve"><tspan fill="{theme.accent}" font-weight="700">{esc(key.ljust(KEY_COLS))}</tspan>'
            f'<tspan fill="{theme.text}">{esc(value)}</tspan></text>'
        )
    t += LINE_STEP
    y += 34
    for i, colour in enumerate(theme.blocks):
        parts.append(
            f'<rect class="a" style="animation-delay:{num(t)}s" x="{num(info_x + i * 26)}" y="{y - 16}" '
            f'width="24" height="20" rx="3" fill="{colour}"/>'
        )

    # 4. a fresh prompt with a blinking cursor
    t += LINE_STEP
    y += 48
    parts.append(text(info_x, y, "$", size=FONT, fill=theme.accent, weight="700", cls="a", delay=t))
    parts.append(
        f'<rect class="cur" style="animation-delay:{num(t)}s" x="{num(info_x + 2 * char)}" y="{y - 13}" '
        f'width="{num(char)}" height="16" fill="{theme.text}"/>'
    )
    return document(WIDTH, height, "".join(parts), title=f"{user} — neofetch", style=STYLE)
```

- [ ] **Step 4: Implement `scripts/profile_assets/icons.py`**

```python
"""Draw a player: a Simple Icons logo if vendored, otherwise a monogram medallion."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Optional

from .svg import esc, num
from .theme import Theme

ICON_VIEWBOX = 24.0  # Simple Icons are all 24x24
_PATH_RE = re.compile(r'<path[^>]*\sd="([^"]+)"')


def load_icon_paths(icon_dir: Path) -> Dict[str, str]:
    """Map slug -> path data for every <slug>.svg in icon_dir."""
    out = {}
    for f in sorted(icon_dir.glob("*.svg")):
        match = _PATH_RE.search(f.read_text())
        if match:
            out[f.stem] = match.group(1)
    return out


def draw_player(icon_d: Optional[str], mono: str, cx: float, cy: float, size: float, theme: Theme) -> str:
    """Logo (or monogram) centred on (cx, cy), size px square, in the accent colour."""
    if icon_d:
        scale = size / ICON_VIEWBOX
        return (
            f'<path transform="translate({num(cx - size / 2)} {num(cy - size / 2)}) scale({num(scale)})" '
            f'd="{icon_d}" fill="{theme.accent}"/>'
        )
    r = size / 2
    return (
        f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r - 1)}" fill="none" stroke="{theme.accent}" stroke-width="2"/>'
        f'<text x="{num(cx)}" y="{num(cy + size * 0.16)}" font-size="{num(size * 0.42)}" font-weight="700" '
        f'text-anchor="middle" fill="{theme.accent}">{esc(mono)}</text>'
    )
```

- [ ] **Step 5: Implement `scripts/profile_assets/orchestra.py`**

```python
"""Skills as an orchestra seating plan: curved rows of logos around a conductor's podium."""
from __future__ import annotations

import math
from typing import Dict, List

from .icons import draw_player
from .svg import document, esc, num, text
from .theme import Theme

WIDTH = 860
CX = WIDTH / 2
CY = 470            # centre of the semicircles (front edge of the stage)
FIRST_R = 150       # radius of the front row
ROW_GAP = 65        # radius step between rows
ARC_FROM, ARC_TO = 160.0, 20.0  # degrees; players are spread across this arc
ICON = 26
LABEL = 9


def _arc(r: float) -> str:
    return f"M{num(CX - r)} {num(CY)}A{num(r)} {num(r)} 0 0 1 {num(CX + r)} {num(CY)}"


def _player(p: Dict, icons: Dict[str, str], x: float, y: float, theme: Theme) -> str:
    return draw_player(icons.get(p.get("icon", "")), p.get("mono", p["name"][:2]), x, y, ICON, theme) + text(
        x, y + ICON / 2 + 12, p["name"], size=LABEL, fill=theme.text, anchor="middle"
    )


def render_orchestra(sections: List[Dict], podium: Dict, icons: Dict[str, str], theme: Theme) -> str:
    """sections are ordered front row first; each = {name, plays, note?, players: [{name, icon|mono}]}."""
    parts: List[str] = []
    defs: List[str] = []
    for row, section in enumerate(sections):
        r = FIRST_R + row * ROW_GAP
        players = section["players"]
        # faint row line + the section label written along the arc, just outside the row
        parts.append(f'<path d="{_arc(r)}" fill="none" stroke="{theme.muted}" stroke-opacity=".25" stroke-dasharray="2 6"/>')
        defs.append(f'<path id="row{row}" d="{_arc(r + 22)}"/>')
        label = f"{section['name'].upper()} · {section['plays'].upper()}"
        if section.get("note"):
            label += f" · {section['note'].upper()}"
        parts.append(
            f'<text font-size="10" font-weight="700" letter-spacing="2" fill="{theme.accent}">'
            f'<textPath href="#row{row}" startOffset="50%" text-anchor="middle">{esc(label)}</textPath></text>'
        )
        for i, p in enumerate(players):
            frac = 0.5 if len(players) == 1 else i / (len(players) - 1)
            angle = math.radians(ARC_FROM + (ARC_TO - ARC_FROM) * frac)
            parts.append(_player(p, icons, CX + r * math.cos(angle), CY - r * math.sin(angle), theme))

    # the stage edge and the podium
    parts.append(f'<line x1="40" y1="{CY + 14}" x2="{WIDTH - 40}" y2="{CY + 14}" stroke="{theme.muted}" stroke-opacity=".5"/>')
    pw, ph, py = 380, 92, CY + 30
    parts.append(
        f'<rect x="{num(CX - pw / 2)}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{theme.surface}" '
        f'stroke="{theme.accent}" stroke-width="1.5"/>'
    )
    parts.append(text(CX, py + 20, f"{podium['name'].upper()} · {podium['plays'].upper()}", size=10,
                      fill=theme.accent, weight="700", anchor="middle", spacing=2))
    players = podium["players"]
    step = pw / len(players)
    for i, p in enumerate(players):
        parts.append(_player(p, icons, CX - pw / 2 + step * (i + 0.5), py + 48, theme))

    height = py + ph + 16
    body = f"<defs>{''.join(defs)}</defs>" + "".join(parts)
    return document(WIDTH, height, body, title="The Orchestra — skills seating chart")
```

- [ ] **Step 6: Implement `scripts/profile_assets/repertoire.py`**

```python
"""Spotify-style tracklist: an album header plus one SVG per track row."""
from __future__ import annotations

from typing import Dict, List

from .svg import document, num, text, text_width
from .theme import Theme

WIDTH = 860
ROW_H = 60
COL_NUM, COL_TITLE, COL_STACK, COL_RIGHT = 36, 76, 470, WIDTH - 24

EQ_STYLE = (
    ".eq{transform-box:fill-box;transform-origin:50% 100%;animation:eq .9s ease-in-out infinite alternate}"
    "@keyframes eq{0%{transform:scaleY(.25)}100%{transform:scaleY(1)}}"
    "@media (prefers-reduced-motion:reduce){.eq{animation:none}}"
)


def render_header(title: str, subtitle: str, theme: Theme) -> str:
    h = 150
    play_cx, play_cy = 66, 62
    parts = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{h + 20}" rx="14" fill="{theme.surface}"/>',
        f'<circle cx="{play_cx}" cy="{play_cy}" r="34" fill="{theme.accent}"/>',
        f'<path d="M{play_cx - 10} {play_cy - 15}L{play_cx + 16} {play_cy}L{play_cx - 10} {play_cy + 15}Z" fill="{theme.bg}"/>',
        text(124, 52, "PLAYLIST", size=11, fill=theme.muted, weight="700", spacing=3),
        text(124, 84, title.upper(), size=30, fill=theme.text, weight="800", spacing=1),
        text(124, 106, subtitle, size=13, fill=theme.muted),
        text(COL_NUM, h - 14, "#", size=11, fill=theme.muted, anchor="middle"),
        text(COL_TITLE, h - 14, "TITLE", size=11, fill=theme.muted, spacing=2),
        text(COL_STACK, h - 14, "STACK", size=11, fill=theme.muted, spacing=2),
        text(COL_RIGHT, h - 14, "STATUS", size=11, fill=theme.muted, anchor="end", spacing=2),
        f'<line x1="20" y1="{h - 4}" x2="{WIDTH - 20}" y2="{h - 4}" stroke="{theme.muted}" stroke-opacity=".5"/>',
    ]
    return document(WIDTH, h, "".join(parts), title=f"{title} — {subtitle}")


def render_track(number: int, track: Dict, playing: bool, theme: Theme) -> str:
    """track = {title, stack, status}; playing draws equaliser bars and a gold title."""
    mid = ROW_H / 2
    parts: List[str] = [
        f'<rect x="1" y="2" width="{WIDTH - 2}" height="{ROW_H - 4}" rx="8" fill="{theme.surface}"/>'
    ]
    if playing:
        for i, delay in enumerate((0.0, 0.3, 0.15)):
            parts.append(
                f'<rect class="eq" style="animation-delay:{num(delay)}s" x="{COL_NUM - 9 + i * 7}" y="{num(mid - 9)}" '
                f'width="4" height="18" rx="1" fill="{theme.accent}"/>'
            )
    else:
        parts.append(text(COL_NUM, mid + 5, str(number), size=14, fill=theme.muted, anchor="middle"))
    parts.append(text(COL_TITLE, mid + 6, track["title"], size=16, weight="700",
                      fill=theme.accent if playing else theme.text))
    parts.append(text(COL_STACK, mid + 5, track["stack"], size=13, fill=theme.muted))

    label = f"● {track['status']}"
    pill_w = text_width(label, 12) + 24
    x = COL_RIGHT - pill_w
    parts.append(
        f'<rect x="{num(x)}" y="{num(mid - 13)}" width="{num(pill_w)}" height="26" rx="13" fill="none" '
        f'stroke="{theme.accent}" stroke-opacity=".7"/>'
    )
    parts.append(text(x + pill_w / 2, mid + 4, label, size=12, fill=theme.accent, anchor="middle"))
    return document(WIDTH, ROW_H, "".join(parts), title=f"{number}. {track['title']} — {track['status']}",
                    style=EQ_STYLE if playing else "")
```

- [ ] **Step 7: Implement `scripts/profile_assets/tickets.py`**

```python
"""'ADMIT ONE' concert tickets for the Finale's contact links."""
from __future__ import annotations

from typing import Dict

from .svg import document, text
from .theme import Theme

WIDTH, HEIGHT = 410, 150
PERF_X = 312  # perforation between ticket body and stub
NOTCH_R = 11


def render_ticket(ticket: Dict, theme: Theme) -> str:
    """ticket = {id, title, detail, seat}."""
    mask_id = f"m-{ticket['id']}"
    stub_cx = (PERF_X + WIDTH) / 2
    body = (
        f'<defs><mask id="{mask_id}"><rect width="{WIDTH}" height="{HEIGHT}" fill="#fff"/>'
        f'<circle cx="{PERF_X}" cy="4" r="{NOTCH_R}" fill="#000"/>'
        f'<circle cx="{PERF_X}" cy="{HEIGHT - 4}" r="{NOTCH_R}" fill="#000"/></mask></defs>'
        f'<g mask="url(#{mask_id})">'
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12" fill="{theme.surface}" '
        f'stroke="{theme.accent}" stroke-width="1.5"/>'
        f'<line x1="{PERF_X}" y1="{4 + NOTCH_R}" x2="{PERF_X}" y2="{HEIGHT - 4 - NOTCH_R}" '
        f'stroke="{theme.muted}" stroke-width="1.5" stroke-dasharray="4 5"/></g>'
        + text(28, 38, "ADMIT ONE", size=11, fill=theme.accent, weight="700", spacing=4)
        + text(28, 80, ticket["title"], size=28, fill=theme.text, weight="800")
        + text(28, 104, ticket["detail"], size=13, fill=theme.muted)
        + text(28, 130, ticket["seat"].upper(), size=10, fill=theme.muted, spacing=2)
        + f'<g transform="rotate(-90 {stub_cx} {HEIGHT / 2})">'
        + text(stub_cx, HEIGHT / 2 - 4, "FINALE", size=13, fill=theme.accent, weight="800", anchor="middle", spacing=4)
        + text(stub_cx, HEIGHT / 2 + 16, "N° 27", size=10, fill=theme.muted, anchor="middle", spacing=2)
        + "</g>"
    )
    return document(WIDTH, HEIGHT, body, title=f"Admit one — {ticket['title']}")
```

- [ ] **Step 8: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest scripts/tests -q`
Expected: `13 passed` (4 svg + 4 braille + 5 renderers).

- [ ] **Step 9: Commit**

```bash
git add scripts/profile_assets/hero.py scripts/profile_assets/icons.py scripts/profile_assets/orchestra.py scripts/profile_assets/repertoire.py scripts/profile_assets/tickets.py scripts/tests/test_renderers.py
git commit -m "feat(readme): hero, seating chart, tracklist and ticket renderers

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Content, icons, portrait and the build

**Files:**
- Create: `profile.yml`, `scripts/build.py`, `assets/icons/*.svg` (36 files), `assets/src/portrait.png`, `assets/*.svg` (16 generated files)
- Test: `scripts/tests/test_build.py`

**Interfaces:**
- Consumes: everything from Tasks 1–3.
- Produces: `build(root: Path) -> List[Path]`, which writes `hero`, `orchestra`, `repertoire-header`, `track-1..3`, `ticket-linkedin` and `ticket-email`, each in `-dark` and `-light` (16 files). CLI: `python scripts/build.py [repo_root]`.

- [ ] **Step 1: Vendor the icons (Simple Icons 16.39.0, CC0)**

```bash
cd assets/icons
for s in openjdk typescript javascript python swift fastapi nodedotjs express springboot sqlalchemy mysql mongodb react nextdotjs angular tailwindcss bootstrap html5 css figma docker googlecloud githubactions pytest vercel git bitbucket jira postman pytorch pyg scikitlearn pandas claude githubcopilot cursor; do
  curl -sf -o "$s.svg" "https://cdn.jsdelivr.net/npm/simple-icons@16.39.0/icons/$s.svg" || echo "MISSING $s"
done
cd ../..
ls assets/icons | wc -l
```
Expected: no `MISSING` lines, and `36`. (Azure, XGBoost and Copilot Studio aren't in Simple Icons, so they use monograms.)

- [ ] **Step 2: Add the portrait**

```bash
# macOS Vision subject lifting (same as Preview's "Copy Subject") on the CV photo, then crop to head + shoulders:
# VNGenerateForegroundInstanceMaskRequest -> RGBA PNG, crop box (70, 82, 330, 342) of the 400x400 photo
cp <cut-out.png> assets/src/portrait.png
.venv/bin/python -c "from PIL import Image; im=Image.open('assets/src/portrait.png'); print(im.mode, im.size, im.getchannel('A').getextrema())"
```
Expected: mode `RGBA`, and alpha extrema `(0, 255)` (the background is really transparent). If the mode is `RGB`, the background wasn't removed. Stop and ask the user for the cut-out again.

- [ ] **Step 3: Write `profile.yml`**

```yaml
# Content for the generated README assets. Edit, then run: python scripts/build.py

hero:
  portrait: assets/src/portrait.png
  cols: 56          # braille cells across
  rows: 28          # braille cells down
  gamma:            # >1 darkens, <1 brightens the dotted areas
    dark: 0.8
    light: 1.6
  user: pavi@colombo
  lines:
    - [OS, "CS @ IIT · Westminster '27"]
    - [Host, "Colombo, Sri Lanka"]
    - [Shell, "TypeScript · Python · Java · Swift"]
    - [Building, "PAVIX · FedTG-FraudBench"]
    - [Research, "Federated graph fraud detection"]
    - [Instrument, "B♭ Clarinet · Symphony Orch. of SL"]
    - [Locale, "தமிழ் · English · සිංහල"]

# Front row first. icon = Simple Icons slug in assets/icons/; mono = monogram when there is no icon.
orchestra:
  sections:
    - name: Strings
      plays: Backend
      players:
        - {name: FastAPI, icon: fastapi}
        - {name: Node.js, icon: nodedotjs}
        - {name: Express, icon: express}
        - {name: Spring Boot, icon: springboot}
        - {name: SQLAlchemy, icon: sqlalchemy}
        - {name: MySQL, icon: mysql}
        - {name: MongoDB, icon: mongodb}
    - name: Woodwinds
      plays: Languages
      note: my section
      players:
        - {name: Java, icon: openjdk}
        - {name: TypeScript, icon: typescript}
        - {name: JavaScript, icon: javascript}
        - {name: Python, icon: python}
        - {name: Swift, icon: swift}
    - name: Keys & Harp
      plays: ML
      players:
        - {name: PyTorch, icon: pytorch}
        - {name: PyG, icon: pyg}
        - {name: scikit-learn, icon: scikitlearn}
        - {name: XGBoost, mono: XG}
        - {name: pandas, icon: pandas}
    - name: Brass
      plays: Frontend
      players:
        - {name: React, icon: react}
        - {name: Next.js, icon: nextdotjs}
        - {name: Angular, icon: angular}
        - {name: Tailwind, icon: tailwindcss}
        - {name: Bootstrap, icon: bootstrap}
        - {name: HTML5, icon: html5}
        - {name: CSS3, icon: css}
        - {name: Figma, icon: figma}
    - name: Percussion
      plays: DevOps & Tools
      players:
        - {name: Docker, icon: docker}
        - {name: Azure, mono: Az}
        - {name: Cloud Run, icon: googlecloud}
        - {name: Actions, icon: githubactions}
        - {name: Vercel, icon: vercel}
        - {name: pytest, icon: pytest}
        - {name: Git, icon: git}
        - {name: Bitbucket, icon: bitbucket}
        - {name: Jira, icon: jira}
        - {name: Postman, icon: postman}
  podium:
    name: Podium
    plays: AI tools
    players:
      - {name: Claude, icon: claude}
      - {name: Copilot, icon: githubcopilot}
      - {name: Cursor, icon: cursor}
      - {name: Copilot Studio, mono: CS}

repertoire:
  title: Repertoire
  subtitle: Pavithran Francis · 3 works
  tracks:   # the first track is drawn as "now playing"
    - {title: PAVIX, stack: "Swift · macOS", status: "v0.5.1 · private"}
    - {title: Sheet Music Transposer, stack: "FastAPI · React", status: open source}
    - {title: Tic-Tac-Toe Live, stack: "React · Socket.IO", status: live}

tickets:
  - {id: linkedin, title: LinkedIn, detail: /pavithranfrancis, seat: "Row F · Seat 27"}
  - {id: email, title: Email, detail: say hello, seat: "Row F · Seat 27"}
```

- [ ] **Step 4: Write the failing test `scripts/tests/test_build.py`**

```python
import shutil
from pathlib import Path

from PIL import Image

from build import build

REPO = Path(__file__).resolve().parents[2]


def _fixture_repo(tmp_path):
    shutil.copy(REPO / "profile.yml", tmp_path / "profile.yml")
    shutil.copytree(REPO / "assets" / "icons", tmp_path / "assets" / "icons")
    (tmp_path / "assets" / "src").mkdir()
    Image.new("RGBA", (60, 60), (200, 150, 120, 255)).save(tmp_path / "assets" / "src" / "portrait.png")
    return tmp_path


def test_build_writes_every_asset_for_both_themes(tmp_path):
    root = _fixture_repo(tmp_path)
    names = sorted(p.name for p in build(root))
    for theme in ("dark", "light"):
        for stem in ("hero", "orchestra", "repertoire-header", "track-1", "track-2", "track-3",
                     "ticket-linkedin", "ticket-email"):
            assert f"{stem}-{theme}.svg" in names
    assert len(names) == 16


def test_build_is_deterministic(tmp_path):
    root = _fixture_repo(tmp_path)
    first = {p.name: p.read_bytes() for p in build(root)}
    second = {p.name: p.read_bytes() for p in build(root)}
    assert first == second


def test_every_icon_slug_in_profile_is_vendored():
    import yaml

    profile = yaml.safe_load((REPO / "profile.yml").read_text(encoding="utf-8"))
    players = [p for s in profile["orchestra"]["sections"] for p in s["players"]]
    players += profile["orchestra"]["podium"]["players"]
    for p in players:
        assert ("icon" in p) != ("mono" in p), p
        if "icon" in p:
            assert (REPO / "assets" / "icons" / f"{p['icon']}.svg").exists(), p["icon"]
```

- [ ] **Step 5: Run it to verify it fails**

Run: `.venv/bin/python -m pytest scripts/tests/test_build.py -q`
Expected: `ModuleNotFoundError: No module named 'build'`.

- [ ] **Step 6: Implement `scripts/build.py`**

```python
"""Generate every README SVG (light + dark) from profile.yml.

Usage: python scripts/build.py [repo_root]
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from profile_assets.braille import dot_grid  # noqa: E402
from profile_assets.hero import render_hero  # noqa: E402
from profile_assets.icons import load_icon_paths  # noqa: E402
from profile_assets.orchestra import render_orchestra  # noqa: E402
from profile_assets.repertoire import render_header, render_track  # noqa: E402
from profile_assets.theme import THEMES  # noqa: E402
from profile_assets.tickets import render_ticket  # noqa: E402


def build(root: Path) -> List[Path]:
    profile = yaml.safe_load((root / "profile.yml").read_text(encoding="utf-8"))
    icons = load_icon_paths(root / "assets" / "icons")
    out_dir = root / "assets"
    written: List[Path] = []

    def write(name: str, svg: str) -> None:
        path = out_dir / name
        path.write_text(svg, encoding="utf-8")
        written.append(path)

    hero = profile["hero"]
    orchestra = profile["orchestra"]
    rep = profile["repertoire"]
    for theme in THEMES:
        grid = dot_grid(
            root / hero["portrait"], hero["cols"], hero["rows"],
            invert=theme.name == "light",
            gamma=hero["gamma"][theme.name],
            outline=theme.name == "dark",
        )
        write(f"hero-{theme.name}.svg", render_hero(hero, grid, theme))
        write(f"orchestra-{theme.name}.svg",
              render_orchestra(orchestra["sections"], orchestra["podium"], icons, theme))
        write(f"repertoire-header-{theme.name}.svg", render_header(rep["title"], rep["subtitle"], theme))
        for n, track in enumerate(rep["tracks"], start=1):
            write(f"track-{n}-{theme.name}.svg", render_track(n, track, n == 1, theme))
        for ticket in profile["tickets"]:
            write(f"ticket-{ticket['id']}-{theme.name}.svg", render_ticket(ticket, theme))
    return written


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    for p in build(root):
        print(p.relative_to(root))
```

- [ ] **Step 7: Run the whole suite**

Run: `.venv/bin/python -m pytest scripts/tests -q`
Expected: `16 passed`.

- [ ] **Step 8: Generate the assets and check them visually**

```bash
.venv/bin/python scripts/build.py
```
Expected: 16 lines, `assets/hero-dark.svg` … `assets/ticket-email-light.svg`.

Make static copies (animations stripped) and screenshot them with headless Chrome:
```bash
V=$(mktemp -d)
for f in hero-dark hero-light orchestra-dark orchestra-light; do
  sed 's#<style>.*</style>##' assets/$f.svg > $V/$f.svg
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
    --window-size=860,620 --screenshot="$V/$f.png" "file://$V/$f.svg" 2>/dev/null
done
echo $V
```
Look at each PNG. Acceptance: the face is recognisable in both hero themes (eyes, glasses, smile and hair outline visible); no text overlaps; the Tamil and Sinhala text renders.

- [ ] **Step 9: Tune the portrait if needed (only `profile.yml`)**

If the face is too dark or too faint, adjust `hero.gamma.dark` (lower = brighter, try 0.5–0.8) and `hero.gamma.light` (try 0.8–1.3), and optionally `hero.cols`/`rows` (keep `cols = 2 × rows`, max 60 cols). Re-run Step 8 after each change. Then show the user the hero PNGs and wait for approval before committing.

- [ ] **Step 10: Check determinism and commit**

```bash
git add assets/*.svg
.venv/bin/python scripts/build.py >/dev/null
git diff --stat -- assets/
```
Expected: no output (the second build is byte-identical to the staged one).

```bash
git add profile.yml scripts/build.py scripts/tests/test_build.py assets/icons assets/src/portrait.png assets/*.svg
git commit -m "feat(readme): profile content, vendored icons, portrait and generated SVGs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 5: README and contribution snake

**Files:**
- Modify: `README.md` (full rewrite)
- Create: `.github/workflows/snake.yml`

**Interfaces:**
- Consumes: the 16 `assets/*.svg` from Task 4; heading anchors `#i-overture`, `#ii-the-orchestra`, `#iii-repertoire`, `#iv-in-rehearsal`, `#v-finale-`.
- Produces: the snake at `https://raw.githubusercontent.com/Pavithran-Francis/Pavithran-Francis/output/snake-{dark,light}.svg` after the first workflow run.

- [ ] **Step 1: Replace `README.md` with**

````markdown
<p align="center"><b>வணக்கம் · ආයුබෝවන් · Hello</b></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <img alt="pavi@colombo — neofetch: braille portrait of Pavithran Francis beside system info" src="assets/hero-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <sub>~ P R O G R A M M E ~</sub><br/>
  <a href="#i-overture">I. Overture</a> · · · · · · · about me<br/>
  <a href="#ii-the-orchestra">II. The Orchestra</a> · · · · · · · skills<br/>
  <a href="#iii-repertoire">III. Repertoire</a> · · · · · · · projects<br/>
  <a href="#iv-in-rehearsal">IV. In Rehearsal</a> · · · · · · · now building<br/>
  <a href="#v-finale-">V. Finale</a> · · · · · · · contact
</p>

## I. Overture
*Adagio — an introduction*

I'm Pavithran, a final-year Computer Science student in Colombo who plays two instruments:
a keyboard and a B♭ clarinet.

By day I build full-stack products and native macOS apps; by night I'm in the clarinet section
of the Symphony Orchestra of Sri Lanka. Both taught me the same thing — rehearse until it's
reliable, then perform like it's easy.

## II. The Orchestra
*Tutti — everyone on stage*

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/orchestra-dark.svg">
    <img alt="Skills as an orchestra seating chart. Strings (backend): FastAPI, Node.js, Express, Spring Boot, SQLAlchemy, MySQL, MongoDB. Woodwinds (languages): Java, TypeScript, JavaScript, Python, Swift. Keys and harp (ML): PyTorch, PyG, scikit-learn, XGBoost, pandas. Brass (frontend): React, Next.js, Angular, Tailwind, Bootstrap, HTML5, CSS3, Figma. Percussion (DevOps and tools): Docker, Azure, Cloud Run, GitHub Actions, Vercel, pytest, Git, Bitbucket, Jira, Postman. Podium (AI tools): Claude, Copilot, Cursor, Copilot Studio." src="assets/orchestra-light.svg" width="100%">
  </picture>
</p>

## III. Repertoire
*Allegro — works performed*

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/repertoire-header-dark.svg">
    <img alt="Repertoire — Pavithran Francis · 3 works" src="assets/repertoire-header-light.svg" width="100%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/track-1-dark.svg">
    <img alt="1. PAVIX — Swift · macOS — v0.5.1 · private" src="assets/track-1-light.svg" width="100%">
  </picture>
  <a href="https://github.com/Pavithran-Francis/music-notation-transposer"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/track-2-dark.svg">
    <img alt="2. Sheet Music Transposer — FastAPI · React — open source" src="assets/track-2-light.svg" width="100%">
  </picture></a>
  <a href="https://tic-tac-toe-six-sooty-85.vercel.app"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/track-3-dark.svg">
    <img alt="3. Tic-Tac-Toe Live — React · Socket.IO — live" src="assets/track-3-light.svg" width="100%">
  </picture></a>
  <br/><sub><a href="https://github.com/Pavithran-Francis/Tic-Tac-Toe">Tic-Tac-Toe source →</a></sub>
</p>

## IV. In Rehearsal
*Andante — works in progress*

| Work | Stage | Next call |
|---|---|---|
| **FedTG-FraudBench** · FYP: federated temporal graph learning for cross-bank fraud detection | Proposal approved · benchmark PoC passed | IPD · Jan 2027 |
| **PAVIX v0.6** | Insights · 3D · onboarding | v0.6.0 release |
| 🎧 **???** | *Something with Spotify & people.* | *Soon.* |

## V. Finale 𝄐
*Fortissimo — come say hello*

<p align="center">
  <a href="https://linkedin.com/in/pavithranfrancis"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ticket-linkedin-dark.svg">
    <img alt="Admit one — LinkedIn /pavithranfrancis" src="assets/ticket-linkedin-light.svg" width="400">
  </picture></a>
  <a href="mailto:pavithranfrancis123@gmail.com"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ticket-email-dark.svg">
    <img alt="Admit one — Email, say hello" src="assets/ticket-email-light.svg" width="400">
  </picture></a>
</p>

<p align="center"><i>— Fin. —</i></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Pavithran-Francis/Pavithran-Francis/output/snake-dark.svg">
    <img alt="Contribution graph being eaten by a gold snake" src="https://raw.githubusercontent.com/Pavithran-Francis/Pavithran-Francis/output/snake-light.svg" width="100%">
  </picture>
</p>
````

- [ ] **Step 2: Write `.github/workflows/snake.yml`**

```yaml
name: Contribution snake

on:
  schedule:
    - cron: "0 0 * * *"   # daily
  workflow_dispatch:

permissions:
  contents: write

jobs:
  snake:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: Platane/snk@v3
        with:
          github_user_name: ${{ github.repository_owner }}
          outputs: |
            dist/snake-dark.svg?palette=github-dark&color_snake=#d4a54a&color_dots=#161b22,#3a342b,#6e541a,#9a7425,#d4a54a
            dist/snake-light.svg?color_snake=#9a7425&color_dots=#efe6d2,#e0c98f,#c19a4a,#9a7425,#6e541a

      - uses: crazy-max/ghaction-github-pages@v5
        with:
          target_branch: output
          build_dir: dist
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

- [ ] **Step 3: Render-check the README locally**

```bash
jq -n --rawfile t README.md '{text:$t, mode:"gfm", context:"Pavithran-Francis/Pavithran-Francis"}' | gh api markdown --input - > /tmp/readme.html
grep -c "<picture>" /tmp/readme.html
grep -c "<h2" /tmp/readme.html
```
Expected: `9` pictures (hero, orchestra, header, 3 tracks, 2 tickets, snake) and `5` headings.

- [ ] **Step 4: Check no excluded content slipped in**

```bash
grep -inE "ifs|instagram|serendib|trophy|github-readme-stats|visitcount" README.md profile.yml || echo CLEAN
```
Expected: `CLEAN`.

- [ ] **Step 5: Commit**

```bash
git add README.md .github/workflows/snake.yml
git commit -m "feat(readme): concert programme README and contribution snake

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Verify on GitHub (needs the user's go-ahead to push)

- [ ] **Step 1: Ask the user** whether to push `readme-redesign` and merge it to `main`. The profile README only renders from `main` on github.com/Pavithran-Francis, so a branch preview has to be viewed at `github.com/Pavithran-Francis/Pavithran-Francis/blob/readme-redesign/README.md`.

- [ ] **Step 2: Push the branch** (after approval) and open the blob URL above. Check in both GitHub themes (Settings → Appearance), at desktop and narrow widths:
  - The hero animation plays (types, prints rows, shows info, blinks the cursor) and switches between light and dark.
  - All five programme index links jump to their headings. If `V. Finale` doesn't, read the real anchor from the heading's link icon and fix the `href` in `README.md`.
  - The Transposer row opens the repo, the Tic-Tac-Toe row opens the live game, and the PAVIX row isn't a link.
  - The LinkedIn ticket opens the profile and the Email ticket opens a mail draft.

- [ ] **Step 3: Run the snake** (after merge to `main`): `gh workflow run "Contribution snake"`, then `gh run watch`. Expected: success, and an `output` branch with `snake-dark.svg` and `snake-light.svg`. Reload the profile and check the snake shows below "Fin.".

- [ ] **Step 4: Report back** with screenshots of the live profile in both themes.
