import shutil
from pathlib import Path

from PIL import Image

from build import build

REPO = Path(__file__).resolve().parents[2]


def _fixture_repo(tmp_path):
    shutil.copy(REPO / "profile.yml", tmp_path / "profile.yml")
    shutil.copytree(REPO / "assets" / "icons", tmp_path / "assets" / "icons")
    (tmp_path / "assets" / "src").mkdir()
    Image.new("RGBA", (60, 60), (200, 150, 120, 255)).save(tmp_path / "assets" / "src" / "portrait.png")
    return tmp_path


def test_build_writes_every_asset_for_both_themes(tmp_path):
    root = _fixture_repo(tmp_path)
    names = sorted(p.name for p in build(root))
    for theme in ("dark", "light"):
        for stem in ("hero", "orchestra", "repertoire-header", "track-1", "track-2", "track-3",
                     "ticket-linkedin", "ticket-email"):
            assert f"{stem}-{theme}.svg" in names
    assert len(names) == 16


def test_build_is_deterministic(tmp_path):
    root = _fixture_repo(tmp_path)
    first = {p.name: p.read_bytes() for p in build(root)}
    second = {p.name: p.read_bytes() for p in build(root)}
    assert first == second


def test_every_icon_slug_in_profile_is_vendored():
    import yaml

    profile = yaml.safe_load((REPO / "profile.yml").read_text(encoding="utf-8"))
    players = [p for s in profile["orchestra"]["sections"] for p in s["players"]]
    players += profile["orchestra"]["podium"]["players"]
    for p in players:
        assert ("icon" in p) != ("mono" in p), p
        if "icon" in p:
            assert (REPO / "assets" / "icons" / f"{p['icon']}.svg").exists(), p["icon"]
