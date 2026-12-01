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
    """Map slug -> path data for every <slug>.svg in icon_dir (all of an icon's paths, joined)."""
    out = {}
    for f in sorted(icon_dir.glob("*.svg")):
        paths = _PATH_RE.findall(f.read_text())
        if paths:
            out[f.stem] = "".join(paths)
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
