"""The 'profile takeover' joke card shown above the reveal button."""
from __future__ import annotations

from typing import Dict, List

import numpy as np

from .braille import CELL_H, CELL_W, DOT_SIZE, dot_rows
from .svg import document, num, text
from .theme import Theme

CARD_W = 860
CARD_PAD = 36
TEXT_X = 470

CARD_STYLE = (
    ".a{opacity:0;animation:in .4s ease-out forwards}"
    ".ring{transform-box:view-box;transform-origin:var(--o);animation:pulse 4s ease-in-out infinite}"
    "@keyframes in{to{opacity:1}}"
    "@keyframes pulse{0%,100%{opacity:.85}50%{opacity:.35}}"
    "@media (prefers-reduced-motion:reduce){.a{animation:none;opacity:1}.ring{animation:none}}"
)


def render_takeover(card: Dict, grid: np.ndarray, theme: Theme) -> str:
    """card = {title, lines: [str, ...], tagline}; grid from braille.dot_grid."""
    rows, cols = grid.shape[0] // 4, grid.shape[1] // 2
    pw, ph = cols * CELL_W, rows * CELL_H
    height = int(ph + 2 * CARD_PAD)
    px, py = CARD_PAD + 20, CARD_PAD
    cx, cy = px + pw / 2, py + ph / 2
    parts: List[str] = [
        f'<rect x="1" y="1" width="{CARD_W - 2}" height="{height - 2}" rx="14" fill="{theme.bg}" '
        f'stroke="{theme.accent}" stroke-opacity=".55"/>',
        f'<clipPath id="card"><rect x="1" y="1" width="{CARD_W - 2}" height="{height - 2}" rx="14"/></clipPath>',
        '<g clip-path="url(#card)">',
    ]
    # concentric spotlight rings behind the portrait
    r_max = max(pw, ph) * 0.62
    for i in range(6):
        r = r_max * (1 - i * 0.15)
        parts.append(
            f'<circle class="ring" style="--o:{num(cx)}px {num(cy)}px;animation-delay:{num(i * 0.25)}s" '
            f'cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="none" stroke="{theme.spark}" '
            f'stroke-width="{num(2.5 - i * 0.3)}" stroke-opacity="{num(0.9 - i * 0.12)}"/>'
        )
    for i, d in enumerate(dot_rows(grid, px, py)):
        if d:
            parts.append(
                f'<path class="a" style="animation-delay:{num(0.2 + i * 0.05)}s" d="{d}" stroke="{theme.accent}" '
                f'stroke-width="{num(DOT_SIZE)}" stroke-linecap="round" fill="none"/>'
            )
    parts.append("</g>")

    # title block on the right, vertically centred
    lines = card["lines"]
    block_h = 44 + len(lines) * 30 + 70
    y = cy - block_h / 2 + 30
    t = 0.2 + rows * 0.05
    parts.append(text(TEXT_X, y, card["title"].upper(), size=30, fill=theme.accent, weight="800",
                      spacing=3, cls="a", delay=t))
    y += 44
    for line in lines:
        t += 0.15
        parts.append(text(TEXT_X, y, line, size=20, fill=theme.text, cls="a", delay=t))
        y += 30
    t += 0.15
    y += 4
    parts.append(f'<rect class="a" style="animation-delay:{num(t)}s" x="{TEXT_X}" y="{num(y)}" '
                 f'width="{num(CARD_W - TEXT_X - CARD_PAD)}" height="2" fill="{theme.spark}"/>')
    t += 0.15
    parts.append(text(TEXT_X, y + 32, card["tagline"].upper(), size=13, fill=theme.spark, weight="700",
                      spacing=5, cls="a", delay=t))
    alt = f"{card['title']} {' '.join(lines)}"
    return document(CARD_W, height, "".join(parts), title=alt, style=CARD_STYLE)

