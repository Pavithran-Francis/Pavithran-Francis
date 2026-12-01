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
