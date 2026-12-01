"""Concert-programme contents: a title strip plus one linkable row per movement."""
from __future__ import annotations

from typing import Dict

from .svg import document, num, text, text_width
from .theme import Theme

WIDTH = 640
ROW_H = 40
COL_NUM, COL_TITLE, COL_RIGHT = 26, 86, WIDTH - 26
TITLE_SIZE, DESC_SIZE = 15, 14


def _card(height: int, theme: Theme) -> str:
    return (
        f'<rect x="1" y="2" width="{WIDTH - 2}" height="{height - 4}" rx="8" fill="{theme.bg}" '
        f'stroke="{theme.muted}" stroke-opacity=".35"/>'
    )


def render_programme_header(title: str, theme: Theme) -> str:
    h = 46
    spaced = " ".join(title.upper())
    body = _card(h, theme) + text(WIDTH / 2, h / 2 + 5, f"~ {spaced} ~", size=13, fill=theme.spark,
                                  weight="700", anchor="middle", spacing=2)
    return document(WIDTH, h, body, title=title)


def render_programme_row(row: Dict, theme: Theme) -> str:
    """row = {numeral, title, desc}: red numeral, gold title, silver dotted leader, right-aligned silver desc."""
    mid = ROW_H / 2
    title_end = COL_TITLE + text_width(row["title"], TITLE_SIZE)
    desc_start = COL_RIGHT - text_width(row["desc"], DESC_SIZE)
    x1, x2 = title_end + 12, desc_start - 12
    leader = ""
    if x2 > x1:
        leader = (
            f'<line x1="{num(x1)}" y1="{num(mid + 4)}" x2="{num(x2)}" y2="{num(mid + 4)}" stroke="{theme.muted}" '
            f'stroke-width="2" stroke-linecap="round" stroke-dasharray="0 7"/>'
        )
    body = (
        _card(ROW_H, theme)
        + text(COL_NUM, mid + 5, row["numeral"], size=14, fill=theme.spark, weight="700")
        + text(COL_TITLE, mid + 5, row["title"], size=TITLE_SIZE, fill=theme.accent, weight="700")
        + leader
        + text(COL_RIGHT, mid + 5, row["desc"], size=DESC_SIZE, fill=theme.text, anchor="end")
    )
    return document(WIDTH, ROW_H, body, title=f"{row['numeral']} {row['title']}: {row['desc']}")
