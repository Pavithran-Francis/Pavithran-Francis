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
