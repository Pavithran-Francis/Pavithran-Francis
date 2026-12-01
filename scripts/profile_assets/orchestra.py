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
            f'<text font-size="10" font-weight="700" letter-spacing="2" fill="{theme.spark}">'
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
                      fill=theme.spark, weight="700", anchor="middle", spacing=2))
    players = podium["players"]
    step = pw / len(players)
    for i, p in enumerate(players):
        parts.append(_player(p, icons, CX - pw / 2 + step * (i + 0.5), py + 48, theme))

    height = py + ph + 16
    backdrop = f'<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="14" fill="{theme.bg}"/>'
    body = f"<defs>{''.join(defs)}</defs>" + backdrop + "".join(parts)
    return document(WIDTH, height, body, title="The Orchestra: skills seating chart")
