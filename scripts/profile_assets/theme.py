"""Red, silver, gold and black colour tokens (one theme, used in both GitHub colour modes)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    bg: str       # page black
    surface: str  # raised card black
    text: str     # silver
    accent: str   # gold: portrait, logos, keys, titles
    spark: str    # red: play button, equaliser, cursor, labels
    muted: str    # dim silver


BLACK = Theme(
    bg="#0b0b0d",
    surface="#17171b",
    text="#d0d3d8",
    accent="#d4af37",
    spark="#d7263d",
    muted="#7c8089",
)
