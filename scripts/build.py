"""Generate every README SVG from profile.yml.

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
from profile_assets.programme import render_programme_header, render_programme_row  # noqa: E402
from profile_assets.repertoire import render_header, render_track  # noqa: E402
from profile_assets.takeover import render_takeover  # noqa: E402
from profile_assets.theme import BLACK as THEME  # noqa: E402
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
    takeover = profile.get("takeover")
    if takeover:
        photo = root / takeover["portrait"]
        if photo.exists():
            grid = dot_grid(photo, takeover["cols"], takeover["rows"], invert=False,
                            gamma=takeover["gamma"], outline=takeover.get("outline", True))
            write("takeover.svg", render_takeover(takeover, grid, THEME))
        else:
            print(f"note: {takeover['portrait']} not found, skipping takeover.svg", file=sys.stderr)

    # dots mark the light areas (the background is black), plus the silhouette outline
    grid = dot_grid(root / hero["portrait"], hero["cols"], hero["rows"],
                    invert=False, gamma=hero["gamma"], outline=True)
    write("hero.svg", render_hero(hero, grid, THEME))
    write("programme-header.svg", render_programme_header(profile["programme"]["title"], THEME))
    for n, row in enumerate(profile["programme"]["rows"], start=1):
        write(f"programme-{n}.svg", render_programme_row(row, THEME))
    write("orchestra.svg", render_orchestra(orchestra["sections"], orchestra["podium"], icons, THEME))
    write("repertoire-header.svg", render_header(rep["title"], rep["subtitle"], THEME))
    for n, track in enumerate(rep["tracks"], start=1):
        write(f"track-{n}.svg", render_track(n, track, n == 1, THEME))
    for ticket in profile["tickets"]:
        write(f"ticket-{ticket['id']}.svg", render_ticket(ticket, THEME))
    return written


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    for p in build(root):
        print(p.relative_to(root))
