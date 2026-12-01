"""Tiny helpers for writing SVG markup as strings."""
from __future__ import annotations

from xml.sax.saxutils import escape

FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
CHAR_W = 0.6  # monospace advance width as a fraction of font size


def esc(value: str) -> str:
    """Escape text for use in SVG element content or a double-quoted attribute."""
    return escape(str(value), {'"': "&quot;"})


def num(value: float) -> str:
    """Format a coordinate compactly and deterministically: 12.0 -> '12', 1.25 -> '1.25'."""
    out = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if out == "-0" else out


def text_width(value: str, size: float) -> float:
    """Approximate rendered width of monospace text."""
    return len(value) * size * CHAR_W


def text(x: float, y: float, value: str, *, size: float, fill: str, weight: str = "",
         anchor: str = "", spacing: float = 0, cls: str = "", delay: float = -1) -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'font-size="{num(size)}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if spacing:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if delay >= 0:
        attrs.append(f'style="animation-delay:{num(delay)}s"')
    return f"<text {' '.join(attrs)}>{esc(value)}</text>"


def document(width: int, height: int, body: str, *, title: str, style: str = "") -> str:
    style_block = f"<style>{style}</style>" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" '
        f'font-family="{esc(FONT)}">'
        f"<title>{esc(title)}</title>{style_block}{body}</svg>\n"
    )
