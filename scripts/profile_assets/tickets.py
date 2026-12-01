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
