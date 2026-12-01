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
