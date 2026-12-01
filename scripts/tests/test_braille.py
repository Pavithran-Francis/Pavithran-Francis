import numpy as np
from PIL import Image

from profile_assets.braille import CELL_H, CELL_W, DOT_X, DOT_Y, dot_grid, dot_rows


def _png(tmp_path, rgba, size=(40, 40)):
    path = tmp_path / "p.png"
    Image.new("RGBA", size, rgba).save(path)
    return path


def test_transparent_image_has_no_dots(tmp_path):
    grid = dot_grid(_png(tmp_path, (255, 255, 255, 0)), 10, 5, invert=False)
    assert grid.shape == (20, 20)
    assert not grid.any()


def test_white_subject_gives_dots_for_light_and_none_for_dark_theme(tmp_path):
    path = tmp_path / "half.png"
    img = Image.new("RGBA", (40, 40), (0, 0, 0, 255))
    img.paste((255, 255, 255, 255), (0, 0, 20, 40))  # left half white, right half black
    img.save(path)
    light_dots = dot_grid(path, 10, 5, invert=False)
    dark_dots = dot_grid(path, 10, 5, invert=True)
    assert light_dots[:, :8].all() and not light_dots[:, 12:].any()
    assert dark_dots[:, 12:].all() and not dark_dots[:, :8].any()


def test_outline_marks_silhouette_edge(tmp_path):
    path = tmp_path / "black.png"
    Image.new("RGBA", (40, 40), (0, 0, 0, 255)).save(path)
    assert not dot_grid(path, 10, 5, invert=False).any()
    edged = dot_grid(path, 10, 5, invert=False, outline=True)
    assert edged[0].all() and edged[:, 0].all() and edged[:, -1].all()  # top, left, right
    assert not edged[-1, 5]  # bottom is a crop line, not an edge
    assert not edged[5, 5]   # interior


def test_dot_rows_positions_follow_braille_cells():
    grid = np.zeros((8, 4), dtype=bool)  # 2 braille rows x 2 braille cols
    grid[0, 0] = True   # cell (0,0), top-left dot
    grid[7, 3] = True   # cell (1,1), bottom-right dot
    rows = dot_rows(grid, 10, 20)
    assert rows[0] == f"M{10 + DOT_X[0]:g} {20 + DOT_Y[0]:g}h0"
    assert rows[1] == f"M{10 + CELL_W + DOT_X[1]:g} {20 + CELL_H + DOT_Y[3]:g}h0"
